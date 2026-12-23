# RQ3 — Decision, Scope and Limitations

**Research question:** Do wage increases keep up with inflation, or do prices grow faster than pay?

**Owner:** Keo Kimhong
**Status:** Scope agreed — primary analysis limited to Sub-question A (long-run, descriptive) and Sub-question B1 (paired month-to-month test)
**Data:** `data/cleaned/` only — `monthly_master.csv` joined with `min_wage.csv` on `date` (246 months, 2006-01 → 2026-06). `data/raw/` is read-only.

---

## 0. Objective

To determine whether Cambodia's statutory minimum wage has kept pace with consumer inflation — or whether prices have grown faster than pay — over January 2006 to June 2026, using Phnom Penh all-items CPI as the price measure.

Operational definitions:

- **Wage:** statutory monthly minimum wage (`min_wage_base_usd`, USD, set by MLVT Prakas); `min_wage_with_allowances_usd` only as a sensitivity.
- **Prices:** Phnom Penh all-items CPI (`cpi_all_items`); YoY inflation = `inflation_yoy_pct`.
- **Month-to-month gap:** `gap_pp = wage_yoy_pct − inflation_yoy_pct` (percentage points).
- **Long-run cumulative change:** from the first observation (2006-01 = 0%):
  `(value_t / value_2006-01 − 1) × 100`.
- **Real statutory minimum wage:** `real_min_wage_usd = min_wage_base_usd / cpi_all_items × 100` (2006 USD).
- **Paired sample:** 234 months with usable YoY values (2007-01 → 2026-06); 2006 lacks a prior year.

---

## 1. What we can claim

1. **Long run (2006–2026):** the nominal statutory minimum wage rose faster than Phnom Penh CPI — **+366.7%** ($45 → $210) vs **+130.9%** (index 95.606 → 220.769) — so its purchasing power increased: real statutory minimum wage **+102.1%** ($47.07 → $95.12), a ratio of **2.02×** its January 2006 level. With mandatory allowances (sensitivity): nominal **+354.0%** ($50 → $227).
2. **Month to month:** each month is a matched pair (same 12-month window) with paired difference `gap_pp = wage_yoy_pct − inflation_yoy_pct`, n = 234. Hypotheses: paired t H₀ mean `gap_pp` = 0 vs H₁ ≠ 0; Wilcoxon signed-rank H₀ median `gap_pp` = 0 vs H₁ ≠ 0 (two-sided, α = 0.05). Shapiro–Wilk rejects normality of the paired differences (W = 0.871, p = 3.6×10⁻¹³), so the **Wilcoxon signed-rank** test is primary: **W = 8334, p ≈ 1.8×10⁻⁷**; median gap **+1.95 pp**, rank-biserial = 0.394. Secondary paired t-test: **t(233) = 5.15, p ≈ 5.6×10⁻⁷**, mean gap +4.56 pp (95% CI 2.81 to 6.30 pp), Cohen's d = 0.337. These reject H₀ and the positive sign shows statutory minimum-wage growth exceeded inflation in the typical month. Effect size: rank-biserial 0.394 is a **medium positive** effect — positive gaps made up about **70%** of the signed-rank weight (148 positive vs 86 negative months); Cohen's d 0.337 is **small-to-medium**, with the mean +4.56 pp pulled up by outlier revision months, so the median +1.95 pp is the better typical-month magnitude.
3. **Frequency (descriptive):** statutory minimum-wage growth was at least equal to inflation in **148 of 234 months (63.2%)**.

**Verdict:** over the full period (Jan 2006–Jun 2026) and in the typical month, the statutory minimum wage kept up with and outpaced Phnom Penh inflation: real statutory minimum wage +102.1% and median monthly statutory minimum-wage–inflation gap +1.95 pp (Wilcoxon p ≈ 1.8×10⁻⁷; 63.2% of months statutory minimum-wage growth ≥ inflation). This claim applies to the stated window and series; it is exact descriptive arithmetic plus a paired test, not a causal or population claim.

