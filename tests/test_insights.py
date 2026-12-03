import unittest

import pandas as pd

from src.data_loader import DATE_COLUMN
from src.insights import build_operational_insights
from src.metrics import (
    APPREHENSIONS,
    CBP_CUSTODY,
    DISCHARGES,
    HHS_CARE,
    TRANSFERS,
    AttentionThresholds,
    add_attention_flags,
)


class InsightTests(unittest.TestCase):
    def test_insights_describe_selected_aggregate_data(self) -> None:
        data = pd.DataFrame(
            {
                DATE_COLUMN: pd.to_datetime(["2025-01-01", "2025-01-02"]),
                APPREHENSIONS: [10, 12],
                CBP_CUSTODY: [25, 30],
                TRANSFERS: [8, 2],
                HHS_CARE: [100, 110],
                DISCHARGES: [4, 7],
            }
        )
        flagged = add_attention_flags(data, AttentionThresholds(30, 110, 2))
        insights = build_operational_insights(flagged)

        self.assertEqual(len(insights), 4)
        self.assertIn("30", insights[0].detail)
        self.assertIn("110", insights[1].detail)
