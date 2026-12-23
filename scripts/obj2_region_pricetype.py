"""Objective 2: Sub-problem 2 (Phnom Penh vs. Provincial) & Sub-problem 3 (Retail vs. Wholesale).

Uses data/cleaned/market_prices.csv (read-only) and only pandas, numpy, matplotlib,
and Python stdlib so it runs directly in the repository venv without extra installs.

Outputs:
  - figures/obj2_s2_pp_vs_prov_diff.png
  - figures/obj2_s2_rice_by_province.png
  - figures/obj2_s3_retail_wholesale_markup.png
  - figures/obj2_s3_markup_by_category.png
  - docs/kong_sophea/obj2_subproblems_2_3_metrics.json
"""

from __future__ import annotations

import json
import math
import os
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
    if stat <= 0.0:
        return 1.0
    a, x = 0.5 * df, 0.5 * stat
    if x < a + 1.0:
        return max(0.0, min(1.0, 1.0 - _gammainc_p_series(a, x)))
    return max(0.0, min(1.0, _gammainc_q_cf(a, x)))


def norm_two_sided_p(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def mann_whitney_u(x: np.ndarray, y: np.ndarray) -> dict:
    """Two-sided tie-corrected Mann-Whitney U test + rank-biserial correlation r."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n1, n2 = len(x), len(y)
    n = n1 + n2
    combined = np.concatenate([x, y])
    ranks = pd.Series(combined).rank(method="average").to_numpy()
    r1 = float(np.sum(ranks[:n1]))
    u1 = r1 - n1 * (n1 + 1.0) / 2.0
    u2 = n1 * n2 - u1
    mu = n1 * n2 / 2.0

    _, counts = np.unique(combined, return_counts=True)
    tie_term = float(np.sum(counts**3 - counts)) / (n * (n - 1.0)) if n > 1 else 0.0
    var = (n1 * n2 / 12.0) * ((n + 1.0) - tie_term)
    if var <= 0.0:
        return {"U1": u1, "U2": u2, "z": 0.0, "p": 1.0, "r_rb": 0.0}
    z = (u1 - mu) / math.sqrt(var)
    p = norm_two_sided_p(z)
    # Positive r_rb means x tends to be larger than y
    r_rb = (2.0 * u1) / (n1 * n2) - 1.0
    return {"U1": float(u1), "U2": float(u2), "z": float(z), "p": float(p), "r_rb": float(r_rb)}


def welch_t_approx(x: np.ndarray, y: np.ndarray) -> dict:
    """Welch's t-statistic, Welch-Satterthwaite df, Cohen's d (pooled), normal-approx p."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n1, n2 = len(x), len(y)
    v1, v2 = float(np.var(x, ddof=1)), float(np.var(y, ddof=1))
    se2 = v1 / n1 + v2 / n2
    if se2 <= 0.0:
        return {"t": 0.0, "df": float(n1 + n2 - 2), "p_approx": 1.0, "cohens_d": 0.0}
    t = (float(np.mean(x)) - float(np.mean(y))) / math.sqrt(se2)
    df_w = (se2**2) / (((v1 / n1) ** 2) / (n1 - 1) + ((v2 / n2) ** 2) / (n2 - 1))
    pooled_sd = math.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2))
    d = (float(np.mean(x)) - float(np.mean(y))) / pooled_sd if pooled_sd > 0 else 0.0
    return {"t": float(t), "df": float(df_w), "p_approx": norm_two_sided_p(t), "cohens_d": float(d)}


def wilcoxon_signed_rank(diffs: np.ndarray) -> dict:
    """Two-sided tie-corrected Wilcoxon signed-rank test (normal approx for n>=10)."""
    d = np.asarray(diffs, dtype=float)
    d = d[d != 0.0]
    n = len(d)
    if n == 0:
        return {"n_nonzero": 0, "W_plus": 0.0, "z": 0.0, "p": 1.0, "r_matched": 0.0}
    abs_d = np.abs(d)
    ranks = pd.Series(abs_d).rank(method="average").to_numpy()
    w_plus = float(np.sum(ranks[d > 0]))
    w_minus = float(np.sum(ranks[d < 0]))
    total_w = w_plus + w_minus
    mu = n * (n + 1.0) / 4.0
    _, counts = np.unique(abs_d, return_counts=True)
    tie_corr = float(np.sum(counts**3 - counts)) / 48.0
    var = n * (n + 1.0) * (2.0 * n + 1.0) / 24.0 - tie_corr
    z = (w_plus - mu) / math.sqrt(var) if var > 0 else 0.0
    p = norm_two_sided_p(z)
    r_matched = (w_plus - w_minus) / total_w if total_w > 0 else 0.0
    return {"n_nonzero": int(n), "W_plus": w_plus, "z": float(z), "p": float(p), "r_matched": float(r_matched)}


