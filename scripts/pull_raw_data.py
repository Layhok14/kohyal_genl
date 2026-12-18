#!/usr/bin/env python3
"""Download the raw data for the project into data/raw/.

Sources
-------
1. WFP / MAFF Cambodia food prices (HDX)  -> data/raw/wfp/
   Found through the HDX CKAN API, so the newest CSV is always used.
2. NIS national CPI, 12 COICOP groups (monthly Excel files) -> data/raw/nis_cpi/
   Links are scraped from https://nis.gov.kh/en/national-cpi/
   Each Excel file only holds 3 months, so they cover about the last two years.
   With --cpi-pdfs, the monthly CPI report PDFs (back to 2016) are downloaded
   too -> data/raw/nis_cpi/reports/
3. MLVT minimum wage -> data/raw/mlvt/min_wage.csv
   minimumwage.gov.kh blocks automated downloads (Cloudflare), so this file
   is not downloaded. The script creates a starter CSV once; the team must
   check each row against the official MLVT Prakas and then mark it verified.

Only the Python standard library is used.

Usage
-----
    python scripts/pull_raw_data.py              # WFP + CPI Excel + wage template
    python scripts/pull_raw_data.py --cpi-pdfs   # also the CPI report PDFs
    python scripts/pull_raw_data.py --force      # download again, even if files exist
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

HDX_API = "https://data.humdata.org/api/3/action/package_show?id=wfp-food-prices-for-cambodia"
NIS_NATIONAL_CPI = "https://nis.gov.kh/en/national-cpi/"
NIS_CPI_REPORTS = "https://nis.gov.kh/en/consumer-price-index/"

USER_AGENT = "Mozilla/5.0 (compatible; student-research-downloader/1.0)"
TIMEOUT = 60
RETRIES = 3

# Starter values: garment/footwear/travel-goods sector monthly minimum wage (USD).
# They come from public MLVT announcements but were typed in, not downloaded.
# The team must confirm each row against the official Prakas before using it.
MIN_WAGE_STARTER = [
    # year, min_wage_usd
    (2014, 100), (2015, 128), (2016, 140), (2017, 153), (2018, 170),
    (2019, 182), (2020, 190), (2021, 192), (2022, 194), (2023, 200),
    (2024, 204), (2025, 208), (2026, 210),
]


# ---------------------------------------------------------------- helpers
def fetch(url: str) -> bytes:
    """GET a URL and return the body, retrying a few times."""
    # Old NIS links use www.nis.gov.kh, whose certificate does not match.
    # The same files are served at nis.gov.kh, so use that host instead.
    url = url.replace("://www.nis.gov.kh/", "://nis.gov.kh/")
    last_err: Exception | None = None
    for attempt in range(1, RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.read()
        except Exception as err:  # noqa: BLE001 - report and retry any network error
            last_err = err
            if attempt < RETRIES:
                time.sleep(2 * attempt)
    raise RuntimeError(f"failed to download {url}: {last_err}")


def download(url: str, dest: Path, force: bool) -> str:
    """Save url to dest. Returns 'skipped', 'downloaded' or an error message."""
    if dest.exists() and dest.stat().st_size > 0 and not force:
        return "skipped"
    try:
        data = fetch(url)
    except RuntimeError as err:
        return f"ERROR: {err}"
    # A broken link can return a web page instead of the file: don't save it
    if dest.suffix.lower() == ".pdf" and not data.startswith(b"%PDF"):
        return "ERROR: not a PDF (link is probably broken)"
    if dest.suffix.lower() in (".xls", ".xlsx", ".csv") and data.lstrip()[:15].lower().startswith((b"<!doctype", b"<html")):
        return "ERROR: got a web page instead of the file (link is probably broken)"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return "downloaded"


def filename_from_url(url: str) -> str:
    return urllib.parse.unquote(Path(urllib.parse.urlparse(url).path).name).replace(" ", "_")


def links_on_page(page_url: str, pattern: str) -> list[str]:
    html = fetch(page_url).decode("utf-8", errors="ignore")
    links = re.findall(r'href="([^"]+)"', html)
    keep = [l for l in links if re.search(pattern, l, flags=re.IGNORECASE)]
    return list(dict.fromkeys(keep))  # remove duplicates, keep order


# ---------------------------------------------------------------- sources
def pull_wfp(force: bool, log: list[dict]) -> None:
    print("\n[1/3] WFP food prices (HDX)")
    meta = json.loads(fetch(HDX_API))["result"]
    out = RAW / "wfp"
    for res in meta["resources"]:
        if res.get("format", "").upper() != "CSV":
            continue
        url = res["url"]
        dest = out / filename_from_url(url)
        status = download(url, dest, force)
        print(f"  {status:<11} {dest.relative_to(ROOT)}")
        log.append({"source": "WFP/HDX", "url": url, "file": str(dest.relative_to(ROOT)), "status": status})


def pull_nis_cpi(force: bool, with_pdfs: bool, log: list[dict]) -> None:
    print("\n[2/3] NIS national CPI (12 COICOP groups, Excel)")
    out = RAW / "nis_cpi"
    # Each Excel file only holds 3 months (same month last year, last month,
    # this month), so these files reach back only about two years.
    for url in links_on_page(NIS_NATIONAL_CPI, r"/[^/]*cpi[^/]*\.xlsx?$"):
        dest = out / filename_from_url(url)
        status = download(url, dest, force)
        print(f"  {status:<11} {dest.relative_to(ROOT)}")
        log.append({"source": "NIS CPI xls", "url": url, "file": str(dest.relative_to(ROOT)), "status": status})

    if with_pdfs:
        print("  ... CPI monthly report PDFs (older history is only in these)")
        urls = links_on_page(NIS_NATIONAL_CPI, r"/[^/]*cpi[^/]*report[^/]*\.pdf$")
        urls += links_on_page(NIS_CPI_REPORTS, r"/[^/]*cpi[^/]*report[^/]*\.pdf$")
        for url in dict.fromkeys(urls):
            dest = out / "reports" / filename_from_url(url)
            status = download(url, dest, force)
            print(f"  {status:<11} {dest.relative_to(ROOT)}")
            log.append({"source": "NIS CPI pdf", "url": url, "file": str(dest.relative_to(ROOT)), "status": status})


def write_min_wage_template(log: list[dict]) -> None:
    print("\n[3/3] MLVT minimum wage (filled in by hand)")
    dest = RAW / "mlvt" / "min_wage.csv"
    if dest.exists():
        print(f"  kept        {dest.relative_to(ROOT)} (already exists; never overwritten)")
        status = "kept"
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["year", "effective_date", "sector", "min_wage_usd", "source_prakas", "verified"])
            for year, usd in MIN_WAGE_STARTER:
                w.writerow([year, f"{year}-01-01", "garment_footwear_travel_goods", usd, "", "no"])
        print(f"  created     {dest.relative_to(ROOT)}  -> check every row against the MLVT Prakas")
        status = "created"
    log.append({"source": "MLVT (manual)", "url": "https://minimumwage.gov.kh/", "file": str(dest.relative_to(ROOT)), "status": status})


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cpi-pdfs", action="store_true", help="also download NIS CPI monthly report PDFs")
    ap.add_argument("--force", action="store_true", help="download again even if the file exists")
    args = ap.parse_args()

    log: list[dict] = []
    failed = False
    for step in (
        lambda: pull_wfp(args.force, log),
        lambda: pull_nis_cpi(args.force, args.cpi_pdfs, log),
        lambda: write_min_wage_template(log),
    ):
        try:
            step()
        except Exception as err:  # noqa: BLE001 - keep going with the other sources
            failed = True
            print(f"  ERROR: {err}", file=sys.stderr)

    # Record what was downloaded and when, so the data can be traced back
    manifest = RAW / "download_log.csv"
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new_file = not manifest.exists()
    with manifest.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["timestamp_utc", "source", "url", "file", "status"])
        if new_file:
            w.writeheader()
        for row in log:
            w.writerow({"timestamp_utc": stamp, **row})

    errors = [r for r in log if r["status"].startswith("ERROR")]
    print(f"\nDone. {len(log)} files checked, {len(errors)} errors. Log: {manifest.relative_to(ROOT)}")
    return 1 if (failed or errors) else 0


if __name__ == "__main__":
    sys.exit(main())
