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
    AttentionThresholds,
    add_derived_metrics,
    add_attention_flags,
    build_day_type_summary,
    build_monthly_summary,
    calculate_default_thresholds,
    calculate_overview_metrics,
    calculate_process_metrics,
    filter_by_date,
    find_low_transfer_streaks,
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
        self.assertIn("net_flow_balance", monthly.columns)
        self.assertIn("discharge_mom_change", monthly.columns)

    def test_attention_flags_are_rule_based_and_explainable(self) -> None:
        data = sample_data()
        thresholds = calculate_default_thresholds(data)
        flagged = add_attention_flags(data, thresholds)

        self.assertEqual(len(flagged), 3)
        self.assertTrue(flagged["Attention flag"].any())
        self.assertTrue((flagged.loc[flagged["Attention flag"], "Attention reason"] != "").all())

    def test_process_metrics_and_temporal_summary_are_aggregate_and_deterministic(self) -> None:
        data = add_derived_metrics(sample_data())
        metrics = calculate_process_metrics(data)
        day_type = build_day_type_summary(data)

        self.assertAlmostEqual(metrics.transfer_coverage_ratio, 29 / 60)
        self.assertAlmostEqual(metrics.discharge_coverage_ratio, 23 / 295)
        self.assertAlmostEqual(metrics.pipeline_throughput_ratio, 23 / 30)
        self.assertEqual(metrics.hhs_load_change_per_reporting_day, -5.0)
        self.assertGreaterEqual(metrics.discharge_output_stability_score, 0.0)
        self.assertLessEqual(metrics.discharge_output_stability_score, 100.0)
        self.assertEqual(day_type["Day_type"].tolist(), ["Weekday", "Weekend"])

    def test_low_transfer_streaks_require_consecutive_reporting_days(self) -> None:
        data = pd.DataFrame(
            {
                DATE_COLUMN: pd.to_datetime(["2025-01-01", "2025-01-02", "2025-01-03", "2025-01-05"]),
                APPREHENSIONS: [10, 10, 10, 10],
                CBP_CUSTODY: [20, 20, 20, 20],
                TRANSFERS: [2, 2, 2, 2],
                HHS_CARE: [100, 100, 100, 100],
                DISCHARGES: [5, 5, 5, 5],
            }
        )
        streaks = find_low_transfer_streaks(data, AttentionThresholds(100, 100, 2))

        self.assertEqual(len(streaks), 1)
        self.assertEqual(streaks.loc[0, "Consecutive reporting days"], 3)
