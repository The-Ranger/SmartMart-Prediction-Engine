import requests

URL = "http://127.0.0.1:5000/predict"

sample = {
    'Item_Weight': 9.3,
    'Item_Fat_Content': 'Low Fat',
    'Item_Visibility': 0.16,
    'Item_Type': 'Dairy',
    'Item_MRP': 249.8,
    'Outlet_Size': 'Medium',
    'Outlet_Location_Type': 'Tier 1',
    'Outlet_Type': 'Supermarket Type1',
    'Outlet_Establishment_Year': 1999,
    'Item_Category': 'Food',
}

cases = [
    ("Valid request", sample),
    ("Cheap item, zero visibility", {**sample, 'Item_MRP': 50, 'Item_Visibility': 0}),
    ("Grocery store, Tier 3", {**sample, 'Outlet_Type': 'Grocery Store', 'Outlet_Location_Type': 'Tier 3'}),
]

for name, payload in cases:
    r = requests.post(URL, json=payload)
    print(f"{name}: {r.status_code} {r.json()}")
