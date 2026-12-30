"""Miles driven on all public roads in each Washington county, from the state's yearly report to the federal government.

    python library/datasets/puget-sound-vehicle-miles/fetch.py

Downloads one small spreadsheet to raw/ (not committed) and writes county_miles.csv. Needs openpyxl.
"""
import csv
import urllib.request
from pathlib import Path

import openpyxl

HERE = Path(__file__).parent
URL = "https://wsdot.wa.gov/sites/default/files/2024-10/DVMT-COrpt.xlsx"

raw = HERE / "raw" / "DVMT-COrpt.xlsx"
if not raw.exists():
    raw.parent.mkdir(exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
        raw.write_bytes(r.read())
sheet = list(openpyxl.load_workbook(raw, data_only=True).active.iter_rows(values_only=True))
assert "2023" in str(sheet[0]) and "Daily VMT" in str(sheet[5]) and "(in 1,000s)" in str(sheet[6]), "the layout changed"
rows = []
for r in sheet[7:]:
    cells = [c for c in r if c is not None]
    if len(cells) >= 6 and isinstance(cells[1], int):
        rows.append({"county": cells[0].strip(), "year": 2023, "lane_miles": round(cells[3]), "vehicle_miles_per_day": round(cells[4] * 1000), "vehicle_miles_per_year": round(cells[5] * 1000)})
assert len(rows) == 39, len(rows)
with open(HERE / "county_miles.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
three = [r for r in rows if r["county"] in ("King", "Pierce", "Snohomish")]
print(len(rows), "counties;", sum(r["vehicle_miles_per_year"] for r in three), "miles a year in King, Pierce and Snohomish")
