"""Column names and settings shared across the package.

Column names follow the BTS "Reporting Carrier On-Time Performance" files.
Check them against the data dictionary published with the download, because
the BTS can add or rename fields over time.
"""

# Columns needed to run the pipeline. Extra columns in the input are ignored.
REQUIRED_COLUMNS = [
    "FlightDate",
    "Reporting_Airline",
    "Origin",
    "Dest",
    "CRSDepTime",
    "Distance",
    "ArrDelay",
    "ArrDel15",
    "Cancelled",
    "Diverted",
]

# Optional columns used for the delay-cause KPIs when present.
CAUSE_COLUMNS = [
    "CarrierDelay",
    "WeatherDelay",
    "NASDelay",
    "SecurityDelay",
    "LateAircraftDelay",
]

# Model settings.
TARGET = "ArrDel15"  # 1 if the flight arrived 15 minutes or more late
CATEGORICAL_FEATURES = ["Reporting_Airline", "Origin", "Dest"]
NUMERIC_FEATURES = ["Month", "DayOfWeek", "DepHour", "Distance"]
MAX_CATEGORIES = 200  # HistGradientBoosting supports up to 255 categories
OTHER_LABEL = "OTHER"
RANDOM_STATE = 42

# Data quality thresholds: share of failed rows tolerated per check.
QUALITY_TOLERANCE = 0.001
