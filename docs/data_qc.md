# Data Quality Check (Summary)

Audit of `data/raw/` and `data/processed/` before building `data/cleaned/` (originally checked with [`scripts/qc_friend_data.py`](../scripts/qc_friend_data.py)).

## Passed checks
- **Row accounting:** 92,297 raw WFP rows = 90,820 market prices + 1,477 informal wages (0 lost, 0 duplicates).
- **Units & FX:** 0 conversion errors; implied FX is 3,714 to 4,292 KHR/USD.
- **CPI:** 0 mismatches vs. raw NIS Excel across 12 COICOP groups (2006-01 to 2026-06).
- **Master formulas:** 0 mismatches on real minimum wage and `wage_beats_inflation` (246 months).

## Issues fixed in `data/cleaned/` (or noted as caveats)
- **Global IQR outliers:** Flagged 100% of 2003 and over 80% of 2004 to 2005 due to inflation. *Fix:* compute IQR within `(commodity, price_type, year)`.
- **Mixed-unit `cost_burden_tier`:** Global tertiles separated dairy/meat (`High`) from eggs/salt (`Low`). *Fix:* compute tiers within `(commodity, price_type)`.
- **Pre-2006 wage backfill:** 308 rows (2003 to 2005) filled with `$45`; restrict wage-ratio analysis to `year >= 2006`.
- **Missing WFP months:** Master table WFP columns are 37% to 68% missing (0 rows in `2025-01`, `2025-02`, `2026-04`, `2026-05`).
- **CPI cutoff & Prakas citations:** Processed CPI stops at `2026-06`; verify MLVT minimum wage rows against official Prakas.
