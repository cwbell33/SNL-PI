"""Download Seattle's yearly housing permits from the Census Building Permits Survey.

Standard library only. Run from the repository folder:

    python library/datasets/seattle-housing-permits-bps/fetch.py

Writes seattle_permits_bps.csv next to this file. The source is the Census
Bureau's annual place-level files for the West Region (one text file a year).
The units columns are the "estimates with imputation" (the first set of
columns), not the "reported only" set.
"""
import csv
import sys
import urllib.request
from pathlib import Path

FIRST_YEAR, LAST_YEAR = 2012, 2025
URL = "https://www2.census.gov/econ/bps/Place/West%20Region/we{year}a.txt"
STATE = "53"          # Washington
PLACE_NAME = "Seattle"
OUT = Path(__file__).with_name("seattle_permits_bps.csv")
COLUMNS = ["year", "bldgs_1_unit", "units_1_unit", "bldgs_2_unit", "units_2_unit",
           "bldgs_3_4_unit", "units_3_4_unit", "bldgs_5_plus", "units_5_plus", "units_total"]


def fetch(year):
    request = urllib.request.Request(URL.format(year=year),
                                     headers={"User-Agent": "snl-policy-institute-data-script"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("latin-1")


def seattle_row(text, year):
    """The Seattle row as numbers. Columns after the place name are, for 1-unit, 2-unit,
    3-4 unit and 5+ unit structures in turn: buildings, units, value."""
    for line in text.splitlines():
        cells = [c.strip() for c in line.split(",")]
        if len(cells) > 17 and cells[1] == STATE and cells[16] == PLACE_NAME:
            n = [int(float(c)) for c in cells[17:29]]
            row = {"year": year,
                   "bldgs_1_unit": n[0], "units_1_unit": n[1],
                   "bldgs_2_unit": n[3], "units_2_unit": n[4],
                   "bldgs_3_4_unit": n[6], "units_3_4_unit": n[7],
                   "bldgs_5_plus": n[9], "units_5_plus": n[10]}
            row["units_total"] = row["units_1_unit"] + row["units_2_unit"] + row["units_3_4_unit"] + row["units_5_plus"]
            return row
    sys.exit(f"{year}: no row for {PLACE_NAME} (state {STATE}); the file layout may have changed")


def main():
    rows = [seattle_row(fetch(year), year) for year in range(FIRST_YEAR, LAST_YEAR + 1)]
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} years to {OUT.name}")


if __name__ == "__main__":
    main()
