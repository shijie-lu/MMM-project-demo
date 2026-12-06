import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
import xarray as xr

from analysis_report import quality_caution, summarize
from model_fit import CHANNELS, diagnostics, fingerprint
from readiness import validate
from spike import synthetic_weeks


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        dates = pd.date_range("2024-01-01", periods=2, freq="W-MON")
        self.data = pd.DataFrame(dict(date=dates, revenue=[100, 200],
                                      search_spend=[12, 8], social_spend=[10, 10], promo=[1, 0]))
        # Search swaps high/low weeks but totals 10 in both draws.
        media = xr.DataArray([[[[1, 4], [9, 6]], [[9, 10], [1, 20]]]],
                             dims=("chain", "draw", "date", "channel"),
                             coords=dict(chain=[0], draw=[0, 1], date=dates, channel=CHANNELS))
        baseline = xr.DataArray([[100, 90]], dims=("chain", "draw"))
        control = xr.full_like(media.isel(channel=0, drop=True), -5).expand_dims(control=["promo"])
        self.parts = xr.Dataset(dict(channels=media, baseline=baseline, controls=control))
        self.mu = media.sum("channel") + baseline + control.sel(control="promo", drop=True)

    def test_period_arithmetic_and_units(self):
        r = summarize(self.data, self.mu, self.parts, {})
        self.assertEqual(r.channels[0]["contribution"], (10, 10, 10))
        self.assertAlmostEqual(r.channels[0]["share"][0], (10/20 + 10/40)/2)
        self.assertEqual(r.channels[0]["average"], (0.5, 0.5, 0.5))
        np.testing.assert_allclose(r.paid, [30, 21, 39])
        np.testing.assert_allclose(r.components["Baseline"], [190, 181, 199])
        self.assertEqual(r.components["Promotions"], (-10, -10, -10))
        self.assertAlmostEqual(r.max_accounting_error, 0)
        np.testing.assert_allclose(r.weekly.lower, self.mu.quantile(0.05, ("chain", "draw")))
        np.testing.assert_allclose(r.weekly.observed, [100, 200])

    def test_paid_iroas_uses_combined_draws_and_total_observed_spend(self):
        factor = xr.DataArray([3.0, 0.5], dims="draw")
        media = self.parts.channels * xr.where(self.parts.channel == CHANNELS[0], factor, 1)
        parts = self.parts.assign(channels=media)
        mu = self.mu - self.parts.channels.sum("channel") + media.sum("channel")
        report = summarize(self.data.assign(social_spend=[30, 40]), mu, parts, {})
        np.testing.assert_allclose(report.paid_iroas, [37.5 / 90, 35.25 / 90, 39.75 / 90])
        self.assertNotAlmostEqual(report.paid_iroas[0], np.mean([row["average"][0] for row in report.channels]))
        self.assertNotAlmostEqual(report.paid_iroas[1], sum(row["contribution"][1] for row in report.channels) / 90)
        unavailable = summarize(self.data.assign(search_spend=0, social_spend=0), mu, parts, {})
        self.assertIsNone(unavailable.paid_iroas)

    def test_zero_denominators(self):
        r = summarize(self.data.assign(search_spend=0), self.mu, self.parts, {})
        self.assertIsNone(r.channels[0]["average"])
        parts = self.parts.assign(channels=self.parts.channels * 0)
        r = summarize(self.data, self.mu-self.parts.channels.sum("channel"), parts, {})
        self.assertIsNone(r.channels[1]["share"])

    def test_refuse_misalignment_and_corrupt_draws(self):
        for mu in (self.mu + 0.5, self.mu * np.nan, self.mu * 0, self.mu.isel(date=[1, 0])):
            with self.subTest(mu=mu.shape), self.assertRaises(ValueError):
                summarize(self.data, mu, self.parts, {})
        with self.assertRaises(ValueError):
            summarize(self.data, self.mu, self.parts.isel(channel=[1, 0]), {})
        with self.assertRaises(ValueError):
            summarize(self.data, self.mu, self.parts.drop_vars("controls"), {})

    def test_constant_revenue(self):
        for value in (0, 35):
            r = validate(synthetic_weeks().assign(revenue=value))
            self.assertIsNone(r.data)
            self.assertIn("Revenue is constant", " ".join(r.blockers))

    def test_fingerprint_changes_with_inputs_and_settings(self):
        data = validate(synthetic_weeks()).data
        key = fingerprint(data)
        self.assertEqual(key, fingerprint(data.copy()))
        self.assertNotEqual(key, fingerprint(data.drop(columns="promo")))
        self.assertNotEqual(key, fingerprint(data.assign(revenue=data.revenue+0.01)))
        with patch.dict("model_fit.SAMPLER", {"tune": 600}):
            self.assertNotEqual(key, fingerprint(data))

    def test_diagnostic_thresholds_and_missing_values(self):
        good = dict(divergences=0, max_parameter_rhat=1.01, min_parameter_bulk_ess=400)
        self.assertFalse(quality_caution(good))
        for key, value in (("divergences", 1), ("max_parameter_rhat", 1.011),
                           ("min_parameter_bulk_ess", 399), ("divergences", None)):
            self.assertTrue(quality_caution({**good, key: value}))
        ds = xr.Dataset({"x": (("chain", "draw"), np.ones((2, 30)))})
        model = SimpleNamespace(idata=xr.DataTree.from_dict({"/posterior": ds}),
                                model=SimpleNamespace(free_RVs=[SimpleNamespace(name="x")]))
        with patch("arviz_stats.rhat", return_value=xr.Dataset({"x": np.nan})):
            self.assertIsNone(diagnostics(model)["max_parameter_rhat"])
        self.assertIsNone(diagnostics(model)["divergences"])
