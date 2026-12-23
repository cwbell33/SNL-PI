"""How many jobs each home tract can reach, by transit, by car and on foot: the access measures the car-ownership model uses.

Run from the repository folder, after the transit map's base trips (transit_assign.py --skims --tag _alld):

    python library/analysis/puget-sound-full-day-model/accessibility.py [--tag=_alld] [--out=accessibility.csv]

For each home tract i, with E_j the jobs located in tract j (LODES 2024):
- transit: ln(1 + sum_j E_j exp(U_ij)), U_ij the commute model's transit time terms (log_model_parameters.csv): its weights on
  ln(riding minutes, with 3 times the expected minutes late), morning waiting, waiting at the trip's weakest off-peak leg, walking
  and boardings, for tract pairs whose transit trip has at least one boarding (a walk-only trip is not transit);
- car: ln(1 + sum_j E_j exp(-b_car ln(driving minutes))), b_car the commute model's weight on ln(driving minutes), with r5py's
  free-flow driving times (at least 1 minute);
- walk: ln(1 + jobs at tract points within 1.6 km (one mile) in a straight line, the tract's own included).
These are logsums of the kind PSRC's SoundCast feeds its car-ownership model (Bowman and Ben-Akiva 2001), simplified to one
measure per mode. A scenario's transit trips (--tag) give its transit access; car and walk access do not change.
Writes accessibility.csv (or --out).
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
LIB = HERE.parents[1]
MODE = LIB / "analysis" / "puget-sound-commute-mode-choice"
SKIMS = LIB / "maps" / "puget-sound-commute-transit-routes" / "raw"
TRACTS = LIB / "datasets" / "puget-sound-commute-flows-lodes" / "tracts.csv"
TIMES = LIB / "datasets" / "puget-sound-tract-travel-times" / "raw" / "travel_times.csv"
LATE = 3.0
WALK_KM = 1.6


def coefficients():
    with open(MODE / "log_model_parameters.csv", newline="", encoding="utf-8") as f:
        return {r["term"]: float(r["coefficient"]) for r in csv.DictReader(f)}


def tracts():
    t = pd.read_csv(TRACTS, dtype={"tract": str})
    t = t[t.year == 2024].copy()
    t["jobs"] = pd.to_numeric(t.jobs_held_by_any_wa_resident.replace("<10", "5"), errors="coerce").fillna(0)
    t = t[["tract", "lat", "lon", "jobs"]].reset_index(drop=True)
    import core
    if core.LAND_USE:  # a future year's jobs (landuse.py)
        import landuse
        t = landuse.apply_access(t)
    return t


def transit_access(tag, t, b):
    s = pd.read_csv(SKIMS / f"transit_skims{tag}.csv", dtype={"from_id": str, "to_id": str})
    s = s[s.boardings >= 1]
    u = (b["ln_ride_min"] * np.log(np.maximum(s.ride_min + LATE * s.mean_late_min, 1.0)) + b["wait_min"] * s.wait_min
         + b["wait_offpeak_weakest_min"] * s.wait_offpeak_weakest_min + b["walk_min"] * s.walk_min + b["boardings"] * s.boardings)
    jobs = s.to_id.map(t.set_index("tract").jobs).fillna(0)
    tot = (jobs * np.exp(u)).groupby(s.from_id).sum()
    return np.log1p(t.tract.map(tot).fillna(0.0).to_numpy())


def car_access(t, b):
    c = pd.read_csv(TIMES, dtype={"from_id": str, "to_id": str}).dropna(subset=["car_min"])
    jobs = c.to_id.map(t.set_index("tract").jobs).fillna(0)
    tot = (jobs * np.exp(-b["ln_car_min"] * np.log(np.maximum(c.car_min, 1.0)))).groupby(c.from_id).sum()
    return np.log1p(t.tract.map(tot).fillna(0.0).to_numpy())


def walk_access(t):
    lat, lon = np.radians(t.lat.to_numpy()), np.radians(t.lon.to_numpy())
    dy = 6371 * (lat[:, None] - lat[None, :])
    dx = 6371 * (lon[:, None] - lon[None, :]) * np.cos(lat[:, None])
    near = np.hypot(dx, dy) <= WALK_KM
    return np.log1p(near @ t.jobs.to_numpy())


def compute(tag="_alld"):
    t, b = tracts(), coefficients()
    t["access_transit"] = transit_access(tag, t, b)
    t["access_car"] = car_access(t, b)
    t["access_walk"] = walk_access(t)
    return t


def main():
    a = sys.argv[1:]
    tag = next((x.split("=", 1)[1] for x in a if x.startswith("--tag=")), "_alld")
    out = next((x.split("=", 1)[1] for x in a if x.startswith("--out=")), "accessibility.csv")
    t = compute(tag)
    t[["tract", "access_transit", "access_car", "access_walk"]].round(4).to_csv(HERE / out, index=False, lineterminator="\n")
    print(t[["access_transit", "access_car", "access_walk"]].describe().round(2).to_string())
    print(t[["access_transit", "access_car", "access_walk"]].corr().round(2).to_string())


if __name__ == "__main__":
    main()
