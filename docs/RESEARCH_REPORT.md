# Care transition analytics: research report

## 1. Purpose and context

This project reframes the supplied Unaccompanied Alien Children (UAC) reporting dataset as an aggregate care-transition and capacity-monitoring problem. The CBP-to-HHS pipeline includes entry into CBP custody, transfer out of CBP custody, active HHS care, and discharge from HHS care.

The project’s purpose is to help operations and policy stakeholders identify reporting periods that deserve review because of higher load, lower reported transfer flow, changing discharge output, or imbalance between incoming volume and reported exits. It is not a clinical analysis and does not make a decision about an individual child.

## 2. Dataset and validation

The supplied CSV contains daily reporting values for apprehensions placed in CBP custody, children in CBP custody, transfers out of CBP custody, children in HHS care, and discharges from HHS care.

The validation layer preserves populated source values, removes only completely blank trailing rows in memory, parses dates and numeric values, rejects invalid or negative records, sorts reporting dates, and reports duplicates. The validated dataset contains 720 records from 12 January 2023 to 21 December 2025, with 450 blank trailing rows removed and no duplicate reporting dates.

## 3. Analytical methodology

The dashboard combines five complementary views:

1. **Pipeline flow modelling:** daily, seven-reporting-day, and monthly comparisons of apprehensions, CBP transfers, and HHS discharges.
2. **Capacity analysis:** daily and rolling CBP/HHS active-load trends plus monthly average loads.
3. **Transition and output proxies:** transfer coverage, discharge coverage, pipeline throughput, HHS load change, and discharge-output stability.
4. **Bottleneck review:** threshold-based attention flags, visible reasons, monthly inflow/output balance, and sustained low-transfer patterns.
5. **Temporal and outcome-pattern review:** weekday/weekend aggregate coverage comparison, monthly discharge-output trend, and month-over-month discharge change.

## 4. Dashboard findings workflow

1. Select a reporting period.
2. Review the latest active loads and selected-period flow counts.
3. Compare the daily, rolling, and monthly flow charts with capacity views.
4. Use the ratio-proxy view to compare reported flow with same-day active load.
5. Review attention flags, their transparent reasons, and sustained low-transfer patterns.
6. Export the selected data when an operations review requires a reproducible record.

A flag, proxy, balance, or streak is a prompt to investigate programme context such as staffing, reporting, capacity, or case-management workflow. It does not establish the cause of a delay.

## 5. Metric definitions

| Measure | Formula | Appropriate interpretation |
|---|---|---|
| Transfer coverage ratio | Total CBP transfers / total reported CBP custody load | Aggregate reported flow relative to aggregate CBP load; not individual transfer speed |
| Discharge coverage ratio | Total HHS discharges / total reported HHS care load | Aggregate output relative to aggregate HHS load; not sponsor-placement success |
| Pipeline throughput | Total HHS discharges / total apprehensions | Aggregate selected-period flow comparison; not a matched-child completion rate |
| HHS load change per reporting day | (Last HHS load − first HHS load) / reporting-day intervals | Direction and pace of reported aggregate HHS load change |
| Discharge-output stability | 100 × max(0, 1 − daily discharge coefficient of variation) | Descriptive discharge-volume consistency; not reunification or placement-quality success |

## 6. Recommendations

1. Review high-load and low-transfer reporting periods with programme operations staff before deciding on an intervention.
2. Compare sustained low-transfer periods with contextual operational records, rather than interpreting a dashboard flag as a cause.
3. Use the monthly inflow/output balance for capacity planning only, not for counting unresolved individual cases.
4. Use the light/dark appearance option to improve readability in different viewing environments without changing values or calculations.
5. Collect linked, privacy-protected child-level stage timestamps only if the programme needs true transfer-time, sponsor-placement, or reunification-outcome measurement.

## 7. Completed deliverables

The completed package includes the Streamlit dashboard, validated data-processing code, automated tests, research report, executive summary, methodology, user guide, screenshot checklist, professional Word/PDF reports, and an eight-slide presentation.

## 8. Limitations and conclusion

The dataset is aggregate and daily. It cannot link an apprehension to a later transfer, discharge, sponsor placement, or reunification event. It therefore cannot establish child-level waiting time, causal delay, placement quality, or verified sponsor/reunification success.

There are no synthetic records or predictive claims in this project. The completed dashboard provides a transparent, evidence-based operational view that helps stakeholders review aggregate pipeline pressure and movement responsibly.
