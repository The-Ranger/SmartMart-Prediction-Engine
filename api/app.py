"""Flask API that serves the gradient boosting sales model."""

import json
import logging
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request
from pycaret import load_model
from werkzeug.exceptions import HTTPException

from rules import (
    DATA_YEAR,
    FAT_CONTENTS,
    ITEM_CATEGORIES,
    ITEM_TYPES,
    categories_for,
    fat_contents_for,
)

HERE = Path(__file__).resolve().parent

app = Flask(__name__)
logger = logging.getLogger(__name__)

model = load_model(HERE / "gbr_item_sales")
# 5th and 95th percentiles of test-set errors, by size of prediction.
error_bands = json.loads((HERE / "error_bands.json").read_text(encoding="utf-8"))["bands"]

# Inclusive limits, taken from the range of the training data.
NUMERIC_FIELDS = {
    'Item_Weight': (4.5, 21.4),
    'Item_Visibility': (0, 0.33),
    'Item_MRP': (31, 267),
}
YEAR_RANGE = (1985, 2009)

CATEGORICAL_FIELDS = {
    'Item_Fat_Content': set(FAT_CONTENTS),
    'Item_Type': set(ITEM_TYPES),
    'Outlet_Size': {'Small', 'Medium', 'High'},
    'Outlet_Location_Type': {'Tier 1', 'Tier 2', 'Tier 3'},
    'Outlet_Type': {'Grocery Store', 'Supermarket Type1', 'Supermarket Type2', 'Supermarket Type3'},
    'Item_Category': set(ITEM_CATEGORIES),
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
        elif not lo <= v <= hi:  # also rejects NaN and infinity
            errors[field] = f"must be between {lo} and {hi}"

    for field, allowed in CATEGORICAL_FIELDS.items():
        if field not in d:
            errors[field] = "required"
        elif not isinstance(d[field], str) or d[field] not in allowed:
            errors[field] = f"must be one of {sorted(allowed)}"

    year = d.get('Outlet_Establishment_Year')
    lo, hi = YEAR_RANGE
    if year is None:
        errors['Outlet_Establishment_Year'] = "required"
    elif isinstance(year, bool) or not isinstance(year, int):
        errors['Outlet_Establishment_Year'] = "must be an integer"
    elif not lo <= year <= hi:
        errors['Outlet_Establishment_Year'] = f"must be between {lo} and {hi}"

    # Check combinations only once the individual values are known to be valid.
    if 'Item_Type' not in errors and 'Item_Category' not in errors:
        categories = categories_for(d['Item_Type'])
        if d['Item_Category'] not in categories:
            errors['Item_Category'] = f"must be one of {list(categories)} for {d['Item_Type']}"
        elif 'Item_Fat_Content' not in errors:
            fats = fat_contents_for(d['Item_Type'], d['Item_Category'])
            if d['Item_Fat_Content'] not in fats:
                errors['Item_Fat_Content'] = f"must be one of {list(fats)} for this item"

    return errors


def typical_range(prediction):
    """Range that held 90% of actual sales for similar test-set predictions."""
    for band in error_bands:
        if band["below"] is None or prediction < band["below"]:
            break
    low = max(0.0, prediction + band["low_error"])
    return low, prediction + band["high_error"]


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
        'Outlet_Age': DATA_YEAR - d['Outlet_Establishment_Year'],
        'Item_Category': d['Item_Category'],
        'Visibility_Zero': int(d['Item_Visibility'] == 0),
        'MRP_Bins': mrp_bin(d['Item_MRP']),
    }])

    try:
        # The model can go slightly below zero for cheap grocery items.
        prediction = max(0.0, float(model.predict(row)[0]))
    except Exception:
        logger.exception("Prediction failed")
        return jsonify({"error": "Prediction failed"}), 500

    low, high = typical_range(prediction)
    return jsonify({
        "Item_Outlet_Sales": round(prediction, 2),
        "range_low": round(low, 2),
        "range_high": round(high, 2),
    })


@app.errorhandler(HTTPException)
def handle_http_error(e):
    return jsonify({"error": e.name, "details": e.description}), e.code


@app.errorhandler(Exception)
def handle_unexpected_error(e):
    logger.exception("Unhandled error")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
