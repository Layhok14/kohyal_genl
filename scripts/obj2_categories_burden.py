"""Objective 2: Sub-problem 4 (Category Comparisons) & Sub-problem 5 (Burden Tier Chi-Square).

Uses data/cleaned/market_prices.csv (read-only) and only pandas, numpy, matplotlib,
and Python stdlib so it runs directly in the repository venv without extra installs.

Outputs:
  - figures/obj2_s4_category_price_kg.png
  - figures/obj2_s4_category_pct_wage.png
  - figures/obj2_s5_burden_by_region_group.png
  - figures/obj2_s5_burden_by_province.png
  - figures/obj2_s5_burden_by_year.png
  - docs/kong_sophea/obj2_subproblems_4_5_metrics.json
"""

from __future__ import annotations

import json
import math
import os
from itertools import combinations
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-kohyal")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "cleaned" / "market_prices.csv"
FIG_DIR = ROOT / "figures"
OUT_DIR = ROOT / "docs" / "kong_sophea"
FIG_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Exact statistical helpers (no scipy dependency required)
# ---------------------------------------------------------------------------


def _gammainc_p_series(a: float, x: float) -> float:
    """Lower regularized gamma P(a, x) via power series (good for x < a + 1)."""
    gln = math.lgamma(a)
    ap = a
    total = 1.0 / a
    term = total
    for _ in range(500):
        ap += 1.0
        term *= x / ap
        total += term
        if abs(term) < abs(total) * 1e-14:
            break
    return total * math.exp(-x + a * math.log(x) - gln)


def _gammainc_q_cf(a: float, x: float) -> float:
    """Upper regularized gamma Q(a, x) via Lentz continued fraction (x >= a + 1)."""
    gln = math.lgamma(a)
    fpmin = 1e-300
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / max(b, fpmin)
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < fpmin:
            d = fpmin
        c = b + an / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    return math.exp(-x + a * math.log(x) - gln) * h


def chi2_sf(stat: float, df: int) -> float:
    """Survival function P(X >= stat) for chi-square(df)."""
    if stat <= 0.0:
        return 1.0
    if df <= 0:
        raise ValueError("df must be positive")
    a = 0.5 * df
    x = 0.5 * stat
    if x < a + 1.0:
        return max(0.0, min(1.0, 1.0 - _gammainc_p_series(a, x)))
    return max(0.0, min(1.0, _gammainc_q_cf(a, x)))


def norm_two_sided_p(z: float) -> float:
    """Two-sided p-value for standard normal statistic z."""
    return math.erfc(abs(z) / math.sqrt(2.0))


def kruskal_wallis_test(groups: dict[str, np.ndarray]) -> dict:
    """Tie-corrected Kruskal-Wallis H-test + epsilon-squared effect size."""
    labels = list(groups.keys())
    arrays = [np.asarray(groups[k], dtype=float) for k in labels]
    values = np.concatenate(arrays)
    group_ids = np.concatenate([np.full(len(a), i) for i, a in enumerate(arrays)])

    N = len(values)
    k = len(labels)
    ranks = pd.Series(values).rank(method="average").to_numpy()

    # Tie correction
    _, counts = np.unique(values, return_counts=True)
    tie_sum = float(np.sum(counts**3 - counts))
    tie_corr = 1.0 - tie_sum / (N**3 - N) if N > 1 else 1.0

    # Uncorrected H
    rank_sum_sq = 0.0
    for i in range(k):
        r_i = ranks[group_ids == i]
        rank_sum_sq += (float(np.sum(r_i)) ** 2) / len(r_i)
    H_raw = (12.0 / (N * (N + 1.0))) * rank_sum_sq - 3.0 * (N + 1.0)
    H = H_raw / tie_corr if tie_corr > 0 else H_raw
    df = k - 1
    p_val = chi2_sf(H, df)

    # Epsilon-squared effect size: H / ((N^2 - 1)/(N + 1)) == H / (N - 1)
    epsilon_sq = H / (N - 1.0) if N > 1 else 0.0
    eta_sq_h = max(0.0, (H - k + 1.0) / (N - k)) if N > k else 0.0

    return {
        "k": k,
        "N": int(N),
        "H": float(H),
        "df": int(df),
        "p_value": float(p_val),
        "tie_correction": float(tie_corr),
        "epsilon_squared": float(epsilon_sq),
        "eta_squared_H": float(eta_sq_h),
        "ranks": ranks,
        "group_ids": group_ids,
        "labels": labels,
        "values": values,
    }


