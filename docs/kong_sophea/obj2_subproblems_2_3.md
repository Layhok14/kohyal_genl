# Objective 2 — Regional & Price-Type Comparisons

**Data:** `data/cleaned/market_prices.csv` (84,184 clean rows, 2020–2026; 21 suspect rows dropped)  
**Script:** [`scripts/obj2_region_pricetype.py`](../../scripts/obj2_region_pricetype.py) · **Metrics:** [`obj2_subproblems_2_3_metrics.json`](./obj2_subproblems_2_3_metrics.json)  
**Notebooks:** archived [`obj2_subproblems_2_3.ipynb`](../../notebooks/archive/obj2_subproblems_2_3.ipynb), consolidated in [`obj2_complete.ipynb`](../../notebooks/obj2_complete.ipynb)

## 1. Phnom Penh vs. Provincial

- **Method:** Compared `price_khr` within each `(commodity, price_type)` pair with $n \ge 10$ in both groups (**63 pairs**). Primary test: **Mann–Whitney U** + rank-biserial $r_{rb}$ (raw $\alpha = 0.05$).
- **Result:** **27/63** higher in Phnom Penh, **5/63** higher in provinces, **31/63** no significant difference.
- **Median gap:** **+7.84%** overall (**+8.41%** Retail, **+7.84%** Wholesale).
- **Largest PP premiums:** Pumpkin Retail (**+60.0%**), Amaranth Wholesale (**+58.3%**), Tomatoes Wholesale/Retail (**+57.1% / +50.0%**), Green papaya Wholesale (**+50.0%**).
- **Notable provincial-higher item:** Groundnuts Wholesale (**−5.6%**).

![Retail Price Gap: Phnom Penh vs. Provincial](../../figures/obj2_s2_pp_vs_prov_diff.png)

### Provincial rice slice (Kruskal–Wallis)

- Retail `Rice (mixed, low quality)` across **22 provinces** ($N = 2{,}210$): **$H = 432.87$, $p = 1.43 \times 10^{-78}$, $\epsilon^2 = 0.196$ (large)**.
- **Cheapest:** Tboung Khmum (1,872 KHR/kg), Battambang (2,000), Kampot (2,000).
- **Most expensive:** Kratie (2,500 KHR/kg), Banteay Meanchey (2,450), Takeo (2,400).

![Retail Rice Price by Province](../../figures/obj2_s2_rice_by_province.png)

## 2. Retail vs. Wholesale (Paired)

- **Method:** **41,759 exact `(date, market_id, commodity)` pairs** across **47 commodities**; Wilcoxon signed-rank test on paired markup.
- **Result:** **47/47 commodities** significantly higher in Retail ($z = 170.62$, $p < 10^{-300}$, matched **$r = 0.9977$**).
- **Typical markup:** **+14.29% median** (IQR: 7.3%–25.0%); Retail > Wholesale in **92.8%** of pairs (equal 7.1%, lower 0.1%); **+1.61 pp** daily minimum-wage burden.
- **Highest markups (perishables):** Green papaya (+42.9%), ripe mango (+33.3%), pumpkin (+29.4%).
- **Lowest markups (staples):** Vegetable oil (+3.2%), low-quality rice (+6.5%), chicken (+7.2%), dry snakehead fish (+7.2%).
