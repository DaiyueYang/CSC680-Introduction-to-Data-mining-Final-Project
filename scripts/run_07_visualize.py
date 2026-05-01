
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from sklearn.decomposition import PCA

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import umap

from src import config
from src.features import SET_A, SET_B, SET_C
from src.viz import save_fig, set_style


set_style()

FINALISTS = [
    {"id": "F1", "set": "A", "method": "kmeans", "k": 3, "title": "Set A · KMeans · k=3"},
    {"id": "F2", "set": "A", "method": "hclust", "k": 3, "title": "Set A · Ward · k=3"},
    {"id": "F3", "set": "B", "method": "kmeans", "k": 2, "title": "Set B · KMeans · k=2"},
]

SET_COLS = {"A": SET_A, "B": SET_B, "C": SET_C}
PALETTE = ["#2563eb", "#10b981", "#ef4444", "#f59e0b", "#7c3aed", "#db2777"]


def banner(t: str) -> None:
    print("\n" + "=" * 72)
    print(t)
    print("=" * 72)


def load_scaled(set_name: str) -> tuple[np.ndarray, np.ndarray]:
    path = config.DATA_PROCESSED / f"features_set_{set_name}_scaled.csv"
    df = pd.read_csv(path)
    X = df[SET_COLS[set_name]].to_numpy(dtype=float)
    cid = df["customer_id"].to_numpy()
    return X, cid


def load_labels(set_name: str, method: str, k: int) -> pd.Series:
    labels_all = pd.read_csv(config.OUT_MODELS / "phase6_all_labels.csv")
    sub = labels_all[
        (labels_all["set"] == set_name)
        & (labels_all["method"] == method)
        & (labels_all["k"] == k)
    ].sort_values("customer_id")
    return sub["cluster"].to_numpy()


def _scatter_with_legend(
    ax, coords: np.ndarray, labels: np.ndarray, title: str, xlabel: str, ylabel: str
) -> None:
    for i, c in enumerate(np.unique(labels)):
        mask = labels == c
        ax.scatter(
            coords[mask, 0],
            coords[mask, 1],
            s=7,
            alpha=0.55,
            c=PALETTE[i % len(PALETTE)],
            edgecolors="none",
            label=f"Cluster {c} (n={int(mask.sum()):,})",
        )
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)

    handles = [
        Line2D(
            [0], [0], marker="o", linestyle="", markersize=7,
            markerfacecolor=PALETTE[i % len(PALETTE)],
            markeredgecolor="none", alpha=0.9,
            label=f"Cluster {c} (n={int((labels == c).sum()):,})",
        )
        for i, c in enumerate(np.unique(labels))
    ]
    ax.legend(handles=handles, loc="best", fontsize=8, framealpha=0.9)


def plot_pca(
    X: np.ndarray, labels: np.ndarray, title: str, out_name: str
) -> tuple[np.ndarray, PCA]:
    pca = PCA(n_components=2, random_state=config.RANDOM_SEED)
    coords = pca.fit_transform(X)
    var_ratio = pca.explained_variance_ratio_
    fig, ax = plt.subplots(figsize=(7.5, 6))
    _scatter_with_legend(
        ax,
        coords,
        labels,
        f"PCA 2D — {title}",
        f"PC1 ({var_ratio[0] * 100:.1f}% var)",
        f"PC2 ({var_ratio[1] * 100:.1f}% var)",
    )

    centers_feature = np.stack(
        [X[labels == c].mean(axis=0) for c in np.unique(labels)]
    )
    centers_pca = pca.transform(centers_feature)
    ax.scatter(
        centers_pca[:, 0],
        centers_pca[:, 1],
        marker="X",
        s=220,
        c="black",
        edgecolors="white",
        linewidths=1.5,
        zorder=5,
    )
    for i, (x, y) in enumerate(centers_pca):
        ax.annotate(
            f"C{np.unique(labels)[i]}",
            (x, y),
            textcoords="offset points",
            xytext=(8, 6),
            fontsize=10,
            fontweight="bold",
            color="black",
        )
    path = save_fig(fig, out_name)
    print(f"  wrote {path}  (PC1 var={var_ratio[0]:.1%}  PC2 var={var_ratio[1]:.1%})")
    return coords, pca


