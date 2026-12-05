import unittest

import numpy as np
import pandas as pd

from readiness import Check, read_csv, validate
from spike import synthetic_weeks


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.data = synthetic_weeks()

    def test_bom_csv_roundtrip_and_totals(self):
        report = read_csv(self.data.to_csv(index=False).encode("utf-8-sig"))
        self.assertFalse(report.blockers or report.warnings or report.sorted_rows)
        for column in ["revenue", "search_spend", "social_spend"]:
            self.assertAlmostEqual(report.data[column].sum(), self.data[column].sum())
        self.assertEqual(report.data.date.tolist(), self.data.date.tolist())

    def test_history_boundaries(self):
        for count in [0, 1, 51, 52, 77, 78]:
            with self.subTest(count=count):
                result = validate(self.data.iloc[:count])
                self.assertEqual(bool(result.blockers), count < 52)
                self.assertEqual(bool(result.warnings), 52 <= count < 78)

    def test_unsorted_input_preserves_observations(self):
        result = validate(self.data.iloc[::-1])
        self.assertTrue(result.sorted_rows)
        pd.testing.assert_frame_equal(result.data, validate(self.data).data)

    def test_missing_headers(self):
        for column in ("date", "search_spend", "social_spend", "revenue"):
            self.assertIn(column, validate(self.data.drop(columns=column)).blockers[0])

    def test_invalid_dates_duplicate_and_gap(self):
        for value, message in [("", "invalid"), ("2024-02-30", "invalid"), ("01/01/24", "invalid"),
                               ("2024-01-02", "Monday"), ("2024-01-08", "Duplicate")]:
            with self.subTest(value=value):
                frame = self.data.astype({"date": str})
                frame.loc[0, "date"] = value
                self.assertIn(message, " ".join(validate(frame).blockers))
        self.assertIn("missing", " ".join(validate(self.data.drop(index=10)).blockers))

    def test_invalid_numeric_and_negative_amounts(self):
        for col in ("revenue", "search_spend", "social_spend", "promo"):
            for bad in ("", "abc", "NaN", "inf", "-inf"):
                with self.subTest(col=col, bad=bad):
                    frame = self.data.astype({col: str})
                    frame.loc[8, col] = bad
                    self.assertIn("finite", " ".join(validate(frame).blockers))
            if col != "promo":
                frame = self.data.copy()
                frame.loc[0, col] = -1
                self.assertIn("negative", " ".join(validate(frame).blockers))

    def test_constant_and_low_spend(self):
        for value in (0, 12):
            self.assertIn("constant", " ".join(validate(self.data.assign(search_spend=value)).blockers))
        result = validate(self.data.assign(search_spend=1000 + np.arange(78) % 2))
        self.assertFalse(result.blockers)
        self.assertIn("varies very little", " ".join(result.warnings))

    def test_correlation_and_optional_control(self):
        for sign in (-1, 1):
            frame = self.data.drop(columns="promo").assign(social_spend=5000 + sign*self.data.search_spend)
            result = validate(frame)
            self.assertFalse(result.blockers)
            self.assertIn("strongly correlated", " ".join(result.warnings))
            self.assertIn("Promotion control is missing", " ".join(result.warnings))

    def test_csv_structure(self):
        for raw in (b"", b"\xff", b"date,date\n1,2", b'a,b\n"unfinished', b"a,b\n1,2,3", b"a,b\n1"):
            with self.subTest(raw=raw):
                result = read_csv(raw)
                self.assertTrue(result.blockers)
                self.assertIsNone(result.data)

    def test_ready_assessment_reports_available_evidence(self):
        result = validate(self.data)
        self.assertEqual(result.status, "Ready")
        self.assertIn("78 consecutive", result.details(Check.HISTORY))
        self.assertIn("passed validation", result.details(Check.COMPLETENESS))
        self.assertIn("variation threshold", result.details(Check.VARIATION))
        self.assertIn("Pearson correlation", result.details(Check.CORRELATION))
        self.assertIn("promotion values that vary", result.details(Check.CONTROLS))
        self.assertEqual(result.recommendations, [])

    def test_cautions_are_actionable_and_allow_modeling(self):
        spend = 1000 + np.arange(60) % 2
        frame = self.data.iloc[:60].drop(columns="promo").assign(search_spend=spend, social_spend=2 * spend)
        result = validate(frame)
        self.assertEqual(result.status, "Ready with Cautions")
        self.assertIsNotNone(result.data)
        self.assertFalse(result.blockers)
        self.assertIn("Short history (60 weeks)", result.details(Check.HISTORY))
        self.assertIn("varies very little", result.details(Check.VARIATION))
        self.assertIn("strongly correlated (1.00)", result.details(Check.CORRELATION))
        self.assertIn("Promotion control is missing", result.details(Check.CONTROLS))
        self.assertEqual(result.recommendations, [
            "Include 78 or more weeks when available to cover more seasonal changes.",
            "Include weeks with a wider range of spend.",
            "Add a numeric promo column if promotions affected revenue.",
            "Include weeks when budgets changed independently.",
        ])

    def test_blockers_take_precedence_and_unavailable_checks_are_labeled(self):
        result = validate(self.data.iloc[:51].drop(columns="promo").assign(revenue=np.nan))
        self.assertEqual(result.status, "Not Ready")
        self.assertIsNone(result.data)
        self.assertIn("51 distinct", result.details(Check.HISTORY))
        self.assertIn("missing or invalid values", result.details(Check.COMPLETENESS))
        self.assertIn("unavailable", result.details(Check.CORRELATION))
        self.assertEqual(result.recommendations[0], "Supply at least 52 consecutive weeks.")
        malformed = read_csv(b"\xff")
        self.assertEqual(malformed.status, "Not Ready")
        self.assertIn("UTF-8", malformed.details(Check.COMPLETENESS))
        self.assertIn("unavailable", malformed.details(Check.HISTORY))

    def test_constant_promotion_values_warn_without_blocking(self):
        result = validate(self.data.assign(promo=0))
        self.assertEqual(result.status, "Ready with Cautions")
        self.assertIsNotNone(result.data)
        self.assertFalse(result.blockers)
        self.assertIn("Promotion values are constant", result.details(Check.CONTROLS))
        self.assertEqual(len(result.recommendations), 1)