def dunn_posthoc_bonferroni(kw: dict) -> list[dict]:
    """Dunn's pairwise post-hoc test with tie correction and Bonferroni adjustment."""
    values = kw["values"]
    ranks = kw["ranks"]
    group_ids = kw["group_ids"]
    labels = kw["labels"]
    N = kw["N"]
    k = kw["k"]
    m = k * (k - 1) // 2

    _, counts = np.unique(values, return_counts=True)
    tie_term = float(np.sum(counts**3 - counts)) / (12.0 * (N - 1.0))
    var_base = (N * (N + 1.0)) / 12.0 - tie_term

    mean_ranks = {i: float(np.mean(ranks[group_ids == i])) for i in range(k)}
    ns = {i: int(np.sum(group_ids == i)) for i in range(k)}

    results = []
    for i, j in combinations(range(k), 2):
        diff = mean_ranks[i] - mean_ranks[j]
        se = math.sqrt(var_base * (1.0 / ns[i] + 1.0 / ns[j]))
        z = diff / se if se > 0 else 0.0
        p_raw = norm_two_sided_p(z)
        p_adj = min(1.0, p_raw * m)
        results.append(
            {
                "group_1": labels[i],
                "group_2": labels[j],
                "mean_rank_diff": round(diff, 2),
                "z_stat": round(z, 3),
                "p_raw": p_raw,
                "p_bonf": p_adj,
                "significant_0.05": bool(p_adj < 0.05),
            }
        )
    return results


def chi2_independence(table: pd.DataFrame) -> dict:
    """Pearson Chi-square test of independence, Cramér's V, and std residuals."""
    obs = table.to_numpy(dtype=float)
    row_sums = obs.sum(axis=1, keepdims=True)
    col_sums = obs.sum(axis=0, keepdims=True)
    N = float(obs.sum())
    exp = (row_sums @ col_sums) / N

    chi2 = float(np.sum(((obs - exp) ** 2) / exp))
    r, c = obs.shape
    df = (r - 1) * (c - 1)
    p_val = chi2_sf(chi2, df)
    cramers_v = math.sqrt(chi2 / (N * min(r - 1, c - 1))) if N > 0 else 0.0

    # Standardized (adjusted Pearson) residuals
    r_prop = row_sums / N
    c_prop = col_sums / N
    denom = np.sqrt(exp * (1.0 - r_prop) * (1.0 - c_prop))
    std_resid = np.where(denom > 0, (obs - exp) / denom, 0.0)

    resid_df = pd.DataFrame(std_resid, index=table.index, columns=table.columns)
    exp_df = pd.DataFrame(exp, index=table.index, columns=table.columns)

    return {
        "N": int(N),
        "rows": int(r),
        "cols": int(c),
        "chi2": chi2,
        "df": int(df),
        "p_value": p_val,
        "cramers_v": cramers_v,
        "min_expected": float(exp.min()),
        "pct_expected_lt_5": float(100.0 * np.mean(exp < 5.0)),
        "expected": exp_df,
        "std_residuals": resid_df,
    }


def interpret_cramers_v(v: float, df_star: int) -> str:
    """Cohen's (1988) guidelines adjusted for min(r-1, c-1)."""
    if df_star <= 1:
        small, med, large = 0.10, 0.30, 0.50
    elif df_star == 2:
        small, med, large = 0.07, 0.21, 0.35
    else:
        small, med, large = 0.06, 0.17, 0.29
    if v < small:
        return "negligible"
    if v < med:
        return "small"
    if v < large:
        return "medium"
    return "large"


def format_p(p: float) -> str:
    return "< 1e-300" if p < 1e-300 else f"{p:.3e}"


# ---------------------------------------------------------------------------
# Plotting helpers
# ---------------------------------------------------------------------------


plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 150,
        "font.size": 9.5,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
    }
)


