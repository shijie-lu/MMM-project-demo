import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
import xarray as xr

from model_fit import CHANNELS
from planning import Response, compare
from posterior_planning import VerifiedPlanning, _JointSupport

QUALITY = dict(divergences=0, max_parameter_rhat=1.001, min_parameter_bulk_ess=1200)
HISTORY = np.array([[0., 0.], [10., 0.], [0., 10.], [10., 10.], *([[3., 7.]] * 4)])
ALPHA = np.array([[[0., 1.], [.5, .7]], [[.4, .2], [.8, .1]]])
LAM = np.array([[[1.1, 2.], [2., .8]], [[.8, 1.], [1.4, 1.2]]])
BETA = np.array([[[6., 4.], [5., 3.]], [[4., 2.], [5., 4.]]])
SCALE = np.array([5., 5.])


def reference_response(history, plan, alpha, lam, amplitude, scale):
    """Independent logistic evaluator using a lag-by-lag weighted sum."""
    spend = np.vstack((history[-3:], [np.asarray(plan) / 4] * 4))
    denominator = 1 + alpha + alpha**2 + alpha**3
    total = np.zeros_like(alpha)
    for week in range(3, 7):
        weighted = sum(spend[week - lag] * alpha**lag for lag in range(4))
        total += amplitude * (2 / (1 + np.exp(-lam * weighted / (scale * denominator))) - 1)
    return total


def stats(draws):
    return [float(np.mean(draws)), *np.percentile(draws, [5, 95])]


def fitted_fixture():
    data = pd.DataFrame(HISTORY, columns=CHANNELS)
    data["date"] = pd.date_range("2024-01-01", periods=len(data), freq="W-MON")
    coords = dict(chain=[1, 3, 5, 7], draw=range(10, 510), channel=CHANNELS)
    dims = ("chain", "draw", "channel")
    alpha, lam, amplitude = (np.tile(value, (2, 250, 1)) for value in (ALPHA, LAM, BETA))
    posterior = xr.Dataset(dict(adstock_alpha=(dims, alpha), saturation_lam=(dims, lam),
                                saturation_beta=(dims, amplitude / 100)), coords=coords)
    denominator = 1 + alpha + alpha**2 + alpha**3
    weeks = []
    for week in range(len(data)):
        exposure = sum(HISTORY[week - lag] * alpha**lag for lag in range(min(4, week + 1)))
        weeks.append(amplitude * (2 / (1 + np.exp(-lam * exposure / (SCALE * denominator))) - 1))
    media = xr.DataArray(np.stack(weeks, axis=2), dims=("chain", "draw", "date", "channel"),
                         coords={**coords, "date": data.date.values})
    model = SimpleNamespace(
        idata=SimpleNamespace(posterior=SimpleNamespace(dataset=posterior)),
        data=SimpleNamespace(
            get_contributions=lambda original_scale: SimpleNamespace(channels=media),
            get_channel_scale=lambda: xr.DataArray(SCALE, dims="channel", coords={"channel": CHANNELS}),
            get_target_scale=lambda: xr.DataArray(100.),
        ),
    )
    return model, data, media


