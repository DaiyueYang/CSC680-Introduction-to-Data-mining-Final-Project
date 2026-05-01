
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src import config


FINALIST = {"set": "A", "method": "kmeans", "k": 3, "id": "F1"}


PROFILE_COLS = [
    "recency_days",
    "frequency",
    "monetary",
    "avg_order_value",
    "avg_basket_size",
    "unique_products",
    "active_months",
    "tenure_days",
    "avg_interpurchase_days",
    "cancel_count",
    "cancelled_revenue",
    "return_rate_rows",
    "return_rate_value",
    "net_monetary",
    "is_uk",
]


def banner(t: str) -> None:
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


def load_finalist() -> pd.DataFrame:

    labels = pd.read_csv(config.OUT_MODELS / "phase6_all_labels.csv")
    f1 = labels[
        (labels["set"] == FINALIST["set"])
        & (labels["method"] == FINALIST["method"])
        & (labels["k"] == FINALIST["k"])
    ][["customer_id", "cluster"]].reset_index(drop=True)

    feats = pd.read_csv(config.FEATURES_C)
    supp = pd.read_csv(config.DATA_PROCESSED / "features_supplementary.csv")
    full = feats.merge(supp, on="customer_id")
    merged = full.merge(f1, on="customer_id")
    assert len(merged) == len(full), "customer alignment failed during join"
    return merged


def build_profile_table(df: pd.DataFrame) -> pd.DataFrame:

    rows = []
    n_total = len(df)

    for c, g in df.groupby("cluster"):
        row = {
            "cluster": f"Cluster {c}",
            "n_customers": len(g),
            "pct_customers": round(100 * len(g) / n_total, 1),
        }
        for col in PROFILE_COLS:
            row[f"{col}_mean"] = round(g[col].mean(), 3)
            row[f"{col}_median"] = round(g[col].median(), 3)
        rows.append(row)

    overall = {"cluster": "OVERALL", "n_customers": n_total, "pct_customers": 100.0}
    for col in PROFILE_COLS:
        overall[f"{col}_mean"] = round(df[col].mean(), 3)
        overall[f"{col}_median"] = round(df[col].median(), 3)
    rows.append(overall)

    return pd.DataFrame(rows).set_index("cluster")


def build_zscore_table(df: pd.DataFrame) -> pd.DataFrame:

    overall_mean = df[PROFILE_COLS].mean()
    overall_std = df[PROFILE_COLS].std(ddof=0).replace(0, np.nan)

    zs = {}
    for c, g in df.groupby("cluster"):
        zs[f"Cluster {c}"] = ((g[PROFILE_COLS].mean() - overall_mean) / overall_std)
    z_df = pd.DataFrame(zs).round(2)
    z_df.index.name = "feature"
    return z_df


def top_distinctive(z_df: pd.DataFrame, k: int = 3) -> dict[str, list[tuple]]:

    picks: dict[str, list[tuple]] = {}
    for col in z_df.columns:
        s = z_df[col].dropna()
        ranked = s.abs().sort_values(ascending=False).head(k)
        picks[col] = [(feat, round(float(s[feat]), 2)) for feat in ranked.index]
    return picks


def format_headline_table(profile: pd.DataFrame) -> pd.DataFrame:

    headline_cols = [
        "recency_days",
        "frequency",
        "monetary",
        "avg_order_value",
        "avg_basket_size",
        "unique_products",
        "active_months",
        "return_rate_rows",
        "return_rate_value",
    ]
    out = pd.DataFrame(index=profile.index)
    out["n"] = profile["n_customers"].astype(int)
    out["%"] = profile["pct_customers"]
    for col in headline_cols:
        out[col] = profile[f"{col}_mean"]
    return out


def write_narrative(
    profile: pd.DataFrame,
    z_df: pd.DataFrame,
    distinctive: dict[str, list[tuple]],
    path: Path,
) -> None:
    lines: list[str] = []
    lines.append("# F1 Cluster Narratives — Set A · KMeans · k=3\n")
    lines.append(
        "Clusters were formed on the 3 RFM features "
        "(recency_days, frequency, monetary). Profiles below describe the "
        "resulting groups using the full customer feature matrix "
        "(RFM + behavioral + return).\n"
    )
    lines.append("## Cluster-level statistics (means)\n")
    lines.append(format_headline_table(profile).to_markdown(floatfmt=".2f"))
    lines.append("\n")

    lines.append("## Distinctiveness — z-scores vs overall average\n")
    lines.append(z_df.to_markdown(floatfmt=".2f"))
    lines.append("\n")

    lines.append("## Per-cluster narrative\n")
    overall = profile.loc["OVERALL"]
    for cluster_label in [c for c in profile.index if c != "OVERALL"]:
        row = profile.loc[cluster_label]
        top = distinctive[cluster_label]
        lines.append(f"### {cluster_label}")
        lines.append(
            f"- **Size:** {int(row['n_customers']):,} customers "
            f"({row['pct_customers']:.1f}% of universe)."
        )
        lines.append(
            f"- **RFM means:** recency {row['recency_days_mean']:.0f} d · "
            f"frequency {row['frequency_mean']:.1f} · "
            f"monetary £{row['monetary_mean']:.0f}."
        )
        lines.append(
            f"- **Behavioral means:** AOV £{row['avg_order_value_mean']:.0f} · "
            f"basket {row['avg_basket_size_mean']:.0f} items · "
            f"{row['unique_products_mean']:.0f} unique products · "
            f"active in {row['active_months_mean']:.1f} months · "
            f"tenure {row['tenure_days_mean']:.0f} d."
        )
        lines.append(
            f"- **Returns:** return rate {row['return_rate_rows_mean']:.3f} by row, "
            f"{row['return_rate_value_mean']:.3f} by value."
        )
        top_str = ", ".join([f"{f} (z={z:+.2f})" for f, z in top])
        lines.append(f"- **Most distinctive features:** {top_str}.")
        lines.append("")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {path}")


def main() -> None:
    df = load_finalist()
    print(f"loaded matrix: {df.shape}")
    print(f"cluster sizes: {df['cluster'].value_counts().sort_index().tolist()}")

    profile = build_profile_table(df)
    headline = format_headline_table(profile)

    z_df = build_zscore_table(df)

    distinctive = top_distinctive(z_df, k=5)
    for cl, feats in distinctive.items():
        print(f"  {cl}")
        for f, z in feats:
            print(f"    {f:28s}  z = {z:+.2f}")

    out_profile = config.OUT_TABLES / "phase7b_cluster_profile_F1.csv"
    out_z = config.OUT_TABLES / "phase7b_cluster_zscores_F1.csv"
    profile.to_csv(out_profile)
    z_df.to_csv(out_z)
    print(f"wrote {out_profile}")
    print(f"wrote {out_z}")

    narrative_path = PROJECT_ROOT / "reports" / "phase7b_cluster_narratives_F1.md"
    write_narrative(profile, z_df, distinctive, narrative_path)



if __name__ == "__main__":
    main()
