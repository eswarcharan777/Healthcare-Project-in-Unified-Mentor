# Methodology and data dictionary

## Scope

The dashboard analyses aggregate daily counts in the CBP-to-HHS care-transition pipeline. It does not analyse individual child records.

## Source fields

| Source field | Dashboard use |
|---|---|
| Date | Reporting date and chart timeline |
| Children apprehended and placed in CBP custody* | Daily incoming-flow indicator |
| Children in CBP custody | Daily CBP active-load indicator |
| Children transferred out of CBP custody | Daily reported transfer-flow indicator |
| Children in HHS Care | Daily HHS active-load indicator |
| Children discharged from HHS Care | Daily reported exit-flow indicator |

## Data preparation

1. Load the supplied CSV without changing populated records.
2. Retain physical blank rows during loading so they can be counted.
3. Remove fully blank rows in memory for analysis.
4. Parse dates and numeric counts, including comma-separated HHS values.
5. Reject missing required columns, invalid dates/numbers, and negative counts.
6. Sort records by reporting date.

## Derived metrics

| Metric | Calculation | Boundary |
|---|---|---|
| HHS care load change | Current HHS load minus prior reporting-day load | Aggregate change only |
| Transfer flow proxy | Transfers out of CBP ÷ same-day apprehensions | Not matched-child transfer efficiency |
| 7-day average | Mean of current and six prior reporting days | Smooths short-term variation |
| Monthly flow totals | Sum of daily flow values | Aggregate reported movement |
| Monthly average load | Mean of daily CBP/HHS loads | Not a sum of daily populations |

## Attention flags

Defaults are calculated from the full dataset: 90th percentile for high CBP/HHS load and 10th percentile for low transfers, provided apprehensions are above zero. Users can adjust these values. A flag only prompts review; it does not prove a bottleneck, delay, cause, risk, or adverse outcome.

## Limitations

The data lacks person-level identifiers, case timelines, facility-level capacity, location, sponsor details, discharge reason, and matched entry/exit records. It cannot measure individual waiting time, verify reunification success, assess placement quality, or make causal claims.
