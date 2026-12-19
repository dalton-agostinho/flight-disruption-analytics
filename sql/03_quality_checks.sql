-- Data quality checks in SQL, mirroring src/disruption/quality.py.
-- Run: envsubst < sql/03_quality_checks.sql | bq query --use_legacy_sql=false

WITH base AS (
  SELECT * FROM `${PROJECT}.${DATASET}.flights_clean`
),
flown AS (
  SELECT * FROM base WHERE NOT is_cancelled AND NOT is_diverted
)
SELECT 'missing_crs_dep_time' AS check_name,
       COUNTIF(crs_dep_time IS NULL) AS failed_rows,
       COUNT(*) AS total_rows
FROM base
UNION ALL
SELECT 'invalid_dep_time',
       COUNTIF(crs_dep_time < 0 OR crs_dep_time > 2400 OR MOD(crs_dep_time, 100) > 59),
       COUNT(*)
FROM base
UNION ALL
SELECT 'non_positive_distance', COUNTIF(distance <= 0), COUNT(*) FROM base
UNION ALL
SELECT 'same_origin_dest', COUNTIF(origin = dest), COUNT(*) FROM base
UNION ALL
SELECT 'flown_without_delay_value', COUNTIF(arr_delay IS NULL), COUNT(*) FROM flown
UNION ALL
SELECT 'arrdel15_inconsistent',
       COUNTIF(arr_delay IS NOT NULL AND CAST(arr_delay >= 15 AS INT64) != arr_del15),
       COUNT(*)
FROM flown
ORDER BY check_name;
