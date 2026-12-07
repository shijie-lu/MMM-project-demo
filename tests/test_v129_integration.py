"""Product integration tests using the accepted evaluator with synthetic draws."""

from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

import numpy as np
from streamlit.testing.v1 import AppTest

from model_fit import CHANNELS, fingerprint
from planning import Response, allocation
from posterior_planning import VerifiedPlanning, _JointSupport


ROOT = Path(__file__).resolve().parents[1]
QUALITY = {"divergences": 0, "max_parameter_rhat": 1.0, "min_parameter_bulk_ess": 900}


class ProductIntegrationTests(TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(ROOT / "app.py")).run()
        self.click("Load synthetic example")
        self.data = self.app.session_state["report"].data
        self.history = self.data[CHANNELS].to_numpy()
        posterior = Response(np.full((4, 1, 8, 2), .25), np.ones((1, 8, 2)),
                             np.tile([2100., 600.], (1, 8, 1)), np.array([600., 600.]))
        self.planning = VerifiedPlanning(posterior, self.history, _JointSupport(self.history), 0.)
        self.run = dict(key=fingerprint(self.data), status="completed", fitted_at="test", model=None,
                        report=SimpleNamespace(quality=QUALITY), seconds=1.0,
                        verified_planning=self.planning)
        self.app.session_state["analysis"] = self.run

    def click(self, label):
        next(widget for widget in self.app.button if widget.label == label).click().run()
        self.assertFalse(self.app.exception)

    def edit(self, key, value):
        self.app.number_input(key=key).set_value(value).run()
        self.assertFalse(self.app.exception)

    def contains(self, element, text):
        return any(text in item.value for item in getattr(self.app, element))

    def test_exact_candidate_state_apply_nav_manual_edit_and_reset(self):
        self.click("Budget Planning")
        self.assertNotIn("candidate", self.run)
        self.edit("search_max", 55.13)
        self.click("Find Best Allocation")
        key, result = self.run["candidate"]
        self.assertEqual(result.candidate_cents, (391580, 318705))
        naive = allocation(key[0], round(100 * result.candidate_cents[0] / sum(result.candidate_cents), 1))
        self.assertNotEqual(round(naive[0] * 100), result.candidate_cents[0])
        self.assertTrue(self.contains("caption", "manual scenario"))
        self.click("Apply to Proposed")
        self.assertTrue(self.contains("caption", "exact cents"))
        self.assertTrue(self.contains("markdown", "3,915.80"))
        self.assertIs(self.run["applied_candidate"], result)
        self.click("Data")
        self.click("Budget Planning")
        self.assertTrue(self.contains("caption", "exact cents"))
        self.assertIs(self.run["applied_candidate"], result)
        self.edit("share", 55.2)
        self.assertNotIn("applied_candidate", self.run)
        self.assertIs(self.run["candidate"][1], result)
        self.assertTrue(self.contains("caption", "manual scenario"))
        self.click("Reset to baseline")
        self.assertNotIn("candidate", self.run)
        self.assertTrue(self.contains("markdown", "No allocation change"))

    def test_budget_constraint_and_source_invalidate_applied_candidate(self):
        self.click("Budget Planning")
        for field, value in (("search_max", 75.), ("budget", 7200.)):
            self.click("Find Best Allocation")
            self.click("Apply to Proposed")
            self.edit(field, value)
            self.assertNotIn("candidate", self.run)
            self.assertNotIn("applied_candidate", self.run)
            self.assertTrue(self.contains("caption", "manual scenario"))
        self.click("Find Best Allocation")
        self.click("Apply to Proposed")
        self.click("Data")
        self.click("Change data source")
        self.assertNotIn("analysis", self.app.session_state)
        self.assertNotIn("search_max", self.app.session_state)
        self.click("Budget Planning")
        self.assertTrue(self.contains("markdown", "Assessment unavailable"))
        self.assertFalse(any(item.label == "Apply to Proposed" for item in self.app.button))

    def test_invalid_search_preserves_manual_comparison(self):
        self.click("Budget Planning")
        self.edit("search_min", 90.)
        self.edit("search_max", 80.)
        self.click("Find Best Allocation")
        self.assertTrue(self.contains("warning", "minimum shares"))
        self.assertTrue(self.contains("markdown", "Reallocation on hold"))
        self.assertTrue(self.contains("markdown", "Both allocations match"))
        self.edit("search_max", 100.)
        self.edit("social_min", 70.)
        self.click("Find Best Allocation")
        self.assertTrue(self.contains("warning", "No allocation meets"))
        self.assertTrue(self.contains("markdown", "Reallocation on hold"))
        self.assertTrue(self.contains("markdown", "Both allocations match"))
        self.edit("budget", 0.)
        self.assertTrue(next(b for b in self.app.button if b.label == "Find Best Allocation").disabled)

    def test_applied_candidate_blocks_action_when_baseline_violates_limits(self):
        self.click("Budget Planning")
        self.edit("search_min", 55.)
        self.click("Find Best Allocation")
        self.assertTrue(self.contains("warning", "Baseline falls outside"))
        self.assertFalse(self.app.success)
        self.click("Apply to Proposed")
        self.assertTrue(self.contains("markdown", "Keep spend decisions on hold"))
        self.assertFalse(self.contains("markdown", "candidate for a bounded evaluation"))

    def test_manual_search_limit_breach_keeps_comparison_and_blocks_advice(self):
        self.click("Budget Planning")
        self.edit("search_max", 55.13)
        self.edit("share", 55.2)
        self.assertTrue(self.contains("warning", "Proposed falls outside the search limits for share"))
        self.assertTrue(self.contains("markdown", "Reallocation on hold"))
        self.assertTrue(self.contains("markdown", "higher modeled paid-media revenue"))
        self.assertFalse(self.contains("markdown", "candidate for a bounded evaluation"))

    def test_joint_support_controls_manual_advice(self):
        self.run["verified_planning"] = Mock(wraps=self.planning)
        self.run["verified_planning"].joint_support.return_value = "unknown"
        self.run["verified_planning"].replay_error = 0.
        self.click("Budget Planning")
        self.edit("share", 62.)
        self.assertTrue(self.contains("warning", "unverifiable historical joint support"))
        self.assertTrue(self.contains("markdown", "Keep spend decisions on hold"))
        self.assertFalse(self.contains("markdown", "candidate for a bounded evaluation"))

    def test_replacing_fit_drops_candidate_even_with_same_fingerprint(self):
        self.click("Budget Planning")
        self.click("Find Best Allocation")
        self.click("Apply to Proposed")
        self.app.session_state["analysis"] = {key: value for key, value in self.run.items()
                                             if key not in ("candidate", "applied_candidate", "planning_inputs_initialized")}
        self.app.run()
        self.assertFalse(self.app.exception)
        self.assertFalse(any(item.label == "Apply to Proposed" for item in self.app.button))
        self.assertTrue(self.contains("caption", "manual scenario"))
        self.assertTrue(self.contains("markdown", "No allocation change"))

    def test_channel_response_settings_and_invalid_fit(self):

        def render():
            from channel_view import channel_analysis
            import streamlit as st
            channel_analysis(st.session_state.data_report, "Synthetic example", lambda page: None)

        app = AppTest.from_function(render)
        app.session_state["data_report"] = self.app.session_state["report"]
        app.session_state["analysis"] = self.run
        with patch("channel_view.render_report"):
            app.run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[-1].label, "Marginal iROAS at reference")
            self.assertEqual(len(app.get("vega_lite_chart")), 2)
            self.assertEqual([item.label for item in app.expander].count("Model Settings & Assumptions"), 1)
            self.assertFalse(app.number_input)
            self.assertIn("3,160.95", app.text[-2].value)
            app.radio(key="response_channel").set_value("Paid social").run()
            self.assertFalse(app.exception)
            self.assertIn("3,941.90", app.text[-2].value)
            app.session_state["analysis"] = dict(self.run, report=SimpleNamespace(quality={}))
            app.run()
            self.assertFalse(app.exception)
            self.assertTrue(any("unavailable until sampling diagnostics pass" in value.value for value in app.warning))
            self.assertEqual(len(app.get("vega_lite_chart")), 0)
