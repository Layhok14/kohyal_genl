# Data Overview

This file explains what is inside each data folder.
All raw files come from `scripts/pull_raw_data.py`.

## Folder summary

| Folder | Files | What is inside |
|---|---|---|
| `raw/` | 1 | A log of every file we downloaded. |
| `raw/wfp/` | 2 | Food prices from markets in Cambodia. |
| `raw/nis_cpi/` | 13 | Monthly CPI tables in Excel, from Nov 2025 to Nov 2026. |
| `raw/nis_cpi/reports/` | 114 | Monthly CPI reports in PDF, from Jan 2017 to Jun 2026. |
| `raw/mlvt/` | 1 | Minimum wage for each year, typed in by hand. |
| `clean/` | 0 | Empty for now. Cleaned data will go here. |

---

## `raw/download_log.csv`

This file shows what we downloaded, from where, and when.

| Column | What it is used for |
|---|---|
| `timestamp_utc` | The date and time of the download. |
| `source` | Where the file came from, like WFP or NIS. |
| `url` | The web link of the file. |
| `file` | Where the file is saved in our folder. |
| `status` | Shows if the download worked, was skipped, or failed. |

---

## `raw/wfp/` — WFP food prices (2 files)

### `wfp_food_prices_khm.csv`

Monthly food prices from Cambodian markets, from Jan 2003 to Sep 2026.
It has about 92,300 rows, 50 products, 86 markets, and 25 provinces.

| Column | What it is used for |
|---|---|
| `date` | The month of the price, always on day 15. |
| `admin1` | The province name. We use it to compare regions. |
| `admin2` | The district name inside the province. |
| `market` | The name of the market where the price was taken. |
| `market_id` | A number for each market. It links to the markets file. |
| `latitude` | The market's position north or south on the map. |
| `longitude` | The market's position east or west on the map. |
| `category` | The food group, like meat, vegetables, or rice. |
| `commodity` | The exact product name, like "Rice (mixed, low quality)". |
| `commodity_id` | A number for each product. |
| `unit` | The amount the price is for, like KG or 10 pcs. |
| `priceflag` | Shows if the price is a real price or an average. |
| `pricetype` | Shows if the price is Retail or Wholesale. |
| `currency` | The money used. Here it is always KHR (riel). |
| `price` | The price in riel. This is our main number. |
| `usdprice` | The same price changed into US dollars. |

Note: units are different, so we must change prices to the same unit first.

### `wfp_markets_khm.csv`

A list of the 87 markets and where they are.

| Column | What it is used for |
|---|---|
| `market_id` | A number for each market. It links to the prices file. |
| `market` | The market name. |
| `countryiso3` | The country code. Here it is always KHM (Cambodia). |
| `admin1` | The province of the market. |
| `admin2` | The district of the market. |
| `latitude` | The market's position north or south on the map. |
| `longitude` | The market's position east or west on the map. |

---

## `raw/nis_cpi/` — NIS CPI Excel tables (13 files)

Each file is one month's CPI table for Phnom Penh.
CPI shows how prices change. The base is Oct–Dec 2006 = 100.
Each file has 3 months: the same month last year, last month, and this month.
Together, the files cover every month from Nov 2024 to Nov 2026.

The table is not a clean data table, so we must reshape it first.
Each row is one spending group. The columns are:

| Column | What it is used for |
|---|---|
| COICOP code | A group number, from 00 (all items) to 12. |
| Group name | The group name in Khmer and in English. |
| Weight (%) | How important the group is in family spending. |
| Index (3 columns) | The CPI number for each of the 3 months. |
| % change, 1 month | How much prices changed since last month. |
| % change, 12 months | How much prices changed since last year. This is inflation. |
| Contribution, 1 month | How much this group added to the total change this month. |
| Contribution, 12 months | How much this group added to the total change this year. |

The 12 spending groups are:

1. Food and non-alcoholic drinks
2. Alcohol and tobacco
3. Clothes and shoes
4. Housing, water, electricity and gas
5. Furniture and home care
6. Health
7. Transport
8. Communication
9. Recreation and culture
10. Education
11. Restaurants
12. Other goods and services

Food has the biggest weight (about 45%), then housing (17%) and transport (12%).

---

## `raw/nis_cpi/reports/` — NIS CPI monthly reports (114 PDF files)

Each PDF is a short 2–3 page report about CPI in Phnom Penh.
It gives the total CPI number and the inflation rate for that month.
It also explains in words which prices went up or down, and why.
Most reports also have a chart of CPI over time.

- There are 114 files, but only 99 different months. Some months appear twice.
- Every month from 2017 to 2023 is here.
- Some months from 2024 to 2026 are missing.
- The Excel tables cover most missing months, but May–Oct 2024 has no data.
- Numbers must be copied from the PDFs by hand or with a script.

---

## `raw/mlvt/min_wage.csv` — Minimum wage (1 file)

The monthly minimum wage for garment and shoe workers, from 2014 to 2026.
The official website blocks downloads, so this file was typed in by hand.
**Check each row with the official MLVT Prakas before you use it.**

| Column | What it is used for |
|---|---|
| `year` | The year the wage is for. |
| `effective_date` | The date the new wage started. |
| `sector` | The type of workers the wage is for. |
| `min_wage_usd` | The minimum wage per month in US dollars. |
| `source_prakas` | The name of the official Prakas. Fill this in when checked. |
| `verified` | Change to "yes" after you check the number. |

---

## `clean/` (0 files)

This folder is empty now.
We will save cleaned and merged data here.