def plot_category_prices_kg(df_kg: pd.DataFrame, order: list[str], out_path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), sharey=True)
    for ax, ptype, color in zip(axes, ["Retail", "Wholesale"], ["#1f77b4", "#ff7f0e"]):
        sub = df_kg[df_kg["price_type"] == ptype]
        data = [sub.loc[sub["category"] == cat, "price_khr"].to_numpy() for cat in order]
        bp = ax.boxplot(
            data,
            vert=False,
            showfliers=False,
            patch_artist=True,
            medianprops={"color": "#111111", "linewidth": 1.6},
            whiskerprops={"color": "#555555"},
            capprops={"color": "#555555"},
        )
        for patch in bp["boxes"]:
            patch.set_facecolor(color)
            patch.set_alpha(0.75)
        ax.set_yticks(range(1, len(order) + 1))
        ax.set_yticklabels(order)
        ax.set_xlabel("Standardized Price (KHR / kg, log scale)")
        ax.set_xscale("log")
        ax.set_title(f"{ptype} (n={len(sub):,})")
    fig.suptitle(
        "Food Prices by Category (kg-only commodities, 2020–2026)",
        fontsize=12.5,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Excludes piece/L items and suspect rows. Outliers hidden in boxes; axis is log-scaled.",
        ha="center",
        fontsize=8.2,
        color="#555555",
    )
    fig.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.savefig(out_path)
    plt.close(fig)


def plot_category_pct_wage(summary_df: pd.DataFrame, out_path: Path) -> None:
    s = summary_df.sort_values("median", ascending=True)
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    y = np.arange(len(s))
    ax.hlines(y, s["q25"], s["q75"], color="#4c78a8", linewidth=6, alpha=0.55, label="IQR (Q25–Q75)")
    ax.scatter(s["median"], y, color="#1b365d", s=70, zorder=3, label="Median")
    labels = [f"{cat}\n({units})" for cat, units in zip(s["category"], s["units"])]
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    for i, (_, row) in enumerate(s.iterrows()):
        ax.text(
            row["q75"] + 1.2,
            i,
            f"{row['median']:.1f}%",
            va="center",
            fontsize=8.5,
            color="#1b365d",
        )
    ax.set_xlabel("Price as % of Daily Statutory Minimum Wage")
    ax.set_title("Wage Burden by Category (Descriptive, All Units, 2020–2026)")
    ax.legend(loc="lower right", frameon=True)
    fig.text(
        0.5,
        0.01,
        "Caution: unit sizes differ (e.g., 1 piece of egg vs. 1 kg of meat or 1 L of oil); do not interpret as equal household basket share.",
        ha="center",
        fontsize=8.0,
        color="#555555",
    )
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(out_path)
    plt.close(fig)


def plot_stacked_burden(
    pct_df: pd.DataFrame,
    title: str,
    xlabel: str,
    out_path: Path,
    horizontal: bool = False,
    figsize: tuple[float, float] = (8.0, 4.8),
) -> None:
    colors = {"Low": "#4e9a67", "Moderate": "#f0b429", "High": "#c94a3d"}
    cols = [c for c in ["Low", "Moderate", "High"] if c in pct_df.columns]
    fig, ax = plt.subplots(figsize=figsize)
    if horizontal:
        left = np.zeros(len(pct_df))
        y = np.arange(len(pct_df))
        for col in cols:
            vals = pct_df[col].to_numpy()
            ax.barh(y, vals, left=left, color=colors[col], label=col, height=0.72)
            left += vals
        ax.set_yticks(y)
        ax.set_yticklabels(pct_df.index)
        ax.set_xlim(0, 100)
        ax.set_xlabel(xlabel)
        ax.axvline(33.3, color="#222222", linestyle="--", linewidth=0.8, alpha=0.5)
        ax.axvline(66.7, color="#222222", linestyle="--", linewidth=0.8, alpha=0.5)
    else:
        bottom = np.zeros(len(pct_df))
        x = np.arange(len(pct_df))
        for col in cols:
            vals = pct_df[col].to_numpy()
            ax.bar(x, vals, bottom=bottom, color=colors[col], label=col, width=0.62)
            for xi, v, b in zip(x, vals, bottom):
                if v >= 7.0:
                    ax.text(
                        xi,
                        b + v / 2.0,
                        f"{v:.1f}%",
                        ha="center",
                        va="center",
                        color="white" if col != "Moderate" else "#222222",
                        fontsize=8.2,
                        fontweight="bold",
                    )
            bottom += vals
        ax.set_xticks(x)
        ax.set_xticklabels(pct_df.index)
        ax.set_ylim(0, 100)
        ax.set_ylabel("Share of Observations (%)")
        ax.set_xlabel(xlabel)
    ax.set_title(title)
    ax.legend(title="Burden Tier", ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.14 if not horizontal else -0.07), frameon=False)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------


