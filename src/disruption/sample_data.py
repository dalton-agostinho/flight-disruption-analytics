"""Generate a small SYNTHETIC dataset with the same columns as the BTS files.

The data is invented. Carrier and airport codes are fictional. The purpose is
to let anyone run and test the pipeline without downloading real data.
Patterns (evening flights are later, summer and winter are worse, some
airports are busier) are built in so that the model has a signal to find.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .config import RANDOM_STATE

CARRIERS = ["XA", "XB", "XC", "XD", "XE"]
AIRPORTS = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG", "HHH", "III", "JJJ"]


def make_sample(n_rows: int = 20000, seed: int = RANDOM_STATE) -> pd.DataFrame:
    """Return a synthetic flight table with n_rows rows."""
    rng = np.random.default_rng(seed)

    dates = pd.to_datetime("2023-01-01") + pd.to_timedelta(
        rng.integers(0, 365, n_rows), unit="D"
    )
    carrier = rng.choice(CARRIERS, n_rows, p=[0.3, 0.25, 0.2, 0.15, 0.1])
    origin = rng.choice(AIRPORTS, n_rows)
    dest = rng.choice(AIRPORTS, n_rows)
    same = origin == dest
    dest = np.where(same, np.roll(dest, 1), dest)
    same = origin == dest
    dest = np.where(same, "KKK", dest)

    dep_hour = rng.choice(np.arange(5, 24), n_rows)
    dep_minute = rng.choice([0, 15, 30, 45], n_rows)
    crs_dep_time = dep_hour * 100 + dep_minute
    distance = rng.integers(150, 2800, n_rows)

    month = dates.month.to_numpy()
    carrier_effect = pd.Series(carrier).map(
        {"XA": 0.0, "XB": 0.3, "XC": -0.2, "XD": 0.5, "XE": 0.1}
    ).to_numpy()
    airport_effect = pd.Series(origin).map(
        {a: 0.08 * i - 0.3 for i, a in enumerate(AIRPORTS)}
    ).to_numpy()
    season_effect = np.where(np.isin(month, [6, 7, 8, 12]), 0.5, 0.0)
    hour_effect = (dep_hour - 5) / 18 * 1.2

    logit = -2.2 + carrier_effect + airport_effect + season_effect + hour_effect
    p_late = 1 / (1 + np.exp(-logit))
    late = rng.random(n_rows) < p_late

    cancelled = rng.random(n_rows) < (0.015 + 0.02 * (season_effect > 0))
    diverted = (~cancelled) & (rng.random(n_rows) < 0.002)

    arr_delay = np.where(
        late,
        15 + rng.exponential(35, n_rows),
        rng.normal(-5, 8, n_rows).clip(max=14),
    ).round()
    arr_delay = arr_delay.astype(float)
    arr_del15 = (arr_delay >= 15).astype(float)

    arr_delay[cancelled | diverted] = np.nan
    arr_del15[cancelled | diverted] = np.nan

    df = pd.DataFrame(
        {
            "FlightDate": dates.strftime("%Y-%m-%d"),
            "Reporting_Airline": carrier,
            "Origin": origin,
            "Dest": dest,
            "CRSDepTime": crs_dep_time,
            "Distance": distance,
            "ArrDelay": arr_delay,
            "ArrDel15": arr_del15,
            "Cancelled": cancelled.astype(float),
            "Diverted": diverted.astype(float),
        }
    )

    # Delay causes, only for flights delayed 15 minutes or more.
    causes = ["CarrierDelay", "WeatherDelay", "NASDelay", "SecurityDelay", "LateAircraftDelay"]
    shares = rng.dirichlet([3, 1, 3, 0.1, 3], n_rows)
    for i, col in enumerate(causes):
        values = (df["ArrDelay"] * shares[:, i]).round()
        df[col] = np.where(df["ArrDel15"] == 1, values, np.nan)

    return df
