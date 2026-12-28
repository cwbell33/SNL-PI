"""Rebuild monthly.csv from Waymo's quarterly reports to the California Public Utilities Commission.

    python library/datasets/waymo-california-monthly-miles/fetch.py

Downloads each quarter's zip (kept in raw/, which git ignores), reads only the monthly totals for driverless service, and
prints checks. To add a quarter, add it to QUARTERS. Needs only Python.
"""
import csv
import io
import re
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
URL = ("https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/consumer-protection-and-enforcement-division/documents/tlab/"
       "av-programs/waymo-deployment-{}.zip")
QUARTERS = ["2025q3", "2025q4", "2026q1", "2026q2", "2026q3"]
FIELDS = {"trips": "TotalTrips", "miles_no_trip": "TotalVMTPeriod1", "miles_to_pickup": "TotalVMTPeriod2", "miles_with_passenger": "TotalVMTPeriod3",
          "miles_electric": "TotalVMTZEV", "passengers": "TotalPassengersCarried", "passenger_miles": "TotalPMT",
          "wheelchair_vehicles_requested": "TotalWAVsRequested", "wheelchair_vehicles_provided": "TotalWAVsFulfilled",
          "waiting_hours": "TotalWaiting"}


def rows(quarter):
    path = HERE / "raw" / f"waymo-{quarter}.zip"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        req = urllib.request.Request(URL.format(quarter), headers={"User-Agent": "Mozilla/5.0"})
        path.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    with zipfile.ZipFile(path) as z:
        # the driverless monthly file; "Tract" files and the "Drivered" service (no trips) are others
        names = [n for n in z.namelist() if re.search(r"driverless.*/[^/]*AV_Month[^/]*Deployment\.csv$", n, re.I) and "Tract" not in n]
        assert len(names) == 1, names
        for r in csv.DictReader(io.StringIO(z.read(names[0]).decode("utf-8-sig"))):
            num = {k: float(r[f].replace(",", "")) for k, f in FIELDS.items()}
            total = num["miles_no_trip"] + num["miles_to_pickup"] + num["miles_with_passenger"]
            assert abs(total - num["miles_electric"]) < 1, "miles by period should add up to the all-electric total"
            yield {"month": f"{r['Year']}-{int(r['Month']):02d}", **{k: int(round(v)) for k, v in num.items() if k != "miles_electric"},
                   "miles_total": round(total), "empty_share": round(1 - num["miles_with_passenger"] / total, 4)}


def main():
    out = [r for q in QUARTERS for r in rows(q)]
    assert [r["month"] for r in out] == sorted({r["month"] for r in out}) and len(out) == 3 * len(QUARTERS)
    cols = ["month", "trips", "passengers", "miles_no_trip", "miles_to_pickup", "miles_with_passenger", "miles_total", "empty_share",
            "passenger_miles", "wheelchair_vehicles_requested", "wheelchair_vehicles_provided", "waiting_hours"]
    with open(HERE / "monthly.csv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r["month"], r["trips"], f"{100 * r['empty_share']:.1f}% empty", f"{r['miles_with_passenger'] / r['trips']:.1f} miles a trip,",
              f"{60 * r['waiting_hours'] / r['trips']:.0f} minutes waiting between trips")
    for label, part in (("all", out), ("last 12 months", out[-12:]), ("last 3 months", out[-3:])):
        total = sum(r["miles_total"] for r in part)
        print(f"{label}: {100 * (1 - sum(r['miles_with_passenger'] for r in part) / total):.1f}% empty,",
              f"{total / sum(r['miles_with_passenger'] for r in part):.2f} miles driven per mile with a passenger")


if __name__ == "__main__":
    main()
