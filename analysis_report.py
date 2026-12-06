"""Summarize original-currency posterior draws before rendering the report."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
import xarray as xr

from model_fit import CHANNELS, diagnostics


@dataclass
class Report:
    weekly: pd.DataFrame
    channels: list[dict]
    components: dict
    paid: tuple
    other: tuple
    quality: dict
    max_accounting_error: float
    paid_iroas: tuple | None = None


def interval(draws):
    """Posterior mean and central 90% credible interval."""
    values = np.asarray(draws)
    if not np.isfinite(values).all():
        raise ValueError("Nonfinite posterior summary.")
    low, high = np.quantile(values, [0.05, 0.95])
    return float(values.mean()), float(low), float(high)


def summarize(data, mu, parts, quality):
    """Expect aligned chain × draw × date samples in USD, with signed controls."""
    dates = pd.DatetimeIndex(data.date)
    mu = mu.transpose("chain", "draw", "date")
    xr.align(mu, parts, join="exact")
    if not dates.equals(pd.DatetimeIndex(mu.date.values)) or list(parts.channel.values) != CHANNELS:
        raise ValueError("Posterior dates or channels differ from the selected data.")
    if not mu.size or not np.isfinite(mu).all() or not bool((mu.std(("chain", "draw")) > 0).any()):
        raise ValueError("Expected revenue draws are missing or degenerate.")
    media = parts.channels.transpose("chain", "draw", "date", "channel")
    if not np.isfinite(media).all() or float(media.min()) < -1e-8:
        raise ValueError("Channel draws are invalid for positive media response.")
    baseline = parts.baseline.broadcast_like(mu).transpose(*mu.dims)
    component_draws = {"Baseline": baseline}
    if ("controls" in parts) != ("promo" in data):
        raise ValueError("Control contributions differ from the selected data.")
    if "promo" in data:
        if list(parts.control.values) != ["promo"]:
            raise ValueError("Unexpected control in fitted model.")
        component_draws["Promotions"] = parts.controls.sel(control="promo", drop=True).transpose(*mu.dims)
    other = sum(component_draws.values())
    reconstructed = media.sum("channel", skipna=False) + other
    if not np.allclose(reconstructed.transpose(*mu.dims), mu, rtol=1e-9, atol=1e-6):
        raise ValueError("Revenue components could not be reconciled.")
    total = media.sum("date", skipna=False)
    paid = total.sum("channel")
    rows = []
    for channel in CHANNELS:
        amount = total.sel(channel=channel)
        spend = float(data[channel].sum())
        rows.append(dict(channel=channel, spend=spend, contribution=interval(amount),
                         share=interval(amount / paid) if bool((paid > 0).all()) else None,
                         average=interval(amount / spend) if spend > 0 else None))

    included_spend = sum(row["spend"] for row in rows)
    paid_iroas = None
    if np.isfinite(included_spend) and included_spend > 0:
        with np.errstate(over="ignore", invalid="ignore"):
            ratios = paid / included_spend
        if np.isfinite(ratios).all():
            paid_iroas = interval(ratios)

    band = mu.quantile([0.05, 0.95], dim=("chain", "draw"))
    weekly = pd.DataFrame(dict(date=dates, observed=data.revenue.to_numpy(),
                               fitted=mu.mean(("chain", "draw")).values,
                               lower=band.isel(quantile=0).values, upper=band.isel(quantile=1).values))
    components = {name: interval(value.sum("date", skipna=False)) for name, value in component_draws.items()}
    return Report(weekly, rows, components, interval(paid), interval(other.sum("date")),
                  quality, float(abs(reconstructed - mu).max()), paid_iroas=paid_iroas)


def model_report(model, data):
    # The identity link scales the observed likelihood target by a single USD factor.
    observed = model.idata.observed_data["y"]
    scale = float(model.data.get_target_scale().item())
    if (not np.isfinite(scale) or scale <= 0 or
            not np.allclose(observed.transpose("date").values * scale, data.revenue, rtol=1e-10, atol=1e-6)):
        raise ValueError("Fitted target scale does not match the uploaded revenue.")
    return summarize(data, model.data.to_original_scale("mu"),
                     model.data.get_contributions(original_scale=True), diagnostics(model))


def quality_caution(quality):
    return (not {"divergences", "max_parameter_rhat", "min_parameter_bulk_ess"}.issubset(quality)
            or any(value is None or not np.isfinite(value) for value in quality.values())
            or quality["divergences"] != 0 or quality["max_parameter_rhat"] > 1.01
            or quality["min_parameter_bulk_ess"] < 400)
