# Dashboard user guide

## Start the app

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8504
```

Open `http://localhost:8504`.

## Use the dashboard

1. Choose a reporting period in the sidebar.
2. Read the KPI cards for the latest selected record and selected-period flows.
3. Compare reported apprehensions, transfers, and discharges using daily and monthly flow charts.
4. Inspect CBP custody and HHS care load using the capacity charts.
5. Open **Attention thresholds** to inspect or change the flagged-day rules.
6. Treat observations as prompts for review, not causal conclusions.
7. Click **Download selected data** to export the filtered values, metrics, and flags.

## Flag meanings

- **High CBP custody load:** reported CBP count meets/exceeds your threshold.
- **High HHS care load:** reported HHS count meets/exceeds your threshold.
- **Low transfer count:** transfers meet/fall below your selected threshold while apprehensions are above zero.

Flags are not medical alerts, legal determinations, or proof of a delay.

## Troubleshooting

- Use the project virtual-environment command above, not a global Streamlit command.
- If port 8504 is occupied, use another port, such as `--server.port 8505`.
- Run the README test command to check the local setup.
