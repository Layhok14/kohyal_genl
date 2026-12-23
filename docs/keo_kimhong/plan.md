# RQ3 Analysis Plan — Do Wage Increases Keep Up With Inflation?

**Research question:** Do wage increases keep up with inflation, or do prices grow faster than pay?

**Owner:** Keo Kimhong
**Status:** Scope agreed — implement Sub-question A (long-run, descriptive) and B1 (paired month-to-month test). Optional/deferred work is listed separately.
**Data:** `data/cleaned/` only (`data/raw/` read-only): `monthly_master.csv` joined with `min_wage.csv` on `date` → 246 months (2006-01 → 2026-06), 234 usable paired YoY months (2007-01 → 2026-06).
**Decisions and limitations:** see `docs/keo_kimhong/hypothesis_test_decision.md`.

---

## 1. Objective

To determine whether Cambodia's statutory minimum wage has kept pace with consumer inflation — or whether prices have grown faster than pay — over January 2006 to June 2026, using Phnom Penh all-items CPI as the price measure.

Operational definitions:

- Wage: statutory monthly minimum wage base (`min_wage_base_usd`); with-allowances as sensitivity only.
- Prices: Phnom Penh all-items CPI (`cpi_all_items`); YoY inflation `inflation_yoy_pct`.
- Gap: `gap_pp = wage_yoy_pct − inflation_yoy_pct`.
- Long-run: cumulative % change from 2006-01 = 0%: `(value_t / value_2006-01 − 1) × 100`.
- Real statutory minimum wage: `real_min_wage_usd = min_wage_base_usd / cpi_all_items × 100`.

---

## 2. What we can claim

- **Long run (2006–2026):** nominal statutory minimum wage +366.7% ($45 → $210) vs Phnom Penh CPI +130.9%; real statutory minimum wage +102.1% ($47.07 → $95.12), 2.02× its Jan 2006 level. Allowance sensitivity: nominal +354.0% ($50 → $227).
- **Typical month:** median `gap_pp` = +1.95 pp, mean +4.56 pp (95% CI 2.81 to 6.30), n = 234. Shapiro–Wilk W = 0.871, p = 3.6×10⁻¹³ → Wilcoxon signed-rank primary W = 8334, p ≈ 1.8×10⁻⁷, rank-biserial 0.394; paired t secondary t(233) = 5.15, p ≈ 5.6×10⁻⁷, Cohen's d 0.337. Reject H₀ gap = 0; sign positive → statutory minimum-wage growth exceeded inflation in the typical month.
- **Frequency (descriptive):** statutory minimum-wage growth ≥ inflation in 148/234 months = 63.2%.

---

## 3. Limitations to state with the result

- Nominal statutory minimum wage measure: statutory minimum wage base only; not average, informal or sectoral earnings; allowances sensitivity only.
- Fixed window, not a sample: 2006-01–2026-06 (246 months; 234 paired YoY months; 2026 partial Jan–Jun); no population/out-of-window inference; before 2006 and after Jun 2026 unavailable.
- Serial dependence: monthly observations are autocorrelated; paired Wilcoxon/t p-values are anticonservative; results are descriptive/conditional inference.
- Deterministic wage path: 17 distinct statutory levels, 16 revision steps, 52 zero-YoY months.
- Price measure: Phnom Penh all-items CPI (urban average, not a low-income/household basket); WFP item prices sparse (zero rows 2025-01, 2025-02, 2026-04, 2026-05) and not used in core tests.
- Coverage gaps: min_wage 2026-07 → 12 has no CPI (excluded); informal wages only 2013-04 → 2020-02.
- MLVT wage values need verification against official Prakas (no raw file).
- Descriptive/associational, not causal or equilibrium; no time-series modelling (Lecture 08 not yet studied; revisit only if rubric requires).

---

## 4. Out of scope (deleted from current analysis)

- Era/period group tests, chi-square association, COICOP category comparison, multiple regression, trend/co-movement, informal-wage comparison, consumption baskets and wage-adjustment cycles.
- Time-series methods (Lecture 08): not used.
- Optional later only: A monthly paired Wilcoxon on 12-month growth differences; B2 one-proportion z-test; age/allowance sensitivity write-up. Not part of the current answer.

---

## 5. Notebook plan (`notebooks/rq3_purchasing_power.ipynb`)

- **Header:** title, objectives, data, roadmap, 8-step workflow, quick reference.
- **Part 0 · Data & analysis table:** load, join, validation checks, derived columns, missingness plot.
- **Part A · Long-run 2006–2026:** cumulative % change plot (CPI vs nominal statutory minimum wage, Jan 2006 = 0%), endpoint table and findings. No formal test.
- **Part B1 · Month-to-month gap:** EDA plots (YoY lines, distributions, scatter single colour), Shapiro–Wilk + Q–Q, Wilcoxon primary + paired t secondary with CI/effect sizes, report-format conclusion.
- **Summary:** verdict for the fixed 2006–2026 window and typical-month scope, limitations block above.
- **Figures:** delete old `figures/rq3_eda_*.png`; output new question-scoped `figures/rq3_A_*.png` / `figures/rq3_B_*.png` (plus Part 0 missingness).
- **Run:** `/home/KIMHONG/miniconda3/bin/python` (pandas 3.0.3, scipy 1.18.0); notebook requirements add `scipy`.

---

## 6. Checklist

- [x] Scope agreed: A + B1 only; optional items deferred
- [x] Objective, claimable results and limitations documented
- [x] Update `notebooks/requirements.txt` (add `scipy`)
- [x] Restructure notebook markdown to Part 0 / A / B1 / Summary; remove era/C/D content
- [x] Implement Part A cumulative %, plots and endpoint table
- [x] Implement Part B1 EDA, normality, Wilcoxon + paired t, effect sizes, conclusion
- [x] Delete old `figures/rq3_eda_*.png`; produce new figures
- [x] Run notebook end to end and verify numbers
- [x] Write `docs/keo_kimhong/rq3_purchasing_power.md`
