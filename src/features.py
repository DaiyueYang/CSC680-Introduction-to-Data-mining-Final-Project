
from __future__ import annotations

import numpy as np
import pandas as pd


SET_A: list[str] = ["recency_days", "frequency", "monetary"]
SET_B: list[str] = SET_A + [
    "avg_order_value",
    "avg_basket_size",
    "unique_products",
    "active_months",
    "tenure_days",
    "avg_interpurchase_days",
]
SET_C: list[str] = SET_B + [
    "cancel_count",
    "cancelled_revenue",
    "return_rate_rows",
    "return_rate_value",
    "is_uk",
]
SUPPLEMENTARY: list[str] = ["net_monetary", "is_single_order"]


def build_customer_features(
    clean: pd.DataFrame, snapshot_date: pd.Timestamp
) -> pd.DataFrame:


    valid = clean.loc[clean["is_valid_purchase"]].copy()
    cancel = clean.loc[clean["is_cancellation"]].copy()


    valid["date"] = valid["invoice_date"].dt.floor("D")
    valid["year_month"] = valid["invoice_date"].dt.to_period("M")


    v = (
        valid.groupby("customer_id", observed=True)
        .agg(
            last_purchase=("invoice_date", "max"),
            first_purchase=("invoice_date", "min"),
            frequency=("invoice", "nunique"),
            monetary=("line_revenue", "sum"),
            total_items=("quantity", "sum"),
            unique_products=("stock_code", "nunique"),
            active_months=("year_month", "nunique"),
            n_unique_dates=("date", "nunique"),
            valid_line_items=("invoice", "size"),
            is_uk=("is_uk", "max"),
        )
        .reset_index()
    )
    v["is_uk"] = v["is_uk"].astype(int)


    v["recency_days"] = (snapshot_date - v["last_purchase"]).dt.days.astype(int)

    v["tenure_days"] = (v["last_purchase"] - v["first_purchase"]).dt.days.astype(int)


    v["avg_order_value"] = v["monetary"] / v["frequency"]
    v["avg_basket_size"] = v["total_items"] / v["frequency"]


    denom = (v["n_unique_dates"] - 1).replace(0, np.nan)
    ipi = v["tenure_days"] / denom
    ipi = ipi.fillna(v["recency_days"].astype(float))
    v["avg_interpurchase_days"] = ipi


    if len(cancel) > 0:
        c = (
            cancel.groupby("customer_id", observed=True)
            .agg(
                cancel_count=("invoice", "size"),
                cancelled_revenue=("line_revenue", lambda s: s.abs().sum()),
            )
            .reset_index()
        )
    else:
        c = pd.DataFrame(
            {
                "customer_id": pd.Series(dtype=v["customer_id"].dtype),
                "cancel_count": pd.Series(dtype="int64"),
                "cancelled_revenue": pd.Series(dtype="float64"),
            }
        )

    features = v.merge(c, on="customer_id", how="left")
    features["cancel_count"] = features["cancel_count"].fillna(0).astype(int)
    features["cancelled_revenue"] = features["cancelled_revenue"].fillna(0.0)


    features["return_rate_rows"] = features["cancel_count"] / (
        features["cancel_count"] + features["valid_line_items"]
    )
    features["return_rate_value"] = features["cancelled_revenue"] / (
        features["cancelled_revenue"] + features["monetary"]
    )


    features["net_monetary"] = features["monetary"] - features["cancelled_revenue"]
    features["is_single_order"] = (features["frequency"] == 1).astype(int)


    ordered = ["customer_id"] + SET_C + SUPPLEMENTARY
    return features[ordered].reset_index(drop=True)


def validate_features(
    features: pd.DataFrame, expected_customer_count: int
) -> dict[str, bool]:

    return {
        "customer_count_matches_universe": len(features) == expected_customer_count,
        "customer_id_unique": bool(features["customer_id"].is_unique),
        "no_nulls": int(features.isna().sum().sum()) == 0,
        "recency_non_negative": bool((features["recency_days"] >= 0).all()),
        "frequency_at_least_one": bool((features["frequency"] >= 1).all()),
        "monetary_strictly_positive": bool((features["monetary"] > 0).all()),
        "tenure_non_negative": bool((features["tenure_days"] >= 0).all()),
        "avg_order_value_positive": bool((features["avg_order_value"] > 0).all()),
        "avg_basket_size_positive": bool((features["avg_basket_size"] > 0).all()),
        "avg_interpurchase_non_negative": bool(
            (features["avg_interpurchase_days"] >= 0).all()
        ),
        "cancel_count_non_negative": bool((features["cancel_count"] >= 0).all()),
        "cancelled_revenue_non_negative": bool(
            (features["cancelled_revenue"] >= 0).all()
        ),
        "return_rate_rows_in_01": bool(
            features["return_rate_rows"].between(0, 1).all()
        ),
        "return_rate_value_in_01": bool(
            features["return_rate_value"].between(0, 1).all()
        ),
        "is_uk_binary": bool(features["is_uk"].isin([0, 1]).all()),
    }
