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
