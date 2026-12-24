# Project Overview

**Team 01 (`kohyal genl`)** | Statistical Data Analysis (CADT)  
**Title:** Statistical Analysis of Living Expenses, Inflation Pressures, and Household Purchasing Power in Cambodia

## Team
- **Leng Layhok** (`IDTB110106`, team leader)
- **Horn Koemhoing** (data QC, RQ1)
- **Kong Sophea** (`IDTB110245`, RQ2)
- **Keo Kimhong** (`IDTB110158`, RQ3)

## Research questions
1. **Trends (RQ1):** How have living-expense prices and indices (food, fuel/transport, housing/utilities, health) changed over time?
2. **Differences (RQ2):** Do food prices differ by region (Phnom Penh vs. provinces), price type (Retail vs. Wholesale), and food category? *(Food proxy = 44.8% of the Phnom Penh CPI basket; non-food CPI indices are covered in RQ1.)*
3. **Purchasing power (RQ3):** Do wage increases keep up with inflation, or do prices grow faster than pay?

## Data sources
- **WFP / MAFF Cambodia Market Prices:** https://data.humdata.org/dataset/wfp-food-prices-for-cambodia
- **NIS Monthly Phnom Penh CPI (COICOP):** https://nis.gov.kh/en/consumer-price-index/
- **MLVT Statutory Minimum Wage Benchmarks:** https://mlvt.gov.kh/

## Key variables
- **Responses:** `price_std` (KHR/unit), `cpi_index`, `expense_to_wage_ratio` (%), `real_wage_index`, `cost_burden_tier` (`Low` / `Moderate` / `High`)
- **Predictors:** `year_month`, `admin1` / `region_group`, `pricetype`, `category` / `commodity`, `min_wage_khr` / `min_wage_usd`

## Methods used (Lectures 01 to 08)
- Descriptive stats, EDA, unit standardization, and outlier checks
- Normality checks (Shapiro-Wilk, Q-Q plots) and independence checks (Durbin-Watson)
- Two-sample and paired tests (t-test, Mann-Whitney U, Wilcoxon signed-rank)
- Multi-group comparisons (Kruskal-Wallis + Dunn post-hoc with Bonferroni correction)
- Categorical association (Chi-square + Cramér's V)
- Time-series trends and wage-CPI co-movement

## Presentation
- **Available:** Saturday, Dec 26 (9:30 to 11:30 AM or 1:00 to 4:00 PM)
- **Repo:** https://github.com/Layhok14/kohyal_genl.git
