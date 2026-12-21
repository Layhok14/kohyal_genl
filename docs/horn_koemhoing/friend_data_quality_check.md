# Data Quality Check (QC) Report — `my_friend_data/`

- **Analyst:** Horn Koemhoing
- **Branch:** `qc-friend-data` (branched from `main`, containing only `my_friend_data/` and QC outputs)
- **Automated QC script:** [`scripts/qc_friend_data.py`](../../scripts/qc_friend_data.py)
- **Machine-readable metrics:** [`docs/horn_koemhoing/friend_data_qc_metrics.json`](./friend_data_qc_metrics.json)
- **Scope:** Standalone quality audit of `my_friend_data/data/raw/` and `my_friend_data/data/processed/`.

---

## Executive Summary

| Check Area | Verdict | Key Finding |
|---|---|---|
| **Row accounting & duplicates** | PASS | 92,297 raw WFP rows = 90,820 market prices + 1,477 informal wages (0 lost, 0 duplicates). |
| **Unit conversion & FX sanity** | PASS | 0 math mismatches across 90,820 rows; 0 non-positive prices; implied FX 3,714–4,292 KHR/USD. |
| **CPI accuracy (IMF vs. NIS Excel)** | PASS | 0 mismatches vs. raw `nis_cpi_jun2026.xlsx` across all 12 COICOP groups (Jun 2025, May 2026, Jun 2026); 0 missing months (2006-01 to 2026-06). |
| **Master table formulas** | PASS | 0 mismatches on `real_min_wage_usd_2006` and `wage_beats_inflation` across 246 months. |
| **Reproducibility** | **FAIL (High)** | 0 `.py` scripts, 0 notebooks, and 0 documentation files in `my_friend_data/`. Processed CSVs cannot be reproduced or audited from code. |
| **`is_outlier_iqr` flag** | **FAIL (High)** | Global IQR across 23 years flags **100% of 2003** (108/108), **81.7% of 2004** (85/104), and **86.5% of 2005** (83/96) as outliers due to inflation over time. |
| **`cost_burden_tier` variable** | **FAIL (High)** | Global 1/3 tertiles across mixed commodities/units force 100% of `milk and dairy` and ≥99% of meat/fish to `High`, while eggs/salt are ≥99% `Low`. |
| **Pre-2006 wage backfill** | **WARN (Medium)** | 308 WFP rows from 2003–2005 are silently assigned `$45` minimum wage even though `mlvt_minimum_wage_monthly.csv` starts in 2006. |
| **Sparse master columns** | **WARN (Medium)** | In `cambodia_living_cost_master_monthly.csv` (246 rows), key WFP columns are 37%–68% missing; 4 months have 0 WFP observations (`2025-01`, `2025-02`, `2026-04`, `2026-05`). |
| **Unused raw CPI & Prakas citations** | **WARN (Low)** | `nis_cpi_nov2026.xls` is present in `data/raw/` but processed CPI stops at `2026-06`; only 36/252 MLVT rows cite an official Prakas number. |

---

## 1. Processed File Inventory

| Processed File | Rows | Cols | Meets ≥300 × ≥8? | Exact Dups | Missing Values |
|---|---:|---:|:---:|---:|---|
| `wfp_market_prices_clean.csv` | 90,820 | 32 | Yes | 0 | None (0%) |
| `wfp_informal_wage_clean.csv` | 1,477 | 23 | Yes | 0 | None (0%) |
| `mlvt_minimum_wage_monthly.csv` | 252 | 11 | No (252 rows) | 0 | `wage_yoy_pct`: 12 (4.8%, expected for 2006) |
| `nis_cpi_monthly_coicop.csv` | 246 | 26 | No (246 rows) | 0 | YoY cols: 12 (4.9%), MoM: 1 (0.4%) — expected |
| `cambodia_living_cost_master_monthly.csv` | 246 | 45 | No (246 rows) | 0 | 21 columns have missing values (up to 67.9%) |

*Note:* The monthly macro tables have <300 rows because there are 246 months from Jan 2006 to Jun 2026. The project meets the ≥300-row minimum via `wfp_market_prices_clean.csv` (90,820 rows).

---

## 2. Verified Strengths

1. **Clean WFP split & unit standardization:** All 92,297 raw rows are accounted for (`90,820` commodity prices + `1,477` informal wage rows, `0` dropped, `0` primary-key duplicates). Unit conversions (`10 pcs → pc`, `5 L → L`, `730 ML → L`, `140 ML → L`) have `0` arithmetic errors.
2. **Accurate 20-year CPI series (2006–Jun 2026):** `imf_cpi_khm.csv` (IMF `IMF.STA:CPI(5.0.0)`) provides all 12 COICOP groups monthly with `0` gaps and `0` discrepancies against raw NIS `nis_cpi_jun2026.xlsx`.
3. **Verified master formulas:** `real_min_wage_usd_2006` and `wage_beats_inflation` have `0` formula mismatches across all 246 rows.

---

## 3. Issues Found & Recommended Fixes

