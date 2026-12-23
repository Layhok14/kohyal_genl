# RQ3 — Do Wage Increases Keep Up With Inflation?

**Owner:** Keo Kimhong
**Notebook:** `notebooks/rq3_purchasing_power.ipynb`
**Figures:** `figures/rq3_0_missingness.png`, `figures/rq3_A_cumulative_pct.png`, `figures/rq3_B_distributions.png`, `figures/rq3_B_scatter.png`, `figures/rq3_B_normality.png`, `figures/rq3_B_hypothesis_test.png`

---

## Objective

How have living-expense prices and household purchasing power changed? Specifically: **Do wage increases keep up with inflation, or do prices grow faster than pay?**

**Operational scope.** Cambodia's statutory monthly minimum wage (MLVT Prakas, USD base) compared with Phnom Penh all-items consumer inflation (CPI, YoY), monthly, January 2006 to June 2026. Two parts:

- **Part A — long-run 2006–2026:** descriptive cumulative % change and real statutory minimum-wage path (exact arithmetic on the complete monthly series; no formal test required).
- **Part B1 — month-to-month:** paired test of `gap_pp = wage_yoy_pct − inflation_yoy_pct` across 234 usable YoY months (2007-01 → 2026-06).

Data: `data/cleaned/monthly_master.csv` joined with `data/cleaned/min_wage.csv` on `date` (246 months; inner join matches 246/246 rows; `data/raw/` untouched). All derived columns are computed in memory; cleaned files are not modified. Validation assertions pass (month grid, join, real statutory minimum-wage formula, statutory minimum-wage growth agreement between files, informal-wage medians).

---

## Part A — Long-run 2006–2026 (descriptive)

Baseline: Jan 2006 = 0% cumulative change. Real statutory minimum wage is the nominal statutory minimum wage deflated by CPI (2006 USD).

| Metric | 2006-01 | 2026-06 | Cumulative change | Ratio |
|---|---:|---:|---:|---:|
| CPI all items | 95.606 | 220.769 | **+130.9%** | 2.31× |
| Nominal statutory minimum wage (USD/month) | $45 | $210 | **+366.7%** | 4.67× |
| Real statutory minimum wage (2006 USD) | $47.07 | $95.12 | **+102.1%** | 2.02× |

**What the plot compares.** Plot A1 shows cumulative % change since Jan 2006 = 0% for Phnom Penh all-items CPI (blue, continuous) and the statutory minimum wage (orange, stepwise).

- **Long run (Jan 2006 → Jun 2026):** CPI all items rose from **95.606 to 220.769** (**2.31×**, +130.9%); the statutory minimum wage rose from **$45 to $210** (**4.67×**, +366.7%).
- **How much it can buy:** because `4.67 ÷ 2.31 = 2.02`, the Jun 2026 statutory minimum wage can buy **about 2.02 times as much of the same Phnom Penh CPI basket as the Jan 2006 statutory minimum wage — roughly twice as much**.
- **Scope:** exact arithmetic for this observed monthly series and fixed window; Phnom Penh all-items CPI only; statutory minimum wage only; descriptive, not causal or a population estimate.

**Takeaway:** over 2006–2026 the statutory minimum wage rose **2.02× as fast as** Phnom Penh CPI (+366.7% vs +130.9%), so the Jun 2026 minimum wage can buy **about twice** the CPI basket it could buy in Jan 2006.
---

## Part B1 — Month-to-month gap (paired hypothesis test)

**Why a paired test (H₀/H₁).** Each month supplies one matched pair (statutory minimum-wage growth, inflation; same 12-month window), and the paired difference is `gap_pp = wage_yoy_pct − inflation_yoy_pct`; n = **234** pairs (2007-01 → 2026-06).
- **Paired t-test (parametric):** H₀: mean `gap_pp` = 0 vs H₁: mean `gap_pp` ≠ 0; assumes approximately normal paired differences.
- **Wilcoxon signed-rank (non-parametric, primary):** H₀: median `gap_pp` = 0 vs H₁: median `gap_pp` ≠ 0; two-sided α = 0.05.
- Why Wilcoxon primary: Shapiro–Wilk on the paired differences rejects normality (**W = 0.871, p = 3.6×10⁻¹³**), so the paired t-test assumption fails; paired t is reported as secondary.

**EDA.** Usable paired months: 234. Gap range −35.57 to +59.64 pp; median **+1.95 pp**, mean **+4.56 pp**, SD 13.53. Statutory minimum-wage growth ≥ inflation in **148/234 months (63.2%)**.

**Assumption check.** Shapiro–Wilk on `gap_pp`: **W = 0.871, p = 3.6×10⁻¹³** → normality rejected → **Wilcoxon signed-rank is primary**; paired t-test reported as secondary. Two-panel diagnostic (histogram + normal curve; normal Q–Q plot) saved to `figures/rq3_B_normality.png`.

