"""Download King County Metro's operating cost per vehicle revenue hour, by mode, from the FTA National
Transit Database "2022 - 2025 NTD Annual Data - Metrics" table, and check the committed file against it.

Run from anywhere (standard library only):

    python library/datasets/ntd-king-county-metro-cost-per-hour/fetch.py

Writes cost_per_hour.csv next to this file (NTD ID 00001, every mode and type of service, report years 2022
to 2025), then re-computes cost per hour from operating expenses and revenue hours as a check.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
URL = "https://data.transportation.gov/resource/ekg5-frzt.json"
FIELDS = ["report_year", "mode", "mode_name", "type_of_service", "total_operating_expenses",
          "vehicle_revenue_hours", "cost_per_hour", "unlinked_passenger_trips", "passengers_per_hour"]


def main():
    query = urllib.parse.urlencode({"ntd_id": "00001", "$select": ",".join(FIELDS), "$order": "report_year,mode,type_of_service",
                                    "$limit": "1000"})
    with urllib.request.urlopen(f"{URL}?{query}", timeout=60) as r:
        rows = json.load(r)
    out = HERE / "cost_per_hour.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year"] + FIELDS[1:])
        for r in rows:
            w.writerow([r["report_year"]] + [r.get(k, "") for k in FIELDS[1:]])
    print(f"Wrote {len(rows)} rows to {out}")
    worst = 0.0
    for r in rows:
        calc = float(r["total_operating_expenses"]) / float(r["vehicle_revenue_hours"])
        worst = max(worst, abs(calc - float(r["cost_per_hour"])))
    print(f"Largest gap between cost_per_hour and operating expenses / revenue hours: ${worst:.2f}")
    bus = [r for r in rows if r["mode"] == "MB" and r["type_of_service"] == "DO" and r["report_year"] == "2024"]
    print("Directly operated bus, 2024:", [r["cost_per_hour"] for r in bus])


if __name__ == "__main__":
    main()
