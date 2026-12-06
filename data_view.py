"""Display-only summaries for the active weekly data report."""

from math import isfinite

import altair as alt
import streamlit as st

from readiness import Check, LABELS, Readiness
from spike import CHANNELS

CHANNEL_COLORS = ("#416fab", "#ae722b")


def format_value(value: float | None, decimals: int = 2, prefix: str = "", suffix: str = "") -> str:
    if value is None or not isfinite(value):
        return "Unavailable"
    magnitude = f"{value:,.{decimals}f}"
    if magnitude.startswith("-"):
        magnitude = magnitude[1:]
        if magnitude != f"{0:.{decimals}f}":
            prefix = f"−{prefix}"
    return f"{prefix}{magnitude}{suffix}"


def safe_ratio(numerator: float, denominator: float) -> float | None:
    if not (isfinite(numerator) and isfinite(denominator)) or denominator <= 0:
        return None
    ratio = numerator / denominator
    return ratio if isfinite(ratio) else None


def readiness_scores(report: Readiness) -> dict[Check, int]:
    if report.data is None or report.blockers:
        return {}
    cautioned = {finding.check for finding in report.findings if not finding.blocking}
    return {check: 50 if check in cautioned else 90 for check in Check}


def data_summary(data, source):
    start, end = data.date.iloc[0], data.date.iloc[-1]
    st.caption(f"{source}  ·  {start:%b %d, %Y} – {end:%b %d, %Y}  ·  {len(data)} weeks  ·  Weekly totals in USD")
    revenue = data.revenue.sum()
    channel_spend = data[list(CHANNELS)].sum()
    spend = channel_spend.sum()
    metrics = {
        "Observed total revenue": format_value(revenue, prefix="$"),
        "Included ad spend": format_value(spend, prefix="$"),
        "Revenue / ad spend": format_value(safe_ratio(revenue, spend), suffix="x"),
        "Paid channels": str(len(CHANNELS)),
    }
    with st.container(border=True, key="spend_share"):
        st.subheader("Observed totals")
        for box, (label, value) in zip(st.columns(4), metrics.items(), strict=True):
            box.metric(label, value)
        st.caption("Revenue / ad spend compares total store revenue with spend in the included channels. It does not measure ROAS.")

        st.subheader("Included ad spend by channel")
        shares = [safe_ratio(channel_spend[col], spend) for col in CHANNELS]
        if all(share is not None for share in shares):
            segments = [
                {"Channel": LABELS[col], "Share": share, "Order": index}
                for index, (col, share) in enumerate(zip(CHANNELS, shares, strict=True))
            ]
            chart = alt.Chart(alt.Data(values=segments)).mark_bar(size=16).encode(
                x=alt.X("Share:Q", stack="zero", scale=alt.Scale(domain=[0, 1]), axis=None),
                color=alt.Color("Channel:N", scale=alt.Scale(
                    domain=[LABELS[col] for col in CHANNELS], range=list(CHANNEL_COLORS),
                ), legend=None),
                order=alt.Order("Order:Q"),
            ).properties(height=18, description="Proportion of included ad spend by channel.")
            st.altair_chart(chart, width="stretch")
        for col, share, color in zip(CHANNELS, shares, CHANNEL_COLORS, strict=True):
            percentage = format_value(None if share is None else share * 100, decimals=1, suffix="%")
            amount = format_value(channel_spend[col], prefix="$")
            st.markdown(f'<span aria-hidden="true" style="color:{color}">●</span> '
                        f"**{LABELS[col]}** · {amount} · {percentage}", unsafe_allow_html=True)


def readiness_view(report: Readiness):
    scores = readiness_scores(report)
    status = report.status
    with st.container(border=True, key="readiness_assessment"):
        st.subheader("MMM Readiness Assessment")
        score_box, summary = st.columns([1, 5], vertical_alignment="center")
        with score_box:
            if scores:
                score = sum(scores.values()) // len(scores)
                color = "#176746" if status == "Ready" else "#9b5c15"
                st.html(
                    f'<div role="img" aria-label="Readiness score {score} out of 100" style="width:5rem;height:5rem;border-radius:50%;padding:.4rem;'
                    f'background:conic-gradient({color} {score}%, #d8e1dc 0);">'
                    '<div style="display:grid;place-items:center;width:100%;height:100%;'
                    'border-radius:50%;background:#fff;color:#192b25;font-size:1.65rem;'
                    'line-height:1;font-weight:700;font-variant-numeric:tabular-nums;">'
                    f'{score}</div></div>'
                )
                st.caption("Heuristic score")
            else:
                st.html(
                    '<div role="img" aria-label="Modeling blocked" '
                    'style="width:5rem;height:5rem;display:grid;place-items:center">'
                    '<div style="display:grid;place-items:center;width:3rem;height:3rem;border-radius:50%;'
                    'border:2px solid #a12629;background:#fff0f0">'
                    '<div style="width:1.45rem;height:.25rem;border-radius:.15rem;background:#a12629"></div>'
                    '</div></div>'
                )
        with summary:
            if status == "Not Ready":
                st.error("Not Ready for Modeling")
                st.write("Fix the issues below and upload the corrected CSV. The template is under CSV format & sample download.")
            elif status == "Ready with Cautions":
                st.warning(status)
                st.write("You can run analysis. Review the limitations before interpreting channel estimates.")
            else:
                st.success("Ready for Modeling")
                st.write("The data meets the demo’s technical requirements for modeling.")
            if status != "Not Ready":
                st.caption("Estimating causal impact requires additional evidence, such as controlled experiments.")

        for blocking, heading in [(True, "Blocking issues"), (False, "Cautions")]:
            findings = [finding for finding in report.findings if finding.blocking == blocking]
            if findings:
                st.markdown(f"**{heading}**")
                for finding in findings:
                    st.markdown(f"- **Problem** · {finding.detail} **How to fix** · {finding.recommendation}")
        if report.sorted_rows:
            st.info("Rows were sorted by date for this report. Weekly values were preserved.")

        st.markdown("**Readiness dimensions**")
        st.html("""<style>
            @media (min-width: 1200px) {
                .st-key-readiness_assessment .readiness-dimension-label { min-height: 2.75rem; line-height: 1.3; }
            }
        </style>""")
        for column, check in zip(st.columns(len(Check)), Check, strict=True):
            with column:
                st.html(f'<div class="readiness-dimension-label"><strong>{check}</strong></div>')
                if check in scores:
                    value = scores[check]
                    indicator, color = ("Meets checks", "green") if value == 90 else ("Caution", "orange")
                    st.badge(f"{indicator} · {value}", color=color)
                elif any(finding.blocking and finding.check == check for finding in report.findings):
                    st.badge("Blocked", color="red")
                elif any(finding.check == check for finding in report.findings):
                    st.badge("Caution", color="orange")
                else:
                    st.badge("Not assessed", color="gray")
        if scores:
            with st.expander("How readiness is scored"):
                st.write("Each dimension starts at 90 and drops to 50 if it has any caution. "
                         "The score averages the five dimensions. This heuristic measures technical "
                         "input readiness and does not estimate model accuracy or probability of success.")
                for check, value in scores.items():
                    if value == 90:
                        detail = report.details(check)
                        if check == Check.CORRELATION:
                            correlation = format_value(report.correlation)
                            detail = f"Weekly search and social spend correlation is {correlation}, within the demo’s threshold."
                        st.markdown(f"- **{check}** · {detail}")
