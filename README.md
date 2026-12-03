# Care Transition Efficiency & Placement Outcome Analytics

An explainable Streamlit dashboard for aggregate daily CBP-to-HHS care-transition and capacity data.

## Purpose

This is a public-sector child-welfare operations analytics project. It helps programme teams monitor aggregate movement through the CBP → HHS care pipeline, identify periods of higher load or lower reported transfer flow, and decide where operational review may be useful. It is not a clinical system and does not make decisions about individual children.

## Features

- Date-range filtering, KPI cards, daily/rolling/monthly flow charts, and capacity charts.
- Company-required aggregate proxy metrics: transfer coverage, discharge coverage, pipeline throughput, HHS load-change rate, and discharge-output stability.
- Ratio-proxy toggle, monthly inflow-versus-output balance, sustained low-transfer pattern review, weekday/weekend comparison, and month-over-month discharge-output trend.
- Visible adjustable attention thresholds and flagged-day reasons.
- Evidence-based observations and selected-period CSV download.
- Native Streamlit theme, accessibility labels, and test coverage.

## Project structure

```text
├── app.py                         # Streamlit entry point
├── data/                          # Supplied aggregate CSV
├── src/                           # Validation, metrics, charts, insights
├── tests/                         # Automated checks
├── docs/                          # Documentation package
├── requirements.txt               # Python dependencies
└── .streamlit/config.toml         # Application theme
```

## Run locally

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8504
```

Open `http://localhost:8504`. If `.venv` does not exist, install Python 3.11+ and run `py -m venv .venv` first.

## Test locally

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The Streamlit UI test is opt-in because the sandbox cannot reliably complete Streamlit's in-process UI runner:

```powershell
$env:RUN_STREAMLIT_APPTEST = '1'
.\.venv\Scripts\python.exe -m unittest tests.test_app -v
```

## Documentation

- [Project blueprint](PROJECT_BLUEPRINT.md)
- [Executive summary](docs/EXECUTIVE_SUMMARY.md)
- [Research report: EDA, findings workflow, recommendations, and limitations](docs/RESEARCH_REPORT.md)
- [Methodology and data dictionary](docs/METHODOLOGY.md)
- [Dashboard user guide](docs/USER_GUIDE.md)
- [Day 9 validation report](docs/DAY9_VALIDATION_REPORT.md)
- [Screenshot checklist](docs/SCREENSHOT_CHECKLIST.md)

## Limitations

The source is aggregate daily data. It cannot establish individual wait times, causes of delay, placement quality, sponsor outcomes, or verified reunification success. Attention flags are prompts for operational review, not risk scores or causal findings.
