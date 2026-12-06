"""Budget Planning presentation for the active fit and numeric inputs."""

from decimal import Decimal

import altair as alt
import streamlit as st

from analysis_report import quality_caution
from channel_view import planning_unavailable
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


def chart_currency(value):
    if value != 0 and dollars(value) == "$0.00":
        return "Between −$0.01 and $0.00" if value < 0 else "Between $0.00 and $0.01"
    return dollars(value)


def interval_chart(delta):
    mean, low, high = delta
    margin = max(map(abs, delta)) * 0.08
    left, right = min(0, mean, low) - margin, max(0, mean, high) + margin
    # Both regions remain visible for one-sided intervals. No result is displaced.
    domain = [left, right] if left < right else [-1, 1]
    scale = alt.Scale(domain=domain, nice=False, padding=12)
    range_axis = alt.Axis(
        format=".3~g" if max(map(abs, delta)) < 1 else "~s",
        labelExpr="datum.value === 0 ? '0' : datum.label",
        title=None, tickCount=5, grid=False,
    )
    regions = alt.Chart(alt.Data(values=[
        {"start": domain[0], "end": 0, "color": "#fae9e9"},
        {"start": 0, "end": domain[1], "color": "#e6f1e9"},
    ])).mark_rect().encode(
        x=alt.X("start:Q", scale=scale), x2="end:Q",
        y=alt.value(33), y2=alt.value(80), color=alt.Color("color:N", scale=None),
    )
    zero = alt.Chart(alt.Data(values=[{"zero": 0}])).mark_rule(
        strokeDash=[4, 3], color="#273449", strokeWidth=2.5,
    ).encode(x=alt.X("zero:Q", scale=scale), y=alt.value(29), y2=alt.value(84))
    values = alt.Chart(alt.Data(values=[{
        "mean": mean, "low": low, "high": high, "result": revenue_interval(delta),
    }]))
    interval = values.mark_rule(color="#64748b", strokeWidth=4).encode(
        x=alt.X("low:Q", scale=scale, axis=range_axis), x2="high:Q", y=alt.value(57),
    )
    point = values.mark_point(filled=True, size=100, color="#334155", stroke="white", strokeWidth=1).encode(
        x=alt.X("mean:Q", scale=scale), y=alt.value(57),
        tooltip=alt.Tooltip("result:N", title="Mean and central 90% interval"),
    )
    # Separate vertical lanes prevent coincident amounts from hiding one another.
    endpoints = [("Endpoints", low, 95)] if low == high else [("Lower", low, 95), ("Upper", high, 117)]
    labels = []
    for name, position, lane in [("Mean", mean, 16), *endpoints]:
        fraction = (position - domain[0]) / (domain[1] - domain[0])
        align = "left" if fraction < 0.3 else "right" if fraction > 0.7 else "center"
        labels.append(alt.Chart(alt.Data(values=[{
            "position": position, "label": f"{name} · {chart_currency(position)}",
        }])).mark_text(align=align, color="#334155", fontSize=12).encode(
            x=alt.X("position:Q", scale=scale), y=alt.value(lane), text="label:N",
        ))
    return (regions + zero + interval + point + alt.layer(*labels)).properties(
        height=155, description="Central 90% interval and mean change in USD. "
        "The shaded regions indicate direction and the dashed line marks zero.",
    )


def rounding_hides_direction(delta):
    _, low, high = delta
    return (low > 0 and dollars(low) == "$0.00") or (high < 0 and dollars(high) == "$0.00")


def plan_labels(text):
    return text.replace("Plan A", "Baseline").replace("Plan B", "Proposed")


