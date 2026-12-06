"""Budget Planning presentation for the active fit and numeric inputs."""

from decimal import Decimal

import altair as alt
import numpy as np
import streamlit as st

from analysis_report import quality_caution
from channel_view import planning_unavailable
from data_view import CHANNEL_COLORS, format_value, safe_ratio
from decision_insights import assess, valid_delta
from model_fit import CHANNELS, fingerprint
from planning import LIMIT, allocation, defaults, horizon, outside
from posterior_planning import within_share_bounds
from response_view import active_planning


CHANNEL_NAMES = ("Search", "Social")
LIMIT_FIELDS = ("search_min", "search_max", "social_min", "social_max")
PLANNING_INPUTS = ("budget", "share", *LIMIT_FIELDS)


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
    with st.container(border=True, key=f"allocation_{label.lower()}"):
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
        height=155,
    )


def rounding_hides_direction(delta):
    _, low, high = delta
    return (low > 0 and dollars(low) == "$0.00") or (high < 0 and dollars(high) == "$0.00")


def plan_labels(text):
    return text.replace("Plan A", "Baseline").replace("Plan B", "Proposed")


def decision_insights(delta=None, *, identical=False, model_caution=False, risks=(), support_risk=False):
    decision = assess(delta, identical=identical, model_caution=model_caution, extrapolation=bool(risks),
                      support_risk=support_risk)
    with st.container(border=True, key="decision_insights"):
        st.subheader("Decision Insights")
        st.markdown(f"**Conclusion** · {plan_labels(decision.summary)}")
        if delta is not None and (risks or support_risk):
            reason = (
                "At least one plan falls outside a historical weekly spend range."
                if risks else "At least one plan lacks verified joint support or falls outside the search limits."
            )
            st.markdown(f"**Why** · {reason} See the warnings above for the affected plans.")
            st.markdown(f"**Modeled comparison** · {decision.interval}")
        else:
            st.markdown(f"**Why** · {decision.interval}")
        if delta is None:
            st.caption("Spend-range risk requires a verified comparison.")
        st.markdown(f"**Next step** · {plan_labels(decision.next_step)}")
        with st.expander("Verification Guidance"):
            st.markdown(
                "- **Check the data.** Confirm the allocations, tracking, promotions and other business changes.\n"
                "- **Evaluate when usable.** Consider a randomized market test with comparable budgets. "
                "Set contribution profit as the outcome, along with a minimum meaningful effect, duration "
                "that allows for carryover, and downside limits before starting.\n"
                "- **Review business outcomes.** Assess measured contribution profit and its uncertainty. "
                "A before-and-after sales comparison alone cannot establish causal lift."
            )


def scenario_results(rows, baseline_spend, proposed_spend, risks, *, support_issues=()):
    if risks:
        warnings = "\n".join(
            f"- {label} plan: {channel} weekly spend is outside its historical range."
            for label, channel in risks
        )
        with st.container(border=True, key="scenario_risk"):
            st.subheader("Spend-range risk")
            st.warning(f"{warnings}\n\nThis extrapolation has limited support.")
    if support_issues:
        st.warning(" ".join(support_issues))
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
            st.altair_chart(interval_chart(delta), width="stretch",
                            alt="Mean modeled revenue change and central 90% interval relative to zero")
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
    decision_insights(delta, identical=(baseline_spend == proposed_spend).all(), risks=risks,
                      support_risk=bool(support_issues))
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


def manual_edit():
    st.session_state["analysis"].pop("applied_candidate", None)


def invalidate_candidate(split):
    run = st.session_state["analysis"]
    run.pop("candidate", None)
    if run.pop("applied_candidate", None) is not None:
        st.session_state.share = split


def adjust_input(key, delta, upper, split):
    value = st.session_state[key]
    if value is not None:
        st.session_state[key] = stepped_value(value, delta, upper)
        if key == "budget":
            invalidate_candidate(split)
        else:
            manual_edit()


def round_entered_share():
    # Display formatting, step buttons, and reset never round the committed split.
    st.session_state.share = round(st.session_state.share, 1)
    manual_edit()


