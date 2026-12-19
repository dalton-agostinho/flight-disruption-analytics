"""KPI tables for the dashboard.

Definitions (also in docs/data_dictionary.md):
- on_time_rate: share of flown flights that arrived less than 15 minutes late.
- cancellation_rate: cancelled flights divided by all scheduled flights.
- avg_arr_delay_min: mean arrival delay in minutes, flown flights only.
"""

from __future__ import annotations

import pandas as pd

from .config import CAUSE_COLUMNS


def _prepare(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["FlightDate"] = pd.to_datetime(out["FlightDate"], errors="coerce")
    out["YearMonth"] = out["FlightDate"].dt.to_period("M").astype(str)
    out["flown"] = (out["Cancelled"] == 0) & (out["Diverted"] == 0)
    out["late"] = ((out["ArrDel15"] == 1) & out["flown"]).astype(int)
    return out


def _summarise(grouped) -> pd.DataFrame:
    table = grouped.apply(
        lambda g: pd.Series(
            {
                "scheduled_flights": len(g),
                "cancelled_flights": int((g["Cancelled"] == 1).sum()),
                "flown_flights": int(g["flown"].sum()),
                "late_flights": int(g["late"].sum()),
                "avg_arr_delay_min": g.loc[g["flown"], "ArrDelay"].mean(),
            }
        ),
        include_groups=False,
    ).reset_index()
    for col in ["scheduled_flights", "cancelled_flights", "flown_flights", "late_flights"]:
        table[col] = table[col].astype(int)
    table["cancellation_rate"] = table["cancelled_flights"] / table["scheduled_flights"]
    table["on_time_rate"] = 1 - table["late_flights"] / table["flown_flights"].where(table["flown_flights"] > 0)
    return table.round(4)


def monthly_by_carrier(df: pd.DataFrame) -> pd.DataFrame:
    """KPIs per month and carrier."""
    prepared = _prepare(df)
    return _summarise(prepared.groupby(["YearMonth", "Reporting_Airline"]))


def by_origin_airport(df: pd.DataFrame) -> pd.DataFrame:
    """KPIs per origin airport."""
    prepared = _prepare(df)
    return _summarise(prepared.groupby("Origin"))


def delay_causes_by_month(df: pd.DataFrame) -> pd.DataFrame:
    """Share of delay minutes by cause and month, when cause columns exist."""
    present = [c for c in CAUSE_COLUMNS if c in df.columns]
    if not present:
        return pd.DataFrame()
    prepared = _prepare(df)
    minutes = prepared.groupby("YearMonth")[present].sum(min_count=1)
    shares = minutes.div(minutes.sum(axis=1), axis=0)
    return shares.reset_index().round(4)
