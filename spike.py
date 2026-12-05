"""Milestone 1: fit a real MMM to synthetic weekly merchant data."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from model_fit import CHANNELS, SEED, diagnostics, fit_model


def synthetic_weeks(seed: int = SEED) -> pd.DataFrame:
    """Return 78 synthetic Monday-start weeks. All monetary values are USD."""
    rng = np.random.default_rng(seed)
    weeks = 78
    spend = rng.uniform(0, [2500, 1500], size=(weeks, 2)).round(2)
    promo = rng.binomial(1, 0.25, weeks)
    revenue = 6000 + 700.0 * promo
    for amounts, decay, ceiling, scale in zip(
        spend.T, [0.3, 0.6], [3200, 1800], [1200, 900], strict=True
    ):
        weights = decay ** np.arange(4)
        exposure = np.convolve(amounts, weights / weights.sum())[:weeks]
        revenue += ceiling * np.tanh(exposure / scale)
    revenue += rng.normal(0, 120, weeks)
    return pd.DataFrame({
        "date": pd.date_range("2024-01-01", periods=weeks, freq="W-MON"),
        CHANNELS[0]: spend[:, 0],
        CHANNELS[1]: spend[:, 1],
        "promo": promo,
        "revenue": revenue.round(2),
    })


def run_fit(data: pd.DataFrame) -> dict:
    model, fit_seconds = fit_model(data)
    posterior = model.idata.posterior.dataset
    decay = posterior["adstock_alpha"]
    return {
        "data": "synthetic weekly revenue (USD)",
        "weeks": len(data),
        "chains": posterior.sizes["chain"],
        "draws_per_chain": posterior.sizes["draw"],
        "fit_seconds": round(fit_seconds, 2),
        **diagnostics(model),
        "posterior_mean_weekly_decay": decay.mean(("chain", "draw")).to_series().to_dict(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-only", metavar="CSV", type=Path,
                        help="write the synthetic weekly data and exit")
    args = parser.parse_args()
    data = synthetic_weeks()
    if args.data_only:
        data.to_csv(args.data_only, index=False)
        return
    print(json.dumps(run_fit(data), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
