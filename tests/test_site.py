"""Site tests. Run from the project folder: python -m unittest discover tests"""

import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib.error import URLError

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

PREDICT = str(ROOT / "views" / "predict.py")
REPLY = {"Item_Outlet_Sales": 2500.0, "range_low": 1000.0, "range_high": 4000.0}


def page_text(at):
    return " ".join(element.proto.body for element in at.get("html"))


class PageTests(unittest.TestCase):
    def test_every_page_loads(self):
        for name in ("home", "explore", "predict", "model"):
            with self.subTest(page=name):
                at = AppTest.from_file(str(ROOT / "views" / f"{name}.py"), default_timeout=30)
                # Page links need the full app, so skip pages' navigation clicks here.
                at.run()
                self.assertEqual([e.value for e in at.exception], [])


class PredictTests(unittest.TestCase):
    def setUp(self):
        self.at = AppTest.from_file(PREDICT, default_timeout=30).run()

    def button(self, label):
        return next(b for b in self.at.button if b.label == label)

    def estimate(self, **patch):
        with mock.patch("urllib.request.urlopen", **patch) as opened:
            self.button("Estimate sales").click().run()
        return opened

    def reply(self):
        return {"side_effect": lambda *a, **k: io.BytesIO(json.dumps(REPLY).encode())}

    def test_no_estimate_before_the_button_is_pressed(self):
        self.assertIn("Press <strong>Estimate sales</strong>", page_text(self.at))

    def test_sends_store_profile_and_ratio_visibility(self):
        opened = self.estimate(**self.reply())
        sent = json.loads(opened.call_args.args[0].data)
        self.assertEqual(sent["Outlet_Size"], "Medium")
        self.assertEqual(sent["Outlet_Establishment_Year"], 1999)
        self.assertAlmostEqual(sent["Item_Visibility"], 0.054)
        self.assertIn("$2,500", page_text(self.at))
        self.assertIn("$1,000", page_text(self.at))

    def test_failure_shows_error_and_no_figure(self):
        self.estimate(**self.reply())
        self.estimate(side_effect=URLError("refused"))
        self.assertEqual(len(self.at.error), 1)
        self.assertNotIn("$2,500", page_text(self.at))

    def test_item_type_limits_category_and_fat(self):
        self.at.selectbox(key="predict_item_type").select("Household").run()
        self.assertEqual(self.at.session_state["predict_category"], "Non-Consumable")
        self.assertEqual(self.at.session_state["predict_fat"], "Low Fat")
        self.at.selectbox(key="predict_item_type").select("Meat").run()
        self.assertEqual(self.at.session_state["predict_category"], "Food")
        self.assertEqual([e.value for e in self.at.exception], [])

    def test_changed_inputs_are_flagged_and_reset_clears(self):
        self.estimate(**self.reply())
        self.at.selectbox(key="predict_outlet").select("OUT010").run()
        self.assertEqual(len(self.at.warning), 1)
        self.button("Reset").click().run()
        self.assertEqual(self.at.session_state["predict_outlet"], "OUT049")
        self.assertNotIn("$2,500", page_text(self.at))


if __name__ == "__main__":
    unittest.main()