def decision_insights(delta=None, *, identical=False, model_caution=False, risks=()):
    decision = assess(delta, identical=identical, model_caution=model_caution, extrapolation=bool(risks))
    with st.container(border=True, key="decision_insights"):
        st.subheader("Decision Insights")
        st.markdown(f"**Conclusion** · {plan_labels(decision.summary)}")
        st.markdown(f"**Why** · {decision.interval}")
        if delta is None:
            st.caption("Spend-range risk requires a verified comparison.")
        st.markdown(f"**Next step** · {plan_labels(decision.next_step)}")
        with st.expander("Verification Guidance"):
            st.markdown(
                "- **Check the data.** Confirm the allocations, tracking, promotions and other business changes.\n"
                "- **Evaluate when usable.** Consider a randomized market test with comparable budgets. "
                "Define a minimum meaningful effect, duration and downside limits before starting. "
                "Allow time for carryover.\n"
                "- **Review business outcomes.** Use measured outcomes such as contribution profit and assess "
                "their uncertainty. A before-and-after sales comparison alone cannot establish causal lift."
            )


def scenario_results(rows, baseline_spend, proposed_spend, risks):
    if risks:
        warnings = "\n".join(
            f"- {label} plan: {channel} weekly spend is outside its historical range."
            for label, channel in risks
        )
        with st.container(border=True, key="scenario_risk"):
            st.subheader("Spend-range risk")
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
            st.markdown(
                '<span style="background:#fae9e9;padding:.15rem .3rem">Lower modeled paid-media revenue</span> '
                '<span style="background:#e6f1e9;padding:.15rem .3rem">Higher modeled paid-media revenue</span>',
                unsafe_allow_html=True,
            )
            st.caption("Shading shows direction only. The dashed line marks zero USD.")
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


def stepped_value(value, delta, upper):
    """Adjust the committed widget value while retaining its decimal precision."""
    return float(max(0, min(upper, Decimal(str(value)) + Decimal(delta))))


def adjust_input(key, delta, upper):
    value = st.session_state[key]
    if value is not None:
        st.session_state[key] = stepped_value(value, delta, upper)


def round_entered_share():
    # Display formatting, step buttons, and reset never round the committed split.
    st.session_state.share = round(st.session_state.share, 1)


def input_steps(key, value, increment, upper, unit):
    down, up, rest = st.columns([1, 1, 2], vertical_alignment="center")
    down.button(f"− {unit}", key=f"{key}_down", on_click=adjust_input, args=(key, -increment, upper),
                disabled=value is None or value <= 0, width="stretch")
    up.button(f"+ {unit}", key=f"{key}_up", on_click=adjust_input, args=(key, increment, upper),
              disabled=value is None or value >= upper, width="stretch")
    if key == "budget":
        rest.caption(f"Current · {dollars(value)}")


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
        st.error("Comparison blocked. " + planning_unavailable(run["report"].quality))
        decision_insights(model_caution=True)
        return
    st.caption("Sampling diagnostics passed.")
    history = data[CHANNELS].to_numpy()
    default, split, fallback = defaults(history)
    def reset():
        st.session_state.share = split
        st.session_state.budget = default if default <= LIMIT else None

    with st.container(border=True, key="allocation_inputs"):
        st.subheader("Compare budget scenarios")
        basis = "full history because the last four weeks had zero spend" if fallback else "last four observed weeks"
        st.write(f"Baseline uses the {basis} for its split. Both plans spread the same budget evenly over four weeks.")
        # The native steppers read formatted text and disable rather than clamp near a bound.
        st.html("""<style>
          .st-key-allocation_inputs [data-testid="stNumberInputStepUp"],
          .st-key-allocation_inputs [data-testid="stNumberInputStepDown"] { display: none; }
        </style>""")
        budget_column, share_column = st.columns(2)
        with budget_column:
            budget = st.number_input(
                "Four-week budget (USD)", 0., float(LIMIT), default if default <= LIMIT else None,
                step=0.01, format="%.2f", key="budget", help="Demo maximum $10 million. Enter whole cents.",
            )
            input_steps("budget", budget, 100, LIMIT, "$100")
        with share_column:
            share = st.number_input(
                "Proposed search share (%)", 0., 100., split, step=0.1, format="%.1f", key="share",
                on_change=round_entered_share,
            )
            input_steps("share", share, 5, 100, "5 pp")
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
