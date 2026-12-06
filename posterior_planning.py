"""Verified-fit calculations for v1.2.9 analysis and budget recommendations."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR

import numpy as np
from scipy.spatial import ConvexHull, QhullError

from analysis_report import interval, quality_caution
from model_fit import CHANNELS
from planning import WEEKS, Response, allocation, compare, defaults, outside, verified_response

HULL_TOLERANCE = 1e-9
GRID_STEPS = 1000
BATCH_SIZE = 64


@dataclass(frozen=True)
class CurvePoint:
    spend: float
    revenue: tuple[float, float, float]
    within_channel_range: bool
    joint_support: str


@dataclass(frozen=True)
class ChannelResponse:
    reference_spend: float
    historical_range: tuple[float, float]
    curve: tuple[CurvePoint, ...]
    marginal_iroas: tuple[float, float, float] | None


@dataclass(frozen=True)
class Optimization:
    baseline_cents: tuple[int, int]
    candidate_cents: tuple[int, int]
    comparison: tuple
    candidate_count: int
    baseline_feasible: bool
    baseline_support: str
    candidate_support: str

    @property
    def supports_bounded_evaluation(self):
        return (
            self.baseline_feasible
            and self.baseline_support == self.candidate_support == "inside"
            and self.baseline_cents != self.candidate_cents
            and self.comparison[-1][-1][1] > 0
        )


class _JointSupport:
    def __init__(self, history):
        self.origin = history.min(axis=0)
        self.scale = history.max(axis=0) - self.origin
        self.equations = None
        if len(history) < 3 or np.any(self.scale <= 0):
            return
        try:
            hull = ConvexHull((history - self.origin) / self.scale)
        except QhullError:
            return
        if hull.volume > HULL_TOLERANCE and np.isfinite(hull.equations).all():
            self.equations = hull.equations

    def classify(self, plan):
        if self.equations is None:
            return "unknown"
        with np.errstate(over="ignore", invalid="ignore"):
            point = (plan / WEEKS - self.origin) / self.scale
            distances = self.equations[:, :2] @ point + self.equations[:, 2]
        if not np.isfinite(distances).all():
            return "unknown"
        return "inside" if np.all(distances <= HULL_TOLERANCE) else "outside"


def _share_limits(share_bounds):
    try:
        (search_min, search_max), (social_min, social_max) = share_bounds
        limits = [(Decimal(str(lo)), Decimal(str(hi)))
                  for lo, hi in ((search_min, search_max), (social_min, social_max))]
    except (TypeError, ValueError, InvalidOperation) as exc:
        raise ValueError("Enter a minimum and maximum share for each channel.") from exc

    for minimum, maximum in limits:
        if not (minimum.is_finite() and maximum.is_finite() and 0 <= minimum <= maximum <= 100):
            raise ValueError("Enter ordered share limits from 0% to 100% for each channel.")
    return limits


def within_share_bounds(plan, share_bounds):
    """Check the exact shares of a positive, cent-rounded plan."""
    cents = [round(amount * 100) for amount in plan]
    total = sum(cents)
    return all(low * total <= 100 * amount <= high * total
               for amount, (low, high) in zip(cents, _share_limits(share_bounds), strict=True))


def _search_cents(total, baseline, budget, history, share_bounds):
    """Intersect share and historical limits in integer four-week cents."""
    lower, upper = [], []
    limits = _share_limits(share_bounds)
    for (min_share, max_share), low, high in zip(limits, history.min(axis=0), history.max(axis=0)):
        minimum = max(total * min_share / 100, Decimal(str(low)) * (100 * WEEKS))
        maximum = min(total * max_share / 100, Decimal(str(high)) * (100 * WEEKS))
        lower.append(int(minimum.to_integral_value(rounding=ROUND_CEILING)))
        upper.append(int(maximum.to_integral_value(rounding=ROUND_FLOOR)))

    first = max(lower[0], total - upper[1])
    last = min(upper[0], total - lower[1])
    if first > last:
        raise ValueError("No whole-cent allocation satisfies both channels' limits.")
    cents = {first, last}
    if first <= baseline <= last:
        cents.add(baseline)
    for step in range(GRID_STEPS + 1):
        amount = allocation(budget, Decimal(step) / 10)[0]
        search = round(amount * 100)
        if first <= search <= last:
            cents.add(search)
    return np.array(sorted(cents)), first <= baseline <= last


@dataclass(frozen=True)
class VerifiedPlanning:
    """Active fit and its validated history. Replace together on a source or fit change."""

    _response: Response
    _history: np.ndarray
    _support: _JointSupport
    replay_error: float

    @classmethod
    def from_fit(cls, model, data, quality):
        """Use sampling diagnostics from the active fitted model's report."""
        if quality is None or quality_caution(quality) or quality["max_parameter_rhat"] <= 0:
            raise ValueError("Passed sampling diagnostics are required.")
        history = data[CHANNELS].to_numpy(dtype=float, copy=True)
        if len(history) < WEEKS or not np.isfinite(history).all() or np.any(history < 0):
            raise ValueError("Valid observed weekly spend is required.")
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            response, error = verified_response(model, data)
        return cls(response, history, _JointSupport(history), error)

    def compare(self, baseline, proposed):
        return compare(self._response, self._history, baseline, proposed)

    def joint_support(self, plan):
        return self._support.classify(plan)

    def adstock_weights(self):
        """Central 90% intervals and means indexed by channel and lag (0–3)."""
        return {
            channel: {lag: interval(weights[..., c])
                      for lag, weights in enumerate(self._response.weights)}
            for c, channel in enumerate(CHANNELS)
        }

    def channel_response(self, channel):
        """Four-week response from zero through the historical upper spend bound."""
        c = CHANNELS.index(channel)
        history = self._history
        reference = history[-WEEKS:].sum(axis=0)
        low, high = history[:, c].min() * WEEKS, history[:, c].max() * WEEKS
        spend = np.unique(np.r_[np.linspace(0, high, 51), low, reference[c]])
        plans = np.tile(reference, (len(spend), 1))
        plans[:, c] = spend
        bumped = reference.copy()
        bumped[c] += 1

        with np.errstate(over="raise", invalid="raise", divide="raise"):
            draws = self._response.total(history, plans)[..., c]
            curve = tuple(CurvePoint(float(amount), interval(samples),
                                     not bool(outside(history, plan)[c]),
                                     self._support.classify(plan))
                          for amount, samples, plan in zip(spend, draws, plans, strict=True))
            marginal = None
            if not (outside(history, reference)[c] or outside(history, bumped)[c]):
                if bumped[c] == reference[c]:
                    raise ValueError("The reference spend cannot represent a $1 increase.")
                base = draws[np.searchsorted(spend, reference[c])]
                marginal = interval(self._response.total(history, bumped)[..., c] - base)
        return ChannelResponse(float(reference[c]), (float(low), float(high)), curve, marginal)

    def optimize(self, budget, share_bounds=((0, 100), (0, 100))):
        """Return the per-channel-feasible model-best candidate and both support checks."""
        history = self._history
        if budget is None or not budget > 0:
            raise ValueError("Enter a positive four-week budget.")
        _, split, _ = defaults(history)
        baseline = allocation(budget, split)
        base_cents = tuple(round(amount * 100) for amount in baseline)
        total = sum(base_cents)
        search, baseline_feasible = _search_cents(total, base_cents[0], budget, history, share_bounds)
        plans = np.column_stack((search, total - search)) / 100

        with np.errstate(over="raise", invalid="raise", divide="raise"):
            scores = np.concatenate([
                self._response.total(history, batch).sum(axis=-1).mean(axis=(1, 2))
                for batch in np.array_split(plans, (len(plans) + BATCH_SIZE - 1) // BATCH_SIZE)
            ])
            if not np.isfinite(scores).all():
                raise ValueError("Nonfinite modeled objective.")
            tied = np.flatnonzero(np.isclose(scores, scores.max(), rtol=1e-14, atol=1e-12))
            # The sorted candidates make argmin prefer lower Search cents at equal distance.
            winner = tied[np.argmin(abs(search[tied] - base_cents[0]))]
            candidate = plans[winner]
            comparison = tuple(compare(self._response, history, baseline, candidate))
        return Optimization(
            base_cents, (int(search[winner]), int(total - search[winner])), comparison, len(search),
            baseline_feasible and not outside(history, baseline).any(),
            self._support.classify(baseline), self._support.classify(candidate),
        )
