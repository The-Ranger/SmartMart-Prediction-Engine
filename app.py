import logging
import pandas as pd
from flask import Flask, request, jsonify
from pycaret import load_model
from datetime import datetime
from werkzeug.exceptions import HTTPException

app = Flask(__name__)
logger = logging.getLogger(__name__)

model = load_model("gbr_item_sales")

NUMERIC_FIELDS = {
    'Item_Weight': (0, None),
    'Item_Visibility': (0, 1),
    'Item_MRP': (0, None),
}

CATEGORICAL_FIELDS = {
    'Item_Fat_Content': {'Low Fat', 'Regular', 'Non-Edible'},
    'Item_Type': {
        'Baking Goods', 'Breads', 'Breakfast', 'Canned', 'Dairy', 'Frozen Foods',
        'Fruits and Vegetables', 'Hard Drinks', 'Health and Hygiene', 'Household',
        'Meat', 'Others', 'Seafood', 'Snack Foods', 'Soft Drinks', 'Starchy Foods',
    },
    'Outlet_Size': {'Small', 'Medium', 'High'},
    'Outlet_Location_Type': {'Tier 1', 'Tier 2', 'Tier 3'},
    'Outlet_Type': {'Grocery Store', 'Supermarket Type1', 'Supermarket Type2', 'Supermarket Type3'},
    'Item_Category': {'Food', 'Drinks', 'Non-Consumable'},
}


def mrp_bin(mrp):
    if mrp <= 70: return 'Low'
    if mrp <= 140: return 'Medium'
    if mrp <= 200: return 'High'
    return 'Very High'


def validate(d):
    errors = {}

    for field, (lo, hi) in NUMERIC_FIELDS.items():
        if field not in d:
            errors[field] = "required"
            continue
        v = d[field]
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            errors[field] = "must be a number"
        elif v < lo or (hi is not None and v > hi):
            errors[field] = f"must be between {lo} and {hi}" if hi is not None else f"must be >= {lo}"

    for field, allowed in CATEGORICAL_FIELDS.items():
        if field not in d:
            errors[field] = "required"
        elif d[field] not in allowed:
            errors[field] = f"must be one of {sorted(allowed)}"

    year = d.get('Outlet_Establishment_Year')
    if year is None:
        errors['Outlet_Establishment_Year'] = "required"
    elif isinstance(year, bool) or not isinstance(year, int):
        errors['Outlet_Establishment_Year'] = "must be an integer"
    elif not 1900 <= year <= datetime.now().year:
        errors['Outlet_Establishment_Year'] = f"must be between 1900 and {datetime.now().year}"

    return errors


@app.route("/predict", methods=["POST"])
def predict():
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    errors = validate(d)
    if errors:
        return jsonify({"error": "Invalid input", "details": errors}), 422

    row = pd.DataFrame([{
        'Item_Weight': d['Item_Weight'],
        'Item_Fat_Content': d['Item_Fat_Content'],
        'Item_Visibility': d['Item_Visibility'],
        'Item_Type': d['Item_Type'],
        'Item_MRP': d['Item_MRP'],
        'Outlet_Size': d['Outlet_Size'],
        'Outlet_Location_Type': d['Outlet_Location_Type'],
        'Outlet_Type': d['Outlet_Type'],
        'Outlet_Age': datetime.now().year - d['Outlet_Establishment_Year'],
        'Item_Category': d['Item_Category'],
        'Visibility_Zero': int(d['Item_Visibility'] == 0),
        'MRP_Bins': mrp_bin(d['Item_MRP']),
    }])

    try:
        prediction = model.predict(row)[0]
    except Exception:
        logger.exception("Prediction failed")
        return jsonify({"error": "Prediction failed"}), 500

    return jsonify({"Item_Outlet_Sales": round(float(prediction), 2)})


@app.errorhandler(HTTPException)
def handle_http_error(e):
    return jsonify({"error": e.name, "details": e.description}), e.code


@app.errorhandler(Exception)
def handle_unexpected_error(e):
    logger.exception("Unhandled error")
    return jsonify({"error": "Internal server error"}), 500
