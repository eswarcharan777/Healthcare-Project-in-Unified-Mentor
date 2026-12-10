# Care Transition Efficiency & Placement Outcome Analytics

An explainable Streamlit dashboard for aggregate daily CBP-to-HHS care-transition and capacity data. This Unified Mentor project is a public-sector child-welfare operations analytics tool, not a clinical system or an individual decision-making system.

## Purpose

The dashboard helps programme teams inspect aggregate flow through the care pipeline:

1. Apprehension and entry into CBP custody.
2. Transfer out of CBP custody into HHS care.
3. Active HHS care, including sheltering, screening, and case management.
4. Discharge from HHS care.

It makes reporting periods with high care load, lower transfer flow, changing discharge output, or aggregate inflow/output imbalance easier to review. It does not recommend actions for individual children.

## Delivered dashboard features

- **Care-pipeline views:** daily, seven-reporting-day, and monthly flow charts for apprehensions, transfers, and HHS discharges.
- **Capacity views:** daily and rolling CBP-custody and HHS-care load charts, plus monthly average capacity charts.
- **Company-required operational proxies:** transfer coverage, discharge coverage, pipeline throughput, HHS load change per reporting day, and discharge-output stability.
- **Bottleneck review:** monthly inflow-versus-output balance, transparent attention flags, flagged-day reasons, and sustained low-transfer pattern detection.
- **Temporal and outcome-pattern analysis:** weekday/weekend aggregate coverage comparison, monthly discharge-output trend, and month-over-month discharge change.
- **Controls:** reporting-period filter, flow-count/ratio-proxy selector, adjustable review thresholds, validated-source table, and selected-period CSV download.
- **Signal & Flow UI:** responsive cards, subtle loading/motion effects, accessibility labels, and native **Light**, **Dark**, and **System** appearance options.

## Data integrity and interpretation

All dashboard values come from the supplied CSV. There is no synthetic data, machine-learning model, forecast, or fake prediction.

The source is aggregate daily data, so the dashboard cannot establish individual transfer time, cause of a delay, placement quality, sponsor-placement success, or verified reunification success. Metrics and attention flags are descriptive operational proxies and prompts for review, not causal findings, risk scores, or automated decisions.

## Verified source profile

| Check | Result |
|---|---:|
| Valid reporting records | 720 |
| Reporting range | 12 Jan 2023 – 21 Dec 2025 |
| Blank trailing rows removed in memory | 450 |
| Duplicate reporting dates | 0 |
| Monthly summary rows | 36 |

## Technology stack

- Python and Pandas for validation, cleaning, transformations, and metrics.
- Streamlit for the interactive web application.
- Plotly for accessible time-series and comparison charts.
- Git and GitHub for version control and portfolio evidence.

## Project structure

```text
├── app.py                         # Streamlit entry point and dashboard layout
├── data/                          # Supplied aggregate source CSV
├── src/                           # Data validation, metrics, charts, insights
├── tests/                         # Automated data, metric, chart, and insight checks
├── docs/                          # Project documentation package
├── deliverables/                  # Word report, PDF report, and presentation
├── screenshots/                   # 13 captured dashboard and Git evidence images
├── requirements.txt               # Pinned dependency ranges
└── .streamlit/config.toml         # Light/Dark/System theme configuration
```

## Run locally

```powershell
Set-Location 'C:\Users\ASUS\Documents\ChatGPT\Healthcare Project in Unified Mentor'
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8504
```

Open `http://localhost:8504`. To change the appearance, use `⋮ → Settings → Theme`, then select **Light**, **Dark**, or **System**.

## Test locally

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Eight data, metric, chart, and insight tests pass. The browser-level Streamlit UI test is opt-in because its in-process runner may not complete reliably in restricted environments:

```powershell
$env:RUN_STREAMLIT_APPTEST = '1'
.\.venv\Scripts\python.exe -m unittest tests.test_app -v
```

## Submission package

- Streamlit dashboard source code and requirements.
- Research report with methodology, findings workflow, recommendations, and limitations.
- Executive summary for government stakeholders.
- Methodology, data dictionary, validation record, user guide, and screenshot checklist.
- Professional Word report, PDF report, and eight-slide presentation.
- Thirteen genuine dashboard screenshots: Light/Dark views, feature sections, full-page captures, and Git-push evidence.

All required screenshots have been captured and committed in [`screenshots/`](screenshots/). Before final portal submission, upload the repository URL, deployed dashboard URL, PPT, PDF, Word report, and screenshots if the portal requests them.

## Documentation

- [Project blueprint](PROJECT_BLUEPRINT.md)
- [Executive summary](docs/EXECUTIVE_SUMMARY.md)
- [Research report](docs/RESEARCH_REPORT.md)
- [Methodology and data dictionary](docs/METHODOLOGY.md)
- [Dashboard user guide](docs/USER_GUIDE.md)
- [Validation report](docs/DAY9_VALIDATION_REPORT.md)
- [Screenshot checklist](docs/SCREENSHOT_CHECKLIST.md)
