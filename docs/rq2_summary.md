# RQ2: Food Price Differences & Wage Burden (Summary)

**Notebook:** [`notebooks/rq2.ipynb`](../notebooks/rq2.ipynb)  
**Data:** `data/cleaned/market_prices.csv` (84,184 clean rows, 2020 to 2026; 21 suspect rows dropped)

## 1. Region: Phnom Penh vs. Provincial
- **Test:** Mann-Whitney U on 63 matched `(commodity, price_type)` pairs ($\alpha = 0.05$).
- **Result:** 27/63 higher in Phnom Penh, 5/63 higher in provinces, 31/63 no difference.
- **Median gap:** **+8.41%** Retail, **+7.84%** Wholesale (largest PP premiums in fresh produce: pumpkin +60%, tomatoes +50% to +57%).
- **Rice across 22 provinces:** Kruskal-Wallis $H = 432.87$, $p = 1.43 \times 10^{-78}$, $\epsilon^2 = 0.196$ (cheapest: Tboung Khmum 1,872 KHR/kg; highest: Kratie 2,500 KHR/kg).

## 2. Channel: Retail vs. Wholesale (Paired)
- **Test:** Wilcoxon signed-rank on 41,759 exact `(date, market_id, commodity)` pairs (47 commodities).
- **Result:** **47/47** higher in Retail ($z = 170.62$, $p < 10^{-300}$, $r = 0.998$).
- **Markup:** **+14.29% median** (IQR 7.3% to 25.0%; +1.61 pp of daily min. wage). Steepest in perishables (vegetables & fruits **+21.8%**); lowest in staples (oil **+3.2%**).

## 3. Food Categories (`kg` only, $N = 72{,}240$)
- **Test:** Kruskal-Wallis + Dunn post-hoc (Bonferroni), keeping `L` and `piece` separate.
- **Result:** Combined $H = 44{,}625.85$, $df = 4$, $p < 10^{-300}$, $\epsilon^2 = 0.618$ (10/10 pairs significant).
- **Median KHR/kg (Retail):** meat/fish/eggs **12,000** | pulses/nuts **7,000** | veg/fruits **3,250** | cereals/tubers **2,200** | misc. food **1,422**.

## 4. Cost-Burden Tiers (Chi-Square, $N = 84{,}184$)
- **By region group:** $V = 0.038$ (negligible; PP 39.1% vs. provincial 32.0% `High`).
- **By province:** $V = 0.165$ (highest `High`: Koh Kong **64.8%**, Mondulkiri **53.0%**; lowest excl. Kep: Tboung Khmum **13.4%**).
- **By year:** Spiked in **2022 (40.7% High)**, eased by **2026 (25.6% High)**.
- *Note:* `price_type` and `category` are not tested against `burden_tier` because tiers are computed within `(commodity, price_type)`.
