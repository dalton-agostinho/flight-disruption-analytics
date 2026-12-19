# SQL for BigQuery

The three scripts run in order. They use two variables, `${PROJECT}` and `${DATASET}`,
which `envsubst` replaces before the query is sent to BigQuery.

```bash
export PROJECT=my-gcp-project
export DATASET=flights

# 1. Create the dataset and load the raw BTS file(s) (CSV, with a header row)
bq mk --dataset "$PROJECT:$DATASET"
bq load --autodetect --source_format=CSV --skip_leading_rows=1 \
  "$DATASET.flights_raw" ./data/On_Time_Reporting_Carrier_2023_01.csv

# 2. Run the scripts
envsubst < sql/01_staging.sql        | bq query --use_legacy_sql=false
envsubst < sql/02_kpis.sql           | bq query --use_legacy_sql=false
envsubst < sql/03_quality_checks.sql | bq query --use_legacy_sql=false
```

Notes

- BigQuery has a free tier (sandbox) that is enough for a few months of data. Check the
  current limits before loading a full year.
- The scripts have not been run against the complete BTS files yet. Check column names
  and types against the BTS data dictionary the first time, and fix them here if they differ.
- Never commit project IDs with credentials, service account files or keys.