def plot_umap(
    X: np.ndarray, labels: np.ndarray, title: str, out_name: str
) -> np.ndarray:
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore")
        reducer = umap.UMAP(
            n_components=2,
            n_neighbors=30,
            min_dist=0.1,
            metric="euclidean",
            random_state=config.RANDOM_SEED,
        )
        coords = reducer.fit_transform(X)
    fig, ax = plt.subplots(figsize=(7.5, 6))
    _scatter_with_legend(
        ax, coords, labels, f"UMAP 2D — {title}", "UMAP-1", "UMAP-2"
    )
    path = save_fig(fig, out_name)
    print(f"  wrote {path}")
    return coords


def plot_combined(
    pca_xy: np.ndarray,
    umap_xy: np.ndarray,
    labels: np.ndarray,
    title: str,
    pca_var: np.ndarray,
    out_name: str,
) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
    _scatter_with_legend(
        axes[0],
        pca_xy,
        labels,
        f"PCA — {title}",
        f"PC1 ({pca_var[0] * 100:.1f}% var)",
        f"PC2 ({pca_var[1] * 100:.1f}% var)",
    )

    centers = np.stack(
        [pca_xy[labels == c].mean(axis=0) for c in np.unique(labels)]
    )
    axes[0].scatter(
        centers[:, 0],
        centers[:, 1],
        marker="X",
        s=200,
        c="black",
        edgecolors="white",
        linewidths=1.5,
        zorder=5,
    )
    _scatter_with_legend(
        axes[1], umap_xy, labels, f"UMAP — {title}", "UMAP-1", "UMAP-2"
    )
    path = save_fig(fig, out_name)
    print(f"  wrote {path}")


def main() -> None:
    summary_rows = []

    for f in FINALISTS:
        X, cid = load_scaled(f["set"])
        labels = load_labels(f["set"], f["method"], f["k"])
        print(f"  X.shape = {X.shape}   labels: {np.bincount(labels).tolist()}")


        pca_full = PCA(random_state=config.RANDOM_SEED).fit(X)
        cum_var = np.cumsum(pca_full.explained_variance_ratio_)
        print(
            f"  PCA cumulative variance: "
            f"{[round(v, 3) for v in cum_var[:min(5, len(cum_var))].tolist()]}"
        )

        pca_out = f"07_pca_{f['id']}_{f['set']}_{f['method']}_k{f['k']}.png"
        umap_out = f"07_umap_{f['id']}_{f['set']}_{f['method']}_k{f['k']}.png"
        combo_out = f"07_combined_{f['id']}_{f['set']}_{f['method']}_k{f['k']}.png"

        pca_coords, pca_model = plot_pca(X, labels, f["title"], pca_out)
        umap_coords = plot_umap(X, labels, f["title"], umap_out)
        plot_combined(
            pca_coords,
            umap_coords,
            labels,
            f["title"],
            pca_model.explained_variance_ratio_,
            combo_out,
        )

        summary_rows.append(
            {
                "finalist": f["id"],
                "set": f["set"],
                "method": f["method"],
                "k": f["k"],
                "pc1_var": round(float(pca_model.explained_variance_ratio_[0]), 4),
                "pc2_var": round(float(pca_model.explained_variance_ratio_[1]), 4),
                "pc1_pc2_var": round(
                    float(pca_model.explained_variance_ratio_[:2].sum()), 4
                ),
                "cluster_sizes": np.bincount(labels).tolist(),
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary.to_csv(config.OUT_TABLES / "phase7_viz_summary.csv", index=False)
    print(f"\nwrote {config.OUT_TABLES / 'phase7_viz_summary.csv'}")


if __name__ == "__main__":
    main()
