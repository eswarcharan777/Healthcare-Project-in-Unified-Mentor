# Care Transition Efficiency & Placement Outcome Analytics

## 1. What this project is

This is a government operations and child-welfare analytics project, not a clinical healthcare system. It studies the daily movement of unaccompanied children through the CBP-to-HHS care pipeline:

1. A child is apprehended and placed in CBP custody.
2. The child remains in CBP custody while transfer is arranged.
3. The child is transferred out of CBP custody into HHS care.
4. HHS provides care, sheltering, medical screening and case management.
5. A child is discharged from HHS care, commonly after an approved placement process.

The goal is to make this pipeline measurable so that teams can see where pressure, delays and possible bottlenecks occur.

## 2. Who it serves

- HHS and partner-program operations teams: monitor care capacity and daily workload.
- Policy and programme managers: identify periods where transfer or discharge flow needs review.
- Child-welfare case-management leaders: use evidence to prioritise process improvements.
- Government stakeholders: receive a concise, non-technical operational summary.

The project does **not** make placement decisions about individual children. The supplied dataset is daily, aggregate-level data with no person-level records.

## 3. Source data

The supplied CSV has 720 populated daily records, dated 12 January 2023 through 21 December 2025. It contains these fields:

| Field | Meaning in the project |
|---|---|
| Date | Reporting day |
| Children apprehended and placed in CBP custody | Daily incoming volume into the pipeline |
| Children in CBP custody | CBP custody load on the reporting day |
| Children transferred out of CBP custody | Daily movement from CBP to the next stage |
| Children in HHS Care | Active HHS care load on the reporting day |
| Children discharged from HHS Care | Daily exits from HHS care |

Important data boundary: the dataset does not contain individual child identifiers, age, location, case status, sponsor type, reason for discharge, or entry/exit timestamps for the same child. Therefore it cannot prove individual wait time, reunification success, placement quality, or causal reasons for a delay.

## 4. Main questions

1. How does daily incoming volume compare with transfers out of CBP custody?
2. When is CBP custody load unusually high or rising?
3. When is HHS care load increasing faster than discharges?
4. Are there sustained periods where transfers or discharges are comparatively low?
5. Do monthly patterns show recurring capacity pressure or volatility?

## 5. KPIs to implement

| KPI | Formula | What it indicates |
|---|---|---|
| Transfer flow ratio | Daily transfers out of CBP / daily apprehensions | A same-day flow proxy; interpret carefully because the numerator and denominator are not matched child cohorts |
| CBP custody load | Children in CBP custody | Current pipeline pressure at CBP |
| HHS care load | Children in HHS Care | Active care capacity pressure |
| HHS discharge flow | Children discharged from HHS Care | Rate of exits from HHS care |
| HHS net-load change | Change in HHS care load from the prior reporting day | Whether active HHS load is expanding or reducing |
| 7-day moving average | Mean of the most recent seven reporting days | Smooths daily noise and highlights sustained movement |
| High-load flag | A transparent, user-selected threshold on CBP or HHS load | Prompts operational review; it is not a clinical risk score |

Do not label the transfer-flow ratio as a verified "transfer efficiency" or label discharge count as a verified "successful reunification" outcome. They are aggregate operational proxies only.

## 6. Product to build

A Streamlit web application with:

- Filters for date range and metric view.
- KPI cards for latest values and selected-period averages.
- A pipeline chart showing apprehensions, transfers and discharges over time.
- A capacity chart for CBP custody and HHS care load.
- Rolling-average and month-over-month trend views.
- A simple bottleneck/attention panel that lists periods meeting stated thresholds.
- A data table and CSV-download option for transparent review.
- A methodology and limitations section inside the app.

## 7. Suggested implementation structure

```text
healthcare-project/
├── app.py                 # Streamlit entry point and page layout
├── data/
│   └── HHS_Unaccompanied_Alien_Children_Program.csv
├── src/
│   ├── data_loader.py     # Load, validate and clean the CSV
│   ├── metrics.py         # KPI and rolling-window calculations
│   ├── charts.py          # Plotly chart functions
│   └── insights.py        # Transparent rule-based observations
├── requirements.txt
└── README.md              # Setup, definitions, data limits and screenshots
```

Implementation flow: raw CSV → date/number cleaning → derived daily and monthly metrics → charts/KPI cards → clearly labeled observations.

## 8. Technology stack

- Python: data preparation and calculations.
- Pandas: CSV loading, validation, grouping and rolling averages.
- Streamlit: interactive web dashboard.
- Plotly: time-series and comparison charts.
- Git and GitHub: version control and portfolio evidence.
- Optional: pytest for metric/data-cleaning tests.

No machine-learning model is necessary for the first version. A clean, explainable operational dashboard is stronger than adding unsupported prediction. Forecasting should be a later extension only after the baseline metrics are validated.

## 9. Build phases

1. **Data audit:** retain populated rows, parse dates, convert counts to numeric values, check duplicates and document blank trailing rows.
2. **Metric layer:** calculate rolling averages, month-level totals/averages, net HHS-load change and transparent flags.
3. **Dashboard:** build the overview, capacity and flow views in Streamlit.
4. **Validation:** reconcile selected charts/KPIs with the raw CSV and test blank-date handling.
5. **Submission:** publish code, screenshots, README, a research/insights report and an executive summary.

## 10. Deliverables

- Streamlit application.
- GitHub repository with source code and pinned dependency versions.
- README with project purpose, setup steps, data dictionary, methodology and limitations.
- Insight report explaining the observed patterns without causal overclaiming.
- Executive summary for stakeholders.
- Screenshots of the working dashboard.

## 11. Honest conclusion for the project

The dashboard converts a raw daily capacity dataset into an evidence-based view of the CBP-to-HHS care pipeline. It helps stakeholders spot periods of high load, reduced throughput and changing discharge flow, so they can investigate where operational attention may be required.

It cannot diagnose why a delay occurred, measure the experience of a specific child, or verify whether a discharge was a successful reunification. Those claims would require confidential, person-level case data and approved safeguarding/governance processes.