| Test | Result | Effect size / CI | Decision |
|---|---|---|---|
| **Wilcoxon signed-rank (primary)** | W = 8334, **p ≈ 1.8×10⁻⁷** | median gap **+1.95 pp**; rank-biserial = **0.394** | Reject H₀ |
| **Paired t-test (secondary)** | t(233) = 5.15, **p ≈ 5.6×10⁻⁷** | mean gap **+4.56 pp**, 95% CI **2.81 to 6.30 pp**; Cohen's d = **0.337** | Reject H₀ |

**Hypothesis-test plot.** `figures/rq3_B_hypothesis_test.png` shows the null distribution, gold 5% rejection region, pink p-value region, and teal observed statistic for the primary Wilcoxon signed-rank test (normal approximation: z = −5.22, p ≈ 1.8×10⁻⁷) and the secondary paired t-test (df = 233: t = 5.15, p ≈ 5.6×10⁻⁷). Both observed statistics lie far inside the rejection region; the pink p-value tails are visually negligible at this scale.

**Direction:** the positive median gap shows statutory minimum-wage growth exceeded Phnom Penh CPI inflation in the typical month.

**Report-format conclusion.** A paired Wilcoxon signed-rank test (primary, because Shapiro–Wilk rejected normality of the paired gap: W = 0.871, p = 3.6×10⁻¹³) rejected H₀ that the median monthly statutory minimum-wage–inflation gap is zero: median **+1.95 percentage points** (n = 234; W = 8334, p ≈ 1.8×10⁻⁷). The rank-biserial correlation was **0.394**, a **medium positive effect**: positive gaps (statutory minimum-wage growth > Phnom Penh CPI inflation) made up about **70%** of the signed-rank weight, consistent with 148 positive vs 86 negative months (63.2% of months with wage growth ≥ inflation). The secondary paired t-test agreed: mean gap **+4.56 pp**, 95% CI **2.81 to 6.30**, t(233) = 5.15, p ≈ 5.6×10⁻⁷, Cohen's d = 0.34 (small-to-medium); the mean is pulled up by outlier revision months, so the median **+1.95 pp** is the better typical-month magnitude. Caveat: months are serially dependent and the statutory wage is stepwise, so this is descriptive inference about this observed series, not causal or population proof.

---

## Verdict for RQ3

**Verdict:** over the full period (Jan 2006–Jun 2026) and in the typical month, the statutory minimum wage kept up with and outpaced Phnom Penh inflation: real statutory minimum wage +102.1% and median monthly statutory minimum-wage–inflation gap +1.95 pp (Wilcoxon p ≈ 1.8×10⁻⁷; 63.2% of months statutory minimum-wage growth ≥ inflation). This claim applies to the stated window and series; it is exact descriptive arithmetic plus a paired test, not a causal or population claim.

---

## Limitations

- **Nominal statutory minimum wage measure:** statutory monthly minimum wage base only; not average, informal or sectoral earnings. Mandatory allowances are only a sensitivity.
- **Fixed window, not a sample:** full observed overlap Jan 2006–Jun 2026 (246 months; 234 paired YoY months from 2007-01; 2026 partial Jan–Jun). Not a random sample of months, households or countries; before 2006 and after Jun 2026 are unavailable; no population or out-of-window generalisation.
- **Serial dependence:** monthly CPI and statutory minimum-wage growth are autocorrelated; paired Wilcoxon/t p-values treat months as independent and are therefore anticonservative. Results are descriptive/conditional inference about this series; no autocorrelation-adjusted or bootstrap inference is reported.
- **Deterministic wage path:** the wage is set by statutory Prakas revisions (17 distinct levels; 16 revision steps; 52 months with 0% YoY growth), not a randomly sampled variable.
- **Price measure:** Phnom Penh all-items CPI — an urban average, not a low-income or household-specific consumption basket. Food is available as a separate CPI sub-index; WFP item prices are sparse medians and not used in the core tests (4 months have zero WFP rows: 2025-01, 2025-02, 2026-04, 2026-05).
- **Coverage gaps:** `min_wage.csv` runs to 2026-12, but 2026-07 → 12 have no CPI and are excluded. Informal wages cover only 2013-04 → 2020-02 (81 months) and cannot represent current informal pay.
- **No source verification:** MLVT minimum-wage values have no raw source file in `data/raw/`; verify against the official Prakas before the final report.
- **Scope:** descriptive and associational, not causal or equilibrium; no time-series modelling. Optional checks (A monthly Wilcoxon, B2 one-proportion z-test) and period/category/cycle/regression analyses are deferred and not part of this answer.

---

## Reproduction

```bash
uv run --with-requirements notebooks/requirements.txt jupyter lab
```

The executed notebook and figures in this repository were produced with the `pydata-book` conda environment (pandas 3.0.3, scipy 1.18.0):

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/rq3_purchasing_power.ipynb
```
