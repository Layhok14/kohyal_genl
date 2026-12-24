# Living Expenses, Inflation & Purchasing Power in Cambodia

**Team 01 (`kohyal genl`)** | Statistical Data Analysis (CADT)  
We combine WFP market prices (2003 to 2026), Phnom Penh CPI (2006 to 2026), and MLVT minimum wages (2006 to 2026) to test whether pay keeps up with inflation.

## Key insights

- **RQ1 (Trends, 2006 to 2026):** Food led inflation at **+201.9%**, far ahead of housing/utilities (**+59.5%**), health (**+48.6%**), and transport (**+32.7%**). Biggest annual shock: **2008 (+52% food inflation)**. Mean monthly change differs from 0 for food, housing/utilities, and health ($p \le 0.002$), not transport ($p = 0.335$). Food moves differently from every other group ($p \le 0.022$) and shows seasonality ($p < 0.001$).
- **RQ2 (Food price differences, 2020 to 2026, $N = 84{,}184$):**
  - **Region:** Phnom Penh is **+8.41% higher** in Retail ($r = 0.877$) and **+7.84% higher** in Wholesale ($r = 0.785$) than provinces. Retail rice alone varies strongly across 22 provinces ($\varepsilon^2 = 0.196$).
  - **Channel:** Retail exceeds Wholesale on **47/47 items** (**+14.29% median markup**, $r = 0.998$), steepest in perishables (vegetables & fruits **+21.8%**) vs. staples (oil **+3.2%**).
  - **Category:** Strong price hierarchy within both `kg` ($\varepsilon^2 = 0.618$) and `L` ($\varepsilon^2 = 0.491$). Cost burden peaked in **2022 (40.7% high-burden)** and is highest in **Koh Kong (64.8%)** and **Mondulkiri (53.0%)**.
- **RQ3 (Purchasing power, 2006 to 2026):** Statutory minimum wage rose **+366.7%** (\$45 to \$210) vs. Phnom Penh CPI **+130.9%**, so real purchasing power roughly doubled (**+102.1%**). Wage growth kept up with or beat inflation in **63.2%** of months (Wilcoxon $p \approx 1.8 \times 10^{-7}$, $r = 0.394$). *Caveat: statutory minimum wage and Phnom Penh CPI only, not informal pay or household baskets.*

## Active notebooks (1 per research question)

| Question | Notebook |
|---|---|
| RQ1: Trends | [`notebooks/rq1.ipynb`](notebooks/rq1.ipynb) |
| RQ2: Differences | [`notebooks/rq2.ipynb`](notebooks/rq2.ipynb) |
| RQ3: Purchasing power | [`notebooks/rq3.ipynb`](notebooks/rq3.ipynb) |

## Repository layout

```text
data/
  raw/        original source files (read-only)
  processed/  earlier processed tables (only min wage is reused)
  cleaned/    final clean data used by all notebooks
notebooks/    3 active RQ notebooks
  archive/    old split, practice, data-QC, and scratch notebooks
docs/         project_overview.md, STYLE_GUIDE.md, and short summaries (data_qc, rq1, rq2, rq3)
figures/      exported charts for report and slides
scripts/      legacy standalone scripts (not required by the active notebooks)
submit/       final presentation deck (local, gitignored)
```

## Quick start

```bash
uv run --with-requirements requirements.txt jupyter lab
```

To rebuild `data/cleaned/` from raw files, run [`notebooks/archive/friend_data_qc_eda.ipynb`](notebooks/archive/friend_data_qc_eda.ipynb). See [`data/overview_data.md`](data/overview_data.md) for dataset details.

## Notes on sources

- **WFP prices:** monthly, 2003 to 2026, by province, market, commodity, and price type.
- **CPI:** IMF series (2006 to 2026) plus NIS May and June 2026 (Phnom Penh only).
- **MLVT minimum wage:** no raw file in `data/raw/`; verify against official Prakas.
