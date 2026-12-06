import unittest

from decision_insights import assess


class DecisionInsightsTests(unittest.TestCase):
    def test_classifies_paired_interval(self):
        for delta, expected in (
            ((2, 1, 3), "Plan B favored by model"),
            ((-2, -3, -1), "Plan A favored by model"),
            ((1, -2, 3), "Inconclusive"),
            ((1, 0, 3), "Inconclusive"),
            ((-1, -3, 0), "Inconclusive"),
            ((0, 0, 0), "Inconclusive"),
        ):
            with self.subTest(delta=delta):
                self.assertEqual(assess(delta).summary, expected)

    def test_identical_allocations_use_the_explicit_plan_match(self):
        clean = assess((0, 0, 0), identical=True)
        self.assertEqual(clean.summary, "No allocation change")
        self.assertIn("change the split", clean.next_step)
        flagged = assess((0, 0, 0), identical=True, extrapolation=True)
        self.assertEqual(flagged.summary, "Reallocation on hold")
        self.assertIn("Both allocations match", flagged.interval)
        self.assertIn("historical weekly ranges", flagged.next_step)

    def test_missing_and_invalid_results(self):
        for delta in (None, (), (1, 2), (1, 3, 2), (float("nan"), 1, 2), (1, 2, float("inf")), ("1", 0, 2)):
            with self.subTest(delta=delta):
                self.assertEqual(assess(delta).summary, "Assessment unavailable")

    def test_diagnostics_block_an_action_even_if_interval_favors_b(self):
        for delta in (None, (2, 1, 3)):
            result = assess(delta, model_caution=True, extrapolation=True)
            self.assertEqual(result.summary, "Model caution")
            self.assertIn("resolve the diagnostic issues", result.next_step)

    def test_extrapolation_retains_direction_and_restricts_action(self):
        for delta in ((2, 1, 3), (-2, -3, -1), (1, -2, 3)):
            with self.subTest(delta=delta):
                clean = assess(delta)
                flagged = assess(delta, extrapolation=True)
                self.assertEqual(flagged.summary, "Reallocation on hold")
                self.assertEqual(flagged.interval, clean.interval)
                self.assertNotEqual(flagged.next_step, clean.next_step)
                self.assertIn("both plans within historical weekly ranges", flagged.next_step)

    def test_joint_support_takes_precedence_over_a_positive_interval(self):
        result = assess((2, 1, 3), support_risk=True)
        self.assertEqual(result.summary, "Reallocation on hold")
        self.assertIn("higher modeled paid-media revenue", result.interval)
        self.assertIn("Keep spend decisions on hold", result.next_step)
        self.assertNotIn("bounded evaluation", result.next_step)
