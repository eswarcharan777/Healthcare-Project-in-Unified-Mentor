# Methodology and data dictionary

## Scope and analytical boundary

The dashboard analyses aggregate daily counts in the CBP-to-HHS care-transition pipeline. It is designed for operational monitoring and review, not clinical care, legal determination, or individual child decision-making.

The supplied data does not contain child identifiers, linked stage timestamps, location, facility capacity, sponsor details, placement status, discharge reason, or outcome quality. Therefore, all transfer, discharge, throughput, bottleneck, and stability measures are aggregate descriptive proxies.

## Source fields

| Source field | Dashboard use |
|---|---|
| Date | Reporting date and chart timeline |
| Children apprehended and placed in CBP custody | Daily incoming-flow indicator |
| Children in CBP custody | Daily CBP active-load indicator |
| Children transferred out of CBP custody | Daily reported transfer-flow indicator |
| Children in HHS Care | Daily HHS active-load indicator |
| Children discharged from HHS Care | Daily reported exit-flow indicator |

## Data preparation and validation

1. Load the supplied CSV without changing populated records.
2. Retain physical blank rows during loading so their count can be reported.
3. Remove fully blank rows in memory for analysis only.
4. Parse reporting dates and numeric counts, including comma-separated values.
5. Reject missing required columns, invalid dates/numbers, and negative counts.
6. Sort valid records by reporting date and report duplicate dates.

Current validated profile: 720 reporting records, 450 blank trailing rows removed in memory, no duplicate dates, no negative values, and a reporting range from 12 January 2023 to 21 December 2025.

## Derived metrics and analytical views

| Metric or view | Calculation / method | Responsible interpretation |
|---|---|---|
| Transfer coverage ratio | Total CBP transfers ÷ total reported CBP custody load in the selected period | Aggregate flow relative to active load; not individual transfer speed |
| Discharge coverage ratio | Total HHS discharges ÷ total reported HHS care load | Aggregate output relative to active HHS load; not sponsor-placement success |
| Pipeline throughput | Total HHS discharges ÷ total apprehensions | Aggregate flow comparison; not a matched-child completion rate |
| HHS load change per reporting day | (Last HHS load − first HHS load) ÷ reporting-day intervals | Direction and pace of aggregate HHS load change |
| Discharge-output stability | 100 × max(0, 1 − discharge coefficient of variation) | Descriptive consistency of reported discharge volume; not placement quality |
| Seven-reporting-day average | Mean of the current and six preceding reporting days | Smooths daily reporting noise |
| Monthly flow totals | Sum of daily apprehension, transfer, and discharge counts | Aggregate reported movement |
| Monthly average capacity load | Mean of daily CBP/HHS active-load counts | Not a sum of daily populations |
| Inflow/output balance | Apprehensions − HHS discharges | Review signal; not a count of unresolved individual cases |
| Weekday/weekend comparison | Compare average aggregate coverage ratios by reporting-day type | Pattern exploration; not verified transition speed |

## Attention flags and low-transfer review

Default thresholds are calculated from the full dataset: the 90th percentile for high CBP/HHS loads and the 10th percentile for low transfers, when apprehensions are above zero. Users may adjust each threshold in the sidebar.

A reporting day is flagged only when it meets one or more visible rules. The app displays the reason. The sustained low-transfer view requires three consecutive reporting days at or below the selected transfer threshold with positive apprehensions. Neither a flag nor a streak proves a bottleneck, delay, cause, risk, or adverse outcome.

## Visual and interaction design

The Streamlit application offers a reporting-period filter, a flow-count/ratio-proxy selector, threshold controls, accessible chart descriptions, CSV download, and validated-source-data review. The Signal & Flow interface supports native Light, Dark, and System appearance choices through the Streamlit settings menu.

## Limitations

The data cannot measure individual waiting time, verify reunification or sponsor-placement success, assess placement quality, identify causal delays, or support individual-level interventions. Any such analysis would require privacy-protected, governed child-level case data with linked stage timestamps.
