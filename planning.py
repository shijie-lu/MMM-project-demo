"""Four-week paid-media scenarios for the pinned M3 model."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

import numpy as np
import pandas as pd
import xarray as xr

from analysis_report import interval
from model_fit import CHANNELS, LAGS, SAMPLER

LIMIT = 10_000_000
WEEKS = 4


def defaults(history):
    recent = history[-WEEKS:].sum(axis=0)
    fallback = recent.sum() == 0
    basis = history.sum(axis=0) if fallback else recent
    return round(float(recent.sum()), 2), float(100 * basis[0] / basis.sum()), fallback


def allocation(budget, percent):
    if not (0 <= budget <= LIMIT and 0 <= percent <= 100):
        raise ValueError("Budget or share outside the demo range.")
    cents = Decimal(str(budget)) * 100
    if cents != cents.to_integral_value():
        raise ValueError("Enter a budget in whole cents.")
    search = (cents * Decimal(str(percent)) / 100).to_integral_value(rounding=ROUND_HALF_UP)
    return np.array([int(search), int(cents - search)]) / 100


def horizon(last):
    return pd.date_range(last + pd.Timedelta(weeks=1), periods=WEEKS, freq="7D")


def outside(history, plan):
    weekly = np.asarray(plan) / WEEKS
    return (weekly < history.min(axis=0)) | (weekly > history.max(axis=0))


@dataclass
class Response:
    weights: np.ndarray  # lag x chain x draw x channel
    steepness: np.ndarray
    amplitude: np.ndarray
    scale: np.ndarray

    def week(self, recent):
        scaled = recent[::-1] / self.scale
        # Axis 1 can index a batch of plans. Chain and draw order stays fixed.
        weights = self.weights[:len(recent)]
        if recent.ndim == 3:
            weights = weights[:, None, ...]
        exposure = (scaled[..., None, None, :] * weights).sum(axis=0)
        return self.amplitude * np.tanh(self.steepness * exposure / 2)

    def total(self, history, plan):
        plan = np.asarray(plan)
        prehistory = history[-(LAGS-1):]
        if plan.ndim == 2:
            prehistory = np.broadcast_to(prehistory[:, None, :], (len(prehistory), *plan.shape))
        weekly = np.broadcast_to(plan / WEEKS, (WEEKS, *plan.shape))
        spend = np.concatenate([prehistory, weekly])
        return sum(self.week(spend[i:i+LAGS]) for i in range(WEEKS))


def verified_response(model, data):
    posterior = model.idata.posterior.dataset
    reference = model.data.get_contributions(original_scale=True).channels.transpose("chain","draw","date","channel")
    params = [posterior[name].transpose("chain","draw","channel")
              for name in ("adstock_alpha", "saturation_lam", "saturation_beta")]
    scale = model.data.get_channel_scale().transpose("channel")
    xr.align(reference, scale, *params, join="exact")
    if (list(reference.channel.values) != CHANNELS or not np.array_equal(reference.date, data.date)
            or any(not reference.get_index(dim).is_unique for dim in reference.dims)
            or reference.sizes["chain"] != SAMPLER["chains"]
            or reference.sizes["draw"] != SAMPLER["draws"]):
        raise ValueError("Fitted coordinates differ.")
    alpha, lam, beta = (p.values for p in params)
    target = float(model.data.get_target_scale().item())
    if (not all(np.isfinite(a).all() for a in [alpha, lam, beta, scale.values, target])
            or np.any((alpha < 0) | (alpha > 1)) or np.any(lam <= 0) or np.any(beta < 0)
            or np.any(scale.values <= 0) or target <= 0):
        raise ValueError("Invalid fitted parameters.")
    weights = np.stack([alpha**lag for lag in range(LAGS)])
    response = Response(weights / weights.sum(axis=0), lam, beta * target, scale.values)
    history = data[CHANNELS].to_numpy()
    error = 0.
    for i in range(len(history)):
        predicted = response.week(history[max(0, i-LAGS+1):i+1])
        actual = reference.values[:, :, i, :]
        if not np.allclose(predicted, actual, atol=1e-6, rtol=1e-9):
            raise ValueError("Historical response differs from the fitted model.")
        error = max(error, float(abs(predicted - actual).max()))
    return response, error


def compare(response, history, baseline, proposed):
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        a, b = (response.total(history, plan) for plan in (baseline, proposed))
        rows = []
        for first, second in [(a[...,0], b[...,0]), (a[...,1], b[...,1]),
                              (a.sum(axis=-1), b.sum(axis=-1))]:
            rows.append((interval(first), interval(second), interval(second-first)))
        return rows
