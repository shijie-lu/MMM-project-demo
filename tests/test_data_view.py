import unittest
from dataclasses import replace

from data_view import format_value, readiness_scores, safe_ratio
from readiness import Check, Finding, Readiness, read_csv, validate
from spike import synthetic_weeks


class DataViewTests(unittest.TestCase):
    def test_scores_follow_dimension_counts_and_ignore_duplicates(self):
        ready = validate(synthetic_weeks())
        findings = [Finding(check, "Caution", "Review input.") for check in Check]
        for count, expected in enumerate((90, 82, 74, 66, 58, 50)):
            with self.subTest(count=count):
                cautions = findings[:count]
                scores = readiness_scores(replace(ready, findings=cautions * 2))
                self.assertEqual(list(scores), list(Check))
                self.assertEqual(list(scores.values()), [50] * count + [90] * (5 - count))
                self.assertEqual(sum(scores.values()) / len(scores), expected)

    def test_unavailable_and_blocked_reports_have_no_scores(self):
        ready = validate(synthetic_weeks())
        blocked = read_csv(b"date,revenue\n2025-01-06,100\n")
        for report in (Readiness(), blocked, replace(ready, findings=blocked.findings)):
            self.assertEqual(readiness_scores(report), {})

    def test_ratios_use_unrounded_values_and_reject_invalid_amounts(self):
        self.assertEqual(safe_ratio(1.008, 0.008), 126)
        self.assertEqual(safe_ratio(0, 12), 0)
        for pair in ((1, 0), (1, -1), (1, float("inf")), (float("nan"), 1), (1e300, 1e-300)):
            with self.subTest(pair=pair):
                self.assertIsNone(safe_ratio(*pair))

    def test_data_formats(self):
        self.assertEqual(format_value(-12345.678, prefix="$"), "−$12,345.68")
        self.assertEqual(format_value(-0.004, prefix="$"), "$0.00")
        self.assertEqual(format_value(-0.0), "0.00")
        self.assertEqual(format_value(62.015, decimals=1, suffix="%"), "62.0%")
        self.assertEqual(format_value(4.687, suffix="x"), "4.69x")
        for value in (None, float("nan"), float("inf"), float("-inf")):
            self.assertEqual(format_value(value, prefix="$"), "Unavailable")


if __name__ == "__main__":
    unittest.main()
