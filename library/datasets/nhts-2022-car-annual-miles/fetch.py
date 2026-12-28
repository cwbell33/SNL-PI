"""How many miles a year US household cars are driven, from the 2022 National Household Travel Survey.

Run from the repository folder (needs Python 3.9+ and numpy):

    python library/datasets/nhts-2022-car-annual-miles/fetch.py

Downloads FHWA's public-use files (about 4.5 MB zipped) into raw/ (not committed) and writes, next to this file:
- share_by_annual_miles.csv: weighted share of cars, and of all miles, below each yearly mileage, for three groups;
- driving_speed.csv: average miles, minutes and speed of trips by a household driver.

Definitions (codebook):
- cars: VEHTYPE 01 car, 02 van, 03 SUV, 04 pickup; vehicles used for business (VEHCOMMERCIAL 01) are left out;
- yearly miles: ANNMILES, the household's own estimate; missing answers are left out;
- metro areas of 1 million or more: MSASIZE 04 and 05; weight: WTHHFIN;
- least-used car: the lowest ANNMILES in a home with two or more of these cars;
- trips: DRVR_FLG 01 in one of those vehicle types (TRPTRANS 01-04), weight WTTRDFIN.
"""
import csv
import io
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ZIP = HERE / "raw" / "nhts_2022_csv.zip"
URL = "https://nhts.ornl.gov/media/2022/download/csv.zip"
TYPES = {"01", "02", "03", "04"}
MILES = [1000, 2000, 3000, 4000, 5000, 6000, 8000, 10000, 15000, 20000]
DRAWS, SEED = 500, 2026


def table(name):
    with zipfile.ZipFile(ZIP) as z, z.open(name) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))


def main():
    if not ZIP.exists():
        ZIP.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, ZIP)
    cars = [(r["HOUSEID"], float(r["ANNMILES"]), float(r["WTHHFIN"]), r["MSASIZE"] in ("04", "05")) for r in table("vehv2pub.csv")
            if r["VEHTYPE"] in TYPES and r["VEHCOMMERCIAL"] != "01" and float(r["ANNMILES"]) >= 0]
    homes = defaultdict(list)
    for c in cars:
        homes[c[0]].append(c)
    groups = {"all cars": cars, "metro areas of 1 million or more": [c for c in cars if c[3]],
              "least-used car in homes with two or more": [min(h, key=lambda c: c[1]) for h in homes.values() if len(h) > 1]}
    rng = np.random.default_rng(SEED)
    with open(HERE / "share_by_annual_miles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", "cars_in_survey", "average_miles", "under_miles", "share_of_cars", "share_low", "share_high", "share_of_miles"])
        for name, g in groups.items():
            miles, weight = np.array([c[1] for c in g]), np.array([c[2] for c in g])
            _, home = np.unique([c[0] for c in g], return_inverse=True)
            n = home.max() + 1
            draws = np.array([np.bincount(rng.integers(0, n, n), minlength=n)[home] * weight for _ in range(DRAWS)])  # resample whole households
            for m in MILES:
                under = miles < m
                low, high = np.percentile(draws[:, under].sum(1) / draws.sum(1), [2.5, 97.5])
                w.writerow([name, len(g), round(np.average(miles, weights=weight)), m, f"{weight[under].sum() / weight.sum():.3f}", f"{low:.3f}", f"{high:.3f}",
                            f"{(weight * miles)[under].sum() / (weight * miles).sum():.3f}"])
            print(name, len(g), round(np.average(miles, weights=weight)))
    trips = np.array([(float(r["TRPMILES"]), float(r["TRVLCMIN"]), float(r["WTTRDFIN"])) for r in table("tripv2pub.csv")
                      if r["DRVR_FLG"] == "01" and r["TRPTRANS"] in TYPES and float(r["TRVLCMIN"]) > 0 and float(r["TRPMILES"]) >= 0])
    miles, minutes = (np.average(trips[:, k], weights=trips[:, 2]) for k in (0, 1))
    with open(HERE / "driving_speed.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["trips_in_survey", "average_miles", "average_minutes", "miles_per_hour"])
        w.writerow([len(trips), f"{miles:.2f}", f"{minutes:.2f}", f"{60 * miles / minutes:.1f}"])

    # all trips by all means: annual trip weights over 365 days, divided by people aged 5 and up
    people, made = defaultdict(float), defaultdict(float)
    for r in table("perv2pub.csv"):
        for g in ("Whole country", "Metro areas of 3 million or more" if r["MSASIZE"] == "05" else ""):
            people[g] += float(r["WTPERFIN"])
    for r in table("tripv2pub.csv"):
        for g in ("Whole country", "Metro areas of 3 million or more" if r["MSASIZE"] == "05" else ""):
            made[g] += float(r["WTTRDFIN"]) / 365
    with open(HERE / "trips_per_person.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["area", "trips_per_person_per_day"])
        for g in ("Whole country", "Metro areas of 3 million or more"):
            w.writerow([g, f"{made[g] / people[g]:.2f}"])


if __name__ == "__main__":
    main()
