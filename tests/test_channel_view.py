import unittest
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
from streamlit.testing.v1 import AppTest

from channel_view import breakdown_shares, estimate_text, rounded_diagnostics_hide_caution, sampling_findings
from model_fit import fingerprint


class ChannelViewTests(unittest.TestCase):
    def test_breakdown_uses_modeled_means_and_falls_back_for_signed_or_unavailable_values(self):
        components = {"Paid media": (30, 10, 50), "Baseline": (70, 55, 90)}
        self.assertEqual(breakdown_shares(components), {"Paid media": 0.3, "Baseline": 0.7})
        for promotions in ((-5, -9, -1), (5, -1, 9), (float("nan"), 0, 1)):
            self.assertIsNone(breakdown_shares({**components, "Promotions": promotions}))
        self.assertIsNone(breakdown_shares({"Paid media": (0, 0, 0), "Baseline": (0, 0, 0)}))
        self.assertIsNone(breakdown_shares({"Paid media": (1e308,) * 3, "Baseline": (1e308,) * 3}))

    def test_formats_intervals_without_signed_zero_or_invalid_values(self):
        self.assertEqual(estimate_text((-1234.567, -1500, -0.001), prefix="$"),
                         "−$1,234.57 (−$1,500.00 – $0.00)")
        self.assertEqual(estimate_text((1.5, 1, 2), suffix="x"), "1.50x (1.00x – 2.00x)")
        self.assertEqual(estimate_text((40, 20, 75), decimals=1, suffix="%"), "40.0% (20.0% – 75.0%)")
        self.assertEqual(estimate_text((1, float("inf"), 2)), "Unavailable")
        self.assertEqual(estimate_text(None, prefix="$"), "Unavailable")

    def test_caution_within_display_rounding_boundary(self):
        self.assertTrue(rounded_diagnostics_hide_caution({"max_parameter_rhat": 1.01001}))
        self.assertTrue(rounded_diagnostics_hide_caution({"min_parameter_bulk_ess": 399.999}))
        self.assertFalse(rounded_diagnostics_hide_caution(
            {"max_parameter_rhat": 1.01, "min_parameter_bulk_ess": 400},
        ))
        self.assertFalse(rounded_diagnostics_hide_caution(
            {"max_parameter_rhat": 1.011, "min_parameter_bulk_ess": float("nan")},
        ))

    def test_missing_diagnostics_never_display_a_pass(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
        next(button for button in app.button if button.label == "Load synthetic example").click().run()
        report = SimpleNamespace(
            quality={"max_parameter_rhat": float("nan")},
            weekly=pd.DataFrame({"observed": [100, 200]}),
            paid=(20, 10, 30),
            paid_iroas=(1, 0.5, 1.5),
            channels=[
                dict(channel=name, spend=10, contribution=(10, 5, 15), average=(1, 0.5, 1.5),
                     share=(0.5, 0.4, 0.6))
                for name in ("search_spend", "social_spend")
            ],
            components={"Baseline": (80, 60, 100), "Promotions": (-10, -15, -5)},
        )
        app.session_state["analysis"] = dict(
            key=fingerprint(app.session_state["report"].data), status="completed", report=report, seconds=1,
        )
        next(button for button in app.button if button.label == "Channel Analysis").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Ready for Modeling" in item.value for item in app.markdown))
        self.assertTrue(any("Needs review" in item.value for item in app.markdown))
        self.assertFalse(any("Passed sampling checks" in item.value for item in app.markdown))
        self.assertIn("Budget Planning unavailable", app.warning[0].value)
        self.assertEqual([item.value for item in app.metric if item.label in (
            "Divergences", "Max R-hat", "Min bulk ESS")], ["Unavailable"] * 3)
        self.assertFalse(app.get("arrow_vega_lite_chart"))

    def test_diagnostic_findings_identify_only_failing_or_missing_fields(self):
        self.assertEqual(sampling_findings({
            "divergences": 3, "max_parameter_rhat": 1.01, "min_parameter_bulk_ess": 399.99,
        }), ["Divergences 3", "Min bulk ESS 399.99"])
        self.assertEqual(sampling_findings({
            "divergences": 0, "max_parameter_rhat": 1.01001, "min_parameter_bulk_ess": None,
        }), ["Max R-hat 1.0100", "Min bulk ESS unavailable"])
