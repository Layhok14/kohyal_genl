# Objective 2 — Food Categories & Cost Burden

**Data:** `data/cleaned/market_prices.csv` (84,184 clean rows, 2020–2026; 72,240 `kg`-only; 21 suspect rows dropped)  
**Script:** [`scripts/obj2_categories_burden.py`](../../scripts/obj2_categories_burden.py) · **Metrics:** [`obj2_subproblems_4_5_metrics.json`](./obj2_subproblems_4_5_metrics.json) · **Figures:** `figures/obj2_s4_*.png`, `figures/obj2_s5_*.png`

## 1. Price Differences by Food Category (`kg` only)

Data are heavily skewed, so we use **Kruskal–Wallis** + **Dunn post-hoc (Bonferroni)** and $\epsilon^2$. `L` and `piece` items are excluded from the `kg` test.

| Scope | $k$ | $N$ | $H$ ($df=4$) | $p$-value | $\epsilon^2$ | Sig. Dunn pairs |
|---|---:|---:|---:|---:|---:|---:|
| Retail | 5 | 36,037 | 22,632.35 | `< 1e-300` | **0.628** | 9 / 10 |
| Wholesale | 5 | 36,203 | 22,322.19 | `< 1e-300` | **0.617** | 10 / 10 |
| Combined | 5 | 72,240 | 44,625.85 | `< 1e-300` | **0.618** | 10 / 10 |

- Only non-significant pair (Retail): `miscellaneous food` vs. `cereals and tubers` ($p_{\text{bonf}} = 1.000$).
- `pct_daily_min_wage` gives nearly the same effect sizes ($\epsilon^2 = 0.620$–$0.632$).

| Category | Retail Median (IQR) KHR/kg | Wholesale Median (IQR) KHR/kg |
|---|---:|---:|
| Miscellaneous food | 1,422 (616) | 1,100 (512) |
| Cereals & tubers | 2,200 (500) | 2,000 (479) |
| Vegetables & fruits | 3,250 (1,983) | 2,600 (1,500) |
| Pulses & nuts | 7,000 (4,069) | 6,000 (3,931) |
| Meat, fish & eggs | 12,000 (11,000) | 10,766 (10,667) |

![Food Prices by Category (kg-only)](../../figures/obj2_s4_category_price_kg.png)

### Descriptive daily-wage burden (all 7 categories, mixed units)

*Caution: compares 1 reported unit per item (e.g., 1 egg vs. 1 kg meat vs. 1 L milk), not an equal household basket.*

| Category | Units | Median % of daily min. wage |
|---|---|---:|
| Milk & dairy | L | 40.2% |
| Meat, fish & eggs | kg, piece | 27.2% |
| Pulses & nuts | kg | 20.2% |
| Oil & fats | L | 17.0% |
| Vegetables & fruits | kg | 9.4% |
| Cereals & tubers | kg | 6.8% |
| Miscellaneous food | L, kg | 4.6% |

![Wage Burden by Category (Descriptive)](../../figures/obj2_s4_category_pct_wage.png)

## 2. Burden Tier Associations (Chi-Square)

| Test | $N$ | $\chi^2$ | $df$ | $p$-value | Cramér's $V$ |
|---|---:|---:|---:|---:|---:|
| `burden_tier × region_group` (2020–26) | 84,184 | 122.24 | 2 | `2.86e-27` | **0.038** (negligible) |
| `burden_tier × province` (2020–26) | 84,184 | 4,562.92 | 48 | `< 1e-300` | **0.165** (small) |
| `burden_tier × year` (2020–26) | 84,184 | 1,212.74 | 12 | `3.12e-252` | **0.085** (small) |
| `burden_tier × year` (2006–26) | 90,491 | 5,182.62 | 40 | `< 1e-300` | **0.169** (small) |

- **PP vs. Provincial:** Negligible overall effect ($V = 0.038$), though PP has more `High`-burden rows (**39.1%** vs. **32.0%**).
- **By province ($V = 0.165$):** Highest `High`-burden share in **Koh Kong (64.8%)**, **Mondulkiri (53.0%)**, and **Preah Sihanouk (49.6%)**; lowest in **Tboung Khmum (13.4%)** (*excludes Kep, $n = 4$*).
- **By year:** Spiked in **2022 (40.7% High)**, then eased to **2026 (25.6% High, 47.2% Low)**.
- **Not tested directly:** `price_type` ($V = 0.004$) and `category` ($V = 0.057$) are flat *by construction* because `burden_tier` is computed within `(commodity, price_type)`.

![Burden Tier by Region Group](../../figures/obj2_s5_burden_by_region_group.png)
![Burden Tier by Province](../../figures/obj2_s5_burden_by_province.png)
![Burden Tier by Year](../../figures/obj2_s5_burden_by_year.png)
