"""Population of every US metropolitan area, July 2025, from the Census Bureau's estimates.

    python library/datasets/us-metro-populations-2025/fetch.py

Downloads one file (under 1 MB) to raw/ (not committed) and writes metros.csv.
"""
import csv
import io
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
URL = "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/metro/totals/cbsa-est2025-alldata.csv"

raw = HERE / "raw" / "cbsa-est2025-alldata.csv"
if not raw.exists():
    raw.parent.mkdir(exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
        raw.write_bytes(r.read())
rows = [{"cbsa": r["CBSA"], "metro": r["NAME"], "population_2025": int(r["POPESTIMATE2025"])}
        for r in csv.DictReader(io.StringIO(raw.read_text(encoding="latin-1"))) if r["LSAD"] == "Metropolitan Statistical Area"]
rows.sort(key=lambda r: -r["population_2025"])
with open(HERE / "metros.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
big = [r for r in rows if r["population_2025"] >= 1_000_000]
here = next(r for r in rows if r["metro"].startswith("Seattle"))
print(len(rows), "metros,", len(big), "of a million or more, with", sum(r["population_2025"] for r in big), "people; Seattle", here["population_2025"], f"{here['population_2025'] / sum(r['population_2025'] for r in big):.2%}")
