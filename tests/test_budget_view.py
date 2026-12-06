import unittest

from budget_view import allocation_shares, interval_chart, revenue_interval, rounding_hides_direction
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
                zero, band, mean = chart["layer"]
                self.assertEqual(zero["mark"]["strokeDash"], [4, 3])
                self.assertEqual(zero["data"]["values"], [{"zero": 0}])
                self.assertEqual(band["data"]["values"][0]["low"], delta[1])
                self.assertEqual(band["data"]["values"][0]["high"], delta[2])
                self.assertEqual(mean["mark"]["type"], "point")
                if max(map(abs, delta)) < 1:
                    self.assertEqual(band["encoding"]["x"]["axis"]["format"], ".3~g")
                for layer in chart["layer"]:
                    self.assertEqual(layer["encoding"]["x"]["scale"]["domain"], domain)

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
