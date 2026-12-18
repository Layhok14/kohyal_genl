# kohyal_genl — Living Expenses, Inflation & Purchasing Power in Cambodia

Team 01 project for Statistical Data Analysis (CADT). The proposal is in `proposal/`. A short project summary for AI agents is in `AGENTS.md`.

## Folder structure

```
data/
  raw/        downloaded source files. Never edit these by hand (except mlvt/min_wage.csv)
    wfp/        WFP/MAFF food prices + market list (HDX)
    nis_cpi/    NIS CPI 12-group Excel files; reports/ = monthly CPI report PDFs
    mlvt/       min_wage.csv, filled in by hand (see below)
    download_log.csv   what was downloaded, from where, and when
  clean/      cleaned and merged datasets made by scripts or notebooks
proposal/     proposal.md (the full project proposal)
AGENTS.md     short project summary for AI agents (CLAUDE.md points to it)
docs/         one folder per analyst for their analysis write-up
  leng_layhok/  kong_sophea/  keo_kimhong/  member2/
notebooks/    Jupyter notebooks (EDA, tests, regression, time series)
figures/      exported plots used in the report and slides
scripts/      reusable Python scripts
```

## Get the raw data

```bash
python scripts/pull_raw_data.py              # WFP prices + NIS CPI Excel + wage CSV
python scripts/pull_raw_data.py --cpi-pdfs   # also the NIS CPI report PDFs (2017 onward)
python scripts/pull_raw_data.py --force      # download everything again
```

Only the Python standard library is needed. Files that already exist are skipped.

## Notes on the sources

- **WFP prices:** one long CSV, with monthly prices from 2003 by province, market, commodity and price type.
- **NIS CPI Excel:** each file only has 3 months (same month last year, last month, this month), so together they cover about Nov 2024 to now. Older CPI values have to be taken from the PDF reports.
- **NIS PDFs:** about 24 links on the NIS site are broken. The script reports them as errors and skips them. Some reports are listed twice under different names, so 2021 is still complete, but 2016 is missing. The PDFs and Excel files together still miss May–Oct 2024. See `data/overview_data.md`.
- **MLVT minimum wage:** minimumwage.gov.kh blocks automated downloads, so `data/raw/mlvt/min_wage.csv` is filled in by hand. Its starter values are typed in, not downloaded. Check each row against the official Prakas, then fill in `source_prakas` and set `verified` to `yes`.
