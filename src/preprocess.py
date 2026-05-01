
from __future__ import annotations

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler


LOG_WINSOR_SCALE_COLS: frozenset[str] = frozenset(
    {
        "frequency",
        "monetary",
        "avg_order_value",
        "avg_basket_size",
        "unique_products",
        "avg_interpurchase_days",
        "cancel_count",
        "cancelled_revenue",
    }
)

LOG_SCALE_ONLY_COLS: frozenset[str] = frozenset({"active_months"})

PASSTHROUGH_SCALE_COLS: frozenset[str] = frozenset(
    {
        "recency_days",
        "tenure_days",
        "return_rate_rows",
        "return_rate_value",
        "is_uk",
    }
)


class Winsorizer(BaseEstimator, TransformerMixin):


    def __init__(self, lower: float = 0.01, upper: float = 0.99):
        self.lower = lower
        self.upper = upper

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        self.lower_bounds_ = np.quantile(X, self.lower, axis=0)
        self.upper_bounds_ = np.quantile(X, self.upper, axis=0)
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        X = np.asarray(X, dtype=float).copy()
        return np.clip(X, self.lower_bounds_, self.upper_bounds_)

    def get_feature_names_out(self, input_features=None):
        if input_features is None:
            return np.asarray([f"x{i}" for i in range(self.n_features_in_)])
        return np.asarray(input_features)


def build_pipeline(feature_cols: list[str]) -> ColumnTransformer:

    log_winsor = [c for c in feature_cols if c in LOG_WINSOR_SCALE_COLS]
    log_only = [c for c in feature_cols if c in LOG_SCALE_ONLY_COLS]
    passthrough = [c for c in feature_cols if c in PASSTHROUGH_SCALE_COLS]

    covered = set(log_winsor) | set(log_only) | set(passthrough)
    missing = [c for c in feature_cols if c not in covered]
    if missing:
        raise ValueError(f"No preprocessing policy for columns: {missing}")

    transformers = []
    if log_winsor:
        transformers.append(
            (
                "log_winsor_scale",
                Pipeline(
                    steps=[
                        ("log1p", FunctionTransformer(np.log1p, validate=True, feature_names_out="one-to-one")),
                        ("winsor", Winsorizer(0.01, 0.99)),
                        ("scaler", StandardScaler()),
                    ]
                ),
                log_winsor,
            )
        )
    if log_only:
        transformers.append(
            (
                "log_scale",
                Pipeline(
                    steps=[
                        ("log1p", FunctionTransformer(np.log1p, validate=True, feature_names_out="one-to-one")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                log_only,
            )
        )
    if passthrough:
        transformers.append(("passthrough_scale", StandardScaler(), passthrough))


    return ColumnTransformer(
        transformers,
        remainder="drop",
        verbose_feature_names_out=False,
    )


def policy_for(col: str) -> str:

    if col in LOG_WINSOR_SCALE_COLS:
        return "log1p + winsor(1,99) + scale"
    if col in LOG_SCALE_ONLY_COLS:
        return "log1p + scale"
    if col in PASSTHROUGH_SCALE_COLS:
        return "scale only"
    return "UNKNOWN"
