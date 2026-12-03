# Dashboard user guide

## Start the app

```powershell
Set-Location 'C:\Users\ASUS\Documents\ChatGPT\Healthcare Project in Unified Mentor'
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8504
```

Open `http://localhost:8504`.

## Choose the appearance

Use the application menu `⋮ → Settings → Theme` and select **Light**, **Dark**, or **System**. This changes only the presentation; it does not change the dataset, metrics, thresholds, or conclusions.

## Use the dashboard

1. Choose a reporting period in the sidebar.
2. Read the validation cards, latest active-load cards, and selected-period flow cards.
3. Choose **Flow counts** or **Ratio proxies** in the daily analysis selector.
4. Compare reported apprehensions, transfers, and discharges using daily, rolling, and monthly charts.
5. Inspect CBP custody and HHS care loads using capacity charts.
6. Open **Attention thresholds** to inspect or change the transparent high-load and low-transfer review rules.
7. Review the inflow/output balance, sustained low-transfer patterns, weekday/weekend comparison, and discharge-output trend.
8. Read the evidence-based observation cards as review prompts, not causal conclusions.
9. Click **Download selected data** to export the selected source values, derived metrics, and flags.
10. Open **View validated source data** to inspect the underlying selected records.

## Flag meanings

- **High CBP custody load:** reported CBP count meets or exceeds the selected threshold.
- **High HHS care load:** reported HHS count meets or exceeds the selected threshold.
- **Low transfer count:** transfers meet or fall below the selected threshold while apprehensions are above zero.
- **Sustained low-transfer pattern:** three or more consecutive reporting days meet the low-transfer rule.

Flags and patterns are not medical alerts, legal determinations, proof of a bottleneck, or proof of an individual delay.

## Interpretation rules

- Transfer and discharge coverage are aggregate flow-to-load proxies, not verified child-level transition speed or sponsor-placement success.
- Pipeline throughput compares aggregate reporting totals; it does not match the same children across stages.
- The inflow/output balance is a planning signal, not a count of unresolved cases.
- The dataset cannot verify reunification success, placement quality, or causes of delay.

## Troubleshooting

- Use the project virtual-environment command above, not a global Streamlit command.
- If port 8504 is occupied, use another port such as `--server.port 8505`.
- Run `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` to check the local installation.
- If a theme change is not immediately visible, refresh the browser after selecting the appearance in Streamlit Settings.
