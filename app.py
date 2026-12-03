"""Day 1 foundation for the Care Transition Analytics dashboard."""

from pathlib import Path

import streamlit as st

from src.charts import (
    create_capacity_chart,
    create_monthly_capacity_chart,
    create_monthly_flow_chart,
    create_pipeline_flow_chart,
    create_rolling_capacity_chart,
    create_rolling_flow_chart,
)
from src.data_loader import DataValidationError, load_care_transition_data
from src.insights import build_operational_insights
from src.metrics import (
    AttentionThresholds,
    add_attention_flags,
    add_derived_metrics,
    build_monthly_summary,
    calculate_default_thresholds,
    calculate_overview_metrics,
    filter_by_date,
)


DATASET_PATH = Path("data/HHS_Unaccompanied_Alien_Children_Program.csv")


@st.cache_data(show_spinner="Loading and validating source data...")
def load_dashboard_data(dataset_path: str):
    """Cache the unchanged CSV while filters remain fast and interactive."""
    return load_care_transition_data(dataset_path)


st.set_page_config(page_title="Care Transition Analytics", page_icon=":material/analytics:", layout="wide")
st.title("Care Transition Efficiency & Placement Outcome Analytics")
st.caption("Aggregate CBP-to-HHS operational flow and capacity monitoring")

try:
    data, report = load_dashboard_data(str(DATASET_PATH))
except (FileNotFoundError, DataValidationError) as error:
    st.error(str(error))
    st.stop()

prepared_data = add_derived_metrics(data)
default_thresholds = calculate_default_thresholds(prepared_data)

st.info(
    "This dashboard uses aggregate daily counts. It supports operational monitoring, "
    "not individual wait-time, placement-quality, or causal-delay claims."
    , icon=":material/info:"
)

with st.sidebar:
    st.header("Dashboard controls")
    selected_dates = st.date_input(
        "Reporting period",
        value=(report.start_date.date(), report.end_date.date()),
        min_value=report.start_date.date(),
        max_value=report.end_date.date(),
    )
    with st.expander("Attention thresholds", icon=":material/tune:"):
        st.caption("Defaults use full-dataset percentiles. Adjust them to explore, not to make a clinical or legal decision.")
        cbp_threshold = st.number_input(
            "High CBP custody load", min_value=0, max_value=int(prepared_data["Children in CBP custody"].max()),
            value=default_thresholds.cbp_custody_high, step=1,
        )
        hhs_threshold = st.number_input(
            "High HHS care load", min_value=0, max_value=int(prepared_data["Children in HHS Care"].max()),
            value=default_thresholds.hhs_care_high, step=1,
        )
        transfer_threshold = st.number_input(
            "Low transfer count", min_value=0, max_value=int(prepared_data["Children transferred out of CBP custody"].max()),
            value=default_thresholds.transfers_low, step=1,
        )

if not isinstance(selected_dates, tuple) or len(selected_dates) != 2:
    st.warning("Select both a start and end date to view the dashboard.")
    st.stop()

filtered_data = filter_by_date(prepared_data, selected_dates[0], selected_dates[1])
if filtered_data.empty:
    st.warning("No reporting records exist in the selected date range. Choose a range that includes a reporting date.")
    st.stop()

thresholds = AttentionThresholds(
    cbp_custody_high=int(cbp_threshold), hhs_care_high=int(hhs_threshold), transfers_low=int(transfer_threshold)
)
flagged_data = add_attention_flags(filtered_data, thresholds)
overview = calculate_overview_metrics(flagged_data)
monthly_data = build_monthly_summary(flagged_data)
attention_events = flagged_data.loc[flagged_data["Attention flag"]].copy()

quality_columns = st.columns(3)
quality_columns[0].metric("Validated records", f"{report.valid_rows:,}", border=True)
quality_columns[1].metric("Blank trailing rows removed", f"{report.blank_rows_removed:,}", border=True)
quality_columns[2].metric("Duplicate dates", f"{report.duplicate_dates:,}", border=True)

st.subheader("Selected-period overview")
overview_columns = st.columns(5)
overview_columns[0].metric("Latest CBP custody load", f"{overview.latest_cbp_custody:,}", border=True)
overview_columns[1].metric("Latest HHS care load", f"{overview.latest_hhs_care:,}", border=True)
overview_columns[2].metric("Transfers in period", f"{overview.period_transfers:,}", border=True)
overview_columns[3].metric("Discharges in period", f"{overview.period_discharges:,}", border=True)
overview_columns[4].metric("Avg. daily apprehensions", f"{overview.average_daily_apprehensions:,.1f}", border=True)
st.caption(f"Latest record within selection: {overview.latest_date:%d %b %Y}")

