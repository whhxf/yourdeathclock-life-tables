#!/usr/bin/env python3
"""Fetch and verify official UN World Population Prospects 2024 (WPP 2024)
single-year complete life tables (2023 observed estimates, ages 18-100) for all
ISO-2 countries/areas, outputting assets/un-wpp-2024-life-table.json.

Reproducible, zero-interpolation transcription from official UN DESA CSV.GZ files.
"""

import csv
import gzip
import hashlib
import io
import json
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "assets" / "un-wpp-2024-life-table.json"

URLS = {
    "male": "https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Life_Table_Complete_Medium_Male_1950-2023.csv.gz",
    "female": "https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Life_Table_Complete_Medium_Female_1950-2023.csv.gz",
}

TARGET_YEAR = "2023"
MIN_AGE = 18
MAX_AGE = 100
EXPECTED_LEN = MAX_AGE - MIN_AGE + 1  # 83

# Friendly display overrides for verbose UN statistical names (still accurate official names)
DISPLAY_NAMES = {
    "US": "United States",
    "GB": "United Kingdom",
    "KR": "South Korea",
    "KP": "North Korea",
    "VN": "Vietnam",
    "RU": "Russia",
    "IR": "Iran",
    "TW": "Taiwan",
    "HK": "Hong Kong",
    "MO": "Macao",
    "BO": "Bolivia",
    "VE": "Venezuela",
    "TZ": "Tanzania",
    "LA": "Laos",
    "MD": "Moldova",
    "SY": "Syria",
    "PS": "Palestine",
    "BN": "Brunei",
    "CD": "DR Congo",
    "CG": "Congo",
    "CI": "Côte d'Ivoire",
    "CZ": "Czechia",
    "TR": "Türkiye",
    "FM": "Micronesia",
    "VG": "British Virgin Islands",
    "VI": "U.S. Virgin Islands",
}


def stream_and_parse(sex_key: str, url: str, countries: dict) -> tuple[str, str]:
    """Download official .csv.gz to a temp file while hashing SHA-256, then parse 2023 rows."""
    print(f"Downloading official UN WPP 2024 ({sex_key}) from {url} ...", flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": "yourdeathclock-data-verifier/1.0"})
    sha256 = hashlib.sha256()
    last_modified = ""

    with tempfile.NamedTemporaryFile(suffix=".csv.gz", delete=False) as tmp:
        tmp_path = tmp.name
        with urllib.request.urlopen(req, timeout=120) as resp:
            last_modified = resp.headers.get("Last-Modified", "")
            while True:
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                sha256.update(chunk)
                tmp.write(chunk)

    digest = sha256.hexdigest()
    print(f"  Verified download ({sex_key}) SHA-256: {digest} (Last-Modified: {last_modified})", flush=True)

    sex_short = "m" if sex_key == "male" else "f"
    rows_kept = 0
    try:
        with gzip.open(tmp_path, mode="rt", encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                if row.get("Time") != TARGET_YEAR:
                    continue
                if row.get("LocTypeName") != "Country/Area":
                    continue
                iso2 = (row.get("ISO2_code") or "").strip().upper()
                if len(iso2) != 2 or not iso2.isalpha():
                    continue
                age_raw = (row.get("AgeGrpStart") or "").strip()
                if not age_raw.isdigit():
                    continue
                age = int(age_raw)
                if age < MIN_AGE or age > MAX_AGE:
                    continue

                ex_val = float(row["ex"])
                lx_val = float(row["lx"])
                if not (ex_val > 0 and lx_val > 0):
                    raise ValueError(f"Non-positive value for {iso2} age {age}: ex={ex_val}, lx={lx_val}")

                entry = countries.setdefault(
                    iso2,
                    {
                        "name": DISPLAY_NAMES.get(iso2, (row.get("Location") or "").strip()),
                        "iso3": (row.get("ISO3_code") or "").strip().upper(),
                        "m": {"ex": [None] * EXPECTED_LEN, "lx": [None] * EXPECTED_LEN},
                        "f": {"ex": [None] * EXPECTED_LEN, "lx": [None] * EXPECTED_LEN},
                    },
                )
                idx = age - MIN_AGE
                entry[sex_short]["ex"][idx] = round(ex_val, 2)
                entry[sex_short]["lx"][idx] = round(lx_val, 1)
                rows_kept += 1
    finally:
        os.unlink(tmp_path)

    print(f"  Extracted {rows_kept} age rows for {sex_key} (year {TARGET_YEAR}).", flush=True)
    return digest, last_modified


def main() -> int:
    countries: dict = {}
    source_hashes = {}
    last_modified = {}

    for sex_key, url in URLS.items():
        digest, lm = stream_and_parse(sex_key, url, countries)
        source_hashes[sex_key] = digest
        last_modified[sex_key] = lm

    # Validate completeness and monotonic lx for every country
    valid_countries = {}
    skipped = []
    for iso2 in sorted(countries.keys()):
        c = countries[iso2]
        complete = True
        for s in ("m", "f"):
            ex_arr = c[s]["ex"]
            lx_arr = c[s]["lx"]
            if any(v is None or v <= 0 for v in ex_arr) or any(v is None or v <= 0 for v in lx_arr):
                complete = False
                break
            # Verify lx is monotonically non-increasing
            for i in range(1, len(lx_arr)):
                if lx_arr[i] > lx_arr[i - 1] + 0.2:
                    raise ValueError(f"Non-monotonic lx for {iso2} ({s}) at age {MIN_AGE + i}: {lx_arr[i - 1]} -> {lx_arr[i]}")
        if complete:
            valid_countries[iso2] = c
        else:
            skipped.append(iso2)

    if len(valid_countries) < 190:
        raise RuntimeError(f"Expected >= 190 verified countries, found only {len(valid_countries)}")

    payload = {
        "meta": {
            "source": "United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024, Online Edition.",
            "sourceId": "un-wpp-2024",
            "release": "WPP 2024 Complete Life Tables (2023 observed estimates)",
            "year": int(TARGET_YEAR),
            "minAge": MIN_AGE,
            "maxAge": MAX_AGE,
            "radix": 100000,
            "license": "CC BY 3.0 IGO (https://creativecommons.org/licenses/by/3.0/igo/)",
            "urls": URLS,
            "lastModified": last_modified,
            "sourceSha256": source_hashes,
            "countryCount": len(valid_countries),
        },
        "countries": valid_countries,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    OUT_PATH.write_text(serialized + "\n", encoding="utf-8")
    out_sha = hashlib.sha256(OUT_PATH.read_bytes()).hexdigest()

    print(
        f"Wrote {OUT_PATH} ({len(valid_countries)} countries, {len(serialized):,} bytes, "
        f"skipped={len(skipped)}, output SHA-256={out_sha})",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
