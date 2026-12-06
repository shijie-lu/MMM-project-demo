"""Interpret the existing paired posterior summary without recalculating scenarios."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Decision:
    summary: str
    interval: str
    next_step: str


def valid_delta(delta):
    try:
        mean, low, high = delta
        return all(map(isfinite, (mean, low, high))) and low <= high
    except (TypeError, ValueError, OverflowError):
        return False


def assess(delta=None, *, identical=False, model_caution=False, extrapolation=False, support_risk=False):
    if model_caution:
        return Decision(
            "Model caution",
            "The sampling checks did not support a comparison.",
            "Review Model quality in Channel Analysis and resolve the diagnostic issues before using this comparison.",
        )
    if not valid_delta(delta):
        return Decision(
            "Assessment unavailable",
            "A verified paired estimate is required to interpret an interval.",
            "Use a completed analysis for the active dataset and enter a valid budget to compare plans.",
        )

    _, low, high = delta
    if identical:
        summary = "No allocation change"
        interval = "Both allocations match. Their modeled difference is zero in every draw."
        next_step = "Enter a positive budget if needed and change the split to compare distinct allocations."
        if extrapolation:
            next_step += " Bring both plans within historical weekly ranges where feasible."
    elif low <= 0 <= high:
        summary = "Inconclusive"
        interval = "The interval includes zero, so the direction of change is uncertain."
        next_step = "Hold off on reallocating based on this result. Compare another split or gather independent evidence."
    else:
        favored = "A" if high < 0 else "B"
        direction = "lower" if favored == "A" else "higher"
        summary = f"Plan {favored} favored by model"
        interval = (
            f"The interval indicates {direction} modeled paid-media revenue for the proposed plan "
            "over four weeks under the fitted model and scenario assumptions."
        )
        next_step = (
            "Keep the baseline for now and gather independent evidence before proposing a change."
            if favored == "A" else
            "Use Proposed as a candidate for a bounded evaluation against Baseline. Review margin, cash and downside."
        )
    if extrapolation and not identical:
        next_step = (
            "Keep spend decisions on hold. Adjust the scenario to bring both plans within historical weekly ranges "
            "where feasible, then reassess."
        )
    if support_risk:
        next_step = "Keep spend decisions on hold. Resolve the historical support limits before considering a reallocation."
    return Decision(summary, interval, next_step)