def kruskal_wallis_test(groups: dict[str, np.ndarray]) -> dict:
    labels = list(groups.keys())
    arrays = [np.asarray(groups[k], dtype=float) for k in labels]
    values = np.concatenate(arrays)
    gids = np.concatenate([np.full(len(a), i) for i, a in enumerate(arrays)])
    N, k = len(values), len(labels)
    ranks = pd.Series(values).rank(method="average").to_numpy()
    _, counts = np.unique(values, return_counts=True)
    tie_corr = 1.0 - float(np.sum(counts**3 - counts)) / (N**3 - N)
    rank_sum_sq = sum((float(np.sum(ranks[gids == i])) ** 2) / len(arrays[i]) for i in range(k))
    H_raw = (12.0 / (N * (N + 1.0))) * rank_sum_sq - 3.0 * (N + 1.0)
    H = H_raw / tie_corr if tie_corr > 0 else H_raw
    df_ = k - 1
    return {"k": k, "N": N, "H": float(H), "df": int(df_), "p": chi2_sf(H, df_), "epsilon_sq": float(H / (N - 1.0))}


def fmt_p(p: float) -> str:
    return "< 1e-300" if p < 1e-300 else f"{p:.3e}"


# ---------------------------------------------------------------------------
# Plotting style
# ---------------------------------------------------------------------------

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "font.size": 9.3,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
})


