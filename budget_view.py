import altair as alt
import pandas as pd
import streamlit as st

from analysis_report import quality_caution
from decision_insights import assess, valid_delta
from model_fit import CHANNELS, fingerprint
from planning import LIMIT, allocation, compare, defaults, horizon, outside, verified_response


CHANNEL_NAMES = ("Search", "Social")


def dollars(value, decimals=0):
    sign = "−" if value < 0 else ""
    return f"{sign}${abs(value):,.{decimals}f}"


def revenue_interval(values):
    # Preserve the direction of sub-dollar differences in the displayed interval.
    mean, low, high = (
        (f"{'−' if value < 0 else '+'}<$0.01" if 0 < abs(value) < 0.01 else dollars(value, 2))
        if 0 < abs(value) < 1 else dollars(value)
        for value in values
    )
    return f"{mean} ({low} – {high})"


def table_currency(text):
    # Streamlit renders Markdown in table cells, including dollar-delimited math.
    return text.replace("$", r"\$")


def decision_insights(delta=None, *, percent=None, identical=False, model_caution=False, risks=()):
    decision = assess(delta, identical=identical, model_caution=model_caution, extrapolation=bool(risks))
    st.subheader("Decision Insights")
    st.caption("Plan A = baseline · Plan B = proposed")
    st.markdown(f"**Decision Summary** — {decision.summary}")
    st.markdown("**Expected Revenue Change**")
    if delta is None:
        st.write("A modeled revenue change is unavailable.")
    else:
        st.text(f"Combined modeled change {revenue_interval(delta)} · {percent}.")
        st.caption("Four-week modeled paid-media revenue, Plan B minus Plan A (USD). "
                   "Total store revenue, profit and realized incremental outcomes require separate evidence.")
    st.markdown(f"**Credible Interval Interpretation** — {decision.interval}")
    if delta is not None:
        st.caption("The central 90% interval spans the middle 90% of paired posterior differences. "
                   "It reflects parameter uncertainty and excludes observation noise.")
    st.markdown("**Model and Extrapolation Risk**")
    if model_caution:
        st.write("Sampling diagnostics are missing or outside the model quality thresholds. Spend-range risk was not assessed.")
    elif delta is None:
        st.write("Spend-range risk is unavailable until a comparison can be verified.")
    else:
        st.caption("Sampling diagnostics passed. Historical confounding and future performance remain uncertain.")
        if risks:
            for label, channel in risks:
                st.warning(f"{label} plan: {channel} weekly spend is outside its historical range. "
                           "This extrapolation has limited support.")
        else:
            st.caption("Each channel’s weekly spend in both plans falls within its observed historical range.")
    st.markdown(f"**Suggested Next Step** — {decision.next_step}")
    with st.expander("Verification Guidance"):
        st.write("Check allocations, tracking, promotions and other business changes before acting. "
                 "Once a comparison is usable, consider a randomized market test of the two plans "
                 "with comparable budgets. Set the business outcome (such as contribution profit), "
                 "minimum meaningful effect, duration and downside limits before starting. "
                 "Allow for carryover and judge the result using measured outcomes and uncertainty. "
                 "A before-and-after sales comparison alone cannot establish causal lift.")


