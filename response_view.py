"""Channel response and carryover displays for the verified active fit."""

import altair as alt
import streamlit as st

from data_view import CHANNEL_COLORS, format_value
from model_fit import CHANNELS
from posterior_planning import VerifiedPlanning

CHANNEL_LABELS = ("Paid search", "Paid social")


def active_planning(run, data):
    if "verified_planning" not in run:
        run["verified_planning"] = VerifiedPlanning.from_fit(run["model"], data, run["report"].quality)
    return run["verified_planning"]


def response_chart(response, color):
    points = alt.Chart(alt.Data(values=[
        dict(spend=p.spend, mean=p.revenue[0], lower=p.revenue[1], upper=p.revenue[2],
             channel="Within historical range" if p.within_channel_range else "Extrapolation",
             joint=p.joint_support)
        for p in response.curve
    ]))
    spend = alt.X("spend:Q", title="Four-week channel spend (USD)", axis=alt.Axis(format="$~s", tickCount=6))
    y_axis = alt.Axis(format="$~s")
    y_title = "Modeled revenue (USD)"
    low, high = response.historical_range
    historical = alt.Chart(alt.Data(values=[dict(spend=low, end=high)])).mark_rect(
        color="#edf2f7"
    ).encode(x=spend, x2="end:Q")
    band = points.mark_area(color=color, opacity=0.18).encode(
        x=spend, y=alt.Y("lower:Q", title=y_title, axis=y_axis), y2="upper:Q",
    )
    line = points.mark_line(color=color, strokeWidth=2.5).encode(
        x=spend, y=alt.Y("mean:Q", title=y_title, axis=y_axis),
    )
    markers = points.mark_point(color=color, opacity=0, size=65).encode(
        x=spend, y=alt.Y("mean:Q", title=y_title, axis=y_axis),
        tooltip=[
            alt.Tooltip("spend:Q", title="Four-week spend", format="$,.2f"),
            alt.Tooltip("mean:Q", title="Modeled mean", format="$,.2f"),
            alt.Tooltip("lower:Q", title="90% lower", format="$,.2f"),
            alt.Tooltip("upper:Q", title="90% upper", format="$,.2f"),
            alt.Tooltip("channel:N", title="Channel range"),
            alt.Tooltip("joint:N", title="Joint support"),
        ],
    )
    reference = alt.Chart(alt.Data(values=[dict(spend=response.reference_spend)])).mark_rule(
        color="#273449", strokeDash=[5, 3], strokeWidth=2,
    ).encode(x=spend)
    return (historical + band + line + markers + reference).properties(height=260)


def adstock_chart(weights, color):
    points = alt.Chart(alt.Data(values=[
        dict(lag=str(lag), mean=mean, lower=low, upper=high)
        for lag, (mean, low, high) in weights.items()
    ]))
    lag = alt.X("lag:O", title="Weeks after spend", axis=alt.Axis(labelAngle=0))
    weight = alt.Y("mean:Q", title="Exposure weight", scale=alt.Scale(domain=[0, 1]),
                   axis=alt.Axis(format=".0%"))
    bars = points.mark_bar(color=color, size=28).encode(
        x=lag, y=weight,
        tooltip=[alt.Tooltip("lag:O", title="Lag (weeks)"),
                 alt.Tooltip("mean:Q", title="Mean", format=".1%"),
                 alt.Tooltip("lower:Q", title="90% lower", format=".1%"),
                 alt.Tooltip("upper:Q", title="90% upper", format=".1%")],
    )
    intervals = points.mark_rule(color="#273449", strokeWidth=2).encode(
        x=lag, y=alt.Y("lower:Q", axis=alt.Axis(format=".0%"), title="Exposure weight"), y2="upper:Q",
    )
    return (bars + intervals).properties(height=190)


def response_view(run, data):
    with st.container(border=True, key="channel_response"):
        st.subheader("Marginal iROAS and saturation")
        channel_name = st.radio("Paid channel", CHANNEL_LABELS, horizontal=True, key="response_channel")
        index = CHANNEL_LABELS.index(channel_name)
        channel, color = CHANNELS[index], CHANNEL_COLORS[index]
        try:
            planning = active_planning(run, data)
            response = planning.channel_response(channel)
            weights = planning.adstock_weights()[channel]
        except Exception:
            st.warning("Channel response and adstock are unavailable. The fitted response could not be verified.")
            return
        st.caption("The reference is this channel’s spend in the last four observed weeks. The other channel "
                   "stays at its own reference. Each scenario spreads spend evenly across four future weeks.")
        st.text(f"Reference spend · {format_value(response.reference_spend, prefix='$')}")
        marginal = response.marginal_iroas
        st.metric("Marginal iROAS at reference", format_value(marginal[0], suffix="x") if marginal else "Unavailable")
        if marginal is None:
            st.warning("Marginal iROAS has limited historical support. The reference or forward $1 increase "
                       "falls outside the channel’s observed weekly spend range.")
        else:
            _, low, high = marginal
            st.caption(f"Central 90% interval · {format_value(low, suffix='x')} to {format_value(high, suffix='x')}. "
                       "This is the modeled channel revenue from adding $1 to its four-week spend, "
                       "with no offsetting change to the other channel.")
        st.subheader("Saturation response curve")
        low, high = response.historical_range
        st.text(f"Historical weekly range × 4 · {format_value(low, prefix='$')} to {format_value(high, prefix='$')}")
        if any(not p.within_channel_range for p in response.curve):
            st.warning("Spend below the historical range is extrapolation. Use estimates outside that range with caution.")
        if any(p.joint_support != "inside" for p in response.curve):
            st.caption("Some spend pairs fall outside historical joint support or cannot be verified. "
                       "Hover over the curve to inspect support at individual spend levels.")
        st.altair_chart(response_chart(response, color), key="saturation_chart", width="stretch",
                        alt=f"{channel_name} modeled four-week revenue by spend, with reference and historical range")
        st.caption("The dashed line marks reference spend. Shading behind the curve marks the historical range. "
                   "The band around the curve is the central 90% posterior interval. The previous three weeks "
                   "of observed spend can contribute revenue even at zero new spend. The band excludes "
                   "observation noise and effects after week four.")

    with st.container(border=True, key="adstock_weights"):
        st.subheader("Adstock exposure weights")
        st.caption("Lag 0 is the week of spend. Lags 1–3 are the next three weeks. The mean weights sum to 100% before rounding. "
                   "They describe how spend carries forward as exposure. Revenue also depends on saturation.")
        st.altair_chart(adstock_chart(weights, color), key="adstock_chart", width="stretch",
                        alt=f"{channel_name} exposure weights for the week of spend and next three weeks")
        st.table([
            {"Weeks after spend": lag, "Mean exposure weight": format_value(100 * mean, decimals=1, suffix="%"),
             "Central 90% interval": f"{format_value(100 * low, decimals=1, suffix='%')} to "
                                     f"{format_value(100 * high, decimals=1, suffix='%')}"}
            for lag, (mean, low, high) in weights.items()
        ], hide_index=True, alt=f"{channel_name} exposure weight estimates and central 90% intervals")
