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


class ContentTests(unittest.TestCase):
    def test_pages_show_no_store_codes(self):
        import content

        shown = json.dumps([content.HOME, content.EXPLORE, content.MODEL])
        self.assertNotRegex(shown, r"OUT\d{3}")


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

    def test_sends_store_inputs_and_ratio_visibility(self):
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

    def test_warns_only_for_stores_not_in_the_data(self):
        def warnings():
            return " ".join(w.value for w in self.at.warning)

        self.assertEqual(warnings(), "")  # the default is a real store
        self.at.number_input(key="predict_year").set_value(1990).run()
        self.assertIn("opening year", warnings())
        self.at.segmented_control(key="predict_outlet_size").set_value("High").run()
        self.at.segmented_control(key="predict_tier").set_value("Tier 3").run()
        self.at.number_input(key="predict_year").set_value(1987).run()
        self.assertEqual(warnings(), "")  # Type1, High, Tier 3, 1987 exists
        self.at.selectbox(key="predict_outlet_type").select("Supermarket Type3").run()
        self.assertIn("type, size, and location", warnings())
        opened = self.estimate(**self.reply())  # untested stores can still be estimated
        sent = json.loads(opened.call_args.args[0].data)
        self.assertEqual(sent["Outlet_Type"], "Supermarket Type3")
        self.assertEqual(sent["Outlet_Size"], "High")

    def test_item_type_limits_category_and_fat(self):
        self.at.selectbox(key="predict_item_type").select("Household").run()
        self.assertEqual(self.at.session_state["predict_category"], "Non-Consumable")
        self.assertEqual(self.at.session_state["predict_fat"], "Low Fat")
        self.at.selectbox(key="predict_item_type").select("Meat").run()
        self.assertEqual(self.at.session_state["predict_category"], "Food")
        self.assertEqual([e.value for e in self.at.exception], [])

    def test_changed_inputs_are_flagged_and_reset_clears(self):
        self.estimate(**self.reply())
        self.at.number_input(key="predict_year").set_value(1987).run()
        self.estimate(**self.reply())
        self.at.selectbox(key="predict_outlet_type").select("Grocery Store").run()
        self.assertTrue(any("Inputs have changed" in w.value for w in self.at.warning))
        self.button("Reset").click().run()
        self.assertEqual(self.at.session_state["predict_outlet_type"], "Supermarket Type1")
        self.assertEqual(self.at.session_state["predict_year"], 1999)
        self.assertEqual(len(self.at.warning), 0)
        self.assertNotIn("$2,500", page_text(self.at))


if __name__ == "__main__":
    unittest.main()
