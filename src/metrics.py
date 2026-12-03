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


@dataclass(frozen=True)
class ProcessMetrics:
    """Selected-period, aggregate operational proxy metrics.

    These measures describe same-reporting-day volumes. They are not matched
    child-level transition times, placement outcomes, or causal delay scores.
    """

    transfer_coverage_ratio: float
    discharge_coverage_ratio: float
    pipeline_throughput_ratio: float
    hhs_load_change_per_reporting_day: float
    discharge_output_stability_score: float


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
    prepared["Transfer coverage ratio"] = prepared[TRANSFERS].div(
        prepared[CBP_CUSTODY].where(prepared[CBP_CUSTODY] != 0)
    )
    prepared["Discharge coverage ratio"] = prepared[DISCHARGES].div(
        prepared[HHS_CARE].where(prepared[HHS_CARE] != 0)
    )

    for column in ROLLING_AVERAGE_COLUMNS:
        prepared[f"{column} (7-day average)"] = prepared[column].rolling(window=7, min_periods=1).mean()

    return prepared


def calculate_process_metrics(data: pd.DataFrame) -> ProcessMetrics:
    """Calculate transparent selected-period operational proxy metrics.

    The requested company KPIs are implemented only where aggregate counts can
    support a descriptive proxy. Ratios use totals for the selected period;
    the stability score is a bounded transformation of daily discharge-volume
    variation and is not a sponsor-placement success score.
    """
    if data.empty:
        raise ValueError("No records are available for process metrics.")

    total_cbp_load = float(data[CBP_CUSTODY].sum())
    total_hhs_load = float(data[HHS_CARE].sum())
    total_apprehensions = float(data[APPREHENSIONS].sum())
    total_transfers = float(data[TRANSFERS].sum())
    total_discharges = float(data[DISCHARGES].sum())

    transfer_coverage = total_transfers / total_cbp_load if total_cbp_load else 0.0
    discharge_coverage = total_discharges / total_hhs_load if total_hhs_load else 0.0
    throughput = total_discharges / total_apprehensions if total_apprehensions else 0.0

    reporting_intervals = max(len(data) - 1, 1)
    hhs_load_change = float(data[HHS_CARE].iloc[-1] - data[HHS_CARE].iloc[0]) / reporting_intervals

    average_discharges = float(data[DISCHARGES].mean())
    discharge_variation = float(data[DISCHARGES].std(ddof=0))
    coefficient_of_variation = discharge_variation / average_discharges if average_discharges else 0.0
    stability_score = max(0.0, min(100.0, 100.0 * (1.0 - coefficient_of_variation)))

    return ProcessMetrics(
        transfer_coverage_ratio=transfer_coverage,
        discharge_coverage_ratio=discharge_coverage,
        pipeline_throughput_ratio=throughput,
        hhs_load_change_per_reporting_day=hhs_load_change,
        discharge_output_stability_score=stability_score,
    )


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
    monthly["net_flow_balance"] = monthly["apprehensions"] - monthly["discharges"]
    monthly["discharge_mom_change"] = monthly["discharges"].pct_change()
    return monthly


def build_day_type_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Compare reported aggregate flow coverage on weekdays and weekends."""
    if data.empty:
        return pd.DataFrame()

    summary = data.assign(
        Day_type=data[DATE_COLUMN].dt.dayofweek.map(lambda value: "Weekend" if value >= 5 else "Weekday")
    ).groupby("Day_type", as_index=False).agg(
        reporting_days=(DATE_COLUMN, "count"),
        average_transfer_coverage=("Transfer coverage ratio", "mean"),
        average_discharge_coverage=("Discharge coverage ratio", "mean"),
        average_transfers=(TRANSFERS, "mean"),
        average_discharges=(DISCHARGES, "mean"),
    )
    return summary.set_index("Day_type").reindex(["Weekday", "Weekend"]).reset_index()


def find_low_transfer_streaks(
    data: pd.DataFrame, thresholds: AttentionThresholds, minimum_days: int = 3
) -> pd.DataFrame:
    """Find consecutive reporting-day low-transfer patterns for review.

    A streak requires positive reported apprehensions and transfers at or below
    the user-visible low-transfer threshold. It is a review pattern, not proof
    of a child-level delay or unresolved case backlog.
    """
    if minimum_days < 2:
        raise ValueError("minimum_days must be at least 2.")

    candidates = data.loc[
        (data[APPREHENSIONS] > 0) & (data[TRANSFERS] <= thresholds.transfers_low),
        [DATE_COLUMN, TRANSFERS],
    ].sort_values(DATE_COLUMN).copy()
    if candidates.empty:
        return pd.DataFrame(columns=["Start date", "End date", "Consecutive reporting days", "Maximum transfers"])

    candidates["new_streak"] = candidates[DATE_COLUMN].diff().dt.days.ne(1)
    candidates["streak_id"] = candidates["new_streak"].cumsum()
    streaks = candidates.groupby("streak_id", as_index=False).agg(
        **{
            "Start date": (DATE_COLUMN, "min"),
            "End date": (DATE_COLUMN, "max"),
            "Consecutive reporting days": (DATE_COLUMN, "count"),
            "Maximum transfers": (TRANSFERS, "max"),
        }
    )
    review_streaks = streaks.loc[streaks["Consecutive reporting days"] >= minimum_days].sort_values(
        ["Consecutive reporting days", "End date"], ascending=[False, False]
    ).reset_index(drop=True)
    return review_streaks.drop(columns="streak_id")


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
