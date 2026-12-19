"""Command line interface.

Examples
--------
    disruption sample --rows 20000 --out data/sample_flights.csv
    disruption quality data/sample_flights.csv --out outputs
    disruption kpis data/sample_flights.csv --out outputs
    disruption train data/sample_flights.csv --out outputs
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from . import features, kpis, model, quality
from .config import CAUSE_COLUMNS, REQUIRED_COLUMNS
from .sample_data import make_sample


def _read(path: str) -> pd.DataFrame:
    wanted = set(REQUIRED_COLUMNS + CAUSE_COLUMNS)
    return pd.read_csv(path, usecols=lambda c: c in wanted, low_memory=False)


def cmd_sample(args) -> None:
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    make_sample(args.rows).to_csv(out, index=False)
    print(f"Wrote synthetic sample with {args.rows} rows to {out}")


def cmd_quality(args) -> None:
    df = _read(args.input)
    report = quality.run_checks(df)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    report.to_csv(out / "data_quality_report.csv", index=False)
    (out / "data_quality_report.md").write_text(quality.to_markdown(report), encoding="utf-8")
    print(report.to_string(index=False))


def cmd_kpis(args) -> None:
    df = _read(args.input)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    kpis.monthly_by_carrier(df).to_csv(out / "kpi_monthly_by_carrier.csv", index=False)
    kpis.by_origin_airport(df).to_csv(out / "kpi_by_origin_airport.csv", index=False)
    causes = kpis.delay_causes_by_month(df)
    if not causes.empty:
        causes.to_csv(out / "kpi_delay_causes_by_month.csv", index=False)
    print(f"KPI tables written to {out}")


def cmd_train(args) -> None:
    df = features.add_features(features.clean(_read(args.input)))
    train, test = features.time_split(df, args.test_fraction)
    trained = model.fit(train)
    metrics = model.evaluate(trained, test)
    metrics["n_train"] = int(len(train))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "model_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    model.calibration_table(trained, test).to_csv(out / "calibration_table.csv", index=False)
    model.explain(trained, test).to_csv(out / "feature_importance.csv", index=False)
    print(json.dumps(metrics, indent=2))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="disruption", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("sample", help="write a synthetic sample file")
    p.add_argument("--rows", type=int, default=20000)
    p.add_argument("--out", default="data/sample_flights.csv")
    p.set_defaults(func=cmd_sample)

    for name, func, help_text in [
        ("quality", cmd_quality, "run data quality checks"),
        ("kpis", cmd_kpis, "write KPI tables for the dashboard"),
        ("train", cmd_train, "train and evaluate the delay model"),
    ]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument("input", help="CSV file with BTS-style columns")
        p.add_argument("--out", default="outputs")
        if name == "train":
            p.add_argument("--test-fraction", type=float, default=0.2)
        p.set_defaults(func=func)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
