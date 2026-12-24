# RQ3 — Do Wage Increases Keep Up With Inflation?

**Owner:** Keo Kimhong · **Notebook:** [`notebooks/rq3_purchasing_power.ipynb`](../../notebooks/rq3_purchasing_power.ipynb)  
**Data:** `data/cleaned/monthly_master.csv` + `min_wage.csv` (246 months, 2006-01 to 2026-06; 234 paired YoY months from 2007-01)  
**Figures:** `figures/rq3_0_missingness.png`, `rq3_A_cumulative_pct.png`, `rq3_B_*.png`

## Short answer

Yes — for the **statutory minimum wage vs. Phnom Penh all-items CPI (2006–2026)**, wages grew faster than prices. Real minimum wage roughly doubled (**+102.1%**), and monthly wage growth exceeded inflation in **63.2%** of months (median gap **+1.95 pp**, Wilcoxon $p \approx 1.8 \times 10^{-7}$).

## Part A — Long-run change (2006–2026, descriptive)

| Metric | 2006-01 | 2026-06 | Change | Ratio |
|---|---:|---:|---:|---:|
| Phnom Penh CPI (all items) | 95.606 | 220.769 | **+130.9%** | 2.31× |
| Nominal min. wage (USD/month) | $45 | $210 | **+366.7%** | 4.67× |
| Real min. wage (2006 USD) | $47.07 | $95.12 | **+102.1%** | 2.02× |

*Allowance sensitivity:* nominal wage with mandatory allowances rose **+354.0%** ($50 → $227).

## Part B1 — Monthly gap (paired test, $n = 234$)

`gap_pp = wage_yoy_pct − inflation_yoy_pct` (range: −35.57 to +59.64 pp; 148 positive vs. 86 negative months).

- **Normality:** Shapiro–Wilk rejects normality ($W = 0.871$, $p = 3.6 \times 10^{-13}$) → use **Wilcoxon signed-rank** as primary; paired $t$-test as cross-check.

| Test | Statistic | p-value | Effect size / typical gap | Decision ($\alpha = 0.05$) |
|---|---:|---:|---|---|
| **Wilcoxon signed-rank (primary)** | $W = 8{,}334$ | $1.8 \times 10^{-7}$ | Median **+1.95 pp**, $r_{rb} = 0.394$ (medium) | Reject $H_0$ |
| Paired $t$-test (secondary) | $t(233) = 5.15$ | $5.6 \times 10^{-7}$ | Mean **+4.56 pp** (95% CI 2.81–6.30), $d = 0.337$ | Reject $H_0$ |

The mean (+4.56 pp) is pulled up by sharp wage-revision months, so the **median (+1.95 pp)** better represents a typical month.

## Limitations

- **Wage measure:** statutory minimum wage base only — not informal, average, or sectoral pay.
- **Price measure:** Phnom Penh all-items CPI (urban average), not a low-income or rural food basket.
- **Series effects:** fixed 2006–2026 window with autocorrelated months and 16 stepwise wage revisions (52 months at 0% YoY), so p-values are descriptive, not causal or population proof.
- **Gaps & verification:** `min_wage.csv` lacks a raw source file in `data/raw/` (verify against official Prakas); 2026-07 to 2026-12 lack CPI; informal wages only cover 2013-04 to 2020-02.

## Run

```bash
uv run --with-requirements requirements.txt jupyter lab
# or execute headless:
jupyter nbconvert --to notebook --execute --inplace notebooks/rq3_purchasing_power.ipynb
```

See also: [`hypothesis_test_decision.md`](./hypothesis_test_decision.md) (scope decisions) and [`plan.md`](./plan.md) (completed checklist).
