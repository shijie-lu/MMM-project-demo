import altair as alt
import pandas as pd
import streamlit as st

from analysis_report import quality_caution
from channel_view import estimate
from model_fit import CHANNELS, fingerprint
from planning import LIMIT, allocation, compare, defaults, horizon, outside, verified_response


def budget_view(report, source, navigate):
    st.title("Budget Planning")
    run = st.session_state.get("analysis")
    if (not run or run["status"] != "completed" or report is None or report.blockers
            or run["key"] != fingerprint(report.data)):
        st.info("Run Channel Analysis on the active dataset to compare two allocations.")
        st.button("Open Channel Analysis", on_click=navigate, args=("Channel Analysis",))
        return
    data = report.data
    weeks = horizon(data.date.iloc[-1])
    st.caption(f"{source} · Four weekly periods starting {weeks[0]:%b %d, %Y} through the week of {weeks[-1]:%b %d, %Y}")
    st.caption(f"Fit {run['fitted_at']} · 4 chains × 500 draws · 500 tuning steps · target acceptance 0.90 · seed 812")
    for warning in report.warnings:
        st.warning(warning)
    if quality_caution(run["report"].quality):
        st.error("Comparison blocked. Sampling diagnostics are missing or outside the model quality thresholds.")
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
        return
    try:
        a, b = allocation(budget, split), allocation(budget, share)
        for name, flag in zip(("Search", "Social"), outside(history,b)):
            if flag:
                st.warning(f"{name} weekly spend is outside its historical range. This extrapolation has limited support.")
        if "response" not in run:
            run["response"] = verified_response(run["model"], data)
        response, error = run["response"]
        rows = compare(response, history, a, b)
    except Exception:
        st.error("Unable to verify this comparison. Check the budget and fitted model.")
        return
    names = ["Search","Social","Combined"]
    st.subheader("Modeled paid-media revenue")
    st.caption("USD · Posterior mean (central 90% credible interval)")
    st.table([{"Channel":name, "Baseline spend":f"${x:,.2f}", "Proposed spend":f"${y:,.2f}",
               "Baseline revenue":estimate(first), "Proposed revenue":estimate(second), "Paired change":estimate(delta)}
              for name,x,y,(first,second,delta) in zip(names,[*a,a.sum()],[*b,b.sum()],rows)])
    baseline, _, delta = rows[-1]
    pct = f"{100*delta[0]/baseline[0]:+.2f}% of baseline modeled media revenue" if baseline[0] else "percent change unavailable (zero baseline revenue)"
    st.text(f"Combined modeled change {estimate(delta)} · {pct}.")
    if (a == b).all():
        st.write("Both allocations match. Their modeled difference is zero.")
    elif delta[1] <= 0 <= delta[2]:
        st.write("The interval includes zero, so the direction of change is uncertain.")
    frame = pd.DataFrame([(n,*r[2]) for n,r in zip(names,rows)], columns=["Channel","Mean","Low","High"])
    base = alt.Chart(frame).encode(y="Channel:N")
    st.altair_chart(base.mark_rule().encode(x=alt.X("Low:Q",title="Paired change in modeled revenue (USD)"), x2="High:Q") + base.mark_point(filled=True).encode(x="Mean:Q"))
    with st.expander("Scenario assumptions"):
        st.write("The baseline is a comparison plan. Each draw continues historical carryover. The horizon ends after four weeks and excludes later carryover. Intervals reflect parameter uncertainty and exclude observation noise. Only paid media is modeled here. Total sales, profit, marginal ROAS and experimentally verified causal lift require separate evidence.")
        st.caption(f"Historical replay maximum absolute difference: ${error:.3g}")
