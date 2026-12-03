"""Care-transition operations dashboard with a Signal & Flow visual layer."""

from pathlib import Path

import streamlit as st

from src.charts import (
    create_backlog_balance_chart,
    create_capacity_chart,
    create_day_type_chart,
    create_monthly_capacity_chart,
    create_monthly_flow_chart,
    create_outcome_trend_chart,
    create_pipeline_flow_chart,
    create_ratio_proxy_chart,
    create_rolling_capacity_chart,
    create_rolling_flow_chart,
)
from src.data_loader import DataValidationError, load_care_transition_data
from src.insights import build_operational_insights
from src.metrics import (
    AttentionThresholds,
    add_attention_flags,
    add_derived_metrics,
    build_day_type_summary,
    build_monthly_summary,
    calculate_default_thresholds,
    calculate_overview_metrics,
    calculate_process_metrics,
    filter_by_date,
    find_low_transfer_streaks,
)


DATASET_PATH = Path("data/HHS_Unaccompanied_Alien_Children_Program.csv")


def apply_signal_flow_style() -> None:
    """Apply the approved Signal & Flow visual system without changing data logic."""
    st.markdown(
        """
        <style>
        @keyframes signal-rise {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes signal-pulse {
            0%, 100% { box-shadow: 0 0 0 0 rgba(79, 124, 255, 0); }
            50% { box-shadow: 0 0 0 7px rgba(79, 124, 255, 0.12); }
        }
        @keyframes signal-shimmer {
            0% { background-position: 200% 0; }
            100% { background-position: -200% 0; }
        }
        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 72% -8%, rgba(79, 124, 255, 0.16), transparent 28rem),
                radial-gradient(circle at 100% 24%, rgba(139, 92, 246, 0.10), transparent 24rem),
                #0B1020;
        }
        [data-testid="stSidebar"] { background: #0D1426; }
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div { animation: signal-rise 360ms ease both; }
        [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > div { animation: signal-rise 420ms ease both; }
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, rgba(27, 40, 70, 0.92), rgba(18, 26, 45, 0.92));
            border: 1px solid #2C3B5E;
            border-top: 2px solid #4F7CFF;
            border-radius: 14px;
            padding: 1rem;
            min-height: 116px;
            transition: transform 160ms ease, border-color 160ms ease, box-shadow 160ms ease;
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-3px);
            border-color: #668CFF;
            box-shadow: 0 14px 30px rgba(0, 0, 0, 0.22);
        }
        [data-testid="stMetricValue"] { letter-spacing: -0.035em; }
        [data-testid="stMetricLabel"] { color: #B8C4E0; font-weight: 600; }
        [data-testid="stButton"] > button, [data-testid="stDownloadButton"] > button {
            transition: transform 140ms ease, box-shadow 140ms ease, background 140ms ease;
        }
        [data-testid="stButton"] > button:hover, [data-testid="stDownloadButton"] > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 8px 20px rgba(79, 124, 255, 0.22);
        }
        [data-testid="stDownloadButton"] > button { animation: signal-pulse 2.8s ease-in-out infinite; }
        [data-testid="stAlert"] { border-radius: 12px; }
        [data-testid="stDataFrame"], [data-testid="stPlotlyChart"] {
            border: 1px solid #26324C;
            border-radius: 14px;
            overflow: hidden;
            background: rgba(18, 26, 45, 0.52);
        }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 0; }
        .signal-kicker {
            color: #9CB6FF;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.13em;
            margin-bottom: 0.35rem;
            text-transform: uppercase;
        }
        .signal-header {
            background: linear-gradient(105deg, rgba(31, 49, 88, 0.72), rgba(18, 26, 45, 0.45));
            border: 1px solid rgba(79, 124, 255, 0.28);
            border-radius: 16px;
            margin: 0.35rem 0 1.2rem;
            padding: 1.15rem 1.25rem;
        }
        .signal-header h1 { color: #F4F7FF; font-size: clamp(1.65rem, 3vw, 2.35rem); letter-spacing: -0.045em; margin: 0; }
        .signal-header p { color: #B8C4E0; margin: 0.35rem 0 0; }
        .filter-chip-row { display: flex; flex-wrap: wrap; gap: 0.45rem; margin: 0 0 1rem; }
        .filter-chip {
            background: rgba(79, 124, 255, 0.12);
            border: 1px solid rgba(112, 143, 255, 0.34);
            border-radius: 999px;
            color: #C9D6FF;
            font-size: 0.78rem;
            padding: 0.34rem 0.62rem;
        }
        .filter-chip b { color: #F4F7FF; }
        .signal-skeleton { display: grid; gap: 0.7rem; grid-template-columns: repeat(3, minmax(0, 1fr)); margin: 0.75rem 0 1.2rem; }
        .signal-skeleton div {
            animation: signal-shimmer 1.45s linear infinite;
            background: linear-gradient(90deg, rgba(36, 50, 83, 0.72) 25%, rgba(65, 86, 137, 0.72) 50%, rgba(36, 50, 83, 0.72) 75%);
            background-size: 200% 100%; border-radius: 14px; height: 7.3rem;
        }
        @media (max-width: 900px) {
            .signal-skeleton { grid-template-columns: 1fr; }
            [data-testid="stMetric"] { min-height: 104px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner="Loading and validating source data...")
def load_dashboard_data(dataset_path: str):
    """Cache the unchanged CSV while filters remain fast and interactive."""
    return load_care_transition_data(dataset_path)


st.set_page_config(page_title="Care Transition Analytics", page_icon=":material/monitoring:", layout="wide")
apply_signal_flow_style()
st.markdown(
    """
    <div class="signal-kicker">Signal &amp; Flow · child-welfare operations</div>
    <div class="signal-header">
        <h1>Care transition efficiency &amp; placement outcome analytics</h1>
        <p>Track aggregate CBP-to-HHS flow, active care load, and reporting periods that deserve operational review.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

loading_placeholder = st.empty()
with loading_placeholder.container():
    st.markdown(
        '<div class="signal-skeleton"><div></div><div></div><div></div></div>',
        unsafe_allow_html=True,
    )

try:
    data, report = load_dashboard_data(str(DATASET_PATH))
except (FileNotFoundError, DataValidationError) as error:
    loading_placeholder.empty()
    st.error(str(error))
    st.stop()

loading_placeholder.empty()

prepared_data = add_derived_metrics(data)
default_thresholds = calculate_default_thresholds(prepared_data)

st.info(
    "This dashboard uses aggregate daily counts. It supports operational monitoring, "
    "not individual wait-time, placement-quality, or causal-delay claims."
    , icon=":material/info:"
)

with st.sidebar:
    st.header("Filter scope", icon=":material/tune:")
    st.caption("Every chart, KPI, flag, and download updates from these controls.")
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
process_metrics = calculate_process_metrics(flagged_data)
day_type_data = build_day_type_summary(flagged_data)
stagnation_periods = find_low_transfer_streaks(flagged_data, thresholds)
attention_events = flagged_data.loc[flagged_data["Attention flag"]].copy()

st.markdown(
    f"""
    <div class="filter-chip-row">
        <span class="filter-chip"><b>Reporting period</b> {selected_dates[0]:%d %b %Y} – {selected_dates[1]:%d %b %Y}</span>
        <span class="filter-chip"><b>CBP review threshold</b> {thresholds.cbp_custody_high:,}</span>
        <span class="filter-chip"><b>HHS review threshold</b> {thresholds.hhs_care_high:,}</span>
        <span class="filter-chip"><b>Low-transfer threshold</b> {thresholds.transfers_low:,}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

quality_columns = st.columns(3)
quality_columns[0].metric("Validated records", f"{report.valid_rows:,}", border=True)
quality_columns[1].metric("Blank trailing rows removed", f"{report.blank_rows_removed:,}", border=True)
quality_columns[2].metric("Duplicate dates", f"{report.duplicate_dates:,}", border=True)

st.header("Selected-period overview", icon=":material/monitoring:")
overview_columns = st.columns(5)
overview_columns[0].metric("Latest CBP custody load", f"{overview.latest_cbp_custody:,}", border=True)
overview_columns[1].metric("Latest HHS care load", f"{overview.latest_hhs_care:,}", border=True)
overview_columns[2].metric("Transfers in period", f"{overview.period_transfers:,}", border=True)
overview_columns[3].metric("Discharges in period", f"{overview.period_discharges:,}", border=True)
overview_columns[4].metric("Avg. daily apprehensions", f"{overview.average_daily_apprehensions:,.1f}", border=True)
st.caption(f"Latest record within selection: {overview.latest_date:%d %b %Y}")

st.header("Required operational proxy metrics", icon=":material/functions:")
st.caption(
    "These company-requested metrics are calculated from aggregate reporting-day counts. "
    "They are descriptive proxies, not verified child-level transfer speed, placement success, or delay severity."
)
process_columns = st.columns(5)
process_columns[0].metric(
    "Transfer coverage ratio", f"{process_metrics.transfer_coverage_ratio:.1%}", border=True,
    help="Total transfers out of CBP divided by total reported CBP custody load for the selected period.",
)
process_columns[1].metric(
    "Discharge coverage ratio", f"{process_metrics.discharge_coverage_ratio:.1%}", border=True,
    help="Total HHS discharges divided by total reported HHS care load for the selected period.",
)
process_columns[2].metric(
    "Pipeline throughput", f"{process_metrics.pipeline_throughput_ratio:.1%}", border=True,
    help="Total HHS discharges divided by total apprehensions. This is an aggregate flow ratio, not a matched-child completion rate.",
)
process_columns[3].metric(
    "HHS load change / day", f"{process_metrics.hhs_load_change_per_reporting_day:+.1f}", border=True,
    help="Change in reported HHS care load from the first to last selected record, divided by reporting-day intervals.",
)
process_columns[4].metric(
    "Discharge output stability", f"{process_metrics.discharge_output_stability_score:.1f}/100", border=True,
    help="A descriptive score derived from daily discharge-volume variability. It is not a sponsor-placement or reunification-success score.",
)

analysis_view = st.segmented_control(
    "Daily analysis view",
    options=["Flow counts", "Ratio proxies"],
    default="Flow counts",
    required=True,
    key="daily_analysis_view",
    help="Switch between reported daily counts and same-day aggregate coverage-ratio proxies.",
)

left, right = st.columns(2)
with left:
    with st.container(border=True):
        if analysis_view == "Ratio proxies":
            st.subheader("Daily flow-coverage proxies")
            st.plotly_chart(
                create_ratio_proxy_chart(filtered_data),
                width="stretch",
                alt="Same-day aggregate transfer and discharge coverage ratios across the selected reporting period.",
            )
            st.caption("Ratios compare reported daily flows with same-day active loads; they do not measure individual transition speed.")
        else:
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

st.header("Pipeline flow analysis", icon=":material/account_tree:")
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

st.header("Backlog and delay review", icon=":material/pending_actions:")
st.caption(
    "The chart compares aggregate monthly inflow and output. A positive inflow-minus-discharge balance is a review signal only; "
    "it does not identify unresolved children or prove a delay."
)
streak_summary = "None"
if not stagnation_periods.empty:
    longest_streak = stagnation_periods.iloc[0]
    streak_summary = f"{int(longest_streak['Consecutive reporting days'])} days"
backlog_columns = st.columns(3)
backlog_columns[0].metric(
    "Selected-period inflow minus output",
    f"{int(monthly_data['net_flow_balance'].sum()):+,}",
    border=True,
    help="Total apprehensions minus total HHS discharges. It is an aggregate balance, not a case backlog count.",
)
backlog_columns[1].metric(
    "Longest low-transfer streak", streak_summary, border=True,
    help="Consecutive reporting days with transfers at or below the visible low-transfer threshold and positive apprehensions.",
)
backlog_columns[2].metric(
    "Streak review threshold", "3 reporting days", border=True,
    help="A descriptive review rule used to surface sustained low-transfer patterns.",
)
left, right = st.columns(2)
with left:
    with st.container(border=True):
        st.subheader("Monthly inflow, output, and balance")
        st.plotly_chart(
            create_backlog_balance_chart(monthly_data),
            width="stretch",
            alt="Monthly apprehensions, HHS discharges, and their aggregate balance for operational review.",
        )
with right:
    with st.container(border=True):
        st.subheader("Sustained low-transfer patterns")
        if stagnation_periods.empty:
            st.success("No low-transfer streak of three consecutive reporting days meets the current rule.", icon=":material/check_circle:")
        else:
            st.dataframe(
                stagnation_periods,
                hide_index=True,
                width="stretch",
                alt="Consecutive low-transfer reporting-day patterns for operational review.",
                column_config={
                    "Start date": st.column_config.DateColumn(format="DD MMM YYYY"),
                    "End date": st.column_config.DateColumn(format="DD MMM YYYY"),
                },
            )
        st.caption("A pattern triggers review; it is not evidence of an individual delay, cause, or adverse outcome.")

st.header("Temporal and outcome-pattern analysis", icon=":material/timeline:")
st.caption(
    "Weekday/weekend and monthly views compare aggregate reported flows. They do not measure matched-child transition time or verified sponsor-placement success."
)
left, right = st.columns(2)
with left:
    with st.container(border=True):
        st.subheader("Weekday versus weekend flow coverage")
        st.plotly_chart(
            create_day_type_chart(day_type_data),
            width="stretch",
            alt="Average transfer and discharge coverage ratios on weekday and weekend reporting days.",
        )
with right:
    with st.container(border=True):
        st.subheader("Monthly discharge-output trend")
        st.plotly_chart(
            create_outcome_trend_chart(monthly_data),
            width="stretch",
            alt="Monthly HHS discharge volumes and month-over-month change over the selected period.",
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
