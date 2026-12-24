# kohyal_genl — Living Expenses, Inflation & Purchasing Power in Cambodia





##Folder structure
```
processed/  first processed version (only the minimum wage table is used)
cleaned/    final clean data: use this for all analysis
proposal/     proposal.md (the full project proposal)
AGENTS.md     short project summary for AI agents
docs/         one folder per analyst for their analysis write-up
  leng_layhok/  kong_sophea/  keo_kimhong/  member2/
notebooks/    3 consolidated RQ notebooks + STYLE_GUIDE.md
  archive/    older split, practice, data-QC, and scratch notebooks
figures/      exported plots used in the report and slides
scripts/      reusable Python scripts
submit/       final presentation deck (TEAM01_KOHYAL_GENL.pdf)
```

## Active analysis notebooks

- **RQ1 (Trends):** `notebooks/objective1_trends.ipynb`
- **RQ2 (Differences):** `notebooks/obj2_complete.ipynb`
- **RQ3 (Purchasing power):** `notebooks/rq3_purchasing_power.ipynb`

## Key insights (from final presentation slides)

- **RQ1 — Living-expense trends (2006–2026):** Food led inflation at **+201.9%**, far ahead of housing/utilities (**+59.5%**), health (**+48.6%**), and volatile transport (**+32.7%**), with the sharpest annual shock in **2008 (+52% food inflation)**. Average monthly change differs from 0 for food ($p < 0.001$), housing/utilities ($p = 0.002$), and health ($p < 0.001$), but not transport ($p = 0.335$). Food also changes differently from every other group (paired $t$-test: $p \le 0.022$) and shows significant seasonality across months (Kruskal–Wallis $p < 0.001$).
- **RQ2 — Food price differences (2020–2026, $N = 84{,}184$):**
  - *Region:* Phnom Penh is significantly higher than provinces by **+8.41% median** (Retail, $r = 0.877$, $p = 1.71 \times 10^{-4}$) and **+7.84% median** (Wholesale, $r = 0.785$, $p = 1.74 \times 10^{-4}$); retail rice alone varies strongly across 22 provinces ($H = 432.87$, $\varepsilon^2 = 0.196$).
  - *Channel:* Retail exceeds Wholesale on **47/47 commodities** (**92.8%** of 41,759 exact pairs) with a **+14.29% median markup** ($z = 170.62$, $p < 10^{-300}$, $r = 0.998$), steepest in perishable produce (e.g., vegetables & fruits **+21.8%**) vs. staples (oil **+3.2%**).
  - *Category:* Strong price hierarchy within both `kg` ($H = 44{,}625.85$, $\varepsilon^2 = 0.618$, $10/10$ Dunn pairs sig.) and `L` ($H = 2{,}750.68$, $\varepsilon^2 = 0.491$, $3/3$ Dunn pairs sig.), with protein/dairy costing far more than cereals and tubers. Cost burden peaked in **2022 (40.7% high-burden)** and is highest in remote/coastal provinces such as Koh Kong (**64.8%**) and Mondulkiri (**53.0%**).
- **RQ3 — Purchasing power (2006–2026):** Statutory minimum wage grew **+366.7%** (\$45 → \$210), outpacing Phnom Penh headline CPI (**+130.9%**), so real purchasing power roughly doubled (**+102.1%**). Paired month-to-month tests reject equal growth (rank-biserial **$r = 0.394$**, medium positive effect), with wage growth $\ge$ inflation in **63.2%** of months. *Caveat:* applies to statutory minimum wages and Phnom Penh CPI only, not informal pay or household-specific food baskets.

## Rebuild the clean data

`notebooks/archive/friend_data_qc_eda.ipynb` makes `data/cleaned/` from the raw files. `notebooks/archive/data_overview.ipynb` describes the result.

```bash
uv run --with-requirements requirements.txt jupyter lab
```

## Notes on the sources

- **WFP prices:** monthly prices from 2003 by province, market, commodity and price type.
- **CPI:** IMF series from 2006, plus May and June 2026 from NIS. Phnom Penh only.
- **MLVT minimum wage:** there is no raw source file. Check the values against the official Prakas.

See `data/overview_data.md` for details.
