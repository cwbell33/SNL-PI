"""Car miles and cars that each 2046 case takes off the road, and what driving and owning them costs.

Run from the repository folder, after fullday_2046.py:

    python library/analysis/ballard-link-alternatives/car_savings_2046.py --land-use=2046 --against=base_split

For each case against the base network (fullday_2046.py's results/ and the full-day model's raw/od_<name>_<period>.csv):
1. Car person-trips saved per weekday, by part of the day: the drop in all trips less transit trips (trips that are no longer
   made, mostly by households that give up a car, are counted with those moved to transit).
2. Their length: the average straight-line distance of the trips that moved to transit (each origin-destination pair's change in
   transit riders as its weight), times 1.25 for the road network (the full-day model's own factor, core.MIN_KM).
3. Car vehicle-miles saved: person-trips times length over USDOT's average occupancy, 1.34 at the weekday peak (AM and PM) and
   1.41 off-peak (Benefit-Cost Analysis Guidance, 2026 update, Table A-3).
4. Cars fewer: the change in households with one car plus twice the change in households with two or more (two or more is
   counted as two, so this is low).
Costs (2024 dollars):
- Operating, per vehicle-mile: USDOT's $0.56 for light-duty vehicles (fuel, maintenance, tires and mileage depreciation; Table A-4,
  from AAA's Your Driving Costs 2024).
- Owning, per car a year: AAA's 2024 fixed costs that USDOT's figure leaves out: insurance $1,715 and finance $1,332. License,
  registration and taxes ($815) are transfers to government and are left out, as USDOT advises for such payments.
Writes car_savings_2046<land use><_vs_against>.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
FD = ROOT / "library" / "analysis" / "puget-sound-full-day-model"
sys.path.insert(0, str(FD))
import core  # noqa: E402

PERIODS = core.PERIODS
LU = "_lu46" if "--land-use=2046" in sys.argv else ""
AGAINST = next((x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--against=")), "base")
SUF = "" if AGAINST == "base" else f"_vs_{AGAINST}"
CASES = ["ballard", "ballard_dt4", "ballard_9min", "ballard_seattle_center", "ballard_stub", "ballard_stub_split", "brt", "atgrade"]
NETWORK = 1.25
KM_PER_MILE = 1.609344
OCCUPANCY = {"peak": 1.34, "pm": 1.34}  # USDOT Table A-3, weekday peak; other parts of the day off-peak
OCCUPANCY_OFFPEAK = 1.41
COST_PER_MILE = 0.56  # USDOT Table A-4, light-duty vehicles, 2024 dollars
OWN_PER_CAR = {"insurance": 1715.0, "finance": 1332.0}  # AAA Your Driving Costs 2024, per year
TRANSFERS_PER_CAR = 815.0  # AAA 2024 license, registration and taxes: a transfer, reported but not counted


def name(case):
    return f"n46{LU}_{case}_main"


def results(case):
    return pd.read_csv(HERE / "results" / f"fullday_2046{LU}_{case}_main.csv")


def main():
    names, feat = core.tracts()
    km = core.straight_km(feat) * NETWORK
    idx = {t: k for k, t in enumerate(names)}
    base = results(AGAINST)
    rows = []
    for case in CASES:
        f = HERE / "results" / f"fullday_2046{LU}_{case}_main.csv"
        if not f.exists():
            continue
        sc = results(case)
        car = lambda d: d[d.purpose != "households"].assign(car=lambda x: x.trips - x.transit_trips).groupby("period").car.sum()
        dcar = (car(base) - car(sc)).reindex(PERIODS).fillna(0.0)  # car person-trips saved
        miles, lengths = 0.0, {}
        for p in PERIODS:
            od = lambda n: pd.read_csv(FD / "raw" / f"od_{n}_{p}.csv", dtype={"home_tract": str, "work_tract": str})
            a, b = od(name(case)), od(name(AGAINST))
            m = a.merge(b, on=["home_tract", "work_tract"], how="outer", suffixes=("", "_b")).fillna(0.0)
            d = (m.transit_riders + m.pnr_riders) - (m.transit_riders_b + m.pnr_riders_b)
            dist = km[m.home_tract.map(idx).to_numpy(), m.work_tract.map(idx).to_numpy()] / KM_PER_MILE
            lengths[p] = float((d * dist).sum() / d.sum()) if d.sum() > 0 else 0.0
            miles += dcar[p] * lengths[p] / OCCUPANCY.get(p, OCCUPANCY_OFFPEAK)
        hh = lambda d: d[d.purpose == "households"].set_index("group").trips
        dh = hh(sc) - hh(base)
        cars_fewer = -float(dh["one"] + 2 * dh["two_or_more"])
        rows.append({"case": case, "against": AGAINST, "car_person_trips_saved_per_weekday": round(float(dcar.sum())),
                     "mean_trip_miles": round(float(np.average(list(lengths.values()), weights=np.maximum(dcar.to_numpy(), 1e-9))), 2),
                     "car_vehicle_miles_saved_per_weekday": round(miles),
                     "operating_savings_per_weekday_dollars": round(miles * COST_PER_MILE),
                     "households_no_car_change": round(float(dh["none"])), "cars_fewer": round(cars_fewer),
                     "ownership_savings_per_year_dollars": round(cars_fewer * sum(OWN_PER_CAR.values())),
                     "registration_and_taxes_per_year_dollars_not_counted": round(cars_fewer * TRANSFERS_PER_CAR)})
    out = pd.DataFrame(rows)
    out.to_csv(HERE / f"car_savings_2046{LU}{SUF}.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 250)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
