# RQ1: Living-Expense Trends (Summary)

**Notebook:** [`notebooks/rq1.ipynb`](../notebooks/rq1.ipynb)  
**Data:** `data/cleaned/monthly_master.csv` (246 months, 2006-01 to 2026-06; Phnom Penh CPI)

## Total price change (Jan 2006 to Jun 2026)

| Group | Jan 2006 | Jun 2026 | Total change | Avg. / year |
|---|---:|---:|---:|---:|
| **Food** | 93.2 | 281.4 | **+201.9%** | +5.6% |
| **Housing/utilities** | 96.5 | 154.0 | **+59.5%** | +2.3% |
| **Health** | 98.4 | 146.3 | **+48.6%** | +2.0% |
| **Transport** | 96.4 | 127.9 | **+32.7%** | +1.4% |
| *All items (reference)* | 95.6 | 220.8 | *+130.9%* | *+4.2%* |

Biggest annual shock: **2008**, when food inflation peaked at **+52.4%**.

## Assumption checks
- Raw CPI levels are strongly autocorrelated (Durbin-Watson 0.05 to 0.09), so tests run on **monthly % change** ($n = 245$, DW 1.09 to 1.96) instead of raw index values.
- Shapiro-Wilk rejects normality for the monthly changes, so Wilcoxon cross-checks and a 2010+ sensitivity check are reported alongside t-tests.

## Hypothesis tests ($\alpha = 0.05$)

### 1. Is there a price trend? (One-sample t-test, mean monthly % change $\ne 0$)

| Group | Mean % / mo | $t$ ($df = 244$) | $p$-value | Cohen's $d$ | Robustness (of 6 versions) |
|---|---:|---:|---:|---:|---|
| **Food** | +0.46% | 5.48 | `< 0.001` | 0.35 | Firm (6/6) |
| **Housing/utilities** | +0.20% | 3.17 | `0.002` | 0.20 | Mostly firm (5/6) |
| **Health** | +0.16% | 3.47 | `< 0.001` | 0.22 | Firm (6/6) |
| **Transport** | +0.14% | 0.97 | `0.335` | 0.06 | Not shown (1/6) |

### 2. Did food rise faster than other groups? (Paired t-test on monthly % change)

| Comparison | Mean diff (pp) | $t$ ($df = 244$) | $p$-value | Cohen's $d$ | Robustness (of 6 versions) |
|---|---:|---:|---:|---:|---|
| **Food minus Housing/utilities** | +0.27 | 3.54 | `< 0.001` | 0.23 | Firm (6/6) |
| **Food minus Health** | +0.30 | 3.20 | `0.002` | 0.20 | Firm (6/6) |
| **Food minus Transport** | +0.32 | 2.30 | `0.022` | 0.15 | Period-dependent (3/6) |

### 3. Is there seasonality across calendar months? (19 full years)
- **Food:** Kruskal-Wallis $H = 36.8$, $p < 0.001$, $\eta^2 = 0.12$ (Friedman $\chi^2 = 32.1$, $p < 0.001$, $W = 0.15$). Significant pairs: Apr vs. Nov ($p = 0.002$) and Aug vs. Nov ($p = 0.004$). Depends on period (not significant from 2015 onward).
- **Non-food groups:** No seasonality shown (Housing $p = 0.610$, Health $p = 0.230$, Transport $p = 0.168$).

## Takeaway & limitations
Food and health prices clearly rose, housing/utilities very likely did too, and food rose faster than both in every test version. Transport moved up and down without a steady trend. Note that CPI covers Phnom Penh only and monthly observations are not strictly independent.
