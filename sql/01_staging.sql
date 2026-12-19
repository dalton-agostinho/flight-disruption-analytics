-- Typed, de-duplicated table of all scheduled flights.
-- Run after loading the raw BTS CSV into `${PROJECT}.${DATASET}.flights_raw`.
-- Replace the variables first, for example:
--   envsubst < sql/01_staging.sql | bq query --use_legacy_sql=false
-- Not yet executed against the full BTS data: check column names and types
-- against the BTS data dictionary before the first run.

CREATE OR REPLACE TABLE `${PROJECT}.${DATASET}.flights_clean` AS
SELECT DISTINCT
  CAST(FlightDate AS DATE)                              AS flight_date,
  Reporting_Airline                                     AS carrier,
  Origin                                                AS origin,
  Dest                                                  AS dest,
  CAST(CRSDepTime AS INT64)                             AS crs_dep_time,
  DIV(CAST(CRSDepTime AS INT64), 100)                   AS dep_hour,
  EXTRACT(MONTH FROM CAST(FlightDate AS DATE))          AS month,
  -- BigQuery counts Sunday as 1. This converts to Monday = 1 ... Sunday = 7.
  MOD(EXTRACT(DAYOFWEEK FROM CAST(FlightDate AS DATE)) + 5, 7) + 1 AS day_of_week,
  CAST(Distance AS FLOAT64)                             AS distance,
  CAST(ArrDelay AS FLOAT64)                             AS arr_delay,
  CAST(ArrDel15 AS INT64)                               AS arr_del15,
  CAST(Cancelled AS INT64) = 1                          AS is_cancelled,
  CAST(Diverted AS INT64) = 1                           AS is_diverted,
  CAST(CarrierDelay AS FLOAT64)                         AS carrier_delay,
  CAST(WeatherDelay AS FLOAT64)                         AS weather_delay,
  CAST(NASDelay AS FLOAT64)                             AS nas_delay,
  CAST(SecurityDelay AS FLOAT64)                        AS security_delay,
  CAST(LateAircraftDelay AS FLOAT64)                    AS late_aircraft_delay
FROM `${PROJECT}.${DATASET}.flights_raw`
WHERE FlightDate IS NOT NULL;

-- Flown flights with a known outcome: the population used by the model.
CREATE OR REPLACE VIEW `${PROJECT}.${DATASET}.flights_flown` AS
SELECT *
FROM `${PROJECT}.${DATASET}.flights_clean`
WHERE NOT is_cancelled
  AND NOT is_diverted
  AND arr_del15 IS NOT NULL;
