# Data Quality Check Report

**Analyst:** Horn Koemhoing · **Script:** [`scripts/qc_friend_data.py`](../../scripts/qc_friend_data.py) · **Metrics:** [`friend_data_qc_metrics.json`](./friend_data_qc_metrics.json)

Audit of `data/raw/` and `data/processed/` before building the final `data/cleaned/` dataset.

## Summary

| Check | Status | Finding |
|---|---|---|
| Row accounting & duplicates | PASS | 92,297 raw WFP rows = 90,820 prices + 1,477 wages (0 lost, 0 duplicates). |
| Unit conversions & FX | PASS | 0 math errors across 90,820 rows; implied FX 3,714–4,292 KHR/USD. |
| CPI vs. NIS Excel | PASS | 0 mismatches across 12 COICOP groups (2006-01 to 2026-06). |
| Master formulas | PASS | 0 mismatches on real wage and `wage_beats_inflation` (246 months). |
| Reproducibility | **FAIL** | No cleaning scripts or docs inside `data/`. |
| `is_outlier_iqr` | **FAIL** | Global IQR flags 100% of 2003, 81.7% of 2004, and 86.5% of 2005 due to inflation. |
| `cost_burden_tier` | **FAIL** | Global tertiles mix units: 100% of dairy/meat is `High`, 99% of eggs/salt is `Low`. |
| Pre-2006 wage backfill | **WARN** | 308 rows (2003–2005) filled with `$45` even though MLVT data starts in 2006. |
| Sparse master columns | **WARN** | WFP columns in master table are 37%–68% missing (4 months have 0 WFP rows). |
| Unused CPI & Prakas citations | **WARN** | `nis_cpi_nov2026.xls` is unused; only 36/252 MLVT rows cite a Prakas number. |

## Processed file sizes

| File | Rows × Cols | Missing |
|---|---:|---|
| `wfp_market_prices_clean.csv` | 90,820 × 32 | 0% |
| `wfp_informal_wage_clean.csv` | 1,477 × 23 | 0% |
| `mlvt_minimum_wage_monthly.csv` | 252 × 11 | `wage_yoy_pct`: 12 (2006) |
| `nis_cpi_monthly_coicop.csv` | 246 × 26 | YoY: 12, MoM: 1 |
| `cambodia_living_cost_master_monthly.csv` | 246 × 45 | Up to 67.9% in WFP cols |

*The ≥300-row course minimum is met by `wfp_market_prices_clean.csv`.*

## Issues & fixes

1. **Missing scripts (High):** Document and script the pipeline from `data/raw/` → `data/cleaned/` (done via `notebooks/archive/friend_data_qc_eda.ipynb`).
2. **Global IQR outliers (High):** 2003–2005 normal prices are flagged as outliers (2,664 / 90,820 total). *Fix:* compute IQR within `(commodity, pricetype, year)`.
3. **Mixed-unit `cost_burden_tier` (High):** Global tertiles compare 1 kg beef to 1 duck egg. *Fix:* compute tiers within each `(commodity, price_type)`.
4. **Pre-2006 wage backfill (Medium):** 308 rows before 2006 are silently set to `$45`. *Fix:* leave `NaN` pre-2006 or restrict wage ratios to `year >= 2006`.
5. **Master table missingness (Medium):** `wfp_duck_eggs` (67.9%), `wfp_informal_daily_wage` (67.1%), `wfp_pp_avg_food` (66.7%), `wfp_veg_oil` (65.0%), `wfp_pork` (45.5%), `wfp_rice` (45.1%), `wfp_prov_avg_food` (37.4%); 0 WFP rows in `2025-01`, `2025-02`, `2026-04`, `2026-05`. *Fix:* use complete sub-periods for WFP regressions.
6. **CPI cutoff & Prakas citations (Low):** Processed CPI stops at `2026-06` despite `nis_cpi_nov2026.xls`; only 36/252 MLVT rows (2020, 2025, 2026) cite a Prakas.

## Re-run

```bash
python3 scripts/qc_friend_data.py --json docs/horn_koemhoing/friend_data_qc_metrics.json
```