left, right = st.columns(2)
with left:
    with st.container(border=True):
        st.subheader("Daily flow")
        st.plotly_chart(
            create_pipeline_flow_chart(filtered_data),
            width="stretch",
            alt="Daily apprehensions, transfers out of CBP custody, and HHS discharges over the selected period.",
        )
with right:
    with st.container(border=True):
        st.subheader("Daily active care load")
        st.plotly_chart(
            create_capacity_chart(filtered_data),
            width="stretch",
            alt="Daily counts of children in CBP custody and HHS care over the selected period.",
        )

st.subheader("Pipeline flow analysis")
st.caption(
    "Use these views to compare aggregate movement through the pipeline. "
    "They do not match individual children across stages or establish reasons for delays."
)
left, right = st.columns(2)
with left:
    with st.container(border=True):
        st.subheader("Seven-day average flow")
        st.plotly_chart(
            create_rolling_flow_chart(filtered_data),
            width="stretch",
            alt="Seven-reporting-day averages for apprehensions, transfers out of CBP custody, and HHS discharges.",
        )
with right:
    with st.container(border=True):
        st.subheader("Monthly flow totals")
        st.plotly_chart(
            create_monthly_flow_chart(monthly_data),
            width="stretch",
            alt="Monthly totals for apprehensions, transfers out of CBP custody, and HHS discharges.",
        )

st.header("Capacity analysis", icon=":material/groups:")
st.caption("Active-load measures are daily aggregate counts. Monthly charts use average reporting-day load, not a total of daily loads.")
left, right = st.columns(2)
with left:
    with st.container(border=True):
        st.subheader("Seven-day average capacity load")
        st.plotly_chart(
            create_rolling_capacity_chart(flagged_data),
            width="stretch",
            alt="Seven-reporting-day averages for children in CBP custody and HHS care.",
        )
with right:
    with st.container(border=True):
        st.subheader("Monthly average capacity load")
        st.plotly_chart(
            create_monthly_capacity_chart(monthly_data),
            width="stretch",
            alt="Monthly average CBP custody and HHS care loads over the selected period.",
        )

st.header("Operational attention", icon=":material/notification_important:")
st.caption(
    "A flag means a reporting day meets one or more visible thresholds. It is a prompt for review, not evidence of a delay, cause, or adverse outcome."
)
attention_columns = st.columns(4)
attention_columns[0].metric("Flagged reporting days", f"{len(attention_events):,}", border=True)
attention_columns[1].metric("CBP high-load threshold", f"{thresholds.cbp_custody_high:,}", border=True)
attention_columns[2].metric("HHS high-load threshold", f"{thresholds.hhs_care_high:,}", border=True)
attention_columns[3].metric("Low-transfer threshold", f"{thresholds.transfers_low:,}", border=True)

if attention_events.empty:
    st.success("No reporting days meet the selected attention thresholds.", icon=":material/check_circle:")
else:
    attention_display = attention_events[
        ["Date", "Children in CBP custody", "Children in HHS Care", "Children transferred out of CBP custody", "Attention reason"]
    ].rename(
        columns={
            "Date": "Reporting date",
            "Children in CBP custody": "CBP custody load",
            "Children in HHS Care": "HHS care load",
            "Children transferred out of CBP custody": "Transfers out of CBP",
        }
    )
    st.dataframe(
        attention_display.sort_values("Reporting date", ascending=False),
        hide_index=True,
        width="stretch",
        alt="Reporting days that meet one or more selected attention thresholds.",
    )

st.header("Evidence-based observations", icon=":material/lightbulb:")
insights = build_operational_insights(flagged_data)
insight_columns = st.columns(2)
for index, insight in enumerate(insights):
    with insight_columns[index % 2]:
        with st.container(border=True):
            st.subheader(insight.title)
            st.write(insight.detail)

download_columns = st.columns([2, 3])
with download_columns[0]:
    st.download_button(
        "Download selected data",
        data=flagged_data.to_csv(index=False).encode("utf-8"),
        file_name="care_transition_selected_period.csv",
        mime="text/csv",
        icon=":material/download:",
        width="stretch",
    )
with download_columns[1]:
    st.caption("The download includes selected source values, derived metrics, and attention flags for transparent review.")

with st.expander("View validated source data"):
    st.dataframe(
        flagged_data,
        hide_index=True,
        width="stretch",
        alt="Validated care-transition data for the selected reporting period.",
    )
