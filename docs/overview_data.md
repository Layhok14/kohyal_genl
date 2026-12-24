# Data Overview

This file explains the 4 clean files in `data/cleaned/`. **Use these files for all analysis.**

| File | One row is | Rows | Columns | Period |
|---|---|---:|---:|---|
| `market_prices.csv` | one product, in one market, in one month, retail or wholesale | 90,820 | 24 | Jan 2003 to Sep 2026 |
| `informal_wages.csv` | one market in one month | 1,477 | 11 | Apr 2013 to Feb 2020 |
| `min_wage.csv` | one month | 252 | 10 | Jan 2006 to Dec 2026 |
| `monthly_master.csv` | one month | 246 | 26 | Jan 2006 to Jun 2026 |

**Which file should I use?**

- Compare products, provinces, or retail and wholesale: `market_prices.csv`
- Look at the pay of informal workers by market: `informal_wages.csv`
- Look up statutory minimum wage by month (merge on `date`): `min_wage.csv`
- Look at trends over time, or wages against prices: `monthly_master.csv` (join `min_wage.csv` on `date` for nominal minimum wage values)

---

## 1. `market_prices.csv`: food prices

Food prices from 86 markets in 25 provinces, for 49 products in 7 food groups.

| Column | What it means |
|---|---|
| `date` | The month, written as its first day. |
| `year` | The year. |
| `province` | The province name. |
| `district` | The district name. |
| `market` | The market name. |
| `market_id` | A number for each market. |
| `latitude` | The market's position north or south. |
| `longitude` | The market's position east or west. |
| `category` | The food group, like "cereals and tubers". |
| `commodity` | The product name, like "Rice (mixed, low quality)". |
| `commodity_id` | A number for each product. |
| `price_type` | Retail or Wholesale. |
| `price_flag` | The WFP label: actual, aggregate or mixed. |
| `unit_raw` | The unit in the original file, like 5 L or 10 pcs. |
| `unit` | The standard unit: kg, L or piece. |
| `unit_assumption` | Shows if oil was changed from kg to litres (0.92 kg per litre). If not, "none". |
| `price_khr_raw` | The original price in riel. |
| `price_usd_raw` | The original price in US dollars. |
| `price_khr` | **The price in riel for one standard unit.** |
| `price_usd` | **The price in US dollars for one standard unit.** |
| `pct_daily_min_wage` | The price as a % of one day's minimum wage. |
| `burden_tier` | Low, Moderate or High, compared with the same product and price type. |
| `is_outlier` | True if the price is unusual for its product, price type and year. |
| `is_suspect` | True if the price is probably a typing error (21 rows). |

**Missing values:** 308 rows from 2003 to 2005 have no minimum wage, because we have no source before 2006.
This affects `pct_daily_min_wage` and `burden_tier`. Join `min_wage.csv` on `date` if you need the monthly or daily minimum wage.

**Before you use it:**

- Leave out rows where `is_suspect` is True.
- Study one product at a time. Do not average kg, litres and pieces together.
- 93% of the rows are from 2020 or later, so use those years to compare provinces.

---

## 2. `informal_wages.csv`: daily pay of unskilled workers

Daily pay from 42 markets in 25 provinces.

| Column | What it means |
|---|---|
| `date` | The month, written as its first day. |
| `year` | The year. |
| `province` | The province name. |
| `district` | The district name. |
| `market` | The market name. |
| `market_id` | A number for each market. |
| `latitude` | The market's position north or south. |
| `longitude` | The market's position east or west. |
| `price_flag` | The WFP label. Here it is always "actual". |
| `daily_wage_khr` | **The pay for one day in riel.** |
| `daily_wage_usd` | **The pay for one day in US dollars.** |

**Missing values:** none. Join `min_wage.csv` on `date` to compare against the statutory minimum wage.

---

## 3. `min_wage.csv`: monthly statutory minimum wage

Monthly minimum wage benchmarks from Jan 2006 to Dec 2026 (from `processed/mlvt_minimum_wage_monthly.csv`). Join to the other tables on `date`.

