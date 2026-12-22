# Data Overview

This file explains what is inside each data folder.

| Folder | What is inside | Use it for |
|---|---|---|
| `raw/` | Original source files | Input for cleaning. Do not edit. |
| `processed/` | First processed version | Only the minimum wage table is used. Do not analyse the rest. |
| `cleaned/` | Final clean data | **All analysis** |

`notebooks/friend_data_qc_eda.ipynb` makes the files in `cleaned/` from `raw/`.
The minimum wage is the one exception: it comes from `processed/mlvt_minimum_wage_monthly.csv`, because there is no raw file for it.

## `cleaned/`

| File | One row is | Rows | Columns | Period |
|---|---|---:|---:|---|
| `market_prices.csv` | one product, market, month and price type | 90,820 | 26 | Jan 2003 to Sep 2026 |
| `informal_wages.csv` | one market and month | 1,477 | 13 | Apr 2013 to Feb 2020 |
| `monthly_master.csv` | one month | 246 | 28 | Jan 2006 to Jun 2026 |

Section 4 of the cleaning notebook explains every column and every missing value.
Leave out rows where `is_suspect` is True in `market_prices.csv`: they are likely typing errors.

## `raw/`

| File | What it is |
|---|---|
| `wfp_food_prices_khm.csv` | WFP market prices and informal wages (92,297 rows) |
| `wfp_markets_khm.csv` | List of WFP markets and where they are |
| `imf_cpi_khm.csv` | CPI by group, Jan 2006 to Apr 2026, from the IMF |
| `nis_cpi_jun2026.xlsx` | NIS CPI table. Used for May and June 2026 |
| `nis_cpi_nov2026.xls` | NIS CPI table. **Not used:** groups 02 to 12 have the wrong numbers under their labels |
| `hdx_wfp_meta.json`, `*.html` | Saved source pages, for reference |

CPI is for Phnom Penh only. The base is Oct-Dec 2006 = 100.

## Still to check

The minimum wage values need to be checked against the official MLVT Prakas. Most rows do not cite one.
