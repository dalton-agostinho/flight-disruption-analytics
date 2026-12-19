# Dashboard (Power BI)

Status: planned. The `.pbix` file is not included yet. Add screenshots to `dashboard/screenshots/` after the first build.

## Data sources

Import the CSV files created by `disruption kpis` and `disruption train`, or the BigQuery tables from `sql/02_kpis.sql`:

- `kpi_monthly_by_carrier`
- `kpi_by_origin_airport`
- `kpi_delay_causes_by_month`
- `feature_importance`, `calibration_table`, `model_metrics`

## Suggested pages

1. **Overview:** on-time rate, cancellation rate and average delay by month, with a carrier filter.
2. **Airports:** ranking by on-time rate with a minimum number of flights.
3. **Delay causes:** share of delay minutes by cause over time.
4. **Model:** feature importance, calibration chart and the main metrics, with a short note on limitations.

## Example measures (DAX)

```
On-Time Rate = 1 - DIVIDE ( SUM ( kpi[late_flights] ), SUM ( kpi[flown_flights] ) )
Cancellation Rate = DIVIDE ( SUM ( kpi[cancelled_flights] ), SUM ( kpi[scheduled_flights] ) )
```

Use the same definitions as `docs/data_dictionary.md`, and show them in a tooltip or an information page.
