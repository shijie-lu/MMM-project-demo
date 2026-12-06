import unittest

from budget_view import (
    allocation_shares, chart_currency, interval_chart, revenue_interval, rounding_hides_direction, stepped_value,
)
from decision_insights import assess
from planning import allocation


class BudgetViewTests(unittest.TestCase):
    def test_allocation_shares_follow_actual_cents(self):
        search, social = allocation_shares(allocation(0.03, 50))
        self.assertAlmostEqual(search, 2 / 3)
        self.assertAlmostEqual(social, 1 / 3)
        self.assertEqual(allocation_shares(allocation(0.01, 49.9999)), (0, 1))
        self.assertEqual(allocation_shares(allocation(0.01, 50.0001)), (1, 0))
        self.assertEqual(allocation_shares(allocation(0, 73)), (None, None))

    def test_chart_spans_zero_interval_and_mean(self):
        for delta, domain in [
            ((3, 2, 4), [0, 4]),
            ((-3, -5, -2), [-5, 0]),
            ((0, -7, 3), [-7, 3]),
            ((9, 2, 3), [0, 9]),
            ((3, 3, 3), [0, 3]),
            ((-3, -3, -3), [-3, 0]),
            ((0, 0, 0), [-1, 1]),
            ((0.002, 0.001, 0.003), [0, 0.003]),
        ]:
            with self.subTest(delta=delta):
                chart = interval_chart(delta).to_dict()
                regions, zero, band, mean, labels = chart["layer"]
                self.assertEqual(zero["mark"]["strokeDash"], [4, 3])
                self.assertEqual(zero["data"]["values"], [{"zero": 0}])
                self.assertEqual(band["data"]["values"][0]["low"], delta[1])
                self.assertEqual(band["data"]["values"][0]["high"], delta[2])
                self.assertEqual(mean["mark"]["type"], "point")
                if max(map(abs, delta)) < 1:
                    self.assertEqual(band["encoding"]["x"]["axis"]["format"], ".3~g")
                actual_domain = band["encoding"]["x"]["scale"]["domain"]
                self.assertLessEqual(actual_domain[0], domain[0])
                self.assertGreaterEqual(actual_domain[1], domain[1])
                self.assertLess(actual_domain[0], 0)
                self.assertGreater(actual_domain[1], 0)
                self.assertEqual([r["end"] for r in regions["data"]["values"]], [0, actual_domain[1]])
                for layer in [regions, zero, band, mean, *labels["layer"]]:
                    self.assertEqual(layer["encoding"]["x"]["scale"]["domain"], actual_domain)
                label_items = [layer["data"]["values"][0] for layer in labels["layer"]]
                expected_positions = [delta[0], delta[1]]
                if delta[1] != delta[2]:
                    expected_positions.append(delta[2])
                self.assertEqual([item["position"] for item in label_items], expected_positions)
                lanes = [layer["encoding"]["y"]["value"] for layer in labels["layer"]]
                self.assertEqual(len(lanes), len(set(lanes)))

    def test_precision_and_direction_use_unrounded_endpoints(self):
        for delta in [(0.009, 0.004, 0.02), (-0.009, -0.02, -0.004)]:
            with self.subTest(delta=delta):
                self.assertTrue(rounding_hides_direction(delta))
                self.assertNotEqual(assess(delta).summary, "Inconclusive")
                self.assertIn("$0.00", revenue_interval(delta))
                self.assertNotIn("−$0.00", revenue_interval(delta))
        self.assertFalse(rounding_hides_direction((0, -0.001, 0.001)))
        self.assertFalse(rounding_hides_direction((1, 0, 2)))
        self.assertEqual(revenue_interval((-1234.32, -1500.9, -0.004)), "−$1,234.32 (−$1,500.90 – $0.00)")
        self.assertEqual(revenue_interval((0, 0, 0)), "$0.00 ($0.00 – $0.00)")
        self.assertEqual(revenue_interval((float("nan"), 0, 0)), "Unavailable")

    def test_result_marks_unavailable_relative_change_and_preserves_decision(self):
        from streamlit.testing.v1 import AppTest

        def render():
            from budget_view import scenario_results
            from planning import allocation

            zero = (0, 0, 0)
            proposed = (0.009, 0.004, 0.02)
            rows = [(zero, proposed, proposed), (zero, zero, zero), (zero, proposed, proposed)]
            scenario_results(rows, allocation(0.01, 0), allocation(0.01, 100), [("Proposed", "Search")])

        app = AppTest.from_function(render).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "$0.01")
        self.assertTrue(any("Relative to Baseline · Unavailable" in item.value for item in app.caption))
        self.assertTrue(any("unrounded endpoints" in item.value for item in app.caption))
        self.assertTrue(any("Proposed favored by model" in item.value for item in app.markdown))
        self.assertTrue(any("Keep spend decisions on hold" in item.value for item in app.markdown))
        self.assertIn("Proposed plan: Search weekly spend", app.warning[0].value)

    def test_subcent_chart_labels_do_not_hide_raw_direction(self):
        self.assertEqual(chart_currency(-0.004), "Between −$0.01 and $0.00")
        self.assertEqual(chart_currency(0.003), "Between $0.00 and $0.01")
        self.assertEqual(chart_currency(0), "$0.00")
        self.assertEqual(chart_currency(-101.23), "−$101.23")

    def test_step_adjustments_clamp_and_preserve_decimal_precision(self):
        for start, increment, end, limit in ((7102.85, 100, 7202.85, 10_000_000), (52.3456, 5, 57.3456, 100)):
            self.assertEqual(stepped_value(start, increment, limit), end)
            self.assertEqual(stepped_value(end, -increment, limit), start)
            self.assertEqual(stepped_value(0.01, -increment, limit), 0)
            self.assertEqual(stepped_value(limit - 0.01, increment, limit), limit)

    def test_step_button_and_reset_use_exact_session_values(self):
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import Mock

        from streamlit.testing.v1 import AppTest

        from model_fit import CHANNELS, fingerprint
        from planning import defaults

        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()

        def click(label):
            next(item for item in app.button if item.label == label).click().run()

        click("Load synthetic example")
        data = app.session_state["report"].data
        budget, share, _ = defaults(data[CHANNELS].to_numpy())
        quality = {"divergences": 0, "max_parameter_rhat": 1, "min_parameter_bulk_ess": 500}
        app.session_state["analysis"] = {
            "key": fingerprint(data), "status": "completed", "fitted_at": "test",
            "model": None, "report": SimpleNamespace(quality=quality),
        }
        zero = (0, 0, 0)
        compare = Mock(return_value=[(zero, zero, zero)] * 3)
        app.session_state["analysis"]["verified_planning"] = SimpleNamespace(
            compare=compare, joint_support=lambda plan: "inside",
        )
        app.session_state["analysis"]["verified_planning"].replay_error = 0
        click("Budget Planning")
        self.assertEqual(app.session_state["share"], share)
        self.assertEqual(app.number_input(key="share").format, "%.1f")
        self.assertNotEqual(share, round(share, 1))
        app.run()
        self.assertEqual(app.session_state["share"], share)
        self.assertEqual(compare.call_args.args[1].tolist(), allocation(budget, share).tolist())
        click("+ 5 pp")
        self.assertEqual(app.session_state["share"], stepped_value(share, 5, 100))
        click("− 5 pp")
        self.assertEqual(app.session_state["share"], share)
        click("+ $100")
        self.assertEqual(app.session_state["budget"], stepped_value(budget, 100, 10_000_000))
        app.number_input(key="share").set_value(52.3456).run()
        self.assertEqual(app.session_state["share"], 52.3)
        self.assertEqual(compare.call_args.args[1].tolist(), allocation(app.session_state["budget"], 52.3).tolist())
        app.number_input(key="share").set_value(52.1).run()
        self.assertEqual(app.session_state["share"], 52.1)
        click("Reset to baseline")
        self.assertEqual(app.session_state["share"], share)
        self.assertEqual(app.session_state["budget"], budget)
        self.assertEqual(compare.call_args.args[1].tolist(), allocation(budget, share).tolist())
        self.assertFalse(app.exception)
