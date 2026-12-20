"""Did assessed land values rise near new Link light rail stations? A before-and-after comparison of King County parcels.

Run from the repository folder, after estimate.py's inputs and the home sales dataset's Value History and Parcel files:

    python library/analysis/link-station-home-prices/land_values.py

Each parcel within 2 miles of a station (stations.csv; locations from King County's address points) gets its nearest station
and ring, as in estimate.py. Its land value in each year is the Assessor's appraised land value (ApprLandVal; for exempt land
too) from the Value History file, the latest record for each parcel and tax year. A tax year's value is the Assessor's estimate
as of 1 January of the year before, so year = tax year - 1. The log land value is regressed on fixed effects for each parcel
and each station area and year, and indicators for the near and middle rings in three periods (construction: the 5 years
before opening; the first 5 years after; later), against six or more years before opening; standard errors clustered by
station area. Run for all parcels, and apart for land in single-family use and in other uses (apartments, condominiums,
commercial and the like; the Parcel file's present use, today's). Years 1999 to 2025 (tax years 2000 to 2026).
Writes land_values_pooled.csv and land_values_event_study.csv; the parcel-year table stays in raw/ (not committed).
Limits: assessed values are the Assessor's estimates, made with mass-appraisal models by neighbourhood, not market prices; a
parcel split or merged gets new numbers, so only parcels whose number lasts are followed; present use is today's.
"""
import csv
import io
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import estimate as est  # noqa: E402

DATA = HERE.parents[1] / "datasets" / "king-county-assessor-home-sales" / "raw"
CACHE = HERE / "raw" / "land_values_near_stations.csv"
FIRST, LAST = 1999, 2025
SINGLE_FAMILY = {"2"}  # PresentUse 2: Single Family (Res Use/Zone) (EXTR_LookUp.csv, type 102)


def parcels():
    p = pd.read_csv(DATA / "parcel_points.csv", dtype={"pin": str})
    st = est.stations()
    miles, idx = est.nearest(p, st)
    p["miles"], p["station"], p["segment"] = miles, st.station.to_numpy()[idx], st.segment.to_numpy()[idx]
    p["opened"] = st.opened.to_numpy()[idx]
    p = p[p.miles < 2.0].copy()
    p["ring"] = pd.cut(p.miles, [0, 0.5, 1.0, 2.0], right=False, labels=["near", "middle", "comparison"]).astype(str)
    use = {}
    with zipfile.ZipFile(DATA / "Parcel.zip") as z:
        for r in csv.DictReader(io.TextIOWrapper(z.open("EXTR_Parcel.csv"), "latin-1")):
            use[r["Major"].strip() + r["Minor"].strip()] = (r["PresentUse"].strip(), r["SqFtLot"].strip())
    p["present_use"] = p.pin.map(lambda k: use.get(k, ("", ""))[0])
    p["sqft_lot"] = pd.to_numeric(p.pin.map(lambda k: use.get(k, ("", ""))[1]), errors="coerce")
    return p


def extract(pins):
    """Latest appraised land and building value for each parcel and tax year, for the given parcels."""
    best = {}
    with zipfile.ZipFile(DATA / "Value_History.zip") as z:
        for name in z.namelist():
            for r in csv.DictReader(io.TextIOWrapper(z.open(name), "latin-1")):
                pin = r["Major"].strip() + r["Minor"].strip()
                if pin not in pins:
                    continue
                ty = int(r["TaxYr"] or 0)
                if not FIRST + 1 <= ty <= LAST + 1:
                    continue
                key = (pin, ty)
                stamp = r["ChangeDate"] or ""
                if key not in best or stamp >= best[key][0]:
                    best[key] = (stamp, r["ApprLandVal"], r["ApprImpsVal"])
            print("  read", name, f"({len(best):,} parcel-years so far)", flush=True)
    CACHE.parent.mkdir(exist_ok=True)
    with open(CACHE, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["pin", "year", "land_value", "building_value"])
        for (pin, ty), (_, land, imps) in sorted(best.items()):
            w.writerow([pin, ty - 1, land, imps])


def main():
    p = parcels()
    print(f"{len(p):,} parcels within 2 miles of a station")
    if not CACHE.exists():
        extract(set(p.pin))
    v = pd.read_csv(CACHE, dtype={"pin": str})
    v = v[pd.to_numeric(v.land_value, errors="coerce") > 0].copy()
    v = v.merge(p[["pin", "station", "segment", "opened", "ring", "present_use"]], on="pin")
    v["ln_price"] = np.log(v.land_value.astype(float))
    v["event"] = (v.year - pd.to_datetime(v.opened).dt.year).clip(est.EVENT_MIN, est.EVENT_MAX)
    v["area_year"] = v.station + "|" + v.year.astype(str)
    v["area_ring"] = v.station + "|" + v.ring
    v["age2"] = 0.0
    # parcels followed over at least ten years, so each compares itself before and after
    v = v[v.groupby("pin").year.transform("size") >= 10].copy()
    print(f"{len(v):,} parcel-years for {v.pin.nunique():,} parcels")

    def periods(sub):
        t = {}
        for ring in ("near", "middle"):
            for name, lo, hi in (("construction", -5, -1), ("first_5_years", 0, 4), ("later", 5, est.EVENT_MAX)):
                t[f"{ring}|{name}"] = ((sub.ring == ring) & sub.event.between(lo, hi)).astype(float)
        return pd.DataFrame(t, index=sub.index)

    rows = []
    for label, sub in (("all parcels", v), ("single-family use", v[v.present_use.isin(SINGLE_FAMILY)]),
                       ("other uses", v[~v.present_use.isin(SINGLE_FAMILY)])):
        X = periods(sub)
        r = est.pct(fit_panel(sub, X)).reset_index()
        r.insert(0, "parcels", label)
        r["parcel_years"] = len(sub)
        rows.append(r)
        print(label, r.to_string(index=False), sep="\n", flush=True)
    pd.concat(rows).to_csv(HERE / "land_values_pooled.csv", index=False, lineterminator="\n")

    ev = {}
    for k in range(est.EVENT_MIN, est.EVENT_MAX + 1):
        if k not in est.REFERENCE:
            ev[f"near_{k}"] = ((v.ring == "near") & (v.event == k)).astype(float)
    es = est.pct(fit_panel(v, pd.DataFrame(ev, index=v.index))).reset_index()
    es["event_year"] = es.term.str.split("_").str[1].astype(int)
    es[["event_year", "coefficient", "se", "percent", "percent_low", "percent_high"]].to_csv(
        HERE / "land_values_event_study.csv", index=False, lineterminator="\n")


def fit_panel(s, terms):
    """Log land value on the terms, with parcel, station area and year, and station area and ring fixed effects."""
    groups = ["pin", "area_year"]
    d = pd.concat([terms, s[["ln_price"] + groups]], axis=1)
    cols = list(terms.columns)
    r = est.absorb(d, cols + ["ln_price"], groups, rounds=200, tol=1e-7)
    keep = [c for c in cols if r[c].abs().max() > 1e-9]
    n_fe = sum(s[g].nunique() for g in groups)
    b, se = est.ols_cluster(r.ln_price.to_numpy(), r[keep].to_numpy(), s.station.to_numpy(), n_fe)
    return pd.DataFrame({"term": keep, "coefficient": b, "se": se}).set_index("term")


if __name__ == "__main__":
    main()
