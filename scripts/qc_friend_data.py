#!/usr/bin/env python3
"""Standalone data quality check (QC) for my_friend_data/.

Runs automated checks across all raw and processed files in my_friend_data/:
1. Inventory & reproducibility check (scripts, notebooks, docs)
2. Schema, completeness, missingness, duplicates, and date continuity
3. Cross-source accuracy (processed CPI vs. raw NIS Jun 2026 Excel in my_friend_data/data/raw/)
4. Unit standardization, formula checks, wage backfill, outlier flags, and tier logic

Only the Python standard library is used.

Usage
-----
    python3 scripts/qc_friend_data.py
    python3 scripts/qc_friend_data.py --json docs/horn_koemhoing/friend_data_qc_metrics.json
"""

from __future__ import annotations

import argparse
import csv
import json
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRIEND_ROOT = ROOT / "my_friend_data"
FRIEND_RAW = FRIEND_ROOT / "data" / "raw"
FRIEND_PROC = FRIEND_ROOT / "data" / "processed"


def read_csv_dicts(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def to_float(val: str) -> float | None:
    if val is None or val.strip() == "":
        return None
    try:
        return float(val)
    except ValueError:
        return None


def month_range(start_ym: str, end_ym: str) -> list[str]:
    sy, sm = map(int, start_ym.split("-"))
    ey, em = map(int, end_ym.split("-"))
    out = []
    y, m = sy, sm
    while (y, m) <= (ey, em):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def read_nis_jun2026_excel(path: Path) -> dict[str, dict[str, float]]:
    """Extract COICOP code -> {Jun 2025, May 2026, Jun 2026} from NIS Jun 2026 xlsx."""
    with zipfile.ZipFile(path) as z:
        ss: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root:
                ss.append("".join(t.text or "" for t in si.iter() if t.tag.endswith("t")))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        out: dict[str, dict[str, float]] = {}
        for row in sheet.findall(".//s:row", ns):
            vals = []
            for c in row.findall("s:c", ns):
                t = c.attrib.get("t")
                v = c.find("s:v", ns)
                val = v.text if v is not None else ""
                if t == "s" and val.isdigit():
                    val = ss[int(val)]
                vals.append(val.strip())
            if len(vals) >= 6 and vals[0] in {f"{i:02d}" for i in range(13)}:
                code = vals[0]
                nums = [to_float(x) for x in vals[2:6]]
                if all(n is not None for n in nums):
                    # nums = [weight, Jun 2025, May 2026, Jun 2026]
                    out[code] = {
                        "weight": nums[0],
                        "2025-06": nums[1],
                        "2026-05": nums[2],
                        "2026-06": nums[3],
                    }
        return out


def check_inventory_and_reproducibility() -> dict:
    raw_files = {p.name: p.stat().st_size for p in sorted(FRIEND_RAW.iterdir()) if p.is_file()}
    proc_files = {p.name: p.stat().st_size for p in sorted(FRIEND_PROC.iterdir()) if p.is_file()}
    return {
        "raw_files_bytes": raw_files,
        "processed_files_bytes": proc_files,
        "friend_scripts_py": [str(p.relative_to(FRIEND_ROOT)) for p in FRIEND_ROOT.rglob("*.py")],
        "friend_notebooks_ipynb": [str(p.relative_to(FRIEND_ROOT)) for p in FRIEND_ROOT.rglob("*.ipynb")],
        "friend_docs_md": [str(p.relative_to(FRIEND_ROOT)) for p in FRIEND_ROOT.rglob("*.md")],
    }


def check_processed_summary() -> dict:
    summary = {}
    for p in sorted(FRIEND_PROC.glob("*.csv")):
        cols, rows = read_csv_dicts(p)
        nulls = {}
        for c in cols:
            n_miss = sum(1 for r in rows if r[c].strip() == "")
            if n_miss > 0:
                nulls[c] = {"missing": n_miss, "pct": round(100.0 * n_miss / len(rows), 2)}
        seen_rows = Counter(tuple(r[c] for c in cols) for r in rows)
        n_exact_dups = sum(v - 1 for v in seen_rows.values() if v > 1)
        summary[p.name] = {
            "rows": len(rows),
            "cols": len(cols),
            "meets_300_rows_8_cols": len(rows) >= 300 and len(cols) >= 8,
            "exact_duplicate_rows": n_exact_dups,
            "columns_with_missing": nulls,
        }
    return summary


def check_wfp_clean() -> dict:
    with (FRIEND_RAW / "wfp_food_prices_khm.csv").open(newline="", encoding="utf-8") as f:
        raw_rows = list(csv.reader(f))
    has_hxl = len(raw_rows) > 1 and raw_rows[1][0].startswith("#")
    raw_data_rows = len(raw_rows) - (2 if has_hxl else 1)

    _, prices = read_csv_dicts(FRIEND_PROC / "wfp_market_prices_clean.csv")
    _, wages = read_csv_dicts(FRIEND_PROC / "wfp_informal_wage_clean.csv")

    unit_mismatches = 0
    non_positive_prices = 0
    implied_fx = []
    for r in prices:
        pk = to_float(r["price_khr_raw"])
        pu = to_float(r["price_usd_raw"])
        pks = to_float(r["price_khr_std"])
        fac = to_float(r["unit_conversion_factor"])
        if pk is None or pk <= 0 or pu is None or pu <= 0:
            non_positive_prices += 1
        if pk and pks and fac:
            if abs(pk / fac - pks) > 0.05:
                unit_mismatches += 1
        if pk and pu and pu > 0:
            implied_fx.append(pk / pu)

    key_counts = Counter(
        (r["date"], r["market_id"], r["commodity_id"], r["pricetype"], r["unit_raw"])
        for r in prices
    )
    key_dups = sum(v - 1 for v in key_counts.values() if v > 1)

    pre2006 = [r for r in prices if int(r["year"]) < 2006]
    pre2006_filled = sum(1 for r in pre2006 if r["mlvt_min_wage_usd"].strip() != "")
    pre2006_values = dict(Counter((r["year"], r["mlvt_min_wage_usd"]) for r in pre2006))

    tier_overall = dict(Counter(r["cost_burden_tier"] for r in prices))
    tier_by_cat: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in prices:
        tier_by_cat[r["category"]][r["cost_burden_tier"]] += 1

    tier_by_comm: dict[str, Counter] = defaultdict(Counter)
    for r in prices:
        tier_by_comm[r["commodity"]][r["cost_burden_tier"]] += 1
    always_high = [c for c, cnt in tier_by_comm.items() if cnt["High"] / sum(cnt.values()) >= 0.99 and sum(cnt.values()) >= 100]
    always_low = [c for c, cnt in tier_by_comm.items() if cnt["Low"] / sum(cnt.values()) >= 0.99 and sum(cnt.values()) >= 100]

    outlier_overall = Counter(r["is_outlier_iqr"] for r in prices)
    outlier_by_year = defaultdict(lambda: [0, 0])
    for r in prices:
        y = r["year"]
        outlier_by_year[y][1] += 1
        if r["is_outlier_iqr"] == "1":
            outlier_by_year[y][0] += 1
    outlier_pct_by_year = {
        y: {"outliers": v[0], "total": v[1], "pct": round(100.0 * v[0] / v[1], 1)}
        for y, v in sorted(outlier_by_year.items())
    }

    return {
        "raw_data_rows": raw_data_rows,
        "has_hxl_tag_row": has_hxl,
        "clean_prices_rows": len(prices),
        "clean_informal_wage_rows": len(wages),
        "row_accounting_diff": raw_data_rows - (len(prices) + len(wages)),
        "primary_key_duplicates": key_dups,
        "unit_conversion_mismatches": unit_mismatches,
        "non_positive_prices": non_positive_prices,
        "implied_fx_min": round(min(implied_fx), 2),
        "implied_fx_max": round(max(implied_fx), 2),
        "pre2006_rows": len(pre2006),
        "pre2006_rows_with_backfilled_wage": pre2006_filled,
        "pre2006_wage_breakdown": {f"{y}:${w}": n for (y, w), n in sorted(pre2006_values.items())},
        "cost_burden_tier_overall": tier_overall,
        "cost_burden_tier_by_category": {k: dict(v) for k, v in sorted(tier_by_cat.items())},
        "commodities_99pct_high_tier_n100": sorted(always_high),
        "commodities_99pct_low_tier_n100": sorted(always_low),
        "outlier_iqr_counts": dict(outlier_overall),
        "outlier_iqr_pct_overall": round(100.0 * outlier_overall["1"] / len(prices), 2),
        "outlier_pct_2003_2005": {y: outlier_pct_by_year[y] for y in ("2003", "2004", "2005") if y in outlier_pct_by_year},
        "outlier_pct_2024_2026": {y: outlier_pct_by_year[y] for y in ("2024", "2025", "2026") if y in outlier_pct_by_year},
    }


def check_cpi_and_master() -> dict:
    _, cpi = read_csv_dicts(FRIEND_PROC / "nis_cpi_monthly_coicop.csv")
    _, master = read_csv_dicts(FRIEND_PROC / "cambodia_living_cost_master_monthly.csv")
    _, wage_fr = read_csv_dicts(FRIEND_PROC / "mlvt_minimum_wage_monthly.csv")

    cpi_yms = [r["year_month"] for r in cpi]
    expected_cpi = month_range(cpi_yms[0], cpi_yms[-1])
    missing_cpi_months = sorted(set(expected_cpi) - set(cpi_yms))

    nis_jun = read_nis_jun2026_excel(FRIEND_RAW / "nis_cpi_jun2026.xlsx")
    coicop_to_col = {
        "00": "cpi_all_items",
        "01": "cpi_food_non_alc",
        "02": "cpi_alc_tobacco",
        "03": "cpi_clothing_footwear",
        "04": "cpi_housing_utilities",
        "05": "cpi_furnishings",
        "06": "cpi_health",
        "07": "cpi_transport",
        "08": "cpi_communication",
        "09": "cpi_recreation",
        "10": "cpi_education",
        "11": "cpi_restaurants",
        "12": "cpi_miscellaneous",
    }
    cpi_by_ym = {r["year_month"]: r for r in cpi}
    excel_diffs = []
    for code, col in coicop_to_col.items():
        if code not in nis_jun:
            continue
        for ym in ("2025-06", "2026-05", "2026-06"):
            nis_val = nis_jun[code][ym]
            fr_val = to_float(cpi_by_ym[ym][col])
            diff = abs(nis_val - fr_val) if fr_val is not None else float("inf")
            if diff > 0.002:
                excel_diffs.append({"coicop": code, "ym": ym, "nis": nis_val, "friend": fr_val, "diff": diff})

    prakas_cited_rows = sum(1 for r in wage_fr if "Prakas" in r["effective_prakas_note"])

    real_wage_mismatches = 0
    beats_inf_mismatches = 0
    zero_wfp_months = []
    for r in master:
        mw = to_float(r["min_wage_base_usd"])
        cpi_all = to_float(r["cpi_all_items"])
        rw = to_float(r["real_min_wage_usd_2006"])
        if mw and cpi_all and rw:
            expected_rw = mw / (cpi_all / 100.0)
            if abs(expected_rw - rw) > 0.05:
                real_wage_mismatches += 1
        wy = to_float(r["wage_yoy_pct"])
        iy = to_float(r["inflation_yoy_pct"])
        wb = r["wage_beats_inflation"].strip()
        if wy is not None and iy is not None and wb != "":
            expected_wb = "1" if wy > iy else "0"
            if wb != expected_wb:
                beats_inf_mismatches += 1
        if r["wfp_obs_count"].strip() in ("0", "", "0.0"):
            zero_wfp_months.append(r["year_month"])

    monthly_tiers = dict(Counter(r["monthly_cost_burden_tier"] for r in master))

    return {
        "cpi_date_range": [cpi_yms[0], cpi_yms[-1]],
        "cpi_rows": len(cpi),
        "cpi_missing_months_in_range": missing_cpi_months,
        "cpi_vs_raw_nis_jun2026_excel_mismatches": excel_diffs,
        "raw_nis_nov2026_present_but_unused_in_processed": (FRIEND_RAW / "nis_cpi_nov2026.xls").exists(),
        "mlvt_rows": len(wage_fr),
        "mlvt_rows_with_prakas_citation": prakas_cited_rows,
        "master_rows": len(master),
        "master_real_wage_formula_mismatches": real_wage_mismatches,
        "master_wage_beats_inflation_mismatches": beats_inf_mismatches,
        "master_zero_wfp_obs_months": zero_wfp_months,
        "master_monthly_cost_burden_tier": monthly_tiers,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run standalone quality checks on my_friend_data/")
    parser.add_argument("--json", type=Path, help="Optional path to save full JSON metrics")
    args = parser.parse_args()

    report = {
        "inventory_and_reproducibility": check_inventory_and_reproducibility(),
        "processed_file_summary": check_processed_summary(),
        "wfp_clean_audit": check_wfp_clean(),
        "cpi_mlvt_master_audit": check_cpi_and_master(),
    }

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Saved JSON metrics to {args.json}")

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
