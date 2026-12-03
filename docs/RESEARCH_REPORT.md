# Care transition analytics: research report

## Purpose

This report examines aggregate daily operational counts across the CBP-to-HHS care pipeline. Its purpose is to support capacity monitoring and review of reporting periods with unusual load or flow patterns. It is not a clinical analysis and does not make decisions about individual children.

## Dataset and preparation

The supplied CSV contains reporting date, apprehensions placed in CBP custody, children in CBP custody, transfers out of CBP custody, children in HHS care, and HHS discharges. The validation process preserves populated source values, removes only fully blank trailing rows, converts counts to numeric values, rejects invalid or negative values, and reports duplicate dates.

## Exploratory analysis

The dashboard provides:

- Daily, seven-reporting-day, and monthly flow views.
- Daily and monthly active-load views for CBP custody and HHS care.
- Selected-period proxy metrics for transfer coverage, discharge coverage, and throughput.
- Monthly inflow-versus-output balance, visible low-transfer rules, and consecutive low-transfer review patterns.
- Weekday/weekend aggregate flow-coverage comparison and monthly discharge-output trend.

## Metric definitions

| Measure | Formula | Appropriate interpretation |
| --- | --- | --- |
| Transfer coverage ratio | Total transfers out of CBP / total reported CBP custody load | Aggregate reported flow relative to reported CBP load. Not individual transfer speed. |
| Discharge coverage ratio | Total HHS discharges / total reported HHS care load | Aggregate reported output relative to reported HHS load. Not sponsor-placement success. |
| Pipeline throughput | Total HHS discharges / total apprehensions | Aggregate selected-period flow comparison. Not a matched-child completion rate. |
| HHS load change per reporting day | (Last HHS load - first HHS load) / reporting-day intervals | Direction and pace of reported aggregate HHS load change. |
| Discharge output stability | 100 x max(0, 1 - daily discharge coefficient of variation) | Descriptive consistency of reported discharge volume, bounded to 0–100. Not a reunification or placement-quality score. |

## Findings workflow

Use the dashboard’s date range to select a review period, inspect the flow and capacity views, then examine the operational attention table and streak table. A threshold flag or sustained low-transfer pattern is a reason to investigate staffing, reporting, capacity, or case-management context; it does not establish the cause of a delay.

## Recommendations

1. Review high-load and low-transfer reporting periods with programme operations staff.
2. Compare sustained low-transfer patterns with contextual operational records before taking action.
3. Use the monthly inflow/output balance for capacity planning, not for counting unresolved individual cases.
4. Collect linked, privacy-protected child-level stage timestamps only if the programme needs true transfer-time, placement, or reunification outcome measurement.

## Limitations

The data is aggregate and daily. It cannot link an apprehension to a transfer, discharge, sponsor placement, or reunification event. It therefore cannot establish child-level wait times, causal delays, placement quality, or verified reunification success. All metrics in this project are transparent operational descriptions and review prompts.