---

## 2. Limitations

- **Nominal statutory minimum wage measure:** statutory monthly minimum wage base only; not average, informal, or sectoral earnings. Mandatory allowances are only a sensitivity, not a substitute for household earnings.
- **Fixed window, not a sample:** full observed overlap Jan 2006–Jun 2026 (246 months; 234 paired YoY months from 2007-01; 2026 partial Jan–Jun). Not a random sample of months, households, or countries; periods before 2006 and after Jun 2026 are unavailable. No population or out-of-window generalisation.
- **Serial dependence:** monthly CPI and statutory minimum-wage growth are autocorrelated; paired Wilcoxon/t p-values treat months as independent and are therefore anticonservative. Results are descriptive/conditional inference about this series; no autocorrelation-adjusted or bootstrap inference is reported.
- **Deterministic wage path:** the wage is set by statutory Prakas revisions (17 distinct levels; 16 revision steps; 52 months with 0% YoY growth), not a randomly sampled variable.
- **Price measure:** Phnom Penh all-items CPI — an urban average, not a low-income or household-specific consumption basket. Food is available as a separate CPI sub-index; WFP item prices are sparse medians and are not used in the core tests (4 months have zero WFP rows: 2025-01, 2025-02, 2026-04, 2026-05).
- **Coverage gaps:** `min_wage.csv` runs to 2026-12, but 2026-07 → 12 have no CPI and are excluded. Informal wages cover only 2013-04 → 2020-02 (81 months) and cannot represent current informal pay.
- **No source verification:** MLVT minimum-wage values have no raw source file in `data/raw/`; verify against the official Prakas before the final report.
- **Scope:** descriptive and associational, not causal, not an equilibrium/policy-effect claim. No time-series modelling (ARIMA/ADF is outside Lectures 01–08 and the team's current analysis scope).

---

## 3. Agreed scope and decisions

| Item | Decision |
|---|---|
| Primary blocks | **A (long-run, descriptive)** + **B1 (paired test on `gap_pp`)** |
| Percentages vs index | Report cumulative **% change from Jan 2006 = 0%**; index (2006-01 = 100) kept only as intermediate calculation |
| B1 primary test | Wilcoxon signed-rank (normality rejected); paired t-test secondary with Cohen's d and 95% CI |
| A optional monthly Wilcoxon | Deferred — optional later (not part of current answer) |
| B2 one-proportion z-test | Deferred — optional later |
| Out of scope (deleted) | Era/period group tests, chi-square association, COICOP category tests, multiple regression, trend/co-movement, informal-wage comparison, consumption baskets/cycles |
| Time series (Lecture 08) | Not used; revisit only if the course rubric requires it after the lecture is studied |

### Optional checks (deferred, not in current answer)

- **A monthly Wilcoxon** on 234 twelve-month log-growth differences (`log(wage_t/wage_{t−12}) − log(CPI_t/CPI_{t−12})`): H₀ median difference = 0; W = 8383, p ≈ 2.3×10⁻⁷; mean +0.039 log points; caveat overlapping windows. An annual year-end version (n = 19) gives p = 0.26, so this is only a secondary check.
- **B2 one-proportion z-test** (`wage_beats_inflation` vs 0.5): 148/234 = 63.2%; z = 4.05, p ≈ 5.1×10⁻⁵; 95% CI 57.1%–69.4%; caveat assumes independent monthly Bernoulli observations.

---

## 4. Reproduction and validation

- Notebook: `notebooks/rq3_purchasing_power.ipynb`
- Inputs: `data/cleaned/monthly_master.csv`, `data/cleaned/min_wage.csv`
- Checks already in notebook Part 0: 246 unique sorted months; inner join matches 246/246 rows; real statutory minimum-wage formula matches; wage YoY agrees between files (rounding); data types.
- Run: `uv run --with-requirements notebooks/requirements.txt jupyter lab`
