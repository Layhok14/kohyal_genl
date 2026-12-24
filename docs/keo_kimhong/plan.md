# RQ3 — Analysis Plan & Checklist

**Owner:** Keo Kimhong · **Status:** Complete  
**Results:** [`rq3_purchasing_power.md`](./rq3_purchasing_power.md) · **Decisions:** [`hypothesis_test_decision.md`](./hypothesis_test_decision.md)

## Structure of `notebooks/rq3_purchasing_power.ipynb`

- **Part 0:** Load & join `monthly_master.csv` + `min_wage.csv` (246 months, 2006-01 to 2026-06), validation checks, missingness plot.
- **Part A:** Long-run cumulative % change (CPI vs. nominal minimum wage) + real wage table.
- **Part B1:** Monthly `gap_pp` EDA, Shapiro–Wilk + Q–Q, Wilcoxon signed-rank (primary) + paired $t$-test (secondary), effect sizes, conclusion.
- **Summary:** Verdict and limitations.

## Checklist

- [x] Scope agreed (A + B1 only; optional checks deferred)
- [x] Results, test choices, and limitations documented
- [x] `scipy` added to `requirements.txt`
- [x] Notebook restructured and executed end to end
- [x] Old `rq3_eda_*.png` replaced with `rq3_0_*.png`, `rq3_A_*.png`, `rq3_B_*.png`
- [x] Final write-up saved to `docs/keo_kimhong/rq3_purchasing_power.md`
