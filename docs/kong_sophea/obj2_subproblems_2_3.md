# Objective 2 — Sub-problems 2 & 3: Regional & Price-Type Comparisons

- **Data source:** `data/cleaned/market_prices.csv` (21 suspect rows dropped; **84,184 clean rows in 2020–2026**)
- **Script:** [`scripts/obj2_region_pricetype.py`](../../scripts/obj2_region_pricetype.py)
- **Notebook:** [`notebooks/archive/obj2_subproblems_2_3.ipynb`](../../notebooks/archive/obj2_subproblems_2_3.ipynb) *(archived; consolidated into [`notebooks/obj2_complete.ipynb`](../../notebooks/obj2_complete.ipynb))*
- **Metrics JSON:** [`docs/kong_sophea/obj2_subproblems_2_3_metrics.json`](./obj2_subproblems_2_3_metrics.json)

---

## Sub-problem 2: Phnom Penh vs. Provincial (2-Group Comparison)

### Method
- Compared `price_khr` **within each `(commodity, price_type)`** pair with $n_{\text{PP}} \ge 10$ and $n_{\text{Prov}} \ge 10$ (**63 pairs** in 2020–2026) so units and products are never mixed.
- Primary test: **Mann–Whitney U** (tie-corrected, two-sided) with **rank-biserial correlation ($r_{rb}$)** effect size (raw unadjusted $\alpha = 0.05$; interpret borderline results cautiously across 63 comparisons).
- Secondary reference: Welch's $t$-test & Cohen's $d$ (reported in the JSON/notebook).

### Key Findings
- **Direction summary (raw $\alpha = 0.05$):**
  - **27 / 63** pairs significantly **higher in Phnom Penh**
  - **5 / 63** pairs significantly **higher in Provincial**
  - **31 / 63** pairs **no significant difference**
- **Median gap (PP vs. Provincial):** **+7.84%** overall (**+8.41%** Retail, **+7.84%** Wholesale).
- **Largest Phnom Penh premiums** (fresh produce dominates):
  - `Pumpkin` (Retail): **+60.0%** (`4,000` vs `2,500` KHR/kg, $r_{rb} = +0.695$, $p = 1.41\times 10^{-4}$)
  - `Amaranth (spineless, fresh)` (Wholesale): **+58.3%** (`4,750` vs `3,000` KHR/kg, $r_{rb} = +0.391$, $p = 0.0255$)
  - `Tomatoes (red, ripe)` (Wholesale): **+57.1%** (`5,500` vs `3,500` KHR/kg, $r_{rb} = +0.677$, $p = 1.13\times 10^{-4}$)
  - `Tomatoes (red, ripe)` (Retail): **+50.0%** (`6,000` vs `4,000` KHR/kg, $r_{rb} = +0.661$, $p = 1.59\times 10^{-4}$)
  - `Papaya (green)` (Wholesale): **+50.0%** (`1,500` vs `1,000` KHR/kg, $r_{rb} = +0.590$, $p = 7.15\times 10^{-4}$)
  - `Soybeans` (Wholesale): **+36.0%** (`3,400` vs `2,500` KHR/kg, $r_{rb} = +0.541$, $p = 3.39\times 10^{-5}$)
  - `Sweet potatoes (orange)` (Retail): **+30.0%** (`3,250` vs `2,500` KHR/kg, $r_{rb} = +0.635$, $p = 4.94\times 10^{-4}$)
  - `Wax gourd` (Retail): **+29.6%** (`3,240` vs `2,500` KHR/kg, $r_{rb} = +0.466$, $p = 2.44\times 10^{-9}$)
- **Notable Provincial-higher item:** `Groundnuts` (Wholesale): **−5.6%** (`8,500` PP vs `9,000` Prov, $r_{rb} = -0.519$, $p = 4.52\times 10^{-6}$).

![Retail Price Gap: Phnom Penh vs. Provincial](../../figures/obj2_s2_pp_vs_prov_diff.png)

### Optional Deeper Slice: Provincial Rice Prices (Kruskal–Wallis)
- **Retail `Rice (mixed, low quality)`** across **22 provinces** ($n \ge 10$ each, $N = 2,210$):
  - **$H = 432.87$, $p = 1.43 \times 10^{-78}$, $\epsilon^2 = 0.1960$ (large)**.
  - Cheapest 3: **Tboung Khmum** (1,872 KHR/kg), **Battambang** (2,000), **Kampot** (2,000).
  - Most expensive 3: **Kratie** (2,500 KHR/kg), **Banteay Meanchey** (2,450), **Takeo** (2,400).

![Retail Rice Price by Province](../../figures/obj2_s2_rice_by_province.png)

---

## Sub-problem 3: Retail vs. Wholesale (Paired 2-Group Comparison)

### Method
- Matched exact **`(date, market_id, commodity)`** pairs where both Retail and Wholesale exist in 2020–2026: **41,759 matched pairs** across **47 commodities**.
- Computed **% markup** $= \frac{\text{Retail} - \text{Wholesale}}{\text{Wholesale}} \times 100$ and ran **Wilcoxon signed-rank tests** (overall and per commodity, raw $\alpha = 0.05$).

### Key Findings
- **47 / 47 commodities** are **significantly higher in Retail than Wholesale** (raw $\alpha = 0.05$).
- **All-pairs summary:**
  - Median markup: **+14.29%** (IQR: **7.3%–25.0%**)
  - Retail > Wholesale in **92.8%** of pairs, equal in **7.1%**, lower in only **0.1%**
  - Wilcoxon signed-rank: $z = 170.62$, $p < 10^{-300}$, matched rank-biserial **$r = 0.9977$**
  - Median difference in wage burden: **+1.61 percentage points** of daily minimum wage
- **Highest markups (perishable produce):** `Papaya (green)` (**+42.9%**), `Mango (ripe)` (**+33.3%**), `Pumpkin` (**+29.4%**), `Bottle gourd` / `Amaranth` / `Bananas` / `Wax gourd` (**+25.0%**).
- **Lowest markups (standardized staples):** `Oil (vegetable)` (**+3.2%**), `Rice (mixed, low quality)` (**+6.5%**), `Meat (chicken)` (**+7.2%**), `Fish (snake head, dry)` (**+7.2%**).

![Retail vs. Wholesale Markup by Commodity](../../figures/obj2_s3_retail_wholesale_markup.png)

### Median Paired Markup by Category

| Category | Matched Pairs | Median Markup | IQR |
|---|---:|---:|---:|
| `vegetables and fruits` | 19,778 | **+21.8%** | 14.5%–33.3% |
| `miscellaneous food` | 3,054 | **+17.6%** | 11.1%–25.0% |
| `milk and dairy` | 363 | **+13.3%** | 7.1%–25.0% |
| `pulses and nuts` | 1,608 | **+9.1%** | 6.4%–11.1% |
| `meat, fish and eggs` | 12,606 | **+8.7%** | 5.9%–12.5% |
| `cereals and tubers` | 2,569 | **+7.2%** | 4.5%–11.1% |
| `oil and fats` | 1,781 | **+3.2%** | 1.9%–4.2% |

![Retail Markup by Food Category](../../figures/obj2_s3_markup_by_category.png)
