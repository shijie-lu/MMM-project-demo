"""Shared settings and sampling entry point for the dashboard and CLI."""

import hashlib
import json
from importlib.metadata import version
from time import perf_counter

import numpy as np

CHANNELS = ["search_spend", "social_spend"]
SEED = 812
LAGS = 4
SAMPLER = dict(chains=4, cores=1, draws=500, tune=500, target_accept=0.9, random_seed=SEED)


def fingerprint(data):
    settings = dict(package=version("pymc-marketing"), channels=CHANNELS,
                    adstock=["normalized-geometric", LAGS], saturation="logistic",
                    link="identity", priors="package defaults", sampler=SAMPLER)
    digest = hashlib.sha256(json.dumps(settings, sort_keys=True).encode())
    digest.update(data.to_csv(index=False, date_format="%Y-%m-%d").encode())
    return digest.hexdigest()


def fit_model(data):
    from pymc_marketing.mmm import GeometricAdstock, LogisticSaturation, MMM

    if data.revenue.nunique() < 2:
        raise ValueError("Revenue must change across weeks before fitting.")
    model = MMM(
        date_column="date", target_column="revenue", channel_columns=CHANNELS,
        control_columns=["promo"] if "promo" in data else None,
        adstock=GeometricAdstock(l_max=LAGS, normalize=True),
        saturation=LogisticSaturation(), link="identity",
    )
    start = perf_counter()
    model.fit(X=data, progressbar=False, **SAMPLER)
    return model, perf_counter() - start


def diagnostics(model):
    import arviz_stats

    posterior = model.idata.posterior.dataset
    params = [rv.name for rv in model.model.free_RVs]
    result = dict(divergences=None, max_parameter_rhat=None, min_parameter_bulk_ess=None)
    stats = model.idata.get("sample_stats")
    if stats is not None and "diverging" in stats:
        values = stats["diverging"].values
        if values.shape == (posterior.sizes["chain"], posterior.sizes["draw"]) and np.isin(values, [0, 1]).all():
            result["divergences"] = int(values.sum())
    if not params or not set(params).issubset(posterior):
        return result
    parameters = posterior[params]
    for key, compute in (
        ("max_parameter_rhat", lambda: arviz_stats.rhat(parameters).to_dataarray().max(skipna=False)),
        ("min_parameter_bulk_ess", lambda: arviz_stats.ess(parameters, method="bulk").to_dataarray().min(skipna=False)),
    ):
        try:
            value = float(compute())
        except (ValueError, KeyError, ArithmeticError):
            continue
        if np.isfinite(value) and value > 0:
            result[key] = value
    return result