### Issue 1 (High) — Missing Reproducibility Scripts & Documentation
- **Evidence:** `my_friend_data/` contains `0` Python scripts, `0` notebooks, and `0` Markdown docs.
- **Impact:** Teammates and graders cannot reproduce `data/processed/` from `data/raw/` or verify how derived variables (`core_living_cpi`, `mandatory_allowances_usd`, `is_outlier_iqr`) were computed.
- **Fix:** Add a reproducible cleaning script (`scripts/clean_data.py`) that builds all processed CSVs directly from raw files.

### Issue 2 (High) — Biased `is_outlier_iqr` Flag Wipes Out Early Years
- **Evidence:** Overall outlier rate is 2.93% (2,664 / 90,820), but broken down by year:
  - **2003:** **100.0%** flagged as outliers (108 / 108)
  - **2004:** **81.7%** flagged as outliers (85 / 104)
  - **2005:** **86.5%** flagged as outliers (83 / 96)
  - **2024–2026:** 3.2%–4.3% flagged as outliers
- **Impact:** Computing IQR globally across 23 years of nominal prices treats normal 2003–2005 prices as extreme low outliers. Filtering `is_outlier_iqr == 0` deletes 2003 completely and biases trend regressions.
- **Fix:** Compute IQR outlier flags **within `(commodity, pricetype, year)`** (or on inflation-adjusted prices).

### Issue 3 (High) — Invalid `cost_burden_tier` for Chi-Square / Group Tests
- **Evidence:** `cost_burden_tier` is split into exact global tertiles (`Low: 30,240`, `Moderate: 30,300`, `High: 30,280`) across all commodities mixed together. As a result:
  - `milk and dairy` is **100% High** (737/737).
  - 8 commodities (`Meat (beef)`, `Meat (chicken)`, `Meat (pork)`, `Fish (snake head)`, `Fish (snake head, dry)`, `Groundnuts`, `Milk (cow, fresh)`, `Prawn`) are **≥99% High**.
  - 4 commodities (`Eggs (duck)`, `Eggs (duck, fermented)`, `Papaya (green)`, `Salt (iodised)`) are **≥99% Low**.
- **Impact:** Comparing 1 kg of beef against 1 duck egg on the same daily-wage percentage scale measures unit item price, not household cost burden. Chi-square tests of `cost_burden_tier` vs. `category` will be trivially inflated.
- **Fix:** Define `cost_burden_tier` either **within each commodity** or on a **standardized household food basket**.

### Issue 4 (Medium) — Undocumented Pre-2006 Wage Backfill
- **Evidence:** 308 WFP rows from 2003 (`108`), 2004 (`104`), and 2005 (`96`) are filled with `mlvt_min_wage_usd = 45.0`, even though `mlvt_minimum_wage_monthly.csv` starts in `2006-01`.
- **Fix:** Leave `mlvt_min_wage_usd` as `NaN` before 2006 (and restrict wage-ratio analyses to `year >= 2006`), or cite the official pre-2006 statutory wage Prakas.

### Issue 5 (Medium) — High Missingness in `cambodia_living_cost_master_monthly.csv`
- **Evidence:** Merged WFP columns have high missingness across the 246 months:
  - `wfp_duck_eggs_retail_usd_10pcs`: **67.89%** missing (167/246)
  - `wfp_informal_daily_wage_usd`: **67.07%** missing (165/246)
  - `wfp_pp_avg_food_usd_kg`: **66.67%** missing (164/246)
  - `wfp_veg_oil_retail_usd_l`: **65.04%** missing (160/246)
  - `wfp_pork_retail_usd_kg`: **45.53%** missing (112/246)
  - `wfp_rice_retail_usd_kg` & `rice_50kg_pct_of_min_wage`: **45.12%** missing (111/246)
  - `wfp_prov_avg_food_usd_kg`: **37.40%** missing (92/246)
  - 4 months (`2025-01`, `2025-02`, `2026-04`, `2026-05`) have `wfp_obs_count = 0`.
- **Impact:** Including these columns in multiple linear regression will silently drop 45%–68% of months via listwise deletion.
- **Fix:** Run core CPI + MLVT regressions on the complete 2006–2026 series, and restrict WFP-merged regressions to documented complete sub-periods.

### Issue 6 (Low) — Unused `nis_cpi_nov2026.xls` & Incomplete Prakas Citations
- **Evidence:** `nis_cpi_nov2026.xls` exists in `my_friend_data/data/raw/` but processed CPI stops at `2026-06`. In `mlvt_minimum_wage_monthly.csv`, only **36 of 252 rows** (2020, 2025, 2026) cite an official Prakas number, and `mandatory_allowances_usd` has no source citations.
- **Fix:** Extend processed CPI with newer NIS Excel tables where available, and add Prakas citations (or clearly document unverified allowances).

---

## 4. How to Re-Run This Quality Check

```bash
python3 scripts/qc_friend_data.py --json docs/horn_koemhoing/friend_data_qc_metrics.json
```
