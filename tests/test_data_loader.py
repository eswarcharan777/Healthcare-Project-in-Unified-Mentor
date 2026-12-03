from pathlib import Path
import unittest

import pandas as pd

from src.data_loader import METRIC_COLUMNS, load_care_transition_data


class DataLoaderTests(unittest.TestCase):
    def test_loader_removes_blank_rows_and_sorts_dates(self) -> None:
        rows = [
            {"Date": "2025-01-02", **{column: 2 for column in METRIC_COLUMNS}},
            {"Date": "2025-01-01", **{column: 1 for column in METRIC_COLUMNS}},
            {"Date": None, **{column: None for column in METRIC_COLUMNS}},
        ]
        with self.subTest("trailing blank records are removed"):
            csv_path = Path(self._testMethodName + ".csv")
            try:
                pd.DataFrame(rows).to_csv(csv_path, index=False)
                data, report = load_care_transition_data(csv_path)
            finally:
                csv_path.unlink(missing_ok=True)

        self.assertEqual(report.source_rows, 3)
        self.assertEqual(report.blank_rows_removed, 1)
        self.assertEqual(report.valid_rows, 2)
        self.assertEqual(data["Date"].tolist(), sorted(data["Date"].tolist()))
