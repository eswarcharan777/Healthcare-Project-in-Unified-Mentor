from datetime import date
import math
import unittest

import pandas as pd

from src.data_loader import DATE_COLUMN
from src.metrics import (
    APPREHENSIONS,
    CBP_CUSTODY,
    DISCHARGES,
    HHS_CARE,
    TRANSFERS,
    add_derived_metrics,
    add_attention_flags,
    build_monthly_summary,
    calculate_default_thresholds,
    calculate_overview_metrics,
    filter_by_date,
)


def sample_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            DATE_COLUMN: pd.to_datetime(["2025-01-01", "2025-01-02", "2025-02-01"]),
            APPREHENSIONS: [10, 0, 20],
            CBP_CUSTODY: [25, 20, 15],
            TRANSFERS: [8, 5, 16],
            HHS_CARE: [100, 105, 90],
            DISCHARGES: [4, 7, 12],
        }
    )


class MetricTests(unittest.TestCase):
    def test_derived_metrics_keep_zero_denominator_as_missing(self) -> None:
        result = add_derived_metrics(sample_data())

        self.assertTrue(math.isnan(result.loc[0, "HHS care load change"]))
        self.assertTrue(math.isnan(result.loc[1, "Transfer flow proxy"]))
        self.assertAlmostEqual(result.loc[2, "Children in HHS Care (7-day average)"], (100 + 105 + 90) / 3)

    def test_filter_metrics_and_monthly_summary(self) -> None:
        data = add_derived_metrics(sample_data())
        selected = filter_by_date(data, date(2025, 1, 1), date(2025, 1, 31))
        overview = calculate_overview_metrics(selected)
        monthly = build_monthly_summary(data)

        self.assertEqual(len(selected), 2)
        self.assertEqual(overview.latest_cbp_custody, 20)
        self.assertEqual(overview.period_transfers, 13)
        self.assertEqual(monthly.loc[0, "apprehensions"], 10)
        self.assertAlmostEqual(monthly.loc[0, "average_hhs_care"], 102.5)

    def test_attention_flags_are_rule_based_and_explainable(self) -> None:
        data = sample_data()
        thresholds = calculate_default_thresholds(data)
        flagged = add_attention_flags(data, thresholds)

        self.assertEqual(len(flagged), 3)
        self.assertTrue(flagged["Attention flag"].any())
        self.assertTrue((flagged.loc[flagged["Attention flag"], "Attention reason"] != "").all())
