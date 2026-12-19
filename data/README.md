# Data

No raw data is committed to this repository (see `.gitignore`).

## Option A: synthetic sample (no download)

```bash
disruption sample --rows 20000 --out data/sample_flights.csv
```

The sample is invented. Carrier and airport codes are fictional. It exists only so that the
pipeline and tests can run anywhere.

## Option B: real public data

1. Go to the US Bureau of Transportation Statistics (BTS) TranStats site
   (https://www.transtats.bts.gov/) and open the database
   "Reporting Carrier On-Time Performance (1987-present)".
2. Download one or more months as CSV. Select at least the columns listed in
   `src/disruption/config.py` (`REQUIRED_COLUMNS`). The delay-cause columns are optional.
3. Save the files in this folder and run the commands in the main README.

Check the BTS terms of use and cite the source in any publication.
Column names can change over time, so compare them with the BTS data dictionary.

## Weather (phase 2)

Hourly METAR observations are published openly, for example by the Iowa Environmental Mesonet.
They are not used in version 0.1.
