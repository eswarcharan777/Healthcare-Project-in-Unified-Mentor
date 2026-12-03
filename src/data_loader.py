"""Load and validate aggregate HHS/CBP operational data."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


DATE_COLUMN = "Date"
METRIC_COLUMNS = [
    "Children apprehended and placed in CBP custody*",
    "Children in CBP custody",
    "Children transferred out of CBP custody",
    "Children in HHS Care",
    "Children discharged from HHS Care",
]


class DataValidationError(ValueError):
    """Raised when the source file cannot support the dashboard."""


@dataclass(frozen=True)
class DataQualityReport:
    """Basic facts about the source-cleaning process."""

    source_rows: int
    blank_rows_removed: int
    valid_rows: int
    duplicate_dates: int
    start_date: pd.Timestamp
    end_date: pd.Timestamp


def load_care_transition_data(csv_path: str | Path) -> tuple[pd.DataFrame, DataQualityReport]:
    """Return sorted, typed daily aggregate data and a validation report.

    The source contains blank rows after the published records. Those rows are
    removed; the original values and metric names are otherwise preserved.
    """
    source = Path(csv_path)
    if not source.exists():
        raise FileNotFoundError(f"Dataset not found: {source}")

    # Keep physical blank lines during loading so the quality report accurately
    # records the trailing blank records present in the supplied source.
    raw = pd.read_csv(source, skip_blank_lines=False)
    missing_columns = [column for column in [DATE_COLUMN, *METRIC_COLUMNS] if column not in raw.columns]
    if missing_columns:
        raise DataValidationError(f"Dataset is missing required columns: {', '.join(missing_columns)}")

    source_rows = len(raw)
    cleaned = raw.dropna(how="all").copy()
    cleaned[DATE_COLUMN] = pd.to_datetime(cleaned[DATE_COLUMN], errors="coerce")
    invalid_dates = int(cleaned[DATE_COLUMN].isna().sum())
    if invalid_dates:
        raise DataValidationError(f"Dataset contains {invalid_dates} non-empty rows with an invalid date.")

    for column in METRIC_COLUMNS:
        # HHS care counts use commas (for example, "2,484") in the source.
        # Normalize separators before coercing every metric to a numeric count.
        normalized = cleaned[column].astype("string").str.replace(",", "", regex=False)
        cleaned[column] = pd.to_numeric(normalized, errors="coerce")
        invalid_values = int(cleaned[column].isna().sum())
        if invalid_values:
            raise DataValidationError(f"Column '{column}' contains {invalid_values} invalid numeric value(s).")
        if (cleaned[column] < 0).any():
            raise DataValidationError(f"Column '{column}' contains negative counts.")

    cleaned = cleaned.sort_values(DATE_COLUMN).reset_index(drop=True)
    report = DataQualityReport(
        source_rows=source_rows,
        blank_rows_removed=source_rows - len(cleaned),
        valid_rows=len(cleaned),
        duplicate_dates=int(cleaned[DATE_COLUMN].duplicated().sum()),
        start_date=cleaned[DATE_COLUMN].min(),
        end_date=cleaned[DATE_COLUMN].max(),
    )
    return cleaned, report