| Column | What it means |
|---|---|
| `date` | The month, written as its first day. |
| `year` | The year. |
| `month` | The month number (1–12). |
| `min_wage_base_usd` | **The minimum wage per month in US dollars.** |
| `daily_min_wage_usd` | The minimum wage per day (month / 26). |
| `mandatory_allowances_usd` | Mandatory allowances per month in US dollars. |
| `min_wage_with_allowances_usd` | Base minimum wage plus mandatory allowances. |
| `wage_index_2006_100` | Wage index (2006 = 100). |
| `wage_yoy_pct` | Year-over-year change in minimum wage, in %. |
| `effective_prakas_note` | Reference note for the effective MLVT Prakas. |

**Missing values:** 12 rows in 2006 have no `wage_yoy_pct` (no prior year).

---

## 4. `monthly_master.csv`: CPI and main prices by month

This file joins CPI, key prices, and derived wage ratios by month. Join `min_wage.csv` on `date` for nominal minimum wage amounts.

| Column | What it means |
|---|---|
| `date` | The month, written as its first day. |
| `cpi_all_items` | **CPI for all goods and services.** |
| `cpi_food_non_alc` | CPI for food and non-alcoholic drinks. |
| `cpi_alc_tobacco` | CPI for alcohol and tobacco. |
| `cpi_clothing_footwear` | CPI for clothes and shoes. |
| `cpi_housing_utilities` | CPI for housing, water, electricity and gas. |
| `cpi_furnishings` | CPI for furniture and home care. |
| `cpi_health` | CPI for health. |
| `cpi_transport` | CPI for transport. |
| `cpi_communication` | CPI for communication. |
| `cpi_recreation` | CPI for recreation and culture. |
| `cpi_education` | CPI for education. |
| `cpi_restaurants` | CPI for restaurants. |
| `cpi_miscellaneous` | CPI for other goods and services. |
| `inflation_yoy_pct` | How much all prices changed from one year before, in %. |
| `food_inflation_yoy_pct` | How much food prices changed from one year before, in %. |
| `wage_yoy_pct` | How much the minimum wage changed from one year before, in %. |
| `real_min_wage_usd` | The minimum wage after removing inflation, in late-2006 prices. |
| `rice_retail_usd_kg` | Middle (median) retail price of rice, per kg. |
| `rice_wholesale_usd_kg` | Median wholesale price of rice, per kg. |
| `pork_retail_usd_kg` | Median retail price of pork, per kg. |
| `oil_retail_usd_l` | Median retail price of vegetable oil, per litre. |
| `duck_egg_retail_usd_piece` | Median retail price of one duck egg. |
| `informal_daily_wage_usd` | Median daily pay of unskilled workers. |
| `rice_50kg_pct_min_wage` | The cost of 50 kg of rice as a % of the monthly minimum wage. |
| `wfp_rows` | How many WFP prices we have for that month. |

CPI shows how prices change. The base is Oct-Dec 2006 = 100, and it covers Phnom Penh only.

**Missing values:**

| Column | Missing months (of 246) | Why |
|---|---:|---|
| `duck_egg_retail_usd_piece` | 167 | Not surveyed |
| `informal_daily_wage_usd` | 165 | Not surveyed |
| `pork_retail_usd_kg` | 112 | Not surveyed |
| `oil_retail_usd_l` | 112 | Not surveyed |
| `rice_retail_usd_kg` | 111 | Not surveyed |
| `rice_50kg_pct_min_wage` | 111 | Needs the retail rice price |
| `inflation_yoy_pct` | 12 | The first year has no year before it |
| `food_inflation_yoy_pct` | 12 | The first year has no year before it |
| `wage_yoy_pct` | 12 | The first year has no year before it |
| `rice_wholesale_usd_kg` | 4 | Not surveyed |

We left these empty. We did not make up values.

---

## Where the clean data comes from

`notebooks/friend_data_qc_eda.ipynb` makes the 4 files.

| Source | Used for | File |
|---|---|---|
| WFP | Food prices and informal pay | `raw/wfp_food_prices_khm.csv` |
| IMF | CPI, Jan 2006 to Apr 2026 | `raw/imf_cpi_khm.csv` |
| NIS | CPI, May and Jun 2026 | `raw/nis_cpi_jun2026.xlsx` |
| MLVT | Minimum wage | `processed/mlvt_minimum_wage_monthly.csv` |

- Do not use `raw/nis_cpi_nov2026.xls`: groups 02 to 12 have the wrong numbers under their labels.
- The minimum wage has no original source file. **Check it with the official MLVT Prakas before the report.**
