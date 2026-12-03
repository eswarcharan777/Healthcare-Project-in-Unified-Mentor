# Executive summary

## Purpose

Care Transition Efficiency & Placement Outcome Analytics converts aggregate daily CBP and HHS reporting data into an interactive operational dashboard. It supports transparent review of pipeline flow, active care load, and reporting periods that meet stated review rules. It is a decision-support tool, not an automated decision-maker.

## Who benefits

- Programme operations teams monitoring daily capacity and workload.
- Policy and programme managers reviewing trends across reporting periods.
- Child-welfare leaders prioritising process investigation and resource planning.
- Government stakeholders who need a concise, non-technical operational view.

## What has been delivered

The Streamlit dashboard includes:

- Daily, rolling, and monthly care-pipeline flow views.
- CBP-custody and HHS-care capacity views.
- Transfer coverage, discharge coverage, pipeline throughput, HHS load-change, and discharge-output-stability panels.
- Date-range selection, flow-count/ratio-proxy selection, and adjustable attention thresholds.
- Rule-based high-load and low-transfer flags with visible reasons.
- Monthly inflow/output balance, sustained low-transfer review patterns, weekday/weekend aggregate comparison, and monthly discharge-output analysis.
- Evidence-based observation cards and selected-period CSV download.
- Light, Dark, and System appearance options, while preserving the Signal & Flow dashboard experience.

## Verified dataset profile

- 720 valid reporting records from 12 January 2023 to 21 December 2025.
- 450 blank trailing rows removed in memory only; populated source values are retained.
- No duplicate reporting dates and no negative numeric values.
- 36 monthly summary rows available for trend analysis.

## Key descriptive observations

- Peak observed CBP custody load: 531 children on 4 February 2024.
- Peak observed HHS care load: 11,516 children on 20 December 2023.
- Default attention thresholds: CBP custody load 326, HHS care load 9,762, and transfer count 7.

These are descriptive reporting signals. They do not prove the cause of a high-load or low-flow period and do not identify any individual child’s experience or outcome.

## Responsible use and conclusion

All values are drawn from the supplied dataset; there are no synthetic records or predictive claims. Because the data is aggregate and daily, the dashboard cannot verify individual transfer speed, sponsor-placement success, reunification success, or placement quality. Discharge-based measures are clearly presented as aggregate proxies.

The completed project gives stakeholders a practical, transparent way to review pipeline pressure and movement, investigate unusual periods with programme context, and plan capacity or process improvements responsibly.
