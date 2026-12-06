"""Streamlit report and explicit fit lifecycle for the active browser session."""

from datetime import datetime
from math import isfinite
from time import perf_counter

import altair as alt
import streamlit as st

from analysis_report import model_report, quality_caution
from data_view import format_value
from model_fit import fingerprint, fit_model


CHANNEL_NAMES = {"search_spend": "Paid search", "social_spend": "Paid social"}
READINESS_LABELS = {"Ready": "Ready for Modeling", "Not Ready": "Not Ready for Modeling"}
DIAGNOSTICS = (
    ("divergences", "Divergences", 0),
    ("max_parameter_rhat", "Max R-hat", 4),
    ("min_parameter_bulk_ess", "Min bulk ESS", 2),
)
COMPONENT_COLORS = {"Paid media": "#237554", "Baseline": "#617286", "Promotions": "#af732b"}


def interval_text(estimate, **format_options):
    if estimate is None or not all(isfinite(value) for value in estimate):
        return "Unavailable"
    _, low, high = (format_value(value, **format_options) for value in estimate)
    return f"{low} – {high}"


def estimate_text(estimate, **format_options):
    bounds = interval_text(estimate, **format_options)
    if bounds == "Unavailable":
        return bounds
    return f"{format_value(estimate[0], **format_options)} ({bounds})"


def breakdown_shares(components):
    # A stacked bar would hide subtractive components or uncertainty around their sign.
    if any(not all(isfinite(value) and value >= 0 for value in values)
           for values in components.values()):
        return None
    total = sum(values[0] for values in components.values())
    if not isfinite(total) or total <= 0:
        return None
    return {name: values[0] / total for name, values in components.items()}


def rounded_diagnostics_hide_caution(quality):
    rhat, ess = quality.get("max_parameter_rhat"), quality.get("min_parameter_bulk_ess")
    return ((rhat is not None and isfinite(rhat) and rhat > 1.01 and round(rhat, 4) == 1.01)
            or (ess is not None and isfinite(ess) and ess < 400 and round(ess, 2) == 400))


def model_quality(readiness, quality=None, *, attempted=False):
    caution = quality is not None and quality_caution(quality)
    st.subheader("Model quality")
    input_column, sampling_column = st.columns(2)
    with input_column:
        st.markdown("**Data readiness**")
        status = readiness.status if readiness is not None else "Not assessed"
        st.write(READINESS_LABELS.get(status, status))
    with sampling_column:
        st.markdown("**Sampling diagnostics**")
        if quality is None:
            st.write("Unavailable" if attempted else "Not run")
        elif caution:
            st.write("Needs review")
        else:
            st.write("Passed sampling checks")
    st.caption("Passing the input checks cannot guarantee stable fitting. Sampling checks do not establish predictive accuracy or causal impact.")
    if quality is None:
        return
    if caution:
        st.warning("Model quality needs review. Sampling diagnostics are unavailable or outside the demo thresholds. "
                   "Review the technical diagnostics and input warnings before using the estimates. "
                   "Budget Planning blocks comparisons for this fit.")
        if rounded_diagnostics_hide_caution(quality):
            st.caption("The unrounded diagnostics cross a caution threshold that the rounded display hides.")
    with st.expander("Technical diagnostics"):
        for column, (key, label, decimals) in zip(st.columns(3), DIAGNOSTICS, strict=True):
            column.metric(label, format_value(quality.get(key), decimals=decimals), border=True)
        st.caption("Caution thresholds are any divergence, R-hat above 1.01 or bulk ESS below 400. "
                   "Missing diagnostics also block comparisons.")


