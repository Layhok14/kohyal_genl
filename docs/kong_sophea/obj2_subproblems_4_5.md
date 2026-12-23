# Objective 2 — Sub-problems 4 & 5: Category Differences and Burden Tier Associations

- **Data source:** `data/cleaned/market_prices.csv` (90,820 rows total; 21 suspect rows dropped; **84,184 clean rows in 2020–2026**; **72,240 kg-only clean rows in 2020–2026**)
- **Script:** [`scripts/obj2_categories_burden.py`](../../scripts/obj2_categories_burden.py)
- **Metrics JSON:** [`docs/kong_sophea/obj2_subproblems_4_5_metrics.json`](./obj2_subproblems_4_5_metrics.json)
- **Figures:** `figures/obj2_s4_*.png`, `figures/obj2_s5_*.png`

---

## Sub-problem 4: Differences Across Expense Categories (Multi-Group)

### Method & Data Hygiene
- **Mixed-unit guard:** For price comparisons (`price_khr`), only the **5 categories measured in `kg`** are tested together (`miscellaneous food`, `cereals and tubers`, `vegetables and fruits`, `pulses and nuts`, `meat, fish and eggs`). `piece` (eggs) and `L` (milk/dairy, oil/fats, liquid misc. food) are excluded from the inferential test.
- **Normality check:** Distributions are strongly skewed (max `|skewness|`: 2.04–2.15 raw, 1.27–1.31 after log transform), so the **non-parametric Kruskal–Wallis H-test** (tie-corrected) is used, followed by **Dunn's pairwise post-hoc test with Bonferroni correction** and **epsilon-squared ($\epsilon^2$)** effect size.

### Kruskal–Wallis Results (`price_khr`, kg-only, 2020–2026)

| Scope | $k$ | $N$ | Kruskal–Wallis $H$ | $df$ | $p$-value | $\epsilon^2$ (effect) | Dunn sig. pairs |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Retail** | 5 | 36,037 | 22,632.35 | 4 | `< 1e-300` | **0.6280** (large) | **9 / 10** |
| **Wholesale** | 5 | 36,203 | 22,322.19 | 4 | `< 1e-300` | **0.6166** (large) | **10 / 10** |
| **Combined** | 5 | 72,240 | 44,625.85 | 4 | `< 1e-300` | **0.6178** (large) | **10 / 10** |

- **Retail only non-significant pair:** `miscellaneous food` vs. `cereals and tubers` ($z = 0.241$, $p_{\text{bonf}} = 1.000$). Every other category pair differs significantly.
- **Wholesale & Combined:** All 10 pairwise category differences are statistically significant after Bonferroni correction.
- **`pct_daily_min_wage` on the same kg-only subset:** Nearly identical effect size (Retail $\epsilon^2 = 0.6324$, Wholesale $\epsilon^2 = 0.6202$, Combined $\epsilon^2 = 0.6216$, all $p < 10^{-300}$).

### Median Prices by Category (kg-only, KHR/kg, 2020–2026)

| Category | Retail $n$ | Retail Median (IQR) | Wholesale $n$ | Wholesale Median (IQR) |
|---|---:|---:|---:|---:|
| `miscellaneous food` | 2,437 | 1,422 (616) | 2,419 | 1,100 (512) |
| `cereals and tubers` | 2,578 | 2,200 (500) | 2,715 | 2,000 (479) |
| `vegetables and fruits` | 19,898 | 3,250 (1,983) | 19,905 | 2,600 (1,500) |
| `pulses and nuts` | 1,624 | 7,000 (4,069) | 1,692 | 6,000 (3,931) |
| `meat, fish and eggs` | 9,500 | 12,000 (11,000) | 9,472 | 10,766 (10,667) |

![Food Prices by Category (kg-only)](../../figures/obj2_s4_category_price_kg.png)

### Descriptive Wage Burden Across All 7 Categories (Mixed Units — Caution)

> **Unit caveat:** Unit sizes differ (e.g., 1 piece of egg vs. 1 kg of meat or 1 L of oil/milk). This ranking is descriptive per reported unit, not an equal household basket share.

