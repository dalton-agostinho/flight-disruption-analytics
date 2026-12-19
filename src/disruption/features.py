"""Cleaning, feature creation and a time-based train/test split.

Only information known BEFORE departure is used as a feature: scheduled
time, route, carrier, calendar and distance. Delay cause columns and actual
times are never used, because they would leak the outcome.
"""

from __future__ import annotations

import pandas as pd

from .config import MAX_CATEGORIES, OTHER_LABEL, TARGET


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Keep flown flights with a known outcome and remove duplicates."""
    out = df.drop_duplicates().copy()
    out["FlightDate"] = pd.to_datetime(out["FlightDate"], errors="coerce")
    out = out.dropna(subset=["FlightDate", "CRSDepTime", "Distance"])
    flown = (out["Cancelled"] == 0) & (out["Diverted"] == 0)
    out = out[flown].dropna(subset=[TARGET])
    out[TARGET] = out[TARGET].astype(int)
    return out.reset_index(drop=True)


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add calendar and time features."""
    out = df.copy()
    out["Month"] = out["FlightDate"].dt.month
    out["DayOfWeek"] = out["FlightDate"].dt.day_of_week + 1
    out["DepHour"] = (out["CRSDepTime"].astype(int) // 100).clip(0, 23)
    return out


def time_split(df: pd.DataFrame, test_fraction: float = 0.2) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split by date so that the test set is always later than the training set."""
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1")
    cutoff = df["FlightDate"].quantile(1 - test_fraction)
    train = df[df["FlightDate"] < cutoff]
    test = df[df["FlightDate"] >= cutoff]
    return train.reset_index(drop=True), test.reset_index(drop=True)


def top_categories(train: pd.DataFrame, columns: list[str], limit: int = MAX_CATEGORIES) -> dict[str, list[str]]:
    """Most frequent categories per column, learned from the training data only."""
    return {c: train[c].value_counts().head(limit).index.tolist() for c in columns}


def cap_categories(df: pd.DataFrame, keep: dict[str, list[str]]) -> pd.DataFrame:
    """Replace rare categories by a single label to limit cardinality."""
    out = df.copy()
    for col, values in keep.items():
        out[col] = out[col].where(out[col].isin(values), OTHER_LABEL)
    return out
