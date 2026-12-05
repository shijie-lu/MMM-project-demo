"""Session lifecycle tests with an injected sampler failure, without fitting."""

import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch


@unittest.skipUnless(find_spec("streamlit"), "Use requirements.txt for Streamlit tests")
class SessionTests(unittest.TestCase):
    def test_failure_retry_and_source_reset(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()

        def click(label):
            next(b for b in app.button if b.label == label).click().run()

        with patch("channel_view.fit_model", side_effect=ValueError("private input")) as fit:
            click("Load synthetic example")
            click("Channel Analysis")
            fit.assert_not_called()
            click("Run analysis")
            self.assertFalse(app.exception)
            self.assertIn("Sampling failed", app.error[0].value)
            self.assertNotIn("private input", app.error[0].value)
            self.assertNotIn("model", app.session_state["analysis"])
            self.assertNotIn("report", app.session_state["analysis"])
            click("Budget Planning")
            click("Channel Analysis")
            self.assertEqual(fit.call_count, 1)
            click("Retry analysis")
            self.assertEqual(fit.call_count, 2)
            click("Data")
            click("Change data source")
            self.assertNotIn("analysis", app.session_state)

    def test_planning_blocks_bad_quality_and_failed_replay(self):
        from types import SimpleNamespace
        from streamlit.testing.v1 import AppTest
        from model_fit import fingerprint

        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
        next(b for b in app.button if b.label == "Load synthetic example").click().run()
        key = fingerprint(app.session_state["report"].data)
        run = dict(key=key, status="completed", fitted_at="test fixture",
                   model=None, report=SimpleNamespace(quality={}))
        app.session_state["analysis"] = run
        next(b for b in app.button if b.label == "Budget Planning").click().run()
        self.assertIn("Comparison blocked", app.error[0].value)
        self.assertTrue(any("Model caution" in item.value for item in app.markdown))
        self.assertTrue(any("resolve the diagnostic issues" in item.value for item in app.markdown))
        self.assertFalse(app.table)
        run["report"].quality = dict(divergences=0, max_parameter_rhat=1, min_parameter_bulk_ess=500)
        app.session_state["analysis"] = run
        app.run()
        self.assertIn("Unable to verify", app.error[0].value)
        self.assertTrue(any("Assessment unavailable" in item.value for item in app.markdown))
        self.assertFalse(app.table)
        app.session_state["analysis"] = dict(run, key="different dataset")
        app.run()
        self.assertIn("active dataset", app.info[0].value)
        self.assertTrue(any("Assessment unavailable" in item.value for item in app.markdown))
        self.assertFalse(app.table)
