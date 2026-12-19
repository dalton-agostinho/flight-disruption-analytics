"""Data quality checks, written like indicator checks in an M&E system.

Each check has a name, a description, the number of rows that fail and a
status. The report can be saved as CSV or Markdown and reviewed before any
analysis. Data quality is treated as a first result, not a side step.
"""

from __future__ import annotations

import pandas as pd

from .config import QUALITY_TOLERANCE, REQUIRED_COLUMNS


def _row(name: str, description: str, failed: int, total: int) -> dict:
    share = failed / total if total else 0.0
    return {
        "check": name,
        "description": description,
        "failed_rows": int(failed),
        "total_rows": int(total),
        "failed_share": round(share, 6),
        "status": "pass" if share <= QUALITY_TOLERANCE else "FAIL",
    }


def run_checks(df: pd.DataFrame) -> pd.DataFrame:
    """Run all quality checks and return one row per check."""
    missing_columns = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    total = len(df)
    rows = []

    rows.append(
        _row(
            "duplicate_rows",
            "Rows that are exact duplicates of another row",
            int(df.duplicated().sum()),
            total,
        )
    )

    for col in ["FlightDate", "Reporting_Airline", "Origin", "Dest", "CRSDepTime", "Distance"]:
        rows.append(
            _row(
                f"missing_{col}",
                f"Rows with a missing {col}",
                int(df[col].isna().sum()),
                total,
            )
        )

    dates = pd.to_datetime(df["FlightDate"], errors="coerce")
    rows.append(
        _row("invalid_date", "FlightDate cannot be parsed as a date", int(dates.isna().sum()), total)
    )

    hhmm = pd.to_numeric(df["CRSDepTime"], errors="coerce")
    bad_time = (hhmm < 0) | (hhmm > 2400) | ((hhmm % 100) > 59)
    rows.append(
        _row("invalid_dep_time", "Scheduled departure time is not a valid hhmm value", int(bad_time.sum()), total)
    )

    rows.append(
        _row(
            "non_positive_distance",
            "Distance is zero or negative",
            int((pd.to_numeric(df["Distance"], errors="coerce") <= 0).sum()),
            total,
        )
    )

    rows.append(
        _row(
            "same_origin_dest",
            "Origin and destination are the same airport",
            int((df["Origin"] == df["Dest"]).sum()),
            total,
        )
    )

    flown = (df["Cancelled"] == 0) & (df["Diverted"] == 0)
    rows.append(
        _row(
            "flown_without_delay_value",
            "Flights that were flown but have no ArrDelay value",
            int((flown & df["ArrDelay"].isna()).sum()),
            int(flown.sum()),
        )
    )

    mismatch = flown & df["ArrDelay"].notna() & ((df["ArrDelay"] >= 15).astype(int) != df["ArrDel15"])
    rows.append(
        _row(
            "arrdel15_inconsistent",
            "ArrDel15 does not match ArrDelay >= 15 minutes",
            int(mismatch.sum()),
            int(flown.sum()),
        )
    )

    not_flown = ~flown
    rows.append(
        _row(
            "cancelled_with_delay_value",
            "Cancelled or diverted flights that still carry an ArrDelay value",
            int((not_flown & df["ArrDelay"].notna()).sum()),
            int(not_flown.sum()),
        )
    )

    return pd.DataFrame(rows)


def to_markdown(report: pd.DataFrame) -> str:
    """Render the report as a Markdown table."""
    header = "| " + " | ".join(report.columns) + " |"
    sep = "| " + " | ".join("---" for _ in report.columns) + " |"
    lines = [header, sep]
    for _, r in report.iterrows():
        lines.append("| " + " | ".join(str(v) for v in r.tolist()) + " |")
    return "\n".join(lines) + "\n"
