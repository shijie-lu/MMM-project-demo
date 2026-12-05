import unittest

import numpy as np
import pandas as pd

from spike import CHANNELS, SEED, synthetic_weeks


class SyntheticDataTests(unittest.TestCase):
    def test_seed_reproducibility(self):
        data = synthetic_weeks()
        pd.testing.assert_frame_equal(data, synthetic_weeks(SEED))
        self.assertFalse(data["revenue"].equals(synthetic_weeks(SEED + 1)["revenue"]))

    def test_complete_weekly_history(self):
        data = synthetic_weeks()
        expected_dates = pd.date_range("2024-01-01", periods=78, freq="W-MON")
        self.assertEqual(data["date"].tolist(), expected_dates.tolist())
        self.assertEqual(list(data.columns), ["date", *CHANNELS, "promo", "revenue"])
        self.assertTrue(np.isfinite(data.drop(columns="date")).all().all())

    def test_spend_control_and_target(self):
        data = synthetic_weeks()
        self.assertTrue((data[CHANNELS] >= 0).all().all())
        self.assertTrue((data[CHANNELS].nunique() > 1).all())
        self.assertEqual(set(data["promo"]), {0, 1})
        self.assertTrue((data["revenue"] > 0).all())