def input_steps(key, value, increment, upper, unit, split):
    down, up, rest = st.columns([1, 1, 2], vertical_alignment="center")
    down.button(f"− {unit}", key=f"{key}_down", on_click=adjust_input, args=(key, -increment, upper, split),
                disabled=value is None or value <= 0, width="stretch")
    up.button(f"+ {unit}", key=f"{key}_up", on_click=adjust_input, args=(key, increment, upper, split),
              disabled=value is None or value >= upper, width="stretch")
    if key == "budget":
        rest.caption(f"Current · {dollars(value)}")


def constraint_inputs(split):
    with st.expander("Search constraints"):
        st.caption("The search checks both channels’ share limits and observed weekly spend ranges. "
                   "Manual comparisons can show any split. Advice requires both plans to meet the limits.")
        search, social = st.columns(2)
        for column, channel, keys in zip((search, social), CHANNEL_NAMES,
                                         (LIMIT_FIELDS[:2], LIMIT_FIELDS[2:]), strict=True):
            with column:
                for label, key, default in zip(("minimum", "maximum"), keys, (0., 100.), strict=True):
                    st.number_input(f"{channel} {label} share (%)", 0., 100., default, step=0.1,
                                    format="%.2f", key=key, on_change=invalidate_candidate,
                                    args=(split,), persist_state="session")
    return tuple(tuple(st.session_state[key] for key in keys)
                 for keys in (LIMIT_FIELDS[:2], LIMIT_FIELDS[2:]))


def support_warnings(baseline, proposed, label):
    messages = {
        "outside": "is outside historical joint support.",
        "unknown": "has unverifiable historical joint support.",
    }
    return [f"{name} {messages[status]}" for name, status in (("Baseline", baseline), (label, proposed))
            if status != "inside"]


def apply_candidate(key):
    state = st.session_state
    run = state["analysis"]
    saved = run.get("candidate")
    bounds = tuple(tuple(state[field] for field in keys) for keys in (LIMIT_FIELDS[:2], LIMIT_FIELDS[2:]))
    if not saved or saved[0] != key or key != (state.budget, bounds):
        return
    result = saved[1]
    run["applied_candidate"] = result
    state.share = 100 * result.candidate_cents[0] / sum(result.candidate_cents)


