"""Transparent, aggregate-level metrics for care-transition monitoring."""

from __future__ import annotations

from dataclasses import dataclass
import math
from datetime import date

import pandas as pd

from src.data_loader import DATE_COLUMN


APPREHENSIONS = "Children apprehended and placed in CBP custody*"
CBP_CUSTODY = "Children in CBP custody"
TRANSFERS = "Children transferred out of CBP custody"
HHS_CARE = "Children in HHS Care"
DISCHARGES = "Children discharged from HHS Care"

ROLLING_AVERAGE_COLUMNS = [APPREHENSIONS, CBP_CUSTODY, TRANSFERS, HHS_CARE, DISCHARGES]


@dataclass(frozen=True)
class OverviewMetrics:
    """Headline figures for the selected reporting period."""

    latest_date: pd.Timestamp
    latest_cbp_custody: int
    latest_hhs_care: int
    period_transfers: int
    period_discharges: int
    average_daily_apprehensions: float


@dataclass(frozen=True)
class AttentionThresholds:
    """Visible, aggregate-level thresholds used for attention flags."""

    cbp_custody_high: int
    hhs_care_high: int
    transfers_low: int


def add_derived_metrics(data: pd.DataFrame) -> pd.DataFrame:
    """Add clearly labelled, non-causal operational measures.

    Transfer flow is a same-reporting-day proxy only. It does not match a
    transfer to the same child's apprehension and must not be treated as a
    verified individual transfer-time measure.
    """
    prepared = data.sort_values(DATE_COLUMN).copy()
    prepared["HHS care load change"] = prepared[HHS_CARE].diff()
    prepared["Transfer flow proxy"] = prepared[TRANSFERS].div(
        prepared[APPREHENSIONS].where(prepared[APPREHENSIONS] != 0)
    )

    for column in ROLLING_AVERAGE_COLUMNS:
        prepared[f"{column} (7-day average)"] = prepared[column].rolling(window=7, min_periods=1).mean()

    return prepared


def filter_by_date(data: pd.DataFrame, start_date: date, end_date: date) -> pd.DataFrame:
    """Return an inclusive date-filtered copy of the prepared dataset."""
    if start_date > end_date:
        raise ValueError("Start date must be before or equal to end date.")
    mask = data[DATE_COLUMN].between(pd.Timestamp(start_date), pd.Timestamp(end_date))
    return data.loc[mask].copy()


def calculate_overview_metrics(data: pd.DataFrame) -> OverviewMetrics:
    """Calculate selected-period headline measures from non-empty rows."""
    if data.empty:
        raise ValueError("No records are available for the selected date range.")

    latest = data.loc[data[DATE_COLUMN].idxmax()]
    return OverviewMetrics(
        latest_date=latest[DATE_COLUMN],
        latest_cbp_custody=int(latest[CBP_CUSTODY]),
        latest_hhs_care=int(latest[HHS_CARE]),
        period_transfers=int(data[TRANSFERS].sum()),
        period_discharges=int(data[DISCHARGES].sum()),
        average_daily_apprehensions=float(data[APPREHENSIONS].mean()),
    )


def build_monthly_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Create a monthly operational summary without mixing stocks and flows.

    Flows are summed. Capacity/load measures are averaged across reporting days.
    """
    if data.empty:
        return pd.DataFrame()

    monthly = (
        data.assign(Month=data[DATE_COLUMN].dt.to_period("M").dt.to_timestamp())
        .groupby("Month", as_index=False)
        .agg(
            reporting_days=(DATE_COLUMN, "count"),
            apprehensions=(APPREHENSIONS, "sum"),
            transfers=(TRANSFERS, "sum"),
            discharges=(DISCHARGES, "sum"),
            average_cbp_custody=(CBP_CUSTODY, "mean"),
            average_hhs_care=(HHS_CARE, "mean"),
        )
    )
    return monthly


def calculate_default_thresholds(data: pd.DataFrame) -> AttentionThresholds:
    """Set transparent baseline thresholds from the full available dataset.

    High-load thresholds use the 90th percentile. The low-transfer threshold
    uses the 10th percentile. They are starting points for operational review,
    not statutory limits or child-level risk classifications.
    """
    if data.empty:
        raise ValueError("Cannot calculate thresholds from an empty dataset.")

    return AttentionThresholds(
        cbp_custody_high=math.ceil(data[CBP_CUSTODY].quantile(0.90)),
        hhs_care_high=math.ceil(data[HHS_CARE].quantile(0.90)),
        transfers_low=math.floor(data[TRANSFERS].quantile(0.10)),
    )


def add_attention_flags(data: pd.DataFrame, thresholds: AttentionThresholds) -> pd.DataFrame:
    """Flag aggregate reporting days for review using visible rule-based logic."""
    flagged = data.copy()
    flagged["CBP high-load flag"] = flagged[CBP_CUSTODY] >= thresholds.cbp_custody_high
    flagged["HHS high-load flag"] = flagged[HHS_CARE] >= thresholds.hhs_care_high
    flagged["Low-transfer flag"] = (
        (flagged[APPREHENSIONS] > 0) & (flagged[TRANSFERS] <= thresholds.transfers_low)
    )
    flagged["Attention flag"] = flagged[
        ["CBP high-load flag", "HHS high-load flag", "Low-transfer flag"]
    ].any(axis=1)
    flagged["Attention reason"] = flagged.apply(_attention_reason, axis=1)
    return flagged


def _attention_reason(row: pd.Series) -> str:
    """Create a readable reason without implying a causal diagnosis."""
    reasons = []
    if row["CBP high-load flag"]:
        reasons.append("High CBP custody load")
    if row["HHS high-load flag"]:
        reasons.append("High HHS care load")
    if row["Low-transfer flag"]:
        reasons.append("Low transfer count")
    return "; ".join(reasons) if reasons else ""
