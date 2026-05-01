
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.features import (
    SET_A,
    SET_B,
    SET_C,
    SUPPLEMENTARY,
    build_customer_features,
    validate_features,
)


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def main() -> None:
    clean = pd.read_parquet(config.DATA_INTERIM / "transactions_clean.parquet")
    universe = pd.read_csv(config.DATA_INTERIM / "customer_universe.csv")
    print(f"clean rows: {len(clean):,}    universe customers: {len(universe):,}")

    valid = clean.loc[clean["is_valid_purchase"]]
    snapshot_date = (valid["invoice_date"].max() + pd.Timedelta(days=1)).normalize()
    print(f"snapshot date: {snapshot_date.date()}")

    features = build_customer_features(clean, snapshot_date)
    print(f"feature matrix shape: {features.shape}")
    print(f"columns: {list(features.columns)}")

    checks = validate_features(features, expected_customer_count=len(universe))
    for k, v in checks.items():
        print(f"  {'PASS' if v else 'FAIL'}  {k}")
    val_df = pd.DataFrame(
        [{"check": k, "pass": bool(v)} for k, v in checks.items()]
    )
    val_df.to_csv(config.OUT_TABLES / "phase4_validation.csv", index=False)
    if not all(checks.values()):
        raise SystemExit("validation FAILED — see phase4_validation.csv")

    set_a = features[["customer_id"] + SET_A].copy()
    set_b = features[["customer_id"] + SET_B].copy()
    set_c = features[["customer_id"] + SET_C].copy()
    supp = features[["customer_id"] + SUPPLEMENTARY].copy()
    for name, df in [("A", set_a), ("B", set_b), ("C", set_c)]:
        print(f"  Set {name}: shape={df.shape}  columns={list(df.columns)}")
    print(f"  Supplementary: shape={supp.shape}  columns={list(supp.columns)}")

    config.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    supp_path = config.DATA_PROCESSED / "features_supplementary.csv"
    set_a.to_csv(config.FEATURES_A, index=False)
    set_b.to_csv(config.FEATURES_B, index=False)
    set_c.to_csv(config.FEATURES_C, index=False)
    supp.to_csv(supp_path, index=False)
    for p in [config.FEATURES_A, config.FEATURES_B, config.FEATURES_C, supp_path]:
        print(f"  wrote {p}")

    for name, df in [("A", set_a), ("B", set_b), ("C", set_c)]:
        print(f"\n--- Set {name} ---")

    num_cols = [c for c in SET_C]
    desc = (
        set_c[num_cols]
        .describe(percentiles=[0.01, 0.25, 0.5, 0.75, 0.99])
        .T
    )
    desc["skew"] = set_c[num_cols].skew().values
    desc["n_nulls"] = set_c[num_cols].isna().sum().values
    desc["n_zeros"] = (set_c[num_cols] == 0).sum().values
    stats_path = config.OUT_TABLES / "phase4_feature_stats.csv"
    desc.round(4).to_csv(stats_path)
    print(f"\nwrote {stats_path}")

    pv = pd.read_csv(config.DATA_INTERIM / "customer_summary_preview.csv")
    pv["customer_id"] = pv["customer_id"].astype("Int64")
    merged = features.merge(
        pv.rename(
            columns={
                "num_orders": "pv_frequency",
                "total_spending": "pv_monetary",
                "unique_products": "pv_unique_products",
                "active_months": "pv_active_months",
                "recency_days": "pv_recency_days",
            }
        )[
            [
                "customer_id",
                "pv_recency_days",
                "pv_frequency",
                "pv_monetary",
                "pv_unique_products",
                "pv_active_months",
            ]
        ],
        on="customer_id",
    )
    pairs = [
        ("recency_days", "pv_recency_days"),
        ("frequency", "pv_frequency"),
        ("monetary", "pv_monetary"),
        ("unique_products", "pv_unique_products"),
        ("active_months", "pv_active_months"),
    ]
    for a, b in pairs:
        diff = (merged[a] - merged[b]).abs().max()
        status = "PASS" if diff < 1e-6 else "FAIL"
        print(f"  {status}  max |{a} - {b}| = {diff}")



if __name__ == "__main__":
    main()
