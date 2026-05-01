
from __future__ import annotations

import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.features import SET_A, SET_B, SET_C
from src.preprocess import build_pipeline, policy_for


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def sanity_check(X_scaled: np.ndarray, n_rows: int, n_cols: int, label: str) -> None:

    assert X_scaled.shape == (n_rows, n_cols), (
        f"{label}: shape {X_scaled.shape} != ({n_rows}, {n_cols})"
    )
    assert np.issubdtype(X_scaled.dtype, np.floating), f"{label}: non-float dtype"
    assert not np.isnan(X_scaled).any(), f"{label}: NaN in transformed matrix"
    assert not np.isinf(X_scaled).any(), f"{label}: Inf in transformed matrix"
    print(
        f"  {label}  shape={X_scaled.shape}  dtype={X_scaled.dtype}  "
        f"NaN=0  Inf=0  PASS"
    )


def process_one_set(
    set_name: str,
    feature_cols: list[str],
    features_path: Path,
    out_scaled_csv: Path,
    out_pipeline_pkl: Path,
) -> pd.DataFrame:
    df = pd.read_csv(features_path)
    print(f"  input shape: {df.shape}")
    print(f"  input columns: {list(df.columns)}")


    sub = df[feature_cols]
    assert sub.isna().sum().sum() == 0, f"Set {set_name}: NaN in input features"
    assert sub.select_dtypes(include=["number"]).shape[1] == len(feature_cols), (
        f"Set {set_name}: non-numeric column in input"
    )


    pipe = build_pipeline(feature_cols)
    X_scaled = pipe.fit_transform(sub)


    sanity_check(X_scaled, len(df), len(feature_cols), f"Set {set_name}")


    out_names = list(pipe.get_feature_names_out())
    out_df = pd.DataFrame(X_scaled, columns=out_names)[feature_cols]
    out_df.insert(0, "customer_id", df["customer_id"].values)
    out_df.to_csv(out_scaled_csv, index=False)
    joblib.dump(pipe, out_pipeline_pkl)
    print(f"  wrote {out_scaled_csv}")
    print(f"  wrote {out_pipeline_pkl}")


    arr = out_df[feature_cols].to_numpy()
    stats = pd.DataFrame(
        {
            "set": set_name,
            "feature": feature_cols,
            "policy": [policy_for(c) for c in feature_cols],
            "mean_scaled": arr.mean(axis=0).round(6),
            "std_scaled": arr.std(axis=0).round(6),
            "min_scaled": arr.min(axis=0).round(4),
            "max_scaled": arr.max(axis=0).round(4),
        }
    )
    print("\nper-column stats after transform:")
    return stats


def main() -> None:
    config.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    config.OUT_MODELS.mkdir(parents=True, exist_ok=True)
    config.OUT_TABLES.mkdir(parents=True, exist_ok=True)

    jobs = [
        (
            "A",
            SET_A,
            config.FEATURES_A,
            config.DATA_PROCESSED / "features_set_A_scaled.csv",
            config.OUT_MODELS / "preprocess_set_A.pkl",
        ),
        (
            "B",
            SET_B,
            config.FEATURES_B,
            config.DATA_PROCESSED / "features_set_B_scaled.csv",
            config.OUT_MODELS / "preprocess_set_B.pkl",
        ),
        (
            "C",
            SET_C,
            config.FEATURES_C,
            config.DATA_PROCESSED / "features_set_C_scaled.csv",
            config.OUT_MODELS / "preprocess_set_C.pkl",
        ),
    ]

    all_stats = []
    for name, cols, src, out_csv, out_pkl in jobs:
        s = process_one_set(name, cols, src, out_csv, out_pkl)
        all_stats.append(s)


    all_cols = sorted(set(SET_C))
    policy_rows = [
        {
            "feature": c,
            "policy": policy_for(c),
            "in_set_A": c in SET_A,
            "in_set_B": c in SET_B,
            "in_set_C": c in SET_C,
        }
        for c in all_cols
    ]
    policy_df = pd.DataFrame(policy_rows).sort_values("feature").reset_index(drop=True)
    policy_path = config.OUT_TABLES / "phase5_preprocess_policy.csv"
    policy_df.to_csv(policy_path, index=False)
    print(f"\nwrote {policy_path}")


    stats_all = pd.concat(all_stats, ignore_index=True)
    stats_path = config.OUT_TABLES / "phase5_transformed_stats.csv"
    stats_all.to_csv(stats_path, index=False)
    print(f"wrote {stats_path}")


    pipe_loaded = joblib.load(config.OUT_MODELS / "preprocess_set_C.pkl")
    df_c = pd.read_csv(config.FEATURES_C)
    reproduced_full = pipe_loaded.transform(df_c[SET_C])
    reproduced = pd.DataFrame(
        reproduced_full, columns=list(pipe_loaded.get_feature_names_out())
    )[SET_C].to_numpy()
    saved = pd.read_csv(
        config.DATA_PROCESSED / "features_set_C_scaled.csv"
    )[SET_C].to_numpy()
    assert np.allclose(reproduced, saved, atol=1e-8), "round-trip mismatch"
    print("  PASS  reloaded pipeline reproduces saved scaled matrix")



if __name__ == "__main__":
    main()
