# kohyal_genl — Living Expenses, Inflation & Purchasing Power in Cambodia

Team 01 project for Statistical Data Analysis (CADT). The proposal is in `proposal/`. A short project summary for AI agents is in `AGENTS.md`.

## Folder structure

```
data/
  raw/        original source files. Never edit these by hand
  processed/  first processed version (only the minimum wage table is used)
  cleaned/    final clean data: use this for all analysis
proposal/     proposal.md (the full project proposal)
AGENTS.md     short project summary for AI agents
docs/         one folder per analyst for their analysis write-up
  leng_layhok/  kong_sophea/  keo_kimhong/  member2/
notebooks/    Jupyter notebooks (EDA, tests, regression, time series)
figures/      exported plots used in the report and slides
scripts/      reusable Python scripts
```

## Rebuild the clean data

`notebooks/friend_data_qc_eda.ipynb` makes `data/cleaned/` from the raw files. `notebooks/data_overview.ipynb` describes the result.

```bash
uv run --with-requirements notebooks/requirements.txt jupyter lab
```

## Notes on the sources

- **WFP prices:** monthly prices from 2003 by province, market, commodity and price type.
- **CPI:** IMF series from 2006, plus May and June 2026 from NIS. Phnom Penh only.
- **MLVT minimum wage:** there is no raw source file. Check the values against the official Prakas.

See `data/overview_data.md` for details.
