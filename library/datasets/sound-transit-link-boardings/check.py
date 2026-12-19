"""Re-check the station boardings transcribed from Sound Transit's ridership dashboard.

Run from the repository folder (standard library only):

    python library/datasets/sound-transit-link-boardings/check.py

The dashboard (https://www.soundtransit.org/ride-with-us/system-performance-tracker/ridership, Power BI, Link page) has no
download, so station_boardings_monthly.csv and dashboard_monthly_totals.csv were read from it (see the README for the steps).
This script checks that each month's station weekday averages add up to the dashboard's Link average weekday, within the
stations' rounding; that the dashboard's average weekday is its weekday total over the month's Monday-to-Friday days; and that,
where the downloaded spreadsheet covers the month, its weekday total is the same.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent


def read(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    bad = 0
    sums, n = defaultdict(int), defaultdict(int)
    for r in read("station_boardings_monthly.csv"):
        k = (int(r["year"]), int(r["month"]))
        sums[k] += int(r["average_weekday_boardings"])
        n[k] += 1
    sheet = {(int(r["year"]), int(r["month"])): r for r in read("link_boardings_monthly.csv")}
    for r in read("dashboard_monthly_totals.csv"):
        k = (int(r["year"]), int(r["month"]))
        avg, total = int(r["average_weekday_boardings"]), int(r["weekday_boardings"])
        if abs(sums[k] - avg) > n[k] / 2:
            print(f"{k}: stations add to {sums[k]}, dashboard average weekday {avg}")
            bad += 1
        if k in sheet:
            if int(sheet[k]["weekday_boardings"]) != total:
                print(f"{k}: dashboard weekday total {total}, spreadsheet {sheet[k]['weekday_boardings']}")
                bad += 1
            if abs(total / int(sheet[k]["monday_to_friday_days"]) - avg) > 1:
                print(f"{k}: dashboard average {avg} is not the weekday total over Monday-to-Friday days")
                bad += 1
        print(f"{k[0]}-{k[1]:02d}: {n[k]} stations add to {sums[k]}; dashboard {avg}")
    print("all checks passed" if not bad else f"{bad} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
