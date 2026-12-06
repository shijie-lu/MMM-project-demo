"""Budget Planning presentation for the active fit and numeric inputs."""

import altair as alt
import streamlit as st

from analysis_report import quality_caution
from data_view import CHANNEL_COLORS, format_value, safe_ratio
from decision_insights import assess, valid_delta
from model_fit import CHANNELS, fingerprint
from planning import LIMIT, allocation, compare, defaults, horizon, outside, verified_response


CHANNEL_NAMES = ("Search", "Social")


def dollars(value):
    return format_value(value, prefix="$")


def table_currency(text):
    # Escape dollar-delimited math in Streamlit Markdown cells.
    return text.replace("$", r"\$")


def revenue_interval(values):
    if not valid_delta(values):
        return "Unavailable"
    mean, low, high = map(dollars, values)
    return f"{mean} ({low} – {high})"


def allocation_shares(plan):
    total = sum(plan)
    return tuple(safe_ratio(amount, total) for amount in plan)


def allocation_view(label, plan):
    with st.container(border=True):
        st.subheader(label)
        st.text(f"{dollars(sum(plan))} total")
        shares = allocation_shares(plan)
        segments = "".join(
            f'<span style="flex:{share};background:{color}"></span>'
            for share, color in zip(shares, CHANNEL_COLORS, strict=True) if share is not None
        )
        st.html('<div aria-hidden="true" style="display:flex;height:1rem;'
                f'overflow:hidden;border-radius:.25rem;background:#e8eeeb">{segments}</div>')
        for name, amount, share, color in zip(CHANNEL_NAMES, plan, shares, CHANNEL_COLORS, strict=True):
            percent = format_value(None if share is None else 100 * share, decimals=1, suffix="%")
            st.markdown(f'<span aria-hidden="true" style="color:{color}">●</span> '
                        f"**{name}** · {dollars(amount)} · {percent}", unsafe_allow_html=True)
        if shares[0] is None:
            st.caption("A zero budget has no spend shares.")


def interval_chart(delta):
    mean, low, high = delta
    left, right = min(0, mean, low), max(0, mean, high)
    # Keep an axis for the all-zero case and position all other marks using raw values.
    domain = [left, right] if left != right else [-1, 1]
    scale = alt.Scale(domain=domain, nice=False, padding=12)
    row = alt.Y("row:N", axis=None)
    axis = alt.Axis(
        format=".3~g" if max(abs(left), abs(right)) < 1 else "~s",
        labelExpr="datum.value === 0 ? '0' : datum.label",
        title=None, tickCount=5, grid=False,
    )
    zero = alt.Chart(alt.Data(values=[{"zero": 0}])).mark_rule(
        strokeDash=[4, 3], color="#273449", strokeWidth=2.5,
    ).encode(x=alt.X("zero:Q", scale=scale))
    values = alt.Chart(alt.Data(values=[{
        "mean": mean, "low": low, "high": high, "row": "Change", "result": revenue_interval(delta),
    }]))
    band = values.mark_rule(color="#64748b", strokeWidth=4).encode(
        x=alt.X("low:Q", scale=scale, axis=axis),
        x2="high:Q", y=row,
    )
    point = values.mark_point(filled=True, size=100, color="#334155", stroke="white", strokeWidth=1).encode(
        x=alt.X("mean:Q", scale=scale), y=row,
        tooltip=alt.Tooltip("result:N", title="Mean and central 90% interval"),
    )
    return (zero + band + point).properties(
        height=90, description="Mean and central 90% interval of the modeled change. The dashed reference marks zero.",
    )


def rounding_hides_direction(delta):
    _, low, high = delta
    return (low > 0 and dollars(low) == "$0.00") or (high < 0 and dollars(high) == "$0.00")


def plan_labels(text):
    return text.replace("Plan A", "Baseline").replace("Plan B", "Proposed")


