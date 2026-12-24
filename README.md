# Living Expenses, Inflation & Purchasing Power in Cambodia

**Team 01 (`kohyal genl`)** · Statistical Data Analysis (CADT)  
We combine WFP market prices (2003–2026), Phnom Penh CPI (2006–2026), and MLVT minimum wages (2006–2026) to test whether pay keeps up with inflation.

## Key insights

- **RQ1 — Trends (2006–2026):** Food led inflation at **+201.9%**, far ahead of housing/utilities (**+59.5%**), health (**+48.6%**), and transport (**+32.7%**). Biggest annual shock: **2008 (+52% food inflation)**. Mean monthly change differs from 0 for food, housing/utilities, and health ($p \le 0.002$), not transport ($p = 0.335$). Food moves differently from every other group ($p \le 0.022$) and is seasonal ($p < 0.001$).
- **RQ2 — Food price differences (2020–2026, $N = 84{,}184$):**
  - **Region:** Phnom Penh is **+8.41% higher** in Retail ($r = 0.877$) and **+7.84% higher** in Wholesale ($r = 0.785$) than provinces. Retail rice alone varies strongly across 22 provinces ($\varepsilon^2 = 0.196$).
  - **Channel:** Retail exceeds Wholesale on **47/47 items** (**+14.29% median markup**, $r = 0.998$), steepest in perishables (vegetables & fruits **+21.8%**) vs. staples (oil **+3.2%**).
  - **Category:** Strong price hierarchy within both `kg` ($\varepsilon^2 = 0.618$) and `L` ($\varepsilon^2 = 0.491$). Cost burden peaked in **2022 (40.7% high-burden)** and is highest in **Koh Kong (64.8%)** and **Mondulkiri (53.0%)**.
- **RQ3 — Purchasing power (2006–2026):** Statutory minimum wage rose **+366.7%** (\$45 → \$210) vs. Phnom Penh CPI **+130.9%**, so real purchasing power roughly doubled (**+102.1%**). Wage growth ≥ inflation in **63.2%** of months (Wilcoxon $p \approx 1.8 \times 10^{-7}$, $r = 0.394$). *Caveat: statutory minimum wage & Phnom Penh CPI only, not informal pay or household baskets.*

## Active notebooks (1 per research question)

| Question | Notebook |
|---|---|
| RQ1 — Trends | [`notebooks/objective1_trends.ipynb`](notebooks/objective1_trends.ipynb) |
| RQ2 — Differences | [`notebooks/obj2_complete.ipynb`](notebooks/obj2_complete.ipynb) |
| RQ3 — Purchasing power | [`notebooks/rq3_purchasing_power.ipynb`](notebooks/rq3_purchasing_power.ipynb) |

## Repository layout

```text
data/
  raw/        original source files (read-only)
  processed/  earlier processed tables (only min wage is reused)
  cleaned/    final clean data used by all notebooks
notebooks/    3 active RQ notebooks + STYLE_GUIDE.md
  archive/    old split, practice, data-QC, and scratch notebooks
docs/         analyst write-ups & HTML slides
figures/      exported charts for report and slides
scripts/      reusable Python scripts
proposal/     project proposal
submit/       final presentation deck (TEAM01_KOHYAL_GENL.pdf)
```

## Quick start

```bash
uv run --with-requirements requirements.txt jupyter lab
```

To rebuild `data/cleaned/` from raw files, run [`notebooks/archive/friend_data_qc_eda.ipynb`](notebooks/archive/friend_data_qc_eda.ipynb). See [`data/overview_data.md`](data/overview_data.md) for dataset details.

## Notes on sources

- **WFP prices:** monthly, 2003–2026, by province, market, commodity, and price type.
- **CPI:** IMF series (2006–2026) + NIS May–Jun 2026 (Phnom Penh only).
- **MLVT minimum wage:** no raw file in `data/raw/`; verify against official Prakas.