def modeled_breakdown(report):
    st.subheader("Modeled revenue breakdown")
    components = {"Paid media": report.paid, **report.components}
    shares = breakdown_shares(components)
    if shares is None:
        st.table([{"Modeled component": name, "Modeled revenue (central 90% interval)": estimate_text(values, prefix="$").replace("$", r"\$")}
                  for name, values in components.items()])
    else:
        segments = [
            {"Component": name, "Share": shares[name], "Order": index,
             "Modeled revenue and 90% interval": estimate_text(values, prefix="$")}
            for index, (name, values) in enumerate(components.items())
        ]
        chart = alt.Chart(alt.Data(values=segments)).mark_bar(size=22).encode(
            x=alt.X("Share:Q", stack="zero", scale=alt.Scale(domain=[0, 1]), axis=None),
            color=alt.Color("Component:N", scale=alt.Scale(
                domain=list(components), range=[COMPONENT_COLORS[name] for name in components],
            ), legend=None),
            order=alt.Order("Order:Q"),
            tooltip=["Component:N", "Modeled revenue and 90% interval:N", alt.Tooltip("Share:Q", format=".1%")],
        ).properties(height=24, description="Share of total modeled revenue by component.")
        st.altair_chart(chart, width="stretch")
        for column, (name, values) in zip(st.columns(len(components)), components.items(), strict=True):
            with column:
                color = COMPONENT_COLORS[name]
                share = format_value(shares[name] * 100, decimals=1, suffix="%")
                st.markdown(f'<span aria-hidden="true" style="color:{color}">●</span> '
                            f"**{name}** · {share}", unsafe_allow_html=True)
                st.text(format_value(values[0], prefix="$"))
        st.caption("Shares divide each component’s posterior mean by the sum of the modeled component means.")
    st.caption("The components sum to expected revenue in each draw. Baseline can absorb other drivers of revenue and should not be read as organic revenue. The gap between observed and expected revenue remains unexplained.")


def render_report(report):
    observed, spend, paid, iroas = st.columns(4, border=True)
    observed.metric("Observed revenue", format_value(report.weekly.observed.sum(), prefix="$"))
    spend.metric("Observed included ad spend", format_value(sum(row["spend"] for row in report.channels), prefix="$"))
    for column, label, estimate, options in (
        (paid, "Modeled paid-media revenue", report.paid, {"prefix": "$"}),
        (iroas, "Modeled iROAS", report.paid_iroas, {"suffix": "x"}),
    ):
        with column:
            st.metric(label, format_value(estimate[0], **options) if estimate is not None else "Unavailable")
            bounds = interval_text(estimate, **options).replace("$", r"\$")
            st.caption(f"90% interval · {bounds}")
    st.caption("Modeled iROAS is historical modeled contribution per dollar of observed included ad spend, conditional on the inputs and model assumptions. Marginal return and experimentally verified incrementality require separate evidence.")

    st.subheader("Channel contribution")
    st.caption("Modeled estimates use the posterior mean and central 90% credible interval. Channel iROAS uses that channel’s observed spend.")
    st.table([{
        "Channel": CHANNEL_NAMES[row["channel"]],
        "Ad spend": format_value(row["spend"], prefix="$").replace("$", r"\$"),
        "Modeled revenue": format_value(row["contribution"][0], prefix="$").replace("$", r"\$"),
        "Modeled iROAS (central 90% interval)": estimate_text(row["average"], suffix="x"),
    } for row in report.channels])
    with st.expander("Contribution intervals and paid-media share"):
        st.caption("Share divides each channel’s modeled revenue by total modeled paid-media revenue within the same draw.")
        st.table([{
            "Channel": CHANNEL_NAMES[row["channel"]],
            "Modeled revenue (central 90% interval)": estimate_text(row["contribution"], prefix="$").replace("$", r"\$"),
            "Paid-media share (central 90% interval)": estimate_text(
                None if row["share"] is None else tuple(100 * value for value in row["share"]),
                decimals=1, suffix="%",
            ),
        } for row in report.channels])

    modeled_breakdown(report)
    with st.expander("Model settings and assumptions"):
        st.write("PyMC-Marketing 1.5.0 · Four sequential NUTS chains · 500 tuning steps and 500 retained draws per chain · Target acceptance 0.90 · Seed 812.")
        st.write("Carryover lets spend affect the current week and the next three weeks, with declining weights. Earlier spend is assumed zero. Saturation allows each additional dollar to have a smaller modeled effect.")
        st.write("A constant baseline captures background revenue. When supplied, historical promotion values enter as a signed linear control. The model uses an identity link, Gaussian observation noise and the pinned library priors described in the README.")


def channel_analysis(report, source, navigate):
    st.title("Channel Analysis")
    if report is None or report.data is None or report.blockers:
        model_quality(report)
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
        model_quality(report, run["report"].quality)
        render_report(run["report"])
        return
    model_quality(report, attempted=run is not None)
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