def decision_insights(delta=None, *, identical=False, model_caution=False, risks=()):
    decision = assess(delta, identical=identical, model_caution=model_caution, extrapolation=bool(risks))
    st.subheader("Decision Insights")
    st.markdown(f"**{plan_labels(decision.summary)}**")
    st.write(decision.interval)
    if delta is None:
        st.caption("Spend-range risk requires a verified comparison.")
    st.markdown(f"**Next step** · {plan_labels(decision.next_step)}")
    with st.expander("Verification Guidance"):
        st.write("Check allocations, tracking, promotions and other business changes before acting. "
                 "Once a comparison is usable, consider a randomized market test of the two plans "
                 "with comparable budgets. Set the business outcome (such as contribution profit), "
                 "minimum meaningful effect, duration and downside limits before starting. "
                 "Allow for carryover and judge the result using measured outcomes and uncertainty. "
                 "A before-and-after sales comparison alone cannot establish causal lift.")


def scenario_results(rows, baseline_spend, proposed_spend, risks):
    if risks:
        warnings = "\n".join(
            f"- {label} plan: {channel} weekly spend is outside its historical range."
            for label, channel in risks
        )
        st.warning(f"{warnings}\n\nThis extrapolation has limited support.")
    baseline, _, delta = rows[-1]
    mean, low, high = delta
    percent = None if baseline[0] == 0 else 100 * mean / baseline[0]
    with st.container(border=True, key="scenario_result"):
        st.subheader("Modeled paid-media revenue change")
        st.caption("Proposed minus Baseline over four weeks")
        change, interval = st.columns([1, 2])
        with change:
            st.metric("Mean change", dollars(mean))
            relative = format_value(percent, decimals=1, suffix="%")
            st.caption(f"Relative to Baseline · {relative}")
        with interval:
            st.text(f"Central 90% interval · {dollars(low)} to {dollars(high)}")
            st.altair_chart(interval_chart(delta), width="stretch")
            st.caption("The dot marks the mean. The dashed line marks zero USD.")
        if rounding_hides_direction(delta):
            st.caption("The interval’s endpoint nearest zero rounds to $0.00. "
                       "Decision Insights uses unrounded endpoints to determine direction.")
        st.caption("The interval reflects parameter uncertainty under the fitted model and excludes observation "
                   "noise and carryover after week four. Total sales, profit and causal lift require separate evidence.")
    decision_insights(delta, identical=(baseline_spend == proposed_spend).all(), risks=risks)
    with st.expander("Channel results"):
        st.caption("Posterior mean (central 90% interval) · USD")
        st.table([
            {
                "Channel": name,
                "Baseline spend": table_currency(dollars(baseline)),
                "Proposed spend": table_currency(dollars(proposed)),
                "Baseline revenue": table_currency(revenue_interval(first)),
                "Proposed revenue": table_currency(revenue_interval(second)),
                "Paired change": table_currency(revenue_interval(delta)),
            }
            for name, baseline, proposed, (first, second, delta) in zip(
                [*CHANNEL_NAMES, "Combined"], [*baseline_spend, baseline_spend.sum()],
                [*proposed_spend, proposed_spend.sum()], rows, strict=True
            )
        ])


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
    st.write(f"Baseline uses the {basis} for its split. Both plans spread the same budget evenly over four weeks.")

    def reset():
        st.session_state.share = split
        st.session_state.budget = default if default <= LIMIT else None

    budget_column, share_column = st.columns(2)
    budget = budget_column.number_input(
        "Four-week budget (USD)", 0., float(LIMIT), default if default <= LIMIT else None,
        step=0.01, key="budget", help="Demo maximum $10 million. Enter whole cents.",
    )
    share = share_column.number_input(
        "Proposed search share (%)", 0., 100., split, step=1., format="%.4f", key="share",
    )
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
    for column, (label, plan) in zip(st.columns(2), (
        ("Baseline", baseline_spend), ("Proposed", proposed_spend),
    ), strict=True):
        with column:
            allocation_view(label, plan)
    scenario_results(rows, baseline_spend, proposed_spend, risks)
    with st.expander("Scenario assumptions"):
        st.write("Each draw continues historical carryover. The horizon ends after four weeks and excludes later carryover.")
        st.caption(f"Fit {run['fitted_at']} · 4 chains × 500 draws · 500 tuning steps · target acceptance 0.90 · seed 812")
        st.caption(f"Historical replay maximum absolute difference: ${error:.3g}")
