"""Plotly charts for the overview dashboard."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from src.data_loader import DATE_COLUMN
from src.metrics import APPREHENSIONS, CBP_CUSTODY, DISCHARGES, HHS_CARE, TRANSFERS


CHART_TEMPLATE = "plotly_white"


def create_pipeline_flow_chart(data: pd.DataFrame) -> go.Figure:
    """Show daily operational flows, not a matched child-level funnel."""
    chart_data = data.melt(
        id_vars=DATE_COLUMN,
        value_vars=[APPREHENSIONS, TRANSFERS, DISCHARGES],
        var_name="Metric",
        value_name="Children",
    )
    figure = px.line(
        chart_data,
        x=DATE_COLUMN,
        y="Children",
        color="Metric",
        template=CHART_TEMPLATE,
        labels={DATE_COLUMN: "Reporting date"},
        color_discrete_map={
            APPREHENSIONS: "#2563eb",
            TRANSFERS: "#7c3aed",
            DISCHARGES: "#059669",
        },
    )
    figure.update_layout(legend_title_text="", margin=dict(l=10, r=10, t=30, b=10))
    return figure


def create_capacity_chart(data: pd.DataFrame) -> go.Figure:
    """Show active daily CBP and HHS capacity/load counts."""
    chart_data = data.melt(
        id_vars=DATE_COLUMN,
        value_vars=[CBP_CUSTODY, HHS_CARE],
        var_name="Metric",
        value_name="Children",
    )
    figure = px.line(
        chart_data,
        x=DATE_COLUMN,
        y="Children",
        color="Metric",
        template=CHART_TEMPLATE,
        labels={DATE_COLUMN: "Reporting date"},
        color_discrete_map={CBP_CUSTODY: "#ea580c", HHS_CARE: "#0f766e"},
    )
    figure.update_layout(legend_title_text="", margin=dict(l=10, r=10, t=30, b=10))
    return figure


def create_rolling_flow_chart(data: pd.DataFrame) -> go.Figure:
    """Show the smoothed seven-reporting-day operational flow trend."""
    rolling_columns = {
        f"{APPREHENSIONS} (7-day average)": "Apprehensions",
        f"{TRANSFERS} (7-day average)": "Transfers out of CBP",
        f"{DISCHARGES} (7-day average)": "HHS discharges",
    }
    chart_data = data.melt(
        id_vars=DATE_COLUMN,
        value_vars=list(rolling_columns),
        var_name="Metric",
        value_name="Average children",
    )
    chart_data["Metric"] = chart_data["Metric"].map(rolling_columns)
    figure = px.line(
        chart_data,
        x=DATE_COLUMN,
        y="Average children",
        color="Metric",
        template=CHART_TEMPLATE,
        labels={DATE_COLUMN: "Reporting date"},
        color_discrete_map={
            "Apprehensions": "#2563eb",
            "Transfers out of CBP": "#7c3aed",
            "HHS discharges": "#059669",
        },
    )
    figure.update_layout(legend_title_text="", margin=dict(l=10, r=10, t=30, b=10))
    return figure


def create_monthly_flow_chart(monthly_data: pd.DataFrame) -> go.Figure:
    """Compare monthly aggregate flow volumes across the care pipeline."""
    chart_data = monthly_data.melt(
        id_vars="Month",
        value_vars=["apprehensions", "transfers", "discharges"],
        var_name="Metric",
        value_name="Children",
    )
    labels = {
        "apprehensions": "Apprehensions",
        "transfers": "Transfers out of CBP",
        "discharges": "HHS discharges",
    }
    chart_data["Metric"] = chart_data["Metric"].map(labels)
    figure = px.bar(
        chart_data,
        x="Month",
        y="Children",
        color="Metric",
        barmode="group",
        template=CHART_TEMPLATE,
        labels={"Month": "Reporting month"},
        color_discrete_map={
            "Apprehensions": "#2563eb",
            "Transfers out of CBP": "#7c3aed",
            "HHS discharges": "#059669",
        },
    )
    figure.update_layout(legend_title_text="", margin=dict(l=10, r=10, t=30, b=10))
    return figure


def create_rolling_capacity_chart(data: pd.DataFrame) -> go.Figure:
    """Show seven-reporting-day average active loads for capacity review."""
    rolling_columns = {
        f"{CBP_CUSTODY} (7-day average)": "CBP custody load",
        f"{HHS_CARE} (7-day average)": "HHS care load",
    }
    chart_data = data.melt(
        id_vars=DATE_COLUMN,
        value_vars=list(rolling_columns),
        var_name="Metric",
        value_name="Average children",
    )
    chart_data["Metric"] = chart_data["Metric"].map(rolling_columns)
    figure = px.line(
        chart_data,
        x=DATE_COLUMN,
        y="Average children",
        color="Metric",
        template=CHART_TEMPLATE,
        labels={DATE_COLUMN: "Reporting date"},
        color_discrete_map={"CBP custody load": "#ea580c", "HHS care load": "#0f766e"},
    )
    figure.update_layout(legend_title_text="", margin=dict(l=10, r=10, t=30, b=10))
    return figure


def create_monthly_capacity_chart(monthly_data: pd.DataFrame) -> go.Figure:
    """Compare monthly average CBP custody and HHS care loads."""
    chart_data = monthly_data.melt(
        id_vars="Month",
        value_vars=["average_cbp_custody", "average_hhs_care"],
        var_name="Metric",
        value_name="Average children",
    )
    labels = {
        "average_cbp_custody": "Average CBP custody load",
        "average_hhs_care": "Average HHS care load",
    }
    chart_data["Metric"] = chart_data["Metric"].map(labels)
    figure = px.line(
        chart_data,
        x="Month",
        y="Average children",
        color="Metric",
        template=CHART_TEMPLATE,
        labels={"Month": "Reporting month"},
        color_discrete_map={
            "Average CBP custody load": "#ea580c",
            "Average HHS care load": "#0f766e",
        },
    )
    figure.update_layout(legend_title_text="", margin=dict(l=10, r=10, t=30, b=10))
    return figure


def create_ratio_proxy_chart(data: pd.DataFrame) -> go.Figure:
    """Show same-reporting-day aggregate flow-coverage proxies as ratios."""
    chart_data = data.melt(
        id_vars=DATE_COLUMN,
        value_vars=["Transfer coverage ratio", "Discharge coverage ratio"],
        var_name="Metric",
        value_name="Ratio",
    )
    chart_data["Metric"] = chart_data["Metric"].map(
        {
            "Transfer coverage ratio": "Transfers ÷ CBP custody load",
            "Discharge coverage ratio": "Discharges ÷ HHS care load",
        }
    )
    figure = px.line(
        chart_data,
        x=DATE_COLUMN,
        y="Ratio",
        color="Metric",
        template=CHART_TEMPLATE,
        labels={DATE_COLUMN: "Reporting date", "Ratio": "Same-day coverage ratio"},
        color_discrete_map={
            "Transfers ÷ CBP custody load": "#7c3aed",
            "Discharges ÷ HHS care load": "#059669",
        },
    )
    figure.update_yaxes(tickformat=".0%")
    figure.update_layout(legend_title_text="", margin=dict(l=10, r=10, t=30, b=10))
    return figure


def create_backlog_balance_chart(monthly_data: pd.DataFrame) -> go.Figure:
    """Show monthly aggregate inflow, output, and their descriptive balance."""
    figure = go.Figure()
    figure.add_bar(
        x=monthly_data["Month"], y=monthly_data["apprehensions"], name="Apprehensions (inflow)", marker_color="#2563eb"
    )
    figure.add_bar(
        x=monthly_data["Month"], y=monthly_data["discharges"], name="HHS discharges (output)", marker_color="#059669"
    )
    figure.add_scatter(
        x=monthly_data["Month"], y=monthly_data["net_flow_balance"], name="Inflow minus discharges", mode="lines+markers", line=dict(color="#f59e0b", width=3)
    )
    figure.update_layout(
        barmode="group",
        template=CHART_TEMPLATE,
        legend_title_text="",
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title="Reporting month",
        yaxis_title="Children",
    )
    return figure


def create_day_type_chart(day_type_data: pd.DataFrame) -> go.Figure:
    """Compare average reported coverage ratios by weekday and weekend."""
    chart_data = day_type_data.melt(
        id_vars="Day_type",
        value_vars=["average_transfer_coverage", "average_discharge_coverage"],
        var_name="Metric",
        value_name="Ratio",
    )
    chart_data["Metric"] = chart_data["Metric"].map(
        {
            "average_transfer_coverage": "Transfers ÷ CBP custody load",
            "average_discharge_coverage": "Discharges ÷ HHS care load",
        }
    )
    figure = px.bar(
        chart_data,
        x="Day_type",
        y="Ratio",
        color="Metric",
        barmode="group",
        template=CHART_TEMPLATE,
        labels={"Day_type": "Reporting-day type", "Ratio": "Average same-day coverage ratio"},
        color_discrete_map={
            "Transfers ÷ CBP custody load": "#7c3aed",
            "Discharges ÷ HHS care load": "#059669",
        },
    )
    figure.update_yaxes(tickformat=".0%")
    figure.update_layout(legend_title_text="", margin=dict(l=10, r=10, t=30, b=10))
    return figure


def create_outcome_trend_chart(monthly_data: pd.DataFrame) -> go.Figure:
    """Show monthly HHS discharge volumes and their month-over-month change."""
    figure = go.Figure()
    figure.add_bar(
        x=monthly_data["Month"], y=monthly_data["discharges"], name="HHS discharges", marker_color="#059669"
    )
    figure.add_scatter(
        x=monthly_data["Month"],
        y=monthly_data["discharge_mom_change"],
        name="Month-over-month change",
        mode="lines+markers",
        line=dict(color="#7c3aed", width=3),
        yaxis="y2",
    )
    figure.update_layout(
        template=CHART_TEMPLATE,
        legend_title_text="",
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title="Reporting month",
        yaxis=dict(title="HHS discharges"),
        yaxis2=dict(title="Month-over-month change", overlaying="y", side="right", tickformat=".0%"),
    )
    return figure
