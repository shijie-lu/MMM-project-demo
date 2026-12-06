"""Run from the repo root with python -m tools.benchmark_v129."""

import json
import platform
from statistics import median
from time import perf_counter

from analysis_report import model_report
from model_fit import CHANNELS, fit_model
from planning import defaults
from posterior_planning import VerifiedPlanning
from spike import synthetic_weeks


def main():
    data = synthetic_weeks()
    start = perf_counter()
    model, sampling_seconds = fit_model(data)
    fit_seconds = perf_counter() - start
    report = model_report(model, data)

    start = perf_counter()
    planning = VerifiedPlanning.from_fit(model, data, report.quality)
    verification_seconds = perf_counter() - start
    budget, _, _ = defaults(data[CHANNELS].to_numpy())
    times = []
    for _ in range(10):
        start = perf_counter()
        result = planning.optimize(budget)
        times.append(perf_counter() - start)
    print(json.dumps({
        "python": platform.python_version(),
        "architecture": platform.machine(),
        "fit_seconds": fit_seconds,
        "sampling_seconds": sampling_seconds,
        "cold_verification_seconds": verification_seconds,
        "replay_error_usd": planning.replay_error,
        "diagnostics": report.quality,
        "warm_optimization_seconds": times,
        "warm_median_seconds": median(times),
        "warm_max_seconds": max(times),
        "baseline_cents": result.baseline_cents,
        "candidate_cents": result.candidate_cents,
        "candidate_count": result.candidate_count,
        "baseline_support": result.baseline_support,
        "candidate_support": result.candidate_support,
        "paired_change_usd": result.comparison[-1][-1],
        "supports_bounded_evaluation": result.supports_bounded_evaluation,
    }, indent=2, allow_nan=False))
    if median(times) > 2 or max(times) > 5:
        raise SystemExit("Warm optimization exceeded the M1 timing target.")


if __name__ == "__main__":
    main()
