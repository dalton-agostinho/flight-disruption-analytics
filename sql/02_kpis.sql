-- Monthly KPIs by carrier. Definitions match docs/data_dictionary.md.
-- Run: envsubst < sql/02_kpis.sql | bq query --use_legacy_sql=false

CREATE OR REPLACE TABLE `${PROJECT}.${DATASET}.kpi_monthly_by_carrier` AS
SELECT
  DATE_TRUNC(flight_date, MONTH)                                     AS month_start,
  carrier,
  COUNT(*)                                                           AS scheduled_flights,
  COUNTIF(is_cancelled)                                              AS cancelled_flights,
  COUNTIF(NOT is_cancelled AND NOT is_diverted)                      AS flown_flights,
  COUNTIF(NOT is_cancelled AND NOT is_diverted AND arr_del15 = 1)    AS late_flights,
  AVG(IF(NOT is_cancelled AND NOT is_diverted, arr_delay, NULL))     AS avg_arr_delay_min,
  SAFE_DIVIDE(COUNTIF(is_cancelled), COUNT(*))                       AS cancellation_rate,
  1 - SAFE_DIVIDE(
        COUNTIF(NOT is_cancelled AND NOT is_diverted AND arr_del15 = 1),
        COUNTIF(NOT is_cancelled AND NOT is_diverted))               AS on_time_rate
FROM `${PROJECT}.${DATASET}.flights_clean`
GROUP BY month_start, carrier;

CREATE OR REPLACE TABLE `${PROJECT}.${DATASET}.kpi_by_origin_airport` AS
SELECT
  origin,
  COUNT(*)                                                           AS scheduled_flights,
  SAFE_DIVIDE(COUNTIF(is_cancelled), COUNT(*))                       AS cancellation_rate,
  1 - SAFE_DIVIDE(
        COUNTIF(NOT is_cancelled AND NOT is_diverted AND arr_del15 = 1),
        COUNTIF(NOT is_cancelled AND NOT is_diverted))               AS on_time_rate
FROM `${PROJECT}.${DATASET}.flights_clean`
GROUP BY origin;
