"""Was more housing built near new Link light rail stations after they opened? Homes by year built, near against farther out.

Run from the repository folder, after the home sales dataset's fetch.py and its Condo, Apartment and Parcel files:

    python library/analysis/link-station-home-prices/new_homes.py

Homes standing today, by the year their building was built (the Assessor's current records), each placed at its parcel
(King County's address points) and assigned to its nearest station and ring as in estimate.py:
- houses, townhouses and small multiplexes: Residential Building, living units per building;
- apartments: Apartment Complex, units per complex;
- condominiums: Condo Complex, units per complex, placed at the mean of the address points on its Major number's parcels.
For each station and period relative to its opening (6 to 10 years before; construction, 1 to 5 years before; the first 5
years after; later), homes built per year in the near ring (within 0.5 mile) and the comparison ring (1 to 2 miles). The
change in the near ring's share of new homes, after against before construction, is the difference-in-differences measure;
its range comes from resampling station areas (2,000 draws). Stations opened in 2021 or earlier have five years after.
Writes new_homes_by_period.csv (all such stations together, and again without the five downtown tunnel stations, whose near
rings are downtown itself), new_homes_by_station.csv (counts under 10 shown as "<10").
Limits: only buildings standing today are counted, so homes built and later demolished are missing (more so for early
years); mixed-use buildings the Assessor values as commercial are missing; a complex's units are all placed at one point.
"""
import csv
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import estimate as est  # noqa: E402

DATA = HERE.parents[1] / "datasets" / "king-county-assessor-home-sales" / "raw"
PERIODS = [("before", -10, -6), ("construction", -5, -1), ("first_5_years", 0, 4), ("later", 5, 30)]
LAST_YEAR = 2026


def rows(zipname, member):
    with zipfile.ZipFile(DATA / zipname) as z:
        yield from csv.DictReader(io.TextIOWrapper(z.open(member), "latin-1"))


def homes():
    pts = pd.read_csv(DATA / "parcel_points.csv", dtype={"pin": str}).set_index("pin")
    out = []
    for r in rows("Residential_Building.zip", "EXTR_ResBldg.csv"):
        out.append(("house or townhouse", r["Major"].strip() + r["Minor"].strip(), r["NbrLivingUnits"], r["YrBuilt"]))
    for r in rows("Apartment_Complex.zip", "EXTR_AptComplex.csv"):
        out.append(("apartment", r["Major"].strip() + r["Minor"].strip(), r["NbrUnits"], r["YrBuilt"]))
    h = pd.DataFrame(out, columns=["kind", "pin", "units", "year_built"])
    h = h.join(pts[["lat", "lon"]], on="pin")
    # condominiums: one row per complex, at the mean of the address points on its parcels (the units themselves have none;
    # a condominium's Major number is its own)
    p2 = pts.reset_index()
    loc = p2.assign(major=p2.pin.str[:6]).groupby("major")[["lat", "lon"]].mean()
    c = pd.DataFrame([(r["Major"].strip(), r["NbrUnits"], r["YrBuilt"]) for r in rows("Condo_Complex_and_Units.zip", "EXTR_CondoComplex.csv")],
                     columns=["major", "units", "year_built"]).join(loc, on="major")
    c["kind"], c["pin"] = "condominium", c.major
    h = pd.concat([h, c[["kind", "pin", "units", "year_built", "lat", "lon"]]], ignore_index=True)
    for col in ("units", "year_built"):
        h[col] = pd.to_numeric(h[col], errors="coerce")
    return h.dropna(subset=["lat", "lon", "units", "year_built"]).query("units > 0 and year_built > 1900")


def by_period(h):
    t = h.groupby(["station", "period", "ring"]).units.sum().unstack("ring").fillna(0.0)
    years = {p: hi - lo + 1 for p, lo, hi in PERIODS}
    return t, years


def share_change(t, stations):
    sub = t.loc[t.index.get_level_values(0).isin(stations)].groupby(level=1).sum()
    share = sub["near"] / (sub["near"] + sub["comparison"])
    return share


