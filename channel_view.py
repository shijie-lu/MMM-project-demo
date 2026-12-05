"""Streamlit report and explicit fit lifecycle for the active browser session."""

from datetime import datetime
from time import perf_counter

import altair as alt
import pandas as pd
import streamlit as st

from analysis_report import model_report, quality_caution
from model_fit import fingerprint, fit_model


def estimate(value, template="${:,.0f}"):
    if value is None:
        return "Unavailable"
    mean, low, high = (template.format(v) for v in value)
    return f"{mean} ({low} – {high})"


def render_report(report):
    quality = report.quality
    if quality_caution(quality):
        st.warning("Model quality needs review. Sampling diagnostics are unavailable or outside the demo thresholds. Treat the estimates as uncertain.")
    observed, paid, other = st.columns(3)
    observed.metric("Observed revenue", f"${report.weekly.observed.sum():,.0f}", border=True)
    paid.metric("Modeled paid media", f"${report.paid[0]:,.0f}", border=True)
    other.metric("Other modeled revenue", f"${report.other[0]:,.0f}", border=True)
    st.subheader("Channel contribution")
    st.caption("Period totals in USD. Estimates show the posterior mean and central 90% credible interval. Share uses total modeled paid-media contribution.")
    st.dataframe(pd.DataFrame([{
        "Channel": {"search_spend": "Paid search", "social_spend": "Paid social"}[r["channel"]],
        "Spend": f"${r['spend']:,.0f}", "Contribution": estimate(r["contribution"]),
        "Paid-media share": estimate(r["share"], "{:.1%}"),
        "Revenue / $1 spent": estimate(r["average"], "{:.2f}"),
    } for r in report.channels]), hide_index=True, width="stretch")
    st.caption("Revenue per dollar is the historical average modeled contribution divided by spend. Platform ROAS uses attributed sales. Marginal response asks what an additional dollar would generate. Experimental incrementality requires separate evidence.")

    with st.container(border=True):
        st.subheader("Observed and fitted weekly revenue")
        st.caption("Shading covers the middle 90% of expected revenue draws for each historical week. It excludes observation noise.")
        base = alt.Chart(report.weekly).encode(x=alt.X("date:T", title=None))
        band = base.mark_area(color="#65ac86", opacity=0.32).encode(y=alt.Y("lower:Q", title="Revenue (USD)", scale=alt.Scale(zero=False)), y2="upper:Q")
        lines = base.transform_fold(["observed", "fitted"], as_=["Series", "Revenue"]).mark_line().encode(
            y=alt.Y("Revenue:Q", title="Revenue (USD)", scale=alt.Scale(zero=False)),
            color=alt.Color("Series:N", scale=alt.Scale(domain=["observed", "fitted"], range=["#416fab", "#176746"]),
                            legend=alt.Legend(orient="top", title=None)),
            tooltip=["date:T", "Series:N", alt.Tooltip("Revenue:Q", format="$,.0f")])
        st.altair_chart((band + lines).properties(height=230), width="stretch")

    st.subheader("Revenue breakdown")
    components = {"Paid media": report.paid, **report.components}
    st.table([{"Modeled component": name, "Period total in USD (90% interval)": estimate(values)}
              for name, values in components.items()])
    st.caption("The components sum to expected revenue in every draw. The difference between observed and fitted revenue remains unexplained.")
    st.subheader("Model quality")
    labels = {"divergences": ("Divergences", ".0f"), "max_parameter_rhat": ("Max R-hat", ".4f"),
              "min_parameter_bulk_ess": ("Min bulk ESS", ",.1f")}
    for column, (key, (label, fmt)) in zip(st.columns(3), labels.items(), strict=True):
        value = quality[key]
        column.metric(label, "Unavailable" if value is None else format(value, fmt), border=True)
    st.caption("Caution thresholds are any divergence, R-hat above 1.01 or bulk ESS below 400. A close historical fit and good sampling diagnostics cannot establish causal impact or future accuracy.")
    with st.expander("Model settings and assumptions"):
        st.write("PyMC-Marketing 1.5.0 · Four sequential NUTS chains · 500 tuning steps and 500 retained draws per chain · Target acceptance 0.90 · Seed 812.")
        st.write("Carryover lets spend affect the current week and the next three weeks, with declining weights. Earlier spend is assumed zero. Saturation allows each additional dollar to have a smaller modeled effect.")
        st.write("A constant baseline captures background revenue. When supplied, historical promotion values enter as a signed linear control. The model uses an identity link, Gaussian observation noise and the pinned library priors described in the README.")


def channel_analysis(report, source, navigate):
    st.title("Channel Analysis")
    if report is None or report.data is None or report.blockers:
        st.info("Load a dataset that passes the blocking checks before running channel analysis.")
        st.button("Return to Data", on_click=navigate, args=("Data",))
        return
    data = report.data
    st.caption(f"{source}  ·  {data.date.iloc[0]:%b %d, %Y} – {data.date.iloc[-1]:%b %d, %Y}  ·  {len(data)} weeks  ·  Paid search and paid social")
    for warning in report.warnings:
        st.warning(warning)
    key = fingerprint(data)
    state = st.session_state
    run = state.get("analysis")
    if run and run["key"] != key:
        state.pop("analysis")
        run = None
    if run and run["status"] == "completed":
        st.caption(f"Analysis completed in {run['seconds']:.2f} s")
        render_report(run["report"])
        return
    if run:
        st.error(run.get("message", "The analysis was interrupted. Retry to start a new fit."))
        if "seconds" in run:
            st.caption(f"Analysis failed after {run['seconds']:.2f} s")
    st.write("Estimate historical channel contribution and its uncertainty using the selected weekly data.")
    if not st.button("Retry analysis" if run else "Run analysis", type="primary"):
        return
    attempt = {"key": key, "status": "running"}
    state.analysis = attempt
    start = perf_counter()
    message = "Sampling failed. Check the weekly amounts and spend variation, then retry. If it persists, verify the pinned environment."
    try:
        with st.spinner("Running Bayesian analysis…", show_time=True):
            model, _ = fit_model(data)
            message = "The fitted output could not be verified in USD. Review the data and retry before interpreting results."
            summary = model_report(model, data)
            outcome = dict(status="completed", fitted_at=datetime.now().astimezone().isoformat(timespec="seconds"), model=model, report=summary)
    except Exception:
        # Keep raw exception text and uploaded cells out of the browser and logs.
        outcome = dict(status="failed", message=message)
    if state.get("analysis") is attempt:
        state.analysis = dict(key=key, seconds=perf_counter() - start, **outcome)
    st.rerun()