def main() -> None:
    df_raw = pd.read_csv(DATA_PATH)
    df = df_raw[~df_raw["is_suspect"]].copy()
    df["region_group"] = np.where(df["province"] == "Phnom Penh", "Phnom Penh", "Provincial")
    d20 = df[df["year"] >= 2020].copy()

    # =======================================================================
    # SUB-PROBLEM 2: Phnom Penh vs. Provincial (within commodity & price_type)
    # =======================================================================
    print("=== SUB-PROBLEM 2: PHNOM PENH VS. PROVINCIAL (2020–2026) ===")
    s2_rows = []
    for (comm, ptype), g in d20.groupby(["commodity", "price_type"]):
        pp = g.loc[g["region_group"] == "Phnom Penh", "price_khr"].to_numpy()
        pr = g.loc[g["region_group"] == "Provincial", "price_khr"].to_numpy()
        if len(pp) < 10 or len(pr) < 10:
            continue
        mw = mann_whitney_u(pp, pr)
        wt = welch_t_approx(pp, pr)
        med_pp = float(np.median(pp))
        med_pr = float(np.median(pr))
        pct_diff = ((med_pp - med_pr) / med_pr) * 100.0
        pp_w = g.loc[g["region_group"] == "Phnom Penh", "pct_daily_min_wage"].to_numpy()
        pr_w = g.loc[g["region_group"] == "Provincial", "pct_daily_min_wage"].to_numpy()
        s2_rows.append({
            "commodity": comm,
            "category": g["category"].iloc[0],
            "unit": g["unit"].iloc[0],
            "price_type": ptype,
            "n_pp": int(len(pp)),
            "n_prov": int(len(pr)),
            "median_pp_khr": round(med_pp, 1),
            "median_prov_khr": round(med_pr, 1),
            "pct_diff_pp_vs_prov": round(pct_diff, 2),
            "median_pp_pct_wage": round(float(np.median(pp_w)), 2),
            "median_prov_pct_wage": round(float(np.median(pr_w)), 2),
            "mw_z": round(mw["z"], 3),
            "mw_p": mw["p"],
            "rank_biserial_r": round(mw["r_rb"], 3),
            "welch_t": round(wt["t"], 3),
            "cohens_d": round(wt["cohens_d"], 3),
        })

    s2_df = pd.DataFrame(s2_rows)
    m_s2 = len(s2_df)
    s2_df["sig_0.05"] = s2_df["mw_p"] < 0.05
    s2_df["direction"] = np.where(
        ~s2_df["sig_0.05"],
        "No significant diff",
        np.where(s2_df["pct_diff_pp_vs_prov"] > 0, "PP higher", "Provincial higher"),
    )

    dir_counts = s2_df["direction"].value_counts().to_dict()
    print(f"Tested {m_s2} (commodity × price_type) pairs with n_PP>=10 & n_Prov>=10:")
    print("  Direction summary (raw α=0.05):", dir_counts)
    print(f"  Overall median % diff (PP vs Prov): {s2_df['pct_diff_pp_vs_prov'].median():+.2f}%")
    print(f"  Retail median % diff:    {s2_df.loc[s2_df['price_type']=='Retail', 'pct_diff_pp_vs_prov'].median():+.2f}%")
    print(f"  Wholesale median % diff: {s2_df.loc[s2_df['price_type']=='Wholesale', 'pct_diff_pp_vs_prov'].median():+.2f}%")

    print("\nTop 8 where Phnom Penh is higher (% diff):")
    top_pp = s2_df.sort_values("pct_diff_pp_vs_prov", ascending=False).head(8)
    for _, r in top_pp.iterrows():
        print(f"  - {r['commodity']:34s} ({r['price_type']:9s}): {r['pct_diff_pp_vs_prov']:+6.1f}% | PP={r['median_pp_khr']:8,.0f} vs Prov={r['median_prov_khr']:8,.0f} | r_rb={r['rank_biserial_r']:+.3f} | p={fmt_p(r['mw_p'])}")

    print("\nTop 5 where Provincial is higher (% diff):")
    top_pr = s2_df.sort_values("pct_diff_pp_vs_prov", ascending=True).head(5)
    for _, r in top_pr.iterrows():
        print(f"  - {r['commodity']:34s} ({r['price_type']:9s}): {r['pct_diff_pp_vs_prov']:+6.1f}% | PP={r['median_pp_khr']:8,.0f} vs Prov={r['median_prov_khr']:8,.0f} | r_rb={r['rank_biserial_r']:+.3f} | p={fmt_p(r['mw_p'])}")

    # Figure 2a: Retail PP vs Provincial median % difference (top/bottom 10 commodities)
    ret_s2 = s2_df[s2_df["price_type"] == "Retail"].sort_values("pct_diff_pp_vs_prov")
    show_s2 = pd.concat([ret_s2.head(6), ret_s2.tail(10)]).drop_duplicates()
    fig, ax = plt.subplots(figsize=(9.6, 6.2))
    colors_bar = [
        "#c94a3d" if (sig and d > 0) else "#2b6cb0" if (sig and d < 0) else "#9aa5b1"
        for sig, d in zip(show_s2["sig_0.05"], show_s2["pct_diff_pp_vs_prov"])
    ]
    ax.barh(range(len(show_s2)), show_s2["pct_diff_pp_vs_prov"], color=colors_bar, alpha=0.88)
    ax.axvline(0, color="#222222", linewidth=1.0)
    ax.set_yticks(range(len(show_s2)))
    ax.set_yticklabels([f"{c} ({u})" for c, u in zip(show_s2["commodity"], show_s2["unit"])])
    ax.set_xlabel("Median Price Difference: Phnom Penh vs. Provincial (%)")
    ax.set_title("Retail Price Gap: Phnom Penh vs. Provincial (2020–2026)")
    for i, val in enumerate(show_s2["pct_diff_pp_vs_prov"]):
        ax.text(val + (0.6 if val >= 0 else -0.6), i, f"{val:+.1f}%", va="center",
                ha="left" if val >= 0 else "right", fontsize=8.0)
    fig.text(0.5, 0.01, "Red = PP significantly higher; Blue = Provincial significantly higher; Gray = n.s. (Mann–Whitney U, α=0.05).",
             ha="center", fontsize=8.0, color="#555555")
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(FIG_DIR / "obj2_s2_pp_vs_prov_diff.png")
    plt.close(fig)

    # Optional deeper slice: 25-province Kruskal-Wallis on the most widely covered Retail staple
    ret_cov = (
        d20[d20["price_type"] == "Retail"]
        .groupby("commodity")["province"]
        .nunique()
        .sort_values(ascending=False)
    )
    staple_comm = "Rice (mixed, low quality)" if "Rice (mixed, low quality)" in ret_cov.index else ret_cov.index[0]
    rice_ret = d20[(d20["commodity"] == staple_comm) & (d20["price_type"] == "Retail")].copy()
    prov_counts = rice_ret["province"].value_counts()
    valid_provs = prov_counts[prov_counts >= 10].index.tolist()
    rice_ret_v = rice_ret[rice_ret["province"].isin(valid_provs)]
    kw_rice = kruskal_wallis_test({p: rice_ret_v.loc[rice_ret_v["province"] == p, "price_khr"].to_numpy() for p in valid_provs})
    rice_meds = rice_ret_v.groupby("province")["price_khr"].agg(["count", "median"]).sort_values("median")
    print(
        f"\n[Optional 25-province KW] Retail '{staple_comm}': "
        f"k={kw_rice['k']} provinces (n>=10), N={kw_rice['N']:,}, "
        f"H={kw_rice['H']:.2f}, p={fmt_p(kw_rice['p'])}, epsilon^2={kw_rice['epsilon_sq']:.4f}"
    )
    print("  Cheapest 3 provinces:", rice_meds.head(3)["median"].round(0).to_dict())
    print("  Most expensive 3:    ", rice_meds.tail(3)["median"].round(0).to_dict())

    # Figure 2b: Median Retail staple price by province
    fig, ax = plt.subplots(figsize=(9.0, 6.8))
    bar_cols = ["#c94a3d" if p == "Phnom Penh" else "#4c78a8" for p in rice_meds.index]
    ax.barh(range(len(rice_meds)), rice_meds["median"], color=bar_cols, alpha=0.88)
    ax.set_yticks(range(len(rice_meds)))
    ax.set_yticklabels(rice_meds.index)
    ax.set_xlabel("Median Retail Price (KHR / kg)")
    ax.set_title(f"Retail {staple_comm} Median Price by Province (2020–2026)")
    ax.axvline(rice_ret_v["price_khr"].median(), color="#222", ls="--", lw=1.0, label=f"Overall median: {rice_ret_v['price_khr'].median():,.0f} KHR")
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "obj2_s2_rice_by_province.png")
    plt.close(fig)

    # =======================================================================
    # SUB-PROBLEM 3: Retail vs. Wholesale (paired + unpaired per commodity)
    # =======================================================================
    print("\n=== SUB-PROBLEM 3: RETAIL VS. WHOLESALE (2020–2026) ===")
    ret_df = d20[d20["price_type"] == "Retail"][["date", "market_id", "market", "province", "category", "commodity", "unit", "price_khr", "pct_daily_min_wage"]]
    whl_df = d20[d20["price_type"] == "Wholesale"][["date", "market_id", "commodity", "price_khr", "pct_daily_min_wage"]]
    paired = ret_df.merge(whl_df, on=["date", "market_id", "commodity"], suffixes=("_ret", "_whl"))
    paired["markup_pct"] = ((paired["price_khr_ret"] - paired["price_khr_whl"]) / paired["price_khr_whl"]) * 100.0
    paired["diff_khr"] = paired["price_khr_ret"] - paired["price_khr_whl"]
    paired["diff_pct_wage"] = paired["pct_daily_min_wage_ret"] - paired["pct_daily_min_wage_whl"]

    ws_all = wilcoxon_signed_rank(paired["diff_khr"].to_numpy())
    print(f"Exact matched pairs (date × market × commodity): {len(paired):,}")
    print(f"  Commodities in paired set: {paired['commodity'].nunique()}")
    print(f"  Overall median markup:     {paired['markup_pct'].median():+.2f}% (IQR: {paired['markup_pct'].quantile(0.25):.1f}%–{paired['markup_pct'].quantile(0.75):.1f}%)")
    print(f"  Share where Retail > Whl:  {(paired['diff_khr'] > 0).mean()*100:.1f}%  (Equal: {(paired['diff_khr']==0).mean()*100:.1f}%, Lower: {(paired['diff_khr']<0).mean()*100:.1f}%)")
    print(f"  Wilcoxon signed-rank (all): n_nz={ws_all['n_nonzero']:,}, z={ws_all['z']:.2f}, p={fmt_p(ws_all['p'])}, r_matched={ws_all['r_matched']:.4f}")
    print(f"  Median diff in % daily min wage: {paired['diff_pct_wage'].median():+.2f} percentage points")

    s3_rows = []
    for comm, g in paired.groupby("commodity"):
        if len(g) < 10:
            continue
        ws = wilcoxon_signed_rank(g["diff_khr"].to_numpy())
        s3_rows.append({
            "commodity": comm,
            "category": g["category"].iloc[0],
            "unit": g["unit"].iloc[0],
            "n_pairs": int(len(g)),
            "median_ret_khr": round(float(g["price_khr_ret"].median()), 1),
            "median_whl_khr": round(float(g["price_khr_whl"].median()), 1),
            "median_markup_pct": round(float(g["markup_pct"].median()), 2),
            "iqr_markup_pct": round(float(g["markup_pct"].quantile(0.75) - g["markup_pct"].quantile(0.25)), 2),
            "median_diff_pct_wage": round(float(g["diff_pct_wage"].median()), 2),
            "ws_z": round(ws["z"], 3),
            "ws_p": ws["p"],
            "r_matched": round(ws["r_matched"], 3),
        })
    s3_df = pd.DataFrame(s3_rows)
    s3_df["sig_0.05"] = s3_df["ws_p"] < 0.05
    n_sig_pos = int(((s3_df["sig_0.05"]) & (s3_df["median_markup_pct"] > 0)).sum())
    print(f"  Per-commodity Wilcoxon (n_pairs>=10): {n_sig_pos}/{len(s3_df)} significantly higher Retail > Wholesale (raw α=0.05)")

    print("\nTop 8 highest Retail markup commodities (%):")
    for _, r in s3_df.sort_values("median_markup_pct", ascending=False).head(8).iterrows():
        print(f"  - {r['commodity']:34s}: {r['median_markup_pct']:+5.1f}% (n={int(r['n_pairs']):4,d}, Ret={r['median_ret_khr']:8,.0f} vs Whl={r['median_whl_khr']:8,.0f}, r={r['r_matched']:+.3f})")

    print("\nBottom 5 lowest Retail markup commodities (%):")
    for _, r in s3_df.sort_values("median_markup_pct", ascending=True).head(5).iterrows():
        print(f"  - {r['commodity']:34s}: {r['median_markup_pct']:+5.1f}% (n={int(r['n_pairs']):4,d}, Ret={r['median_ret_khr']:8,.0f} vs Whl={r['median_whl_khr']:8,.0f}, r={r['r_matched']:+.3f})")

    # Markup by category
    cat_markup = (
        paired.groupby("category")["markup_pct"]
        .agg(n="count", median="median", q25=lambda s: s.quantile(0.25), q75=lambda s: s.quantile(0.75))
        .sort_values("median", ascending=True)
    )
    print("\nMedian paired Retail markup % by category:")
    for cat, r in cat_markup.sort_values("median", ascending=False).iterrows():
        print(f"  - {cat:24s}: n={int(r['n']):6,d}, median={r['median']:+5.1f}%, IQR=[{r['q25']:.1f}%, {r['q75']:.1f}%]")

    # Figure 3a: Top 12 + Bottom 6 commodities by median markup %
    s3_sorted = s3_df.sort_values("median_markup_pct")
    show_s3 = pd.concat([s3_sorted.head(6), s3_sorted.tail(12)]).drop_duplicates()
    fig, ax = plt.subplots(figsize=(9.6, 6.4))
    ax.barh(range(len(show_s3)), show_s3["median_markup_pct"], color="#e07a2c", alpha=0.88)
    ax.axvline(paired["markup_pct"].median(), color="#222", ls="--", lw=1.0,
               label=f"All-pairs median: {paired['markup_pct'].median():.1f}%")
    ax.set_yticks(range(len(show_s3)))
    ax.set_yticklabels(show_s3["commodity"])
    ax.set_xlabel("Median Paired Retail Markup Over Wholesale (%)")
    ax.set_title("Retail vs. Wholesale Markup by Commodity (2020–2026, paired)")
    for i, val in enumerate(show_s3["median_markup_pct"]):
        ax.text(val + 0.5, i, f"{val:.1f}%", va="center", fontsize=8.0)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "obj2_s3_retail_wholesale_markup.png")
    plt.close(fig)

    # Figure 3b: Paired markup % by category (IQR + median)
    fig, ax = plt.subplots(figsize=(9.0, 4.6))
    y = np.arange(len(cat_markup))
    ax.hlines(y, cat_markup["q25"], cat_markup["q75"], color="#e07a2c", linewidth=6, alpha=0.5, label="IQR (Q25–Q75)")
    ax.scatter(cat_markup["median"], y, color="#8c3b00", s=70, zorder=3, label="Median")
    ax.set_yticks(y)
    ax.set_yticklabels(cat_markup.index)
    for i, (_, r) in enumerate(cat_markup.iterrows()):
        ax.text(r["q75"] + 0.8, i, f"{r['median']:.1f}%", va="center", fontsize=8.4, color="#8c3b00")
    ax.set_xlabel("Paired Retail Markup Over Wholesale (%)")
    ax.set_title("Retail Markup by Food Category (2020–2026, paired observations)")
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "obj2_s3_markup_by_category.png")
    plt.close(fig)

    # Save metrics JSON
    s2_json = s2_df.assign(
        mw_p=s2_df["mw_p"].map(fmt_p),
    ).to_dict(orient="records")
    s3_json = s3_df.assign(
        ws_p=s3_df["ws_p"].map(fmt_p),
    ).to_dict(orient="records")

    payload = {
        "data_source": "data/cleaned/market_prices.csv",
        "rows_2020plus_clean": int(len(d20)),
        "subproblem_2": {
            "pairs_tested": int(m_s2),
            "direction_counts": dir_counts,
            "median_pct_diff_all": round(float(s2_df["pct_diff_pp_vs_prov"].median()), 2),
            "median_pct_diff_retail": round(float(s2_df.loc[s2_df["price_type"] == "Retail", "pct_diff_pp_vs_prov"].median()), 2),
            "median_pct_diff_wholesale": round(float(s2_df.loc[s2_df["price_type"] == "Wholesale", "pct_diff_pp_vs_prov"].median()), 2),
            "staple_25_province_kw": {
                "commodity": staple_comm,
                "k_provinces": kw_rice["k"],
                "N": kw_rice["N"],
                "H": round(kw_rice["H"], 2),
                "df": kw_rice["df"],
                "p_value": fmt_p(kw_rice["p"]),
                "epsilon_squared": round(kw_rice["epsilon_sq"], 4),
            },
            "commodity_results": s2_json,
        },
        "subproblem_3": {
            "matched_pairs": int(len(paired)),
            "commodities_in_paired": int(paired["commodity"].nunique()),
            "overall_median_markup_pct": round(float(paired["markup_pct"].median()), 2),
            "overall_iqr_markup_pct": [round(float(paired["markup_pct"].quantile(0.25)), 2), round(float(paired["markup_pct"].quantile(0.75)), 2)],
            "share_retail_gt_wholesale_pct": round(float((paired["diff_khr"] > 0).mean() * 100), 2),
            "share_equal_pct": round(float((paired["diff_khr"] == 0).mean() * 100), 2),
            "share_retail_lt_wholesale_pct": round(float((paired["diff_khr"] < 0).mean() * 100), 2),
            "wilcoxon_all": {
                "n_nonzero": ws_all["n_nonzero"],
                "z": round(ws_all["z"], 2),
                "p_value": fmt_p(ws_all["p"]),
                "r_matched": round(ws_all["r_matched"], 4),
            },
            "median_diff_pct_daily_wage": round(float(paired["diff_pct_wage"].median()), 2),
            "commodities_sig_retail_higher": f"{n_sig_pos}/{len(s3_df)}",
            "markup_by_category": cat_markup.round(2).to_dict(orient="index"),
            "commodity_results": s3_json,
        },
    }
    out_path = OUT_DIR / "obj2_subproblems_2_3_metrics.json"
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nSaved metrics to {out_path}")
    print(f"Saved figures to {FIG_DIR}")


if __name__ == "__main__":
    main()
