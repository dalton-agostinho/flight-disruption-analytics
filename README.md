# Flight Disruption Analytics

Data quality checks, operational KPIs and an explainable model that estimates, before departure,
whether a flight will arrive 15 minutes or more late. Built on public US Bureau of Transportation
Statistics (BTS) data, with SQL for BigQuery, a Python package and a Power BI dashboard design.

> **Status: version 0.1 (scaffold).** The Python pipeline (quality checks, KPIs, model, tests) runs end to end
> on a synthetic sample, and the tests pass. The BigQuery scripts and the dashboard are prepared but not yet run
> on the full BTS data. Real results will be added after the first full run. No result from the synthetic sample
> should be read as a statement about real flights.

## Why this project

Airlines and airports make daily decisions under disruption. Good decisions need three things: trusted data,
clear indicators and models whose limits are understood. This project shows each step:

1. **Data quality first.** A check report in the style of an M&E data quality assessment.
2. **Clear indicators.** On-time rate, cancellation rate, average delay and delay causes, each with a written definition.
3. **Explainable AI.** A gradient boosting model with a time-based test, several metrics, calibration and feature importance.

## Questions

- What share of flights is late or cancelled, by carrier, airport and month?
- Which factors are associated with late arrivals?
- Can late arrival be anticipated before departure, and how well compared with a naive baseline?

## Quick start

```bash
git clone <this repository>
cd flight-disruption-analytics
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

pytest -q                                               # run the tests

disruption sample --rows 20000 --out data/sample_flights.csv
disruption quality data/sample_flights.csv --out outputs
disruption kpis    data/sample_flights.csv --out outputs
disruption train   data/sample_flights.csv --out outputs
```

To use real data, download BTS files as described in [`data/README.md`](data/README.md) and replace the input path.

Outputs written to `outputs/`:

| File | Content |
| --- | --- |
| `data_quality_report.csv` / `.md` | Result of each quality check |
| `kpi_monthly_by_carrier.csv` | KPIs by month and carrier |
| `kpi_by_origin_airport.csv` | KPIs by origin airport |
| `kpi_delay_causes_by_month.csv` | Share of delay minutes by cause |
| `model_metrics.json` | ROC AUC, PR AUC, Brier score and baselines |
| `calibration_table.csv` | Predicted versus observed late rate by decile |
| `feature_importance.csv` | Permutation importance per feature |

## Method in brief

- **Population:** flown flights with a known arrival delay.
- **Target:** `ArrDel15`, equal to 1 when arrival delay is 15 minutes or more.
- **Features:** carrier, origin, destination, month, day of week, scheduled departure hour, distance.
  Only information known before departure is used, to avoid leakage.
- **Validation:** time-based split, with the latest dates held out for testing.
- **Metrics:** ROC AUC, PR AUC, Brier score, each compared with a no-skill baseline, plus a calibration table.
- **Explainability:** permutation importance.

Full details: [`docs/methodology.md`](docs/methodology.md). KPI definitions: [`docs/data_dictionary.md`](docs/data_dictionary.md).

## BigQuery workflow

SQL scripts in [`sql/`](sql/) load, clean and aggregate the data in BigQuery and reproduce the KPIs and quality checks.
See [`sql/README.md`](sql/README.md).

## Dashboard

The Power BI design (pages and measures) is in [`dashboard/README.md`](dashboard/README.md).

## Project structure

```
flight-disruption-analytics/
├── src/disruption/      # package: config, sample_data, quality, features, model, kpis, cli
├── tests/               # unit tests
├── sql/                 # BigQuery scripts
├── data/                # data instructions (raw data is not committed)
├── docs/                # methodology and data dictionary
├── dashboard/           # dashboard design
├── outputs/             # generated files (not committed)
└── .github/workflows/   # continuous integration
```

## Limitations

- Version 0.1 has no weather or aircraft-rotation features, so predictive skill is expected to be modest.
- US domestic data only. Results may not transfer to other regions.
- Permutation importance shows what the model uses, not what causes delays.

## Roadmap

- [ ] Run on a full year of BTS data and publish real metrics
- [ ] Add hourly weather (METAR) features
- [ ] Add a logistic regression baseline
- [ ] Publish the Power BI dashboard and screenshots
- [ ] Add a short analytical brief with the main findings

## Data source and licence

Flight data: US Bureau of Transportation Statistics, public data. Check the BTS terms of use and cite the source.
Code: MIT licence, see [`LICENSE`](LICENSE).

## Author

Dalton Ngando José Agostinho. Data management and M&E specialist, with more than 25 years in public health
information systems, including 17 years at the WHO Country Office in Angola, now applying analytics and AI to aviation.
