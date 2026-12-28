"""Download fare revenue, rides, service hours and operating cost by mode for the five transit agencies of the Seattle area,
from the FTA National Transit Database "2022 - 2025 NTD Annual Data - Metrics" table, and check it.

Run from anywhere (standard library only; a few seconds):

    python library/datasets/ntd-puget-sound-transit-fares-and-costs/fetch.py

Writes fares_and_costs.csv next to this file.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
URL = "https://data.transportation.gov/resource/ekg5-frzt.json"
AGENCIES = {"00001": "King County Metro", "00003": "Pierce Transit", "00005": "Everett Transit", "00029": "Community Transit",
            "00040": "Sound Transit"}
FIELDS = ["mode", "mode_name", "type_of_service", "fare_revenues_earned", "unlinked_passenger_trips", "total_operating_expenses",
          "vehicle_revenue_hours", "fare_revenues_per_unlinked", "cost_per_hour", "passenger_miles"]


def main():
    out = []
    for ntd_id, agency in AGENCIES.items():
        query = urllib.parse.urlencode({"ntd_id": ntd_id, "$select": ",".join(["report_year"] + FIELDS),
                                        "$order": "report_year,mode,type_of_service", "$limit": "1000"})
        with urllib.request.urlopen(f"{URL}?{query}", timeout=60) as r:
            out += [[agency, ntd_id, x["report_year"]] + [x.get(k, "") for k in FIELDS] for x in json.load(r)]
    with open(HERE / "fares_and_costs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["agency", "ntd_id", "year"] + FIELDS)
        w.writerows(out)
    print(f"Wrote {len(out)} rows")
    rows = [dict(zip(["agency", "ntd_id", "year"] + FIELDS, x)) for x in out]
    fare_gap = cost_gap = 0.0
    for r in rows:
        if r["fare_revenues_per_unlinked"] and float(r["unlinked_passenger_trips"] or 0) > 0:
            fare_gap = max(fare_gap, abs(float(r["fare_revenues_earned"] or 0) / float(r["unlinked_passenger_trips"]) - float(r["fare_revenues_per_unlinked"])))
        if r["cost_per_hour"] and float(r["vehicle_revenue_hours"] or 0) > 0:
            cost_gap = max(cost_gap, abs(float(r["total_operating_expenses"]) / float(r["vehicle_revenue_hours"]) - float(r["cost_per_hour"])))
    print(f"Largest gap between the published ratios and ours: fare per ride ${fare_gap:.3f}, cost per hour ${cost_gap:.3f}")
    for y in sorted({r["year"] for r in rows}):
        fixed = [r for r in rows if r["year"] == y and r["mode"] in ("MB", "CB", "RB", "TB", "LR", "SR", "CR")]
        fare, trips = (sum(float(r[k] or 0) for r in fixed) for k in ("fare_revenues_earned", "unlinked_passenger_trips"))
        print(y, f"buses and trains, all five: ${fare / 1e6:.1f} million fares / {trips / 1e6:.1f} million rides = ${fare / trips:.2f} a ride")
        far, cost = (sum(float(r[k] or 0) for r in fixed) for k in ("passenger_miles", "total_operating_expenses"))
        print("    ", f"{far / 1e6:.0f} million passenger miles: {far / trips:.1f} miles a boarding, ${fare / far:.2f} in fares and ${cost / far:.2f} to run per passenger mile; fares cover {fare / cost:.0%}")


if __name__ == "__main__":
    main()
