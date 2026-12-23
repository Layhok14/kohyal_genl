# Project Proposal & Hand-off Brief — Team 01 (`kohyal genl`)

- **Course:** Statistical Data Analysis (CADT)
- **Domain:** Economy & Public Sector
- **Main Tool:** Python
- **GitHub Repository:** https://github.com/Layhok14/kohyal_genl.git
- **Time Series Component:** Yes (time variable in data)

---

## 1. Project Title
**Statistical Analysis of Living Expenses, Inflation Pressures, and Household Purchasing Power in Cambodia**

---

## 2. Team Roster & Contacts
- **Team Leader:** Leng Layhok (https://t.me/Layhok15)
- **Member 1:** Leng Layhok — `IDTB110106`
- **Member 2:** *[Action needed: currently listed as GitHub link in `Teams!G7` — replace with Name & Student ID]*
- **Member 3:** Kong Sophea — `IDTB110245`
- **Member 4:** Keo Kimhong — `IDTB110158`

---

## 3. Research Questions
1. **Trends Over Time:** How have core living-expense prices and indices (food staples, fuel/transport, housing/utilities, and health) changed over time in Cambodia?
2. **Regional & Market Differences:** Do food prices and estimated food-to-wage burdens differ significantly across regions (Phnom Penh vs. provincial regions), market price types (Retail vs. Wholesale), and food categories?
3. **Purchasing Power vs. Inflation:** Do wage increases balance out rising inflation over time in Cambodia, or do prices grow faster than pay?

> *Note (RQ2 scope):* Market-level regional, price-type, and category comparisons use WFP food prices (a core living-expense proxy representing 44.8% of the Phnom Penh CPI basket); non-food categories are analyzed using Phnom Penh CPI indices under RQ1.

---

## 4. Data Sources
- **WFP / MAFF Cambodia Market Price:** https://data.humdata.org/dataset/wfp-food-prices-for-cambodia
- **NIS Monthly Phnom Penh CPI COICOP Sub-Indices:** https://nis.gov.kh/en/consumer-price-index/
- **MLVT Statutory Minimum Wage Benchmarks:** https://mlvt.gov.kh/
- **Dataset Size:** To confirm after cleaning *(ensure final cleaned dataset meets course minimum: ≥ 300 rows and ≥ 8 variables)*

---

## 5. Key Variables
### Response Variables
- `price_std`: Standardized commodity price (KHR/unit)
- `cpi_index`: NIS CPI & COICOP sub-indices
- `expense_to_wage_ratio`: Estimated expense-to-wage burden (%)
- `real_wage_index`: Inflation-adjusted wage index
- `cost_burden_tier`: Categorical burden tier (`Low` / `Moderate` / `High`)

### Predictor Variables
- `year_month`: Time dimension
- `admin1` / `region_group`: Phnom Penh vs. Provincial regions
- `pricetype`: `Retail` vs. `Wholesale`
- `category` / `commodity`: Expense groups
- `min_wage_khr` / `min_wage_usd`: MLVT statutory minimum wage

---

## 6. Planned Statistical Methods (Lectures 01–08)
1. **Descriptive Statistics & EDA:** Unit cleaning/standardization, outlier & distribution plots.
2. **Normality Checks:** Shapiro–Wilk test and Q–Q plots.
3. **Two-Sample Hypothesis Tests:** Welch's t-test and Mann–Whitney U test (comparing regions, market types, and real wage vs. CPI).
4. **Group Comparisons (ANOVA):** One-way ANOVA / Kruskal–Wallis test with Tukey HSD / Dunn post-hoc tests (regions & expense categories).
5. **Categorical Association:** Chi-square test of independence + Cramér's V.
6. **Regression Modeling:** Multiple linear regression.
7. **Time Series Analysis:** Trend analysis and wage–CPI co-movement analysis.

---

## 7. Presentation Availability
- **Available:**
  - Saturday, Dec 26 — 9:30–11:30 AM
  - Saturday, Dec 26 — 1:00–4:00 PM
- **Unavailable:**
  - Thursday, Dec 24 — Morning
  - Friday, Dec 25 — Afternoon

---

## 8. Immediate Action Items & Direction
1. **Update the `Teams` sheet before final proposal sign-off:**
   - **`Teams!G7`:** Replace the GitHub link with Member 2's Name and Student ID.
   - **`Teams!R7`:** Update Dataset Size (`rows × columns`) once data merging/cleaning is complete.
   - **`Teams!W7`:** Set Proposal Status to `Submitted` when ready for lecturer review.
2. **Recommended Team Workflow:**
   - **Data Pipeline (Python):** Ingest WFP, NIS CPI, and MLVT wage tables; standardize units (`price_std`); merge on `year_month` and region; document cleaning steps.
   - **Checkpoint 1 (W13):** Deliver cleaned dataset + descriptive statistics + EDA plots.
   - **Checkpoint 2 (W14):** Complete inferential tests (t-test/Mann–Whitney, ANOVA/Kruskal–Wallis, Chi-square, regression) and time-series co-movement analysis.
   - **Final Deliverables (W15):** 10–15 page PDF report (including contribution table & AI-use statement), reproducible Python code + cleaned data on GitHub, and 10-minute presentation.
