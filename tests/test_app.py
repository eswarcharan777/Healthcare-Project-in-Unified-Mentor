import unittest
from datetime import date
import os
from pathlib import Path

from streamlit.testing.v1 import AppTest


@unittest.skipUnless(
    os.getenv("RUN_STREAMLIT_APPTEST") == "1",
    "Run this optional headless UI test in a normal local terminal with RUN_STREAMLIT_APPTEST=1.",
)
class DashboardAppTests(unittest.TestCase):
    def test_overview_renders_and_date_filter_updates(self) -> None:
        app_path = Path(__file__).resolve().parent.parent / "app.py"
        app = AppTest.from_file(app_path).run(timeout=15)
        self.assertFalse(app.exception)
        self.assertEqual(app.title[0].value, "Care Transition Efficiency & Placement Outcome Analytics")
        self.assertEqual(len(app.metric), 8)
        self.assertEqual(len(app.plotly_chart), 4)

        app.date_input[0].set_value((date(2025, 12, 15), date(2025, 12, 21))).run(timeout=15)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "720")
