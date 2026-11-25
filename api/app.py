import pandas as pd
from flask import Flask, request, jsonify
from pycaret import load_model

app = Flask(__name__)

model = load_model("gbr_item_sales")

def mrp_bin(mrp):
    if mrp <= 70: return 'Low'
    if mrp <= 140: return 'Medium'
    if mrp <= 200: return 'High'
    return 'Very High'

@app.route("/predict", methods=["POST"])
def predict():
    d = request.get_json()

    row = pd.DataFrame([{
        'Item_Weight': d['Item_Weight'],
        'Item_Fat_Content': d['Item_Fat_Content'],
        'Item_Visibility': d['Item_Visibility'],
        'Item_Type': d['Item_Type'],
        'Item_MRP': d['Item_MRP'],
        'Outlet_Size': d['Outlet_Size'],
        'Outlet_Location_Type': d['Outlet_Location_Type'],
        'Outlet_Type': d['Outlet_Type'],
        'Outlet_Age': 2013 - d['Outlet_Establishment_Year'],
        'Item_Category': d['Item_Category'],
        'Visibility_Zero': int(d['Item_Visibility'] == 0),
        'MRP_Bins': mrp_bin(d['Item_MRP']),
    }])

    prediction = model.predict(row)[0]
    return jsonify({"Item_Outlet_Sales": round(float(prediction), 2)})