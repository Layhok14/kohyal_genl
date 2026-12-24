# RQ3: Purchasing Power (Summary)

**Notebook:** [`notebooks/rq3.ipynb`](../notebooks/rq3.ipynb)  
**Data:** `data/cleaned/monthly_master.csv` + `min_wage.csv` (246 months, 2006-01 to 2026-06; 234 paired YoY months from 2007-01)

## Short answer
Yes. From 2006 to 2026, Cambodia's **statutory minimum wage** outpaced **Phnom Penh all-items CPI**, roughly doubling in real purchasing power (**+102.1%**).

## Long-run change (2006 to 2026, descriptive)

| Metric | 2006-01 | 2026-06 | Change | Ratio |
|---|---:|---:|---:|---:|
| Phnom Penh CPI (all items) | 95.606 | 220.769 | **+130.9%** | 2.31x |
| Nominal min. wage (USD/month) | $45 | $210 | **+366.7%** | 4.67x |
| Real min. wage (2006 USD) | $47.07 | $95.12 | **+102.1%** | 2.02x |

*With mandatory allowances (sensitivity):* nominal wage rose **+354.0%** ($50 to $227).

## Monthly gap test (`gap_pp = wage_yoy_pct - inflation_yoy_pct`, $n = 234$)
Shapiro-Wilk rejects normality ($W = 0.871$, $p = 3.6 \times 10^{-13}$), so **Wilcoxon signed-rank** is primary (paired $t$-test as cross-check).

| Test | Statistic | p-value | Typical gap / effect | Decision |
|---|---:|---:|---|---|
| **Wilcoxon (primary)** | $W = 8{,}334$ | $1.8 \times 10^{-7}$ | Median **+1.95 pp**, $r_{rb} = 0.394$ | Reject $H_0$ |
| Paired $t$ (secondary) | $t(233) = 5.15$ | $5.6 \times 10^{-7}$ | Mean **+4.56 pp**, $d = 0.337$ | Reject $H_0$ |

Wage growth kept up with or beat inflation in **148/234 months (63.2%)**.

## Limitations
- Statutory minimum wage base only (not informal or sectoral pay); Phnom Penh urban CPI only.
- Fixed 2006 to 2026 window with autocorrelated months and 16 stepwise wage revisions. Results are descriptive, not causal.
- Verify MLVT wage values against official Prakas (no raw file in `data/raw/`).
