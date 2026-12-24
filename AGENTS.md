# AGENTS.md — Project Context for AI Agents

> Read this first. Full proposal: [`proposal/proposal.md`](./proposal/proposal.md).

## What this project is
Team 01 (`kohyal genl`) course project for **Statistical Data Analysis (CADT)**.
Title: **Statistical Analysis of Living Expenses, Inflation Pressures, and Household Purchasing Power in Cambodia.**

We test whether Cambodian household purchasing power keeps up with inflation by combining market prices, CPI, and minimum wage data.

- **Language:** Python (pandas, scipy/statsmodels, matplotlib/seaborn)
- **Repo:** https://github.com/Layhok14/kohyal_genl.git
- **Team leader:** Leng Layhok · Members: Horn Koemhoing, Kong Sophea, Keo Kimhong

## Research questions
1. **Trends:** How have living-expense prices/indices (food, fuel/transport, housing/utilities, health) changed over time?
2. **Differences:** Do food prices differ by region (Phnom Penh vs. provinces), price type (Retail vs. Wholesale), and food category? *(Food proxy = 44.8% of Phnom Penh CPI basket; non-food CPI indices are covered in RQ1.)*
3. **Purchasing power:** Do wage increases keep up with inflation, or do prices grow faster than pay?

## Data sources
| Source | Content | Link |
|---|---|---|
| WFP / MAFF (HDX) | Commodity market prices by market/region | https://data.humdata.org/dataset/wfp-food-prices-for-cambodia |
| NIS | Monthly Phnom Penh CPI + COICOP sub-indices | https://nis.gov.kh/en/consumer-price-index/ |
| MLVT | Statutory minimum wage benchmarks | https://mlvt.gov.kh/ |

**Merge keys:** `year_month` + region. **Course minimum for cleaned data:** ≥ 300 rows and ≥ 8 variables.

## Key variables
- **Responses:** `price_std` (KHR/unit), `cpi_index`, `expense_to_wage_ratio` (%), `real_wage_index`, `cost_burden_tier` (Low/Moderate/High)
- **Predictors:** `year_month`, `admin1` / `region_group`, `pricetype`, `category` / `commodity`, `min_wage_khr` / `min_wage_usd`

## Planned methods (Lectures 01–08)
1. Descriptive stats & EDA (unit standardization, outliers, distributions)
2. Normality: Shapiro–Wilk, Q–Q plots
3. Two-sample: Welch's t-test / Mann–Whitney U
4. Groups: one-way ANOVA / Kruskal–Wallis + Tukey HSD / Dunn post-hoc
5. Categorical: Chi-square independence + Cramér's V
6. Multiple linear regression
7. Time series: trend analysis, wage–CPI co-movement

Choose parametric vs. non-parametric tests based on normality results, and report both effect sizes and p-values.

## Timeline
The team will finish the whole project in **4–5 days, by about Dec 22–23, 2026**. Work fast and focus on the final deliverables:
- Cleaned dataset with descriptive stats and EDA plots
- All inferential tests, regression, and time-series analysis
- 10–15 page PDF report (with contribution table & AI-use statement)
- Reproducible code and cleaned data on GitHub
- 10-minute presentation (Sat Dec 26, 9:30–11:30 AM or 1:00–4:00 PM)

## Open items
- `Teams!G7`: replace the GitHub link with Member 2's name and student ID
- `Teams!R7`: fill in dataset size (rows × cols) after cleaning
- `Teams!W7`: set proposal status to `Submitted`

## Repo layout (`kohyal_genl/`)
- `data/raw/`: original source files. Treat them as read-only.
- `data/processed/`: first processed version. Only `mlvt_minimum_wage_monthly.csv` is used; it must be checked against the MLVT Prakas.
- `data/cleaned/`: final clean data for all analysis, made from `data/raw/` by `notebooks/archive/friend_data_qc_eda.ipynb`
- `proposal/`: the full project proposal
- `docs/<analyst>/`: each analyst's analysis write-up
- `notebooks/`: 3 active notebooks (`objective1_trends.ipynb`, `obj2_complete.ipynb`, `rq3_purchasing_power.ipynb`) + `STYLE_GUIDE.md`
- `notebooks/archive/`: older split, practice, data-QC, and scratch notebooks
- `figures/`, `scripts/`, `submit/`

## Rules for agents
- Keep the pipeline reproducible: raw data is read-only, cleaning steps are scripted and documented, and outputs are written to a separate cleaned file.
- Standardize units before comparing prices (convert to KHR per standard unit → `price_std`).
- Only use methods from Lectures 01–08 unless the team asks for more.
- Don't invent data. If a source is missing or unavailable, say so.