def main() -> None:
    df_raw = pd.read_csv(DATA_PATH)
    df = df_raw[~df_raw["is_suspect"]].copy()
    df["region_group"] = np.where(df["province"] == "Phnom Penh", "Phnom Penh", "Provincial")

    # 2020+ working subset for spatial/category comparisons
    d20 = df[df["year"] >= 2020].copy()
    d20_kg = d20[d20["unit"] == "kg"].copy()

    # =======================================================================
    # SUB-PROBLEM 4: Differences Across Expense Categories
    # =======================================================================
    print("=== SUB-PROBLEM 4: CATEGORY COMPARISONS (2020–2026, clean) ===")
    kg_cats_order = (
        d20_kg.groupby("category")["price_khr"]
        .median()
        .sort_values(ascending=True)
        .index.tolist()
    )

    s4_results: dict = {"kg_only_tests": {}, "kg_category_summary": {}, "pct_wage_descriptive_all_units": []}

    # Descriptive summary for kg-only by category (overall + by price_type)
    for cat in kg_cats_order:
        sub = d20_kg[d20_kg["category"] == cat]["price_khr"]
        s4_results["kg_category_summary"][cat] = {
            "n": int(len(sub)),
            "median": round(float(sub.median()), 1),
            "iqr": round(float(sub.quantile(0.75) - sub.quantile(0.25)), 1),
            "mean": round(float(sub.mean()), 1),
            "std": round(float(sub.std(ddof=1)), 1),
            "skewness": round(float(sub.skew()), 2),
        }

    # Kruskal-Wallis + Dunn post-hoc on kg-only price_khr (Retail & Wholesale separately, plus combined)
    for scope in ["Retail", "Wholesale", "Combined"]:
        sub = d20_kg if scope == "Combined" else d20_kg[d20_kg["price_type"] == scope]
        groups = {cat: sub.loc[sub["category"] == cat, "price_khr"].to_numpy() for cat in kg_cats_order}
        kw = kruskal_wallis_test(groups)
        dunn = dunn_posthoc_bonferroni(kw)
        n_sig = sum(1 for r in dunn if r["significant_0.05"])
        print(
            f"\n[kg-only {scope}] k={kw['k']}, N={kw['N']:,}, H={kw['H']:.2f}, "
            f"df={kw['df']}, p={format_p(kw['p_value'])}, "
            f"epsilon^2={kw['epsilon_squared']:.4f}, Dunn sig pairs={n_sig}/{len(dunn)}"
        )
        # Also show per-category medians for this scope
        for cat in kg_cats_order:
            arr = groups[cat]
            print(f"  - {cat:24s}: n={len(arr):6,d}, median={np.median(arr):8,.0f} KHR/kg, IQR={np.percentile(arr,75)-np.percentile(arr,25):7,.0f}")

        # Log-price skewness check (normality diagnostic)
        max_abs_skew_raw = max(abs(float(pd.Series(v).skew())) for v in groups.values())
        max_abs_skew_log = max(abs(float(pd.Series(np.log(v)).skew())) for v in groups.values())
        print(f"  Max |skewness| raw={max_abs_skew_raw:.2f}, log={max_abs_skew_log:.2f} -> non-parametric Kruskal-Wallis justified")

        # Also test pct_daily_min_wage on the same kg-only subset
        groups_pct = {cat: sub.loc[sub["category"] == cat, "pct_daily_min_wage"].to_numpy() for cat in kg_cats_order}
        kw_pct = kruskal_wallis_test(groups_pct)
        print(
            f"  [pct_daily_min_wage, kg-only {scope}] H={kw_pct['H']:.2f}, "
            f"p={format_p(kw_pct['p_value'])}, epsilon^2={kw_pct['epsilon_squared']:.4f}"
        )

        s4_results["kg_only_tests"][scope] = {
            "N": kw["N"],
            "k": kw["k"],
            "H": round(kw["H"], 2),
            "df": kw["df"],
            "p_value": format_p(kw["p_value"]),
            "epsilon_squared": round(kw["epsilon_squared"], 4),
            "eta_squared_H": round(kw["eta_squared_H"], 4),
            "max_abs_skew_raw": round(max_abs_skew_raw, 2),
            "max_abs_skew_log": round(max_abs_skew_log, 2),
            "dunn_sig_pairs": n_sig,
            "dunn_total_pairs": len(dunn),
            "dunn_pairs": [
                {
                    **r,
                    "p_raw": format_p(r["p_raw"]),
                    "p_bonf": format_p(r["p_bonf"]),
                }
                for r in dunn
            ],
            "pct_daily_min_wage_kw": {
                "H": round(kw_pct["H"], 2),
                "df": kw_pct["df"],
                "p_value": format_p(kw_pct["p_value"]),
                "epsilon_squared": round(kw_pct["epsilon_squared"], 4),
            },
        }

    # Descriptive ranking of pct_daily_min_wage across ALL 7 categories (all units)
    rows_pct = []
    for cat, g in d20.groupby("category"):
        units = ", ".join(sorted(g["unit"].unique()))
        rows_pct.append(
            {
                "category": cat,
                "units": units,
                "n": int(len(g)),
                "median": float(g["pct_daily_min_wage"].median()),
                "q25": float(g["pct_daily_min_wage"].quantile(0.25)),
                "q75": float(g["pct_daily_min_wage"].quantile(0.75)),
                "mean": float(g["pct_daily_min_wage"].mean()),
            }
        )
    pct_summary_df = pd.DataFrame(rows_pct).sort_values("median", ascending=False)
    print("\n[Descriptive: pct_daily_min_wage across all 7 categories (mixed units)]")
    for _, r in pct_summary_df.iterrows():
        print(
            f"  - {r['category']:24s} ({r['units']:9s}): n={int(r['n']):6,d}, "
            f"median={r['median']:5.1f}%, IQR=[{r['q25']:.1f}%, {r['q75']:.1f}%]"
        )
    s4_results["pct_wage_descriptive_all_units"] = pct_summary_df.round(2).to_dict(orient="records")

    # Figures for Sub-problem 4
    plot_category_prices_kg(d20_kg, kg_cats_order, FIG_DIR / "obj2_s4_category_price_kg.png")
    plot_category_pct_wage(pct_summary_df, FIG_DIR / "obj2_s4_category_pct_wage.png")

    # =======================================================================
    # SUB-PROBLEM 5: Categorical Burden Association (Chi-Square)
    # =======================================================================
    print("\n=== SUB-PROBLEM 5: BURDEN TIER CHI-SQUARE TESTS ===")
    tier_order = ["Low", "Moderate", "High"]
    s5_results: dict = {}

    def run_chi2_block(name: str, frame: pd.DataFrame, row_col: str) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
        ct = pd.crosstab(frame[row_col], frame["burden_tier"]).reindex(columns=tier_order, fill_value=0)
        res = chi2_independence(ct)
        df_star = min(res["rows"] - 1, res["cols"] - 1)
        interp = interpret_cramers_v(res["cramers_v"], df_star)
        pct_ct = ct.div(ct.sum(axis=1), axis=0) * 100.0
        print(
            f"\n[{name}] N={res['N']:,}, chi2={res['chi2']:.2f}, df={res['df']}, "
            f"p={format_p(res['p_value'])}, Cramer's V={res['cramers_v']:.4f} ({interp}), "
            f"min_exp={res['min_expected']:.1f}, pct_exp<5={res['pct_expected_lt_5']:.1f}%"
        )
        summary = {
            "N": res["N"],
            "chi2": round(res["chi2"], 2),
            "df": res["df"],
            "p_value": format_p(res["p_value"]),
            "cramers_v": round(res["cramers_v"], 4),
            "effect_size_label": interp,
            "min_expected": round(res["min_expected"], 2),
            "pct_expected_lt_5": round(res["pct_expected_lt_5"], 2),
        }
        return ct, pct_ct, summary

    # 5a. burden_tier x region_group (2020+)
    ct_rg, pct_rg, sum_rg = run_chi2_block("burden_tier x region_group (2020–2026)", d20, "region_group")
    print("  Row %:")
    print(pct_rg.round(2).to_string())
    s5_results["region_group_2020plus"] = {
        **sum_rg,
        "counts": ct_rg.to_dict(orient="index"),
        "row_pct": pct_rg.round(2).to_dict(orient="index"),
    }
    plot_stacked_burden(
        pct_rg.loc[["Phnom Penh", "Provincial"]],
        "Burden Tier Distribution: Phnom Penh vs. Provincial (2020–2026)",
        "Region Group",
        FIG_DIR / "obj2_s5_burden_by_region_group.png",
        horizontal=False,
        figsize=(6.8, 4.6),
    )

    # 5b. burden_tier x province (2020+)
    ct_prov, pct_prov, sum_prov = run_chi2_block("burden_tier x province (2020–2026)", d20, "province")
    pct_prov_sorted = pct_prov.sort_values("High", ascending=True)
    print("  Top 5 provinces by High burden share:")
    for prov, r in pct_prov.sort_values("High", ascending=False).head(5).iterrows():
        print(f"    - {prov:20s}: High={r['High']:5.1f}%, Moderate={r['Moderate']:5.1f}%, Low={r['Low']:5.1f}% (n={int(ct_prov.loc[prov].sum()):,})")
    print("  Bottom 5 provinces by High burden share:")
    for prov, r in pct_prov.sort_values("High", ascending=True).head(5).iterrows():
        print(f"    - {prov:20s}: High={r['High']:5.1f}%, Moderate={r['Moderate']:5.1f}%, Low={r['Low']:5.1f}% (n={int(ct_prov.loc[prov].sum()):,})")
    s5_results["province_2020plus"] = {
        **sum_prov,
        "top5_high": pct_prov.sort_values("High", ascending=False).head(5).round(2).to_dict(orient="index"),
        "bottom5_high": pct_prov.sort_values("High", ascending=True).head(5).round(2).to_dict(orient="index"),
    }
    plot_stacked_burden(
        pct_prov_sorted,
        "Burden Tier Distribution by Province (2020–2026, sorted by High %)",
        "Share of Observations (%)",
        FIG_DIR / "obj2_s5_burden_by_province.png",
        horizontal=True,
        figsize=(9.0, 7.6),
    )

    # 5c. burden_tier x year (2020–2026) AND full period (2006–2026)
    ct_yr20, pct_yr20, sum_yr20 = run_chi2_block("burden_tier x year (2020–2026)", d20, "year")
    print("  Row % (2020–2026):")
    print(pct_yr20.round(2).to_string())
    s5_results["year_2020plus"] = {
        **sum_yr20,
        "row_pct": pct_yr20.round(2).to_dict(orient="index"),
    }
    plot_stacked_burden(
        pct_yr20,
        "Burden Tier Distribution by Year (2020–2026)",
        "Year",
        FIG_DIR / "obj2_s5_burden_by_year.png",
        horizontal=False,
        figsize=(8.6, 4.8),
    )

    d06 = df[df["burden_tier"].notna()].copy()
    _, pct_yr06, sum_yr06 = run_chi2_block("burden_tier x year (2006–2026, all non-null)", d06, "year")
    s5_results["year_2006plus"] = {
        **sum_yr06,
        "row_pct": pct_yr06.round(2).to_dict(orient="index"),
    }

    # Sanity check: why price_type and category should NOT be tested directly
    _, pct_pt_chk, sum_pt_chk = run_chi2_block("SANITY CHECK: burden_tier x price_type (2020–2026)", d20, "price_type")
    _, pct_cat_chk, sum_cat_chk = run_chi2_block("SANITY CHECK: burden_tier x category (2020–2026)", d20, "category")
    s5_results["sanity_checks_by_construction"] = {
        "price_type": sum_pt_chk,
        "category": sum_cat_chk,
    }

    payload = {
        "data_source": "data/cleaned/market_prices.csv",
        "total_rows": int(len(df_raw)),
        "suspect_rows_dropped": int(df_raw["is_suspect"].sum()),
        "rows_2020plus_clean": int(len(d20)),
        "rows_2020plus_kg_clean": int(len(d20_kg)),
        "subproblem_4": s4_results,
        "subproblem_5": s5_results,
    }
    metrics_path = OUT_DIR / "obj2_subproblems_4_5_metrics.json"
    metrics_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nSaved metrics to {metrics_path}")
    print(f"Saved figures to {FIG_DIR}")


if __name__ == "__main__":
    main()
