"""Train and evaluate an explainable arrival-delay classifier.

The model predicts whether a flight will arrive 15 minutes or more late,
using only information available before departure. Evaluation uses a time
based split, several metrics and a calibration table. Explainability uses
permutation importance, which needs no extra dependency.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder

from .config import CATEGORICAL_FEATURES, NUMERIC_FEATURES, RANDOM_STATE, TARGET
from .features import cap_categories, top_categories

FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES


def build_pipeline() -> Pipeline:
    """Ordinal-encode categorical columns, pass numeric ones, then boost."""
    encoder = OrdinalEncoder(
        handle_unknown="use_encoded_value",
        unknown_value=np.nan,
        encoded_missing_value=np.nan,
    )
    pre = ColumnTransformer(
        [
            ("cat", encoder, CATEGORICAL_FEATURES),
            ("num", "passthrough", NUMERIC_FEATURES),
        ]
    )
    clf = HistGradientBoostingClassifier(
        categorical_features=list(range(len(CATEGORICAL_FEATURES))),
        max_iter=300,
        learning_rate=0.05,
        min_samples_leaf=50,
        l2_regularization=1.0,
        early_stopping=True,  # stops adding trees when a validation split stops improving
        validation_fraction=0.1,
        n_iter_no_change=15,
        random_state=RANDOM_STATE,
    )
    return Pipeline([("pre", pre), ("clf", clf)])


@dataclass
class TrainedModel:
    pipeline: Pipeline
    keep: dict

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        data = cap_categories(df, self.keep)[FEATURES]
        return self.pipeline.predict_proba(data)[:, 1]


def fit(train: pd.DataFrame) -> TrainedModel:
    """Fit the model on the training data."""
    keep = top_categories(train, CATEGORICAL_FEATURES)
    data = cap_categories(train, keep)
    pipe = build_pipeline()
    pipe.fit(data[FEATURES], train[TARGET])
    return TrainedModel(pipe, keep)


def evaluate(model: TrainedModel, test: pd.DataFrame) -> dict:
    """Return metrics on the test set, including the naive baseline."""
    proba = model.predict_proba(test)
    y = test[TARGET].to_numpy()
    prevalence = float(y.mean())
    return {
        "n_test": int(len(test)),
        "late_arrival_rate": round(prevalence, 4),
        "roc_auc": round(float(roc_auc_score(y, proba)), 4),
        "pr_auc": round(float(average_precision_score(y, proba)), 4),
        "pr_auc_baseline": round(prevalence, 4),  # a model with no skill scores the prevalence
        "brier_score": round(float(brier_score_loss(y, proba)), 4),
        "brier_baseline": round(float(brier_score_loss(y, np.full_like(proba, prevalence))), 4),
    }


def calibration_table(model: TrainedModel, test: pd.DataFrame, bins: int = 10) -> pd.DataFrame:
    """Compare predicted and observed late-arrival rates by probability decile."""
    proba = model.predict_proba(test)
    frame = pd.DataFrame({"predicted": proba, "observed": test[TARGET].to_numpy()})
    frame["bin"] = pd.qcut(frame["predicted"], q=bins, duplicates="drop")
    table = (
        frame.groupby("bin", observed=True)
        .agg(flights=("observed", "size"), mean_predicted=("predicted", "mean"), observed_rate=("observed", "mean"))
        .reset_index(drop=True)
    )
    return table.round(4)


def explain(model: TrainedModel, test: pd.DataFrame, sample: int = 20000, repeats: int = 5) -> pd.DataFrame:
    """Permutation importance on a sample of the test set (drop in ROC AUC)."""
    part = test.sample(min(sample, len(test)), random_state=RANDOM_STATE)
    data = cap_categories(part, model.keep)[FEATURES]
    result = permutation_importance(
        model.pipeline,
        data,
        part[TARGET],
        scoring="roc_auc",
        n_repeats=repeats,
        random_state=RANDOM_STATE,
    )
    table = pd.DataFrame(
        {
            "feature": FEATURES,
            "importance_mean": result.importances_mean,
            "importance_std": result.importances_std,
        }
    ).sort_values("importance_mean", ascending=False)
    return table.round(5).reset_index(drop=True)
