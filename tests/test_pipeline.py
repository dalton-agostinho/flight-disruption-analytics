import pandas as pd
import pytest

from disruption import features, kpis, model, quality
from disruption.sample_data import make_sample


@pytest.fixture(scope="module")
def raw():
    return make_sample(6000, seed=1)


def test_sample_has_required_columns(raw):
    assert {"FlightDate", "Reporting_Airline", "ArrDel15", "Cancelled"} <= set(raw.columns)


def test_quality_checks_pass_on_clean_sample(raw):
    report = quality.run_checks(raw)
    assert (report["status"] == "pass").all(), report[report["status"] != "pass"]


def test_quality_detects_inconsistent_arrdel15(raw):
    bad = raw.copy()
    idx = bad.index[(bad["Cancelled"] == 0) & (bad["Diverted"] == 0)][:200]
    bad.loc[idx, "ArrDel15"] = 1 - bad.loc[idx, "ArrDel15"]
    report = quality.run_checks(bad).set_index("check")
    assert report.loc["arrdel15_inconsistent", "status"] == "FAIL"


def test_quality_requires_columns(raw):
    with pytest.raises(ValueError):
        quality.run_checks(raw.drop(columns=["Origin"]))


def test_clean_removes_cancelled_and_diverted(raw):
    clean = features.clean(raw)
    assert len(clean) < len(raw)
    assert clean["ArrDel15"].isin([0, 1]).all()


def test_time_split_is_chronological(raw):
    df = features.add_features(features.clean(raw))
    train, test = features.time_split(df, 0.2)
    assert train["FlightDate"].max() <= test["FlightDate"].min()
    assert 0.15 < len(test) / len(df) < 0.25


def test_features_ranges(raw):
    df = features.add_features(features.clean(raw))
    assert df["Month"].between(1, 12).all()
    assert df["DayOfWeek"].between(1, 7).all()
    assert df["DepHour"].between(0, 23).all()


def test_model_beats_baseline_on_synthetic_signal(raw):
    df = features.add_features(features.clean(raw))
    train, test = features.time_split(df, 0.25)
    trained = model.fit(train)
    metrics = model.evaluate(trained, test)
    assert metrics["roc_auc"] > 0.55
    assert metrics["brier_score"] <= metrics["brier_baseline"] + 0.01
    table = model.calibration_table(trained, test)
    assert {"mean_predicted", "observed_rate"} <= set(table.columns)


def test_kpis_rates_between_zero_and_one(raw):
    monthly = kpis.monthly_by_carrier(raw)
    assert monthly["on_time_rate"].between(0, 1).all()
    assert monthly["cancellation_rate"].between(0, 1).all()
    airports = kpis.by_origin_airport(raw)
    assert (airports["scheduled_flights"] > 0).all()


def test_delay_causes_shares_sum_to_one(raw):
    causes = kpis.delay_causes_by_month(raw)
    cols = [c for c in causes.columns if c != "YearMonth"]
    assert pd.Series(causes[cols].sum(axis=1)).round(2).eq(1.0).all()
