"""Evidence-based, non-causal observations for the dashboard."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.data_loader import DATE_COLUMN
from src.metrics import CBP_CUSTODY, HHS_CARE


@dataclass(frozen=True)
class Insight:
    """A short dashboard observation tied directly to the selected data."""

    title: str
    detail: str


def build_operational_insights(data: pd.DataFrame) -> list[Insight]:
    """Return descriptive observations without claiming causes or outcomes."""
    if data.empty:
        return []

    peak_cbp = data.loc[data[CBP_CUSTODY].idxmax()]
    peak_hhs = data.loc[data[HHS_CARE].idxmax()]
    attention_days = int(data["Attention flag"].sum())
    latest = data.loc[data[DATE_COLUMN].idxmax()]

    return [
        Insight(
            "Peak CBP custody load",
            f"{int(peak_cbp[CBP_CUSTODY]):,} children on {peak_cbp[DATE_COLUMN]:%d %b %Y} within the selected period.",
        ),
        Insight(
            "Peak HHS care load",
            f"{int(peak_hhs[HHS_CARE]):,} children on {peak_hhs[DATE_COLUMN]:%d %b %Y} within the selected period.",
        ),
        Insight(
            "Days meeting attention rules",
            f"{attention_days:,} reporting day(s) meet at least one selected threshold. Review is recommended; the flags do not identify a cause.",
        ),
        Insight(
            "Latest selected record",
            f"{latest[DATE_COLUMN]:%d %b %Y}: CBP custody {int(latest[CBP_CUSTODY]):,}; HHS care {int(latest[HHS_CARE]):,}.",
        ),
    ]
