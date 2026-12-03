import unittest

import pandas as pd

from src.charts import (
    create_capacity_chart,
    create_monthly_capacity_chart,
    create_monthly_flow_chart,
    create_pipeline_flow_chart,
    create_rolling_capacity_chart,
    create_rolling_flow_chart,
)
from src.data_loader import DATE_COLUMN
from src.metrics import APPREHENSIONS, CBP_CUSTODY, DISCHARGES, HHS_CARE, TRANSFERS, add_derived_metrics, build_monthly_summary


def sample_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            DATE_COLUMN: pd.to_datetime(["2025-01-01", "2025-01-02", "2025-02-01"]),
            APPREHENSIONS: [10, 12, 20],
            CBP_CUSTODY: [25, 20, 15],
            TRANSFERS: [8, 5, 16],
            HHS_CARE: [100, 105, 90],
            DISCHARGES: [4, 7, 12],
        }
    )


class ChartTests(unittest.TestCase):
    def test_all_dashboard_charts_build_expected_series(self) -> None:
        data = add_derived_metrics(sample_data())
        monthly = build_monthly_summary(data)

        self.assertEqual(len(create_pipeline_flow_chart(data).data), 3)
        self.assertEqual(len(create_capacity_chart(data).data), 2)
        self.assertEqual(len(create_rolling_flow_chart(data).data), 3)
        self.assertEqual(len(create_monthly_flow_chart(monthly).data), 3)
        self.assertEqual(len(create_rolling_capacity_chart(data).data), 2)
        self.assertEqual(len(create_monthly_capacity_chart(monthly).data), 2)
