"""API tests. Run from the project folder: python -m unittest discover tests"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "api"))

import app as api  # noqa: E402  (api/app.py, found through the path above)
from rules import OUTLETS, ITEM_TYPES, categories_for, fat_contents_for  # noqa: E402

SAMPLE = {
    "Item_Weight": 9.3,
    "Item_Fat_Content": "Low Fat",
    "Item_Visibility": 0.16,
    "Item_Type": "Dairy",
    "Item_MRP": 249.8,
    "Outlet_Size": "Medium",
    "Outlet_Location_Type": "Tier 1",
    "Outlet_Type": "Supermarket Type1",
    "Outlet_Establishment_Year": 1999,
    "Item_Category": "Food",
}


class PredictTests(unittest.TestCase):
    def setUp(self):
        self.client = api.app.test_client()

    def post(self, **changes):
        # json.dumps allows NaN, which the API has to reject.
        return self.client.post(
            "/predict", data=json.dumps({**SAMPLE, **changes}), content_type="application/json"
        )

    def test_valid_request_uses_store_age_in_2013(self):
        response = self.post()
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        # 4096.64 is the model output for Outlet_Age 14. Age 27 would give 3670.85.
        self.assertAlmostEqual(body["Item_Outlet_Sales"], 4096.64, places=2)
        self.assertLess(body["range_low"], body["Item_Outlet_Sales"])
        self.assertGreater(body["range_high"], body["Item_Outlet_Sales"])

    def test_never_negative(self):
        response = self.post(
            Item_MRP=31.3, Outlet_Type="Grocery Store", Outlet_Size="Small",
        )
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(body["Item_Outlet_Sales"], 0)
        self.assertGreaterEqual(body["range_low"], 0)

    def test_every_allowed_item_and_store_is_accepted(self):
        for item_type in ITEM_TYPES:
            for category in categories_for(item_type):
                for fat in fat_contents_for(item_type, category):
                    response = self.post(
                        Item_Type=item_type, Item_Category=category, Item_Fat_Content=fat
                    )
                    self.assertEqual(response.status_code, 200, (item_type, category, fat))
        for outlet_type, size, tier, year in OUTLETS.values():
            response = self.post(
                Outlet_Type=outlet_type, Outlet_Size=size,
                Outlet_Location_Type=tier, Outlet_Establishment_Year=year,
            )
            self.assertEqual(response.status_code, 200, (outlet_type, size, tier, year))

    def test_invalid_input_returns_422(self):
        cases = [
            {"Outlet_Size": "Missing"},
            {"Item_Fat_Content": "Non-Edible"},
            {"Item_MRP": float("nan")},
            {"Item_MRP": 1e9},
            {"Item_Weight": "heavy"},
            {"Item_Visibility": 1.5},
            {"Outlet_Establishment_Year": 2020},
            {"Item_Type": ["Dairy"]},
            {"Item_Type": "Fruits and Vegetables", "Item_Category": "Drinks"},
            {"Item_Type": "Household", "Item_Category": "Non-Consumable", "Item_Fat_Content": "Regular"},
        ]
        for changes in cases:
            with self.subTest(changes=changes):
                self.assertEqual(self.post(**changes).status_code, 422)

    def test_missing_field_and_bad_body(self):
        partial = {k: v for k, v in SAMPLE.items() if k != "Item_MRP"}
        self.assertEqual(self.client.post("/predict", json=partial).status_code, 422)
        self.assertEqual(self.client.post("/predict", data="x").status_code, 400)


if __name__ == "__main__":
    unittest.main()