def main():
    st = est.stations()
    h = homes()
    miles, idx = est.nearest(h, st)
    h["miles"], h["station"], h["opened_year"] = miles, st.station.to_numpy()[idx], pd.to_datetime(st.opened.to_numpy()[idx]).year
    h = h[h.miles < 2.0].copy()
    h["ring"] = pd.cut(h.miles, [0, 0.5, 1.0, 2.0], right=False, labels=["near", "middle", "comparison"]).astype(str)
    h["event"] = h.year_built - h.opened_year
    h["period"] = None
    for name, lo, hi in PERIODS:
        h.loc[h.event.between(lo, hi), "period"] = name
    h = h.dropna(subset=["period"])
    print(f"{int(h.units.sum()):,} homes built within 2 miles of a station in the study periods")

    downtown = {"Westlake", "Symphony", "Pioneer Square", "Int'l Dist/Chinatown", "Stadium"}
    out = []
    for label, old in (("all stations opened by 2021", st[pd.to_datetime(st.opened).dt.year <= 2021].station.tolist()),
                       ("without downtown tunnel stations", [x for x in st[pd.to_datetime(st.opened).dt.year <= 2021].station if x not in downtown])):
        out.append(pool(h, st, old, label))
    res = pd.concat(out)
    res.to_csv(HERE / "new_homes_by_period.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 220)
    print(res.to_string(index=False))

    s = h.groupby(["station", "period", "ring"]).units.sum().unstack("ring").fillna(0).astype(int).reset_index()
    for c in ("near", "middle", "comparison"):
        s[c] = s[c].map(lambda v: "<10" if v < 10 else str(v))
    s.to_csv(HERE / "new_homes_by_station.csv", index=False, lineterminator="\n")
    kinds = h.groupby(["kind", "period", "ring"]).units.sum().unstack("ring").fillna(0).astype(int)
    print(kinds.to_string())


def pool(h, st, old, label):
    t, years = by_period(h[h.station.isin(old)])
    pooled = t.groupby(level=1).sum().reindex([p for p, _, _ in PERIODS])
    opened = st.set_index("station").opened.dt.year
    span = {p: sum(max(0, min(hi, LAST_YEAR - opened[s]) - lo + 1) for s in old) for p, lo, hi in PERIODS}
    pooled["station_years"] = [span[p] for p in pooled.index]
    for ring in ("near", "middle", "comparison"):
        pooled[f"{ring}_per_station_year"] = (pooled[ring] / pooled.station_years).round(1)
    pooled["near_share"] = (pooled.near / (pooled.near + pooled.comparison)).round(4)
    # resample station areas for a range on the change in the near share (first 5 years after, against before)
    rng = np.random.default_rng(0)
    stations = sorted(set(t.index.get_level_values(0)))
    draws = {p: [] for p in ("construction", "first_5_years", "later")}
    for _ in range(2000):
        pick = rng.choice(stations, len(stations), replace=True)
        sub = pd.concat([t.xs(s, level=0) for s in pick if s in t.index.get_level_values(0)]).groupby(level=0).sum()
        sh = sub.near / (sub.near + sub.comparison)
        for p in draws:
            if p in sh and "before" in sh:
                draws[p].append(sh[p] - sh["before"])
    pooled["change_in_near_share_vs_before"] = [round(pooled.near_share[p] - pooled.near_share["before"], 4) if p != "before" else 0.0
                                                for p in pooled.index]
    pooled["change_low"] = [round(np.percentile(draws[p], 2.5), 4) if p in draws else "" for p in pooled.index]
    pooled["change_high"] = [round(np.percentile(draws[p], 97.5), 4) if p in draws else "" for p in pooled.index]
    pooled.insert(0, "stations", len(stations))
    pooled.insert(0, "sample", label)
    return pooled.reset_index()


if __name__ == "__main__":
    main()
