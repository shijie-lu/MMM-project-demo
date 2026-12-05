import unittest

import numpy as np
import pandas as pd

from readiness import read_csv, validate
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