def optimization_view(run, planning, budget, bounds):
    key = budget, bounds
    with st.container(border=True, key="optimization"):
        st.subheader("Find the best allocation")
        st.caption("Maximizes mean modeled paid-media revenue over four weeks on a 0.1 percentage-point grid, "
                   "including feasible boundaries and Baseline when eligible.")
        if st.button("Find Best Allocation", type="primary", disabled=budget <= 0):
            run.pop("candidate", None)
            try:
                run["candidate"] = (key, planning.optimize(budget, bounds))
            except ValueError as exc:
                if str(exc) == "No whole-cent allocation satisfies both channels' limits.":
                    st.warning("No allocation meets both channels’ limits at this budget. "
                               "Adjust the budget or widen the search constraints.")
                else:
                    st.warning("The search could not verify a result. Check that minimum shares do not exceed "
                               "maximum shares and that the budget and fit are valid.")
            except ArithmeticError:
                st.warning("The optimizer could not calculate a finite result. Review the budget and fitted model.")
        if budget <= 0:
            st.info("Enter a positive budget to search for an allocation.")
        saved = run.get("candidate")
        if not saved or saved[0] != key:
            return
        result = saved[1]
        baseline, candidate = (np.asarray(cents) / 100
                               for cents in (result.baseline_cents, result.candidate_cents))
        if not result.baseline_feasible:
            st.warning("Baseline falls outside the search limits for share or historical weekly spend.")
        joint = support_warnings(result.baseline_support, result.candidate_support, "Model-best candidate")
        if joint:
            st.warning(" ".join(joint) + " Joint support checks historical spend pairs.")
        delta = result.comparison[-1][-1]
        identical = result.candidate_cents == result.baseline_cents
        st.markdown("**Model-best candidate**")
        st.text(f"Search {dollars(candidate[0])} · Social {dollars(candidate[1])} · Total {dollars(sum(candidate))}")
        st.text(f"Baseline · Search {dollars(baseline[0])} · Social {dollars(baseline[1])}")
        st.text(f"Mean modeled change · {dollars(delta[0])}")
        st.text(f"Central 90% interval · {dollars(delta[1])} to {dollars(delta[2])}")
        (search_min, search_max), (social_min, social_max) = bounds
        st.caption(f"Search limits {search_min:g}%–{search_max:g}% · Social limits {social_min:g}%–{social_max:g}% "
                   f"· {result.candidate_count:,} feasible allocations checked.")
        if joint or not result.baseline_feasible:
            st.info("Hold off on reallocating. Review the budget and constraints for a comparison with historical support.")
        elif identical:
            st.info("The model-best allocation matches Baseline. There is no change to evaluate.")
        elif result.supports_bounded_evaluation:
            st.success("Candidate for bounded evaluation. Both plans meet the support checks and the modeled "
                       "interval is above zero. Review Verification Guidance in Decision Insights.")
        else:
            decision = assess(delta)
            st.info(f"{decision.summary}. {decision.next_step}")
        st.button("Apply to Proposed", on_click=apply_candidate, args=(key,),
                  disabled=run.get("applied_candidate") == result)
        st.caption("Apply copies exact cents into the comparison. The share field rounds for display.")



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
    if not run.get("planning_inputs_initialized"):
        for key in PLANNING_INPUTS:
            st.session_state.pop(key, None)
        run["planning_inputs_initialized"] = True

    def reset():
        invalidate_candidate(split)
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
                on_change=invalidate_candidate, args=(split,), persist_state="session",
            )
            input_steps("budget", budget, 100, LIMIT, "$100", split)
        with share_column:
            share = st.number_input(
                "Proposed search share (%)", 0., 100., split, step=0.1, format="%.1f", key="share",
                on_change=round_entered_share, persist_state="session",
            )
            input_steps("share", share, 5, 100, "5 pp", split)
        st.button("Reset to baseline", on_click=reset)
    bounds = constraint_inputs(split)
    if budget is None:
        st.info("Enter a four-week budget within the demo limit.")
        decision_insights()
        return
    try:
        baseline_spend = allocation(budget, split)
        planning = active_planning(run, data)
        stored = run.get("candidate")
        applied = run.get("applied_candidate") if stored and stored[0] == (budget, bounds) else None
        proposed_spend = np.asarray(applied.candidate_cents) / 100 if applied else allocation(budget, share)
        risks = [
            (label, channel)
            for label, plan in (("Baseline", baseline_spend), ("Proposed", proposed_spend))
            for channel, flag in zip(CHANNEL_NAMES, outside(history, plan), strict=True)
            if flag
        ]
        rows = applied.comparison if applied else planning.compare(baseline_spend, proposed_spend)
        support_issues = support_warnings(planning.joint_support(baseline_spend),
                                          planning.joint_support(proposed_spend), "Proposed")
        if budget > 0:
            try:
                for label, plan in (("Baseline", baseline_spend), ("Proposed", proposed_spend)):
                    if not within_share_bounds(plan, bounds):
                        support_issues.append(f"{label} falls outside the search limits for share.")
            except ValueError:
                support_issues.append("Search share limits are invalid. Set each minimum at or below its maximum.")
        if applied and not applied.baseline_feasible and not any(label == "Baseline" for label, _ in risks):
            # The optimizer also enforces exact historical bounds after cent rounding.
            warning = "Baseline falls outside the search limits for share."
            if warning not in support_issues:
                support_issues.append("Baseline falls outside the search limits for historical weekly spend.")
        if len(rows) != len(CHANNEL_NAMES) + 1 or any(
            len(row) != 3 or not all(map(valid_delta, row)) for row in rows
        ):
            raise ValueError("Invalid scenario summary.")
    except Exception:
        st.error("Unable to verify this comparison. Check the budget and fitted model.")
        decision_insights()
        return
    optimization_view(run, planning, budget, bounds)
    origin = ("Proposed uses the model-best candidate’s exact cents. The share field rounds for display."
              if applied else "Proposed is a manual scenario.")
    st.caption(origin)
    for column, (label, plan) in zip(st.columns(2), (
        ("Baseline", baseline_spend), ("Proposed", proposed_spend),
    ), strict=True):
        with column:
            allocation_view(label, plan)

    scenario_results(rows, baseline_spend, proposed_spend, risks, support_issues=support_issues)
    st.caption("Both plans start with the previous three observed weeks’ carryover.")
    st.caption(f"Historical replay maximum difference · {planning.replay_error:.3g} USD")
