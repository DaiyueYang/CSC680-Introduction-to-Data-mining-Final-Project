
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config
from src.viz import save_fig, set_style


set_style()


SETS: list[str] = ["A", "B", "C"]


METRICS: list[dict] = [
    {
        "col": "silhouette",
        "title": "Silhouette score vs k   (higher is better)",
        "ylabel": "Silhouette score",
        "file": "06_curve_silhouette.png",
    },
    {
        "col": "calinski_harabasz",
        "title": "Calinski-Harabasz index vs k   (higher is better)",
        "ylabel": "Calinski-Harabasz index",
        "file": "06_curve_calinski_harabasz.png",
    },
    {
        "col": "davies_bouldin",
        "title": "Davies-Bouldin index vs k   (lower is better)",
        "ylabel": "Davies-Bouldin index",
        "file": "06_curve_davies_bouldin.png",
    },
]

METHOD_STYLE: dict[str, dict] = {
    "kmeans": {"label": "KMeans", "color": "#2563eb", "marker": "o", "linestyle": "-"},
    "hclust": {"label": "Ward (hierarchical)", "color": "#10b981", "marker": "s", "linestyle": "--"},
    "gmm": {"label": "GMM (full covariance)", "color": "#ef4444", "marker": "^", "linestyle": ":"},
}


def banner(t: str) -> None:
    print("\n" + "=" * 72)
    print(t)
    print("=" * 72)


def plot_metric_curve(metrics: pd.DataFrame, cfg: dict) -> Path:

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.3), sharey=True)
    for ax, set_name in zip(axes, SETS):
        sub = metrics[metrics["set"] == set_name]
        for method, style in METHOD_STYLE.items():
            mdf = sub[sub["method"] == method].sort_values("k")
            ax.plot(
                mdf["k"],
                mdf[cfg["col"]],
                marker=style["marker"],
                linestyle=style["linestyle"],
                linewidth=1.6,
                markersize=6,
                color=style["color"],
                label=style["label"],
            )
        ax.set_title(f"Feature Set {set_name}", fontsize=11)
        ax.set_xlabel("k (number of clusters)")
        ax.set_xticks(sorted(sub["k"].unique()))
        ax.grid(True, alpha=0.3)

    axes[0].set_ylabel(cfg["ylabel"])
    axes[0].legend(loc="best", fontsize=9, framealpha=0.9)
    fig.suptitle(cfg["title"], fontsize=12, y=1.02)
    path = save_fig(fig, cfg["file"])
    print(f"  wrote {path}")
    return path


def plot_kmeans_elbow(km: pd.DataFrame) -> Path | None:

    if "inertia" not in km.columns or km["inertia"].dropna().empty:
        print(
            "  INERTIA DATA IS NOT AVAILABLE in the source file. "
            "Skipping the elbow plot rather than fabricating values."
        )
        return None

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.3))
    for ax, set_name in zip(axes, SETS):
        sub = km[km["set"] == set_name].sort_values("k")
        ax.plot(
            sub["k"],
            sub["inertia"],
            marker="o",
            linestyle="-",
            linewidth=1.6,
            markersize=6,
            color="#2563eb",
        )
        ax.set_title(f"Feature Set {set_name}", fontsize=11)
        ax.set_xlabel("k (number of clusters)")
        ax.set_ylabel("KMeans inertia\n(within-cluster sum of squares)")
        ax.set_xticks(sorted(sub["k"].unique()))
        ax.grid(True, alpha=0.3)

    fig.suptitle(
        "KMeans elbow — inertia vs k   "
        "(lower is better; look for the 'elbow' where the marginal gain plateaus)",
        fontsize=12,
        y=1.02,
    )
    path = save_fig(fig, "06_kmeans_elbow.png")
    print(f"  wrote {path}")
    return path


def main() -> None:

    metrics_path = config.OUT_TABLES / "phase6_metrics_internal.csv"
    km_path = config.OUT_TABLES / "phase6_kmeans_diagnostics.csv"

    if not metrics_path.exists():
        raise SystemExit(f"missing required input: {metrics_path}")
    if not km_path.exists():
        raise SystemExit(f"missing required input: {km_path}")

    metrics = pd.read_csv(metrics_path)
    kmeans_diag = pd.read_csv(km_path)
    print(f"  metrics rows:  {len(metrics)}  columns: {list(metrics.columns)}")
    print(f"  kmeans rows:   {len(kmeans_diag)}  columns: {list(kmeans_diag.columns)}")

    for cfg in METRICS:
        plot_metric_curve(metrics, cfg)

    plot_kmeans_elbow(kmeans_diag)



if __name__ == "__main__":
    main()