| Category | Units | $n$ | Median % of Daily Min. Wage | IQR |
|---|---|---:|---:|---:|
| `milk and dairy` | L | 737 | 40.2% | 36.2%–44.6% |
| `meat, fish and eggs` | kg, piece | 25,317 | 27.2% | 3.3%–50.1% |
| `pulses and nuts` | kg | 3,316 | 20.2% | 17.1%–28.9% |
| `oil and fats` | L | 3,585 | 17.0% | 15.5%–18.8% |
| `vegetables and fruits` | kg | 39,803 | 9.4% | 7.1%–12.6% |
| `cereals and tubers` | kg | 5,293 | 6.8% | 6.2%–7.8% |
| `miscellaneous food` | L, kg | 6,133 | 4.6% | 3.4%–14.9% |

![Wage Burden by Category (Descriptive)](../../figures/obj2_s4_category_pct_wage.png)

---

## Sub-problem 5: Categorical Burden Association (Chi-Square)

### Chi-Square Tests of Independence

| Test | $N$ | $\chi^2$ | $df$ | $p$-value | Cramér's $V$ (label) | Min. Exp. | Exp. < 5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `burden_tier × region_group` (2020–2026) | 84,184 | 122.24 | 2 | `2.860e-27` | **0.0381** (negligible) | 939.9 | 0.0% |
| `burden_tier × province` (2020–2026) | 84,184 | 4,562.92 | 48 | `< 1e-300` | **0.1646** (small) | 1.3 | 4.0% |
| `burden_tier × year` (2020–2026) | 84,184 | 1,212.74 | 12 | `3.118e-252` | **0.0849** (small) | 1,850.2 | 0.0% |
| `burden_tier × year` (2006–2026) | 90,491 | 5,182.62 | 40 | `< 1e-300` | **0.1692** (small) | 36.6 | 0.0% |

### Key Findings

1. **Phnom Penh vs. Provincial (`region_group`):** Statistically significant due to large $N$, but **negligible** overall association ($V = 0.0381$). Still, Phnom Penh has a higher share of `High`-burden observations (**39.1%**) and fewer `Low`-burden observations (**25.2%**) than Provincial markets (**32.0% High**, **34.7% Low**).
   ![Burden Tier by Region Group](../../figures/obj2_s5_burden_by_region_group.png)

2. **Across Provinces (`province`):** Much stronger association ($V = 0.1646$) than the binary Phnom Penh vs. Provincial split.
   - **Data caveat:** `Kep` has only **$n = 4$** rows (`min_exp = 1.3`, 4.0% of cells `< 5`), so exclude it when ranking provinces.
   - **Highest `High`-burden share:** Koh Kong (64.8%, $n=494$), Mondulkiri (53.0%, $n=1,554$), Preah Sihanouk (49.6%, $n=2,260$), Ratanakiri (48.4%, $n=1,962$), Stung Treng (45.6%, $n=3,143$).
   - **Lowest `High`-burden share (excl. Kep):** Tboung Khmum (13.4%, $n=1,998$), Banteay Meanchey (22.9%, $n=5,189$), Kampong Cham (23.0%, $n=6,908$), Kampong Chhnang (23.4%, $n=5,304$).
   ![Burden Tier by Province](../../figures/obj2_s5_burden_by_province.png)

3. **Over Time (`year`, 2020–2026):** Clear 2022 price-burden spike (**40.65% High**, **25.64% Low**), followed by steady improvement through 2026 (**25.55% High**, **47.19% Low**).
   ![Burden Tier by Year](../../figures/obj2_s5_burden_by_year.png)

### Sanity Checks (Why `price_type` and `category` Were Not Tested Directly)
Because `burden_tier` is constructed within each `(commodity, price_type)` group:
- `burden_tier × price_type`: $\chi^2 = 1.22$, $df = 2$, $p = 0.544$, $V = 0.0038$ — completely flat **by construction**.
- `burden_tier × category`: $\chi^2 = 542.26$, $df = 12$, $p = 2.21\times 10^{-108}$, $V = 0.0568$ — negligible **by construction**.
