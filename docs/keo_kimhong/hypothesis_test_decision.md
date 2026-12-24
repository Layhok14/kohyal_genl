# RQ3 — Scope Decisions & Test Choices

**Owner:** Keo Kimhong · **Full results:** [`rq3_purchasing_power.md`](./rq3_purchasing_power.md)

## Agreed scope

| Item | Decision |
|---|---|
| Primary analysis | **Part A** (long-run cumulative % change) + **Part B1** (paired test on `gap_pp`) |
| Baseline | Jan 2006 = 0% cumulative change (index kept only to calculate ratios) |
| B1 primary test | **Wilcoxon signed-rank** (Shapiro–Wilk rejected normality, $W = 0.871$, $p = 3.6 \times 10^{-13}$) |
| B1 cross-check | Paired $t$-test with Cohen's $d$ and 95% CI |
| Deferred (optional) | Monthly Wilcoxon on 12-month log growth; one-proportion $z$-test (`wage_beats_inflation` vs. 50%) |
| Out of scope | Era tests, chi-square, COICOP group tests, regression, informal-wage comparisons, ARIMA/ADF (Lecture 08) |

## Optional checks (not part of headline answer)

- **12-month log-growth Wilcoxon ($n = 234$):** $W = 8{,}383$, $p \approx 2.3 \times 10^{-7}$ (mean +0.039 log pts). Annual year-end version ($n = 19$): $p = 0.26$.
- **One-proportion $z$-test (148/234 = 63.2% vs. 50%):** $z = 4.05$, $p \approx 5.1 \times 10^{-5}$, 95% CI 57.1%–69.4% (assumes independent months).

## Key limitations

Statutory minimum wage base only; Phnom Penh urban CPI only; fixed 2006–2026 window; autocorrelated monthly series with stepwise wage revisions; MLVT values need Prakas verification.
