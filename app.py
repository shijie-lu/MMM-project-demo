"""Local merchant-facing onboarding. Model fitting stays in the standalone spike."""

import altair as alt
import streamlit as st

from readiness import LABELS, Readiness, read_csv, validate
from spike import CHANNELS, synthetic_weeks

st.set_page_config(page_title="Marketing Mix Modeling · Analytics", layout="wide")
st.html("""<style>
.st-key-workspace {border-bottom:1px solid #d8e1dc;padding-bottom:1rem}
.st-key-sample_card {background:#f4faf6}
.st-key-navigation button {justify-content:flex-start !important;text-align:left}
.st-key-navigation button[kind="primary"] {background:#e1eee6;color:#18583d;border:1px solid #b9d2c2;}
.st-key-sample_card,.st-key-upload_card {padding:1.35rem}
</style>""")

state = st.session_state
state.setdefault("page", "Data")
state.setdefault("source", None)
state.setdefault("report", None)
state.setdefault("upload_mode", False)


def replace(source=None, report=None, upload=False):
    state.source, state.report, state.upload_mode = source, report, upload
    for key in ("model", "results", "scenarios"):
        state.pop(key, None)


def load_sample():
    replace("Synthetic example", validate(synthetic_weeks()))


def import_upload():
    file = state.upload_file
    if file is None:
        replace(upload=True)
    else:
        replace("Uploaded CSV", read_csv(file.getvalue()), upload=True)


def navigate(page):
    state.page = page


def schema():
    with st.expander("CSV format & sample download"):
        st.markdown("Use a UTF-8 CSV with one row per Monday, at least 52 consecutive weeks, and monetary amounts in USD.")
        st.table({
            "Column": ["date", "revenue", "search_spend", "social_spend", "promo"],
            "Weekly value": ["Monday in YYYY-MM-DD format", "Total store revenue", "Paid search spend", "Paid social spend", "Optional numeric promotion control"],
        })
        st.download_button("Download synthetic sample CSV", synthetic_weeks().to_csv(index=False),
                           "synthetic_weekly.csv", "text/csv", on_click="ignore")


def onboarding():
    st.title("Marketing Mix Modeling")
    st.write("Bring weekly revenue and channel spend together to check your data before modeling.")
    st.subheader("Choose a data source")
    sample, upload = st.columns(2)
    with sample.container(border=True, key="sample_card"):
        st.badge("Synthetic example", color="green")
        st.subheader("Explore a sample store")
        st.write("Review 78 weeks of fictional store revenue, paid search, paid social and promotions.")
        sample_data = synthetic_weeks()
        chart = alt.Chart(sample_data).mark_area(line={"color": "#287651"}, color="#d1e8d9").encode(
            x=alt.X("date:T", axis=None), y=alt.Y("revenue:Q", axis=None),
            tooltip=["date:T", alt.Tooltip("revenue:Q", format="$,.2f")],
        ).properties(height=78, title="Sample weekly revenue · USD")
        st.altair_chart(chart, width="stretch")
        st.button("Load synthetic example", type="primary", on_click=load_sample)
    with upload.container(border=True, key="upload_card"):
        st.badge("CSV import", color="gray")
        st.subheader("Use your store data")
        st.write("Upload weekly totals from one store. Check coverage, missing weeks and spend variation.")
        st.markdown("**Required fields**")
        st.code("date, revenue, search_spend, social_spend", language=None)
        st.button("Upload a CSV", on_click=replace, kwargs={"upload": True})
    schema()


def report_view(report: Readiness):
    if report.blockers:
        st.subheader("Resolve data issues")
        for message in report.blockers:
            st.error(message)
        st.caption("Correct the export and choose the updated CSV above.")
        return
    data = report.data
    start, end = data.date.iloc[0], data.date.iloc[-1]
    st.caption(f"{state.source}  ·  {start:%b %d, %Y} – {end:%b %d, %Y}  ·  Weekly totals in USD")
    metrics = st.columns(4)
    metrics[0].metric("Weeks of history", len(data), border=True)
    for box, col in zip(metrics[1:], ["revenue", *CHANNELS], strict=True):
        box.metric("Total revenue" if col == "revenue" else LABELS[col], f"${data[col].sum():,.2f}", border=True)
    with st.container(border=True):
        st.subheader("Weekly performance")
        series = data.rename(columns=LABELS).melt("date", value_vars=["Revenue", "Search spend", "Social spend"],
                                                  var_name="Series", value_name="USD")
        chart = alt.Chart(series).mark_line().encode(
            x=alt.X("date:T", title=None), y=alt.Y("USD:Q", title="USD", axis=alt.Axis(format="~s")),
            color=alt.Color("Series:N", scale=alt.Scale(domain=["Revenue", "Search spend", "Social spend"],
                                                        range=["#237554", "#416fab", "#ae722b"]),
                            legend=alt.Legend(orient="top", title=None)),
            tooltip=[alt.Tooltip("date:T", title="Week of", format="%b %d, %Y"), "Series:N", alt.Tooltip("USD:Q", format="$,.2f")],
        ).properties(height=215)
        st.altair_chart(chart, width="stretch")
    st.subheader("Data readiness")
    if report.sorted_rows:
        st.info("Rows were sorted by date for this report. Weekly values were preserved.")
    if report.warnings:
        for warning in report.warnings:
            st.warning(warning)
    else:
        st.success("Weekly coverage, amounts and channel variation passed the prototype checks.")
    st.caption("These checks flag common input problems. Estimating causal impact requires additional assumptions and evidence.")
    with st.expander("Preview weekly data"):
        st.dataframe(data, hide_index=True, width="stretch", column_config={"date": st.column_config.DateColumn("date")})
    st.button("View Channel Analysis", on_click=navigate, args=("Channel Analysis",))


with st.sidebar:
    with st.container(key="workspace"):
        st.subheader("Analytics workspace")
        st.caption("Independent merchant prototype")
    st.markdown("**Marketing Mix Modeling**")
    with st.container(key="navigation", gap="xxsmall"):
        for page in ("Data", "Channel Analysis", "Budget Planning"):
            st.button(page, on_click=navigate, args=(page,), width="stretch",
                      type="primary" if state.page == page else "tertiary")
    st.divider()
    st.caption("Active data source")
    st.text(state.source or "No dataset loaded")

st.caption(f"Analytics   /   Marketing Mix Modeling   /   {state.page}")
if state.page != "Data":
    st.title(state.page)
    with st.container(border=True):
        st.badge("Upcoming", color="gray")
        if state.page == "Channel Analysis":
            st.subheader("Channel contribution")
            st.write("A later milestone will fit the model and show estimated channel contribution with uncertainty. Review your weekly data first.")
        else:
            st.subheader("Compare budget scenarios")
            st.write("A later milestone will compare spend allocations after a model has been fitted. Start by checking your weekly spend history.")
        st.button("Return to Data", on_click=navigate, args=("Data",))
elif not state.upload_mode and state.report is None:
    onboarding()
else:
    st.title("Weekly data" if state.report and not state.report.blockers else "Import weekly data")
    st.button("Change data source", on_click=replace)
    if state.upload_mode:
        st.file_uploader("Choose a weekly CSV", type="csv", key="upload_file", on_change=import_upload,
                         help="Upload one store's weekly totals in USD. Files stay in this local session.")
    if state.report is not None:
        report_view(state.report)
    if state.upload_mode:
        schema()