class VerifiedPlanningTests(unittest.TestCase):
    def setUp(self):
        weights = np.stack([ALPHA**i for i in range(4)])
        self.response = Response(weights / weights.sum(axis=0), LAM, BETA, SCALE)
        self.plan = self.make_plan(HISTORY)

    def make_plan(self, history):
        return VerifiedPlanning(self.response, history, _JointSupport(history), 0.)

    def test_replay_and_diagnostic_gate(self):
        model, data, media = fitted_fixture()
        verified = VerifiedPlanning.from_fit(model, data, QUALITY)
        self.assertLess(verified.replay_error, 1e-12)
        for quality in (None, {}, {**QUALITY, "divergences": 1}, {**QUALITY, "max_parameter_rhat": np.nan},
                        {**QUALITY, "max_parameter_rhat": 1.02}, {**QUALITY, "min_parameter_bulk_ess": 399}):
            with self.subTest(quality=quality), patch("posterior_planning.verified_response") as replay:
                with self.assertRaisesRegex(ValueError, "sampling diagnostics"):
                    VerifiedPlanning.from_fit(model, data, quality)
                replay.assert_not_called()
        model.data.get_contributions = lambda original_scale: SimpleNamespace(channels=media[::-1])
        with self.assertRaises(ValueError):
            VerifiedPlanning.from_fit(model, data, QUALITY)
        model.data.get_contributions = lambda original_scale: SimpleNamespace(channels=media + .01)
        with self.assertRaisesRegex(ValueError, "Historical response"):
            VerifiedPlanning.from_fit(model, data, QUALITY)

    def test_batched_response_and_manual_pairing(self):
        plans = np.array([[0., 0.], [12.13, 27.88], [40., 0.]])
        batched = self.response.total(HISTORY, plans)
        for p, actual in zip(plans, batched, strict=True):
            np.testing.assert_array_equal(actual, self.response.total(HISTORY, p))
            np.testing.assert_allclose(actual, reference_response(HISTORY, p, ALPHA, LAM, BETA, SCALE),
                                       atol=1e-12)
        a, b = batched[:2]
        rows = compare(self.response, HISTORY, *plans[:2])
        np.testing.assert_allclose(rows[-1], [stats(a.sum(-1)), stats(b.sum(-1)), stats((b-a).sum(-1))])
        self.assertEqual(compare(self.response, HISTORY, plans[1], plans[1])[-1][-1], (0., 0., 0.))

    def test_curve_and_forward_marginal(self):
        for c, channel in enumerate(CHANNELS):
            result = self.plan.channel_response(channel)
            reference = HISTORY[-4:].sum(axis=0)
            self.assertEqual(result.reference_spend, reference[c])
            self.assertEqual(result.historical_range, (0., 40.))
            self.assertTrue(result.curve[-1].within_channel_range)
            for point in result.curve:
                plan = reference.copy()
                plan[c] = point.spend
                draws = reference_response(HISTORY, plan, ALPHA, LAM, BETA, SCALE)
                np.testing.assert_allclose(point.revenue, stats(draws[..., c]), atol=1e-12)
            self.assertGreater(result.curve[0].revenue[0], 0)
            bumped = reference.copy()
            bumped[c] += 1
            a, b = [reference_response(HISTORY, p, ALPHA, LAM, BETA, SCALE) for p in (reference, bumped)]
            np.testing.assert_allclose(result.marginal_iroas, stats((b-a)[..., c]), atol=1e-12)

    def test_unsupported_marginal_and_lower_curve_extrapolation(self):
        history = np.array([[2., 3.], [2., 8.], [10., 3.], *([[10., 8.]] * 4)])
        result = self.make_plan(history).channel_response(CHANNELS[0])
        self.assertIsNone(result.marginal_iroas)
        self.assertFalse(result.curve[0].within_channel_range)
        self.assertTrue(result.curve[-1].within_channel_range)
        history[-1, 0] = 9
        self.assertIsNotNone(self.make_plan(history).channel_response(CHANNELS[0]).marginal_iroas)

    def test_adstock_lags_and_normalization(self):
        actual = self.plan.adstock_weights()
        denominator = 1 + ALPHA + ALPHA**2 + ALPHA**3
        for c, channel in enumerate(CHANNELS):
            self.assertEqual(list(actual[channel]), [0, 1, 2, 3])
            self.assertAlmostEqual(sum(row[0] for row in actual[channel].values()), 1, delta=1e-9)
            for lag, row in actual[channel].items():
                np.testing.assert_allclose(row, stats((ALPHA**lag / denominator)[..., c]), atol=1e-12)
                self.assertTrue(np.all((0 <= np.array(row)) & (np.array(row) <= 1)))

    def test_exhaustive_interior_and_constrained_boundary(self):
        # Independent integer half-up grid construction and scalar-per-plan objective.
        for bounds, first, last in [(((0, 100), (0, 100)), 0, 4001),
                                     (((0, 42.015), (0, 100)), 0, 1681),
                                     (((0, 100), (0, 50)), 2001, 4001)]:
            result = self.plan.optimize(40.01, bounds)
            base = result.baseline_cents[0]
            self.assertEqual(base, 1200)
            reference_set = {(4001 * i + 500) // 1000 for i in range(1001)} | {first, last, base}
            feasible = {cents for cents in reference_set if first <= cents <= last}
            scores = {}
            for cents in feasible:
                plan = np.array([cents, 4001 - cents]) / 100
                scores[cents] = reference_response(HISTORY, plan, ALPHA, LAM, BETA, SCALE).sum(-1).mean()
            expected = max(feasible, key=lambda c: (scores[c], -abs(c - base), -c))
            if last == 1681:
                self.assertEqual(expected, last)
            if first == 0 and last == 4001:
                self.assertTrue(first < expected < last)
            self.assertEqual(result.candidate_cents, (expected, 4001 - expected))
            self.assertEqual(result.candidate_count, len(feasible))
            np.testing.assert_allclose(result.comparison[-1][1][0], scores[expected], rtol=1e-9, atol=1e-6)
            baseline, candidate = (reference_response(HISTORY, np.array(p) / 100, ALPHA, LAM, BETA, SCALE)
                                   for p in (result.baseline_cents, result.candidate_cents))
            for c in range(3):
                a, b = (baseline[..., c], candidate[..., c]) if c < 2 else (
                    baseline.sum(-1), candidate.sum(-1))
                np.testing.assert_allclose(result.comparison[c], [stats(a), stats(b), stats(b-a)], atol=1e-12)

    def test_cent_singleton_and_infeasible_inputs(self):
        for budget in (None, 0, -1, .011, np.inf, np.nan):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                self.plan.optimize(budget)
        for bounds in (((60, 100), (60, 100)), ((40, 20), (0, 100)),
                       ((50, 50), (50, 50)), ((0, np.nan), (0, 100)), ((0, None), (0, 100)), ((0, 100),)):
            with self.subTest(bounds=bounds), self.assertRaises(ValueError):
                self.plan.optimize(.01, bounds)
        result = self.plan.optimize(.01, ((100, 100), (0, 0)))
        self.assertEqual(result.candidate_cents, (1, 0))
        self.assertEqual(result.candidate_count, 1)
        self.assertFalse(result.baseline_feasible)
        self.assertFalse(result.supports_bounded_evaluation)
        self.assertEqual(self.plan.optimize(80).candidate_cents, (4000, 4000))
        with self.assertRaisesRegex(ValueError, "No whole-cent allocation"):
            self.plan.optimize(80.01)

    def test_fractional_historical_cent_boundaries(self):
        history = np.array([[.0026, 0.], [.0074, 0.], [.0026, .01], [.0074, .01]])
        result = self.make_plan(history).optimize(.04)
        # Search: ceil(1.04) through floor(2.96) cents.
        self.assertEqual(result.candidate_cents, (2, 2))
        self.assertEqual(result.candidate_count, 1)

    def test_ties_and_fallback_split(self):
        constant = Response(self.response.weights, LAM, BETA * 0, SCALE)
        plan = VerifiedPlanning(constant, HISTORY, _JointSupport(HISTORY), 0.)
        result = plan.optimize(40.01)
        self.assertEqual(result.candidate_cents, result.baseline_cents)
        self.assertEqual(result.comparison[-1][-1], (0., 0., 0.))
        self.assertFalse(result.supports_bounded_evaluation)
        self.assertEqual(plan.optimize(40.01, ((35, 100), (0, 100))).candidate_cents[0], 1401)
        history = np.array([[1., 3.], *([[0., 0.]] * 4)])
        self.assertEqual(self.make_plan(history).optimize(4).baseline_cents, (100, 300))

    def test_joint_hull_edges_and_degenerate_history(self):
        triangle = np.array([[0., 0.], [10., 0.], [0., 10.], [0., 0.]])
        support = _JointSupport(triangle)
        for point in ([0., 0.], [40., 0.], [20., 20.], [12., 12.], [20., 20.000000004]):
            self.assertEqual(support.classify(np.array(point)), "inside")
        for point in ([30., 30.], [20., 20.00004]):
            self.assertEqual(support.classify(np.array(point)), "outside")
        for history in ([[0, 0], [4, 1], [8, 2], [4, 1]], [[1, 1], [1, 2], [1, 3]],
                        [[0, 0], [1, 1], [0.5, 0.50000000001]]):
            self.assertEqual(_JointSupport(np.array(history)).classify(np.array([4., 4.])), "unknown")

    def test_advice_requires_both_plans_and_positive_paired_interval(self):
        dominant_search = Response(self.response.weights, LAM, BETA * [100, 0], SCALE)
        for history, budget, expected_support, advice in [
            (HISTORY, 40, ("inside", "inside"), True),
            (np.array([[0., 0.], [0., 10.], [10., 10.], *([[3., 7.]] * 4)]),
             40, ("inside", "outside"), False),
            (np.array([[0., 0.], [10., 0.], [0., 10.], *([[3., 7.]] * 4)]),
             60, ("outside", "outside"), False),
            (np.array([[0., 0.], [10., 10.], *([[3., 3.]] * 4)]),
             40, ("unknown", "unknown"), False),
        ]:
            plan = VerifiedPlanning(dominant_search, history, _JointSupport(history), 0.)
            result = plan.optimize(budget)
            self.assertEqual((result.baseline_support, result.candidate_support), expected_support)
            self.assertGreater(result.comparison[-1][-1][1], 0)
            self.assertEqual(result.supports_bounded_evaluation, advice)

        uncertain = Response(self.response.weights, LAM, BETA * [[[100, 0], [100, 0]],
                                                                  [[0, 100], [0, 100]]], SCALE)
        result = VerifiedPlanning(uncertain, HISTORY, _JointSupport(HISTORY), 0.).optimize(40)
        self.assertNotEqual(result.baseline_cents, result.candidate_cents)
        self.assertLess(result.comparison[-1][-1][1], 0)
        self.assertGreater(result.comparison[-1][-1][2], 0)
        self.assertFalse(result.supports_bounded_evaluation)

    def test_overflow_prevents_recommendation(self):
        overflow = Response(self.response.weights, LAM, BETA * 2e307, SCALE)
        plan = VerifiedPlanning(overflow, HISTORY, _JointSupport(HISTORY), 0.)
        with self.assertRaises(FloatingPointError):
            plan.optimize(40)
