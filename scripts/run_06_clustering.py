
from __future__ import annotations

import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.clustering import (
    build_ward_linkage,
    cut_ward_labels,
    evaluate_internal,
    fit_gmm,
    fit_kmeans,
)
from src.features import SET_A, SET_B, SET_C


SETS: list[str] = ["A", "B", "C"]
METHODS: list[str] = ["kmeans", "hclust", "gmm"]
K_RANGE: list[int] = list(range(2, 11))


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def load_scaled_set(set_name: str) -> tuple[np.ndarray, np.ndarray]:

    path_map = {
        "A": config.DATA_PROCESSED / "features_set_A_scaled.csv",
        "B": config.DATA_PROCESSED / "features_set_B_scaled.csv",
        "C": config.DATA_PROCESSED / "features_set_C_scaled.csv",
    }
    col_map = {"A": SET_A, "B": SET_B, "C": SET_C}
    df = pd.read_csv(path_map[set_name])
    X = df[col_map[set_name]].to_numpy(dtype=float)
    cid = df["customer_id"].to_numpy()
    return X, cid


def run_cell(
    method: str, X: np.ndarray, k: int, ward_Z: np.ndarray | None
) -> tuple[np.ndarray, dict]:

    extras: dict = {}
    if method == "kmeans":
        model, labels = fit_kmeans(X, k)
        extras["inertia"] = float(model.inertia_)
        extras["n_iter"] = int(model.n_iter_)
    elif method == "hclust":
        assert ward_Z is not None
        labels = cut_ward_labels(ward_Z, k)
    elif method == "gmm":
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model, labels = fit_gmm(X, k)
        extras["bic"] = float(model.bic(X))
        extras["aic"] = float(model.aic(X))
        extras["converged"] = bool(model.converged_)
        extras["n_iter"] = int(model.n_iter_)
    else:
        raise ValueError(f"unknown method: {method}")
    return labels, extras


def composite_selection(results: pd.DataFrame) -> pd.DataFrame:

    rows = []
    for set_name in SETS:
        for method in METHODS:
            cell = results[
                (results["set"] == set_name) & (results["method"] == method)
            ].copy()
            cell["rank_silhouette"] = cell["silhouette"].rank(ascending=False)
            cell["rank_ch"] = cell["calinski_harabasz"].rank(ascending=False)
            cell["rank_db"] = cell["davies_bouldin"].rank(ascending=True)
            cell["composite_rank"] = (
                cell["rank_silhouette"] + cell["rank_ch"] + cell["rank_db"]
            ) / 3.0
            cell = cell.sort_values(["composite_rank", "k"]).reset_index(drop=True)
            best = cell.iloc[0]
            rows.append(
                {
                    "set": set_name,
                    "method": method,
                    "k_selected": int(best["k"]),
                    "silhouette": round(float(best["silhouette"]), 4),
                    "calinski_harabasz": round(float(best["calinski_harabasz"]), 2),
                    "davies_bouldin": round(float(best["davies_bouldin"]), 4),
                    "composite_rank": round(float(best["composite_rank"]), 3),
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    print(f"  sets    : {SETS}")
    print(f"  methods : {METHODS}")
    print(f"  k range : {K_RANGE}")
    print(f"  seed    : {config.RANDOM_SEED}")

    all_results: list[dict] = []
    all_labels: list[dict] = []

    for set_name in SETS:
        X, customer_ids = load_scaled_set(set_name)
        print(f"  X.shape = {X.shape}")


        print("  building Ward linkage matrix ...")
        t0 = time.time()
        Z = build_ward_linkage(X)
        print(f"    done in {time.time() - t0:.2f}s")

        for method in METHODS:
            for k in K_RANGE:
                t0 = time.time()
                labels, extras = run_cell(method, X, k, ward_Z=Z)
                fit_time = time.time() - t0
                metrics = evaluate_internal(X, labels)

                row = {
                    "set": set_name,
                    "method": method,
                    "k": k,
                    "silhouette": round(metrics["silhouette"], 6),
                    "calinski_harabasz": round(metrics["calinski_harabasz"], 4),
                    "davies_bouldin": round(metrics["davies_bouldin"], 6),
                    "fit_time_sec": round(fit_time, 3),
                    "n_clusters_observed": int(len(np.unique(labels))),
                }
                row.update(extras)
                all_results.append(row)


                for cid, lab in zip(customer_ids, labels):
                    all_labels.append(
                        {
                            "set": set_name,
                            "method": method,
                            "k": k,
                            "customer_id": int(cid),
                            "cluster": int(lab),
                        }
                    )

                print(
                    f"  {method:7s}  k={k}  "
                    f"sil={metrics['silhouette']:.3f}  "
                    f"CH={metrics['calinski_harabasz']:8.1f}  "
                    f"DB={metrics['davies_bouldin']:.3f}  "
                    f"fit={fit_time:5.2f}s"
                )


    results_df = pd.DataFrame(all_results)
    labels_df = pd.DataFrame(all_labels)

    results_path = config.OUT_TABLES / "phase6_metrics_internal.csv"
    labels_path = config.OUT_MODELS / "phase6_all_labels.csv"
    results_df.to_csv(results_path, index=False)
    labels_df.to_csv(labels_path, index=False)
    print(f"  wrote {results_path}  ({len(results_df)} rows)")
    print(f"  wrote {labels_path}   ({len(labels_df):,} rows)")


    km_diag = (
        results_df.loc[
            results_df["method"] == "kmeans",
            ["set", "k", "silhouette", "inertia", "n_iter"],
        ]
        .reset_index(drop=True)
    )
    gmm_diag = (
        results_df.loc[
            results_df["method"] == "gmm",
            ["set", "k", "silhouette", "bic", "aic", "converged", "n_iter"],
        ]
        .reset_index(drop=True)
    )
    km_path = config.OUT_TABLES / "phase6_kmeans_diagnostics.csv"
    gmm_path = config.OUT_TABLES / "phase6_gmm_diagnostics.csv"
    km_diag.to_csv(km_path, index=False)
    gmm_diag.to_csv(gmm_path, index=False)
    print(f"  wrote {km_path}")
    print(f"  wrote {gmm_path}")


    sel_df = composite_selection(results_df)
    sel_path = config.OUT_TABLES / "phase6_selection_rationale.csv"
    sel_df.to_csv(sel_path, index=False)
    print(f"\n  wrote {sel_path}")


    pivot_sil = results_df.pivot_table(
        index=["set", "method"], columns="k", values="silhouette"
    ).round(3)

    pivot_db = results_df.pivot_table(
        index=["set", "method"], columns="k", values="davies_bouldin"
    ).round(3)

    pivot_ch = results_df.pivot_table(
        index=["set", "method"], columns="k", values="calinski_harabasz"
    ).round(1)



if __name__ == "__main__":
    main()