def budget_view(report, source, navigate):
    st.title("Budget Planning")
    run = st.session_state.get("analysis")
    if (not run or run["status"] != "completed" or report is None or report.blockers
            or run["key"] != fingerprint(report.data)):
        st.info("Run Channel Analysis on the active dataset to compare two allocations.")
        st.button("Open Channel Analysis", on_click=navigate, args=("Channel Analysis",))
        decision_insights()
        return
    data = report.data
    weeks = horizon(data.date.iloc[-1])
    st.caption(f"{source} · Four weekly periods starting {weeks[0]:%b %d, %Y} through the week of {weeks[-1]:%b %d, %Y}")
    st.caption(f"Fit {run['fitted_at']} · 4 chains × 500 draws · 500 tuning steps · target acceptance 0.90 · seed 812")
    for warning in report.warnings:
        st.warning(warning)
    if quality_caution(run["report"].quality):
        st.error("Comparison blocked. Sampling diagnostics are missing or outside the model quality thresholds.")
        decision_insights(model_caution=True)
        return
    st.caption("Sampling diagnostics passed.")
    history = data[CHANNELS].to_numpy()
    default, split, fallback = defaults(history)
    st.subheader("Compare budget scenarios")
    basis = "full history because the last four weeks had zero spend" if fallback else "last four observed weeks"
    st.write(f"Baseline uses the {basis} for its split ({split:.4f}% search). Both plans spread the same budget evenly over four weeks.")
    def reset():
        st.session_state.share = split
        st.session_state.budget = default if default <= LIMIT else None

    budget = st.number_input("Four-week budget (USD)", 0., float(LIMIT), default if default <= LIMIT else None,
                             step=0.01, key="budget", help="Demo maximum $10 million. Enter whole cents.")
    share = st.number_input("Proposed search share (%)", 0., 100., split, step=1., format="%.4f", key="share")
    st.caption(f"Proposed social share {100-share:.4f}%")
    st.button("Reset to baseline", on_click=reset)
    if budget is None:
        st.info("Enter a four-week budget within the demo limit.")
        decision_insights()
        return
    try:
        baseline_spend = allocation(budget, split)
        proposed_spend = allocation(budget, share)
        risks = [
            (label, channel)
            for label, plan in (("Baseline", baseline_spend), ("Proposed", proposed_spend))
            for channel, flag in zip(CHANNEL_NAMES, outside(history, plan), strict=True)
            if flag
        ]
        if "response" not in run:
            run["response"] = verified_response(run["model"], data)
        response, error = run["response"]
        rows = compare(response, history, baseline_spend, proposed_spend)
        if len(rows) != len(CHANNEL_NAMES) + 1 or any(
            len(row) != 3 or not all(map(valid_delta, row)) for row in rows
        ):
            raise ValueError("Invalid scenario summary.")
    except Exception:
        st.error("Unable to verify this comparison. Check the budget and fitted model.")
        decision_insights()
        return
    names = [*CHANNEL_NAMES, "Combined"]
    st.subheader("Modeled paid-media revenue")
    st.caption("USD · Posterior mean (central 90% credible interval)")
    st.table([
        {
            "Channel": name,
            "Baseline spend": table_currency(dollars(baseline, 2)),
            "Proposed spend": table_currency(dollars(proposed, 2)),
            "Baseline revenue": table_currency(revenue_interval(first)),
            "Proposed revenue": table_currency(revenue_interval(second)),
            "Paired change": table_currency(revenue_interval(delta)),
        }
        for name, baseline, proposed, (first, second, delta) in zip(
            names, [*baseline_spend, baseline_spend.sum()],
            [*proposed_spend, proposed_spend.sum()], rows, strict=True
        )
    ])
    baseline, _, delta = rows[-1]
    pct = (f"{100 * delta[0] / baseline[0]:+.2f}% of baseline modeled media revenue"
           if baseline[0] else "percent change unavailable (zero baseline revenue)")
    decision_insights(delta, percent=pct, identical=(baseline_spend == proposed_spend).all(), risks=risks)
    frame = pd.DataFrame([(n,*r[2]) for n,r in zip(names,rows)], columns=["Channel","Mean","Low","High"])
    base = alt.Chart(frame).encode(y="Channel:N")
    st.altair_chart(base.mark_rule().encode(x=alt.X("Low:Q",title="Paired change in modeled revenue (USD)"), x2="High:Q") + base.mark_point(filled=True).encode(x="Mean:Q"))
    with st.expander("Scenario assumptions"):
        st.write("The baseline is a comparison plan. Each draw continues historical carryover. The horizon ends after four weeks and excludes later carryover. Intervals reflect parameter uncertainty and exclude observation noise. Only paid media is modeled here. Total sales, profit, marginal ROAS and experimentally verified causal lift require separate evidence.")
        st.caption(f"Historical replay maximum absolute difference: ${error:.3g}")
