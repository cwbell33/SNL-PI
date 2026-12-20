"""Did home prices rise near new Link light rail stations? A before-and-after comparison of King County home sales.

Run from the repository folder, after the King County home sales dataset's fetch.py and the tract travel-time dataset's fetch.py
(for station locations):

    python library/analysis/link-station-home-prices/estimate.py

Method: difference in differences with an event study (as in Ransom 2018 for the Rainier Valley stations, extended to every
King County opening from 2009 to 2026). Each sale is assigned to its nearest station (stations.csv, with Sound Transit's opening
dates; locations from Sound Transit's timetable feed) and a distance ring: near (within 0.5 mile), middle (0.5 to 1 mile) or
comparison (1 to 2 miles). Sales over 2 miles from every station are left out. The log sale price is regressed on:
- the house: log living area, age and its square, bedrooms, bathrooms, and the Assessor's building grade and condition (as
  categories);
- fixed effects for each station area and year (prices in each area move together over time) and each station area and ring
  (near homes may always cost more or less);
- for the near and middle rings, an indicator for each year relative to the opening (event time), against the years six or
  more before opening (before most construction).
The event-time coefficients trace how near and middle homes' prices moved relative to the comparison ring, before and after
opening. A pooled version replaces them with three periods: construction (the 5 years before opening), the first 5 years after
opening, and later. Standard errors are clustered by station area. Percent effects are exp(b) - 1.
Limits: building details are today's, not at the time of sale (an Assessor file limitation); houses and townhouses only (no
condominiums); the comparison ring is assumed to show what would have happened near the station without it.
A repeat-sales version compares each house's own sales (a fixed effect for each parcel), for houses sold at least twice and not
rebuilt or renovated after their first sale here: it removes differences between houses, such as new townhouses on small lots
near stations, which the house terms above (without lot size) can miss.
Writes event_study.csv, pooled.csv, pooled_by_opening.csv, their _repeat versions (pooled only) and sample.csv.
"""
import csv
import io
import math
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
LIB = HERE.parents[1]
SALES = LIB / "datasets" / "king-county-assessor-home-sales" / "raw" / "home_sales.csv"
GTFS = LIB / "datasets" / "puget-sound-tract-travel-times" / "raw" / "gtfs_sound_transit.zip"
MILE = 1609.344
RINGS = [(0, 0.5, "near"), (0.5, 1.0, "middle"), (1.0, 2.0, "comparison")]
EVENT_MIN, EVENT_MAX = -12, 12  # event years outside are pooled into the end bins
REFERENCE = range(EVENT_MIN, -5)  # six or more years before opening


def stations():
    st = pd.read_csv(HERE / "stations.csv", parse_dates=["opened"])
    with zipfile.ZipFile(GTFS) as z:
        stops = pd.read_csv(io.TextIOWrapper(z.open("stops.txt"), "utf-8-sig"), dtype=str)
    stops = stops.dropna(subset=["stop_lat"])
    loc = stops.groupby("stop_name")[["stop_lat", "stop_lon"]].agg(lambda s: s.astype(float).mean())
    st = st.join(loc, on="station")
    missing = st[st.stop_lat.isna()].station.tolist()
    if missing:
        raise SystemExit(f"stations not in the timetable feed: {missing}")
    return st.rename(columns={"stop_lat": "lat", "stop_lon": "lon"})


def nearest(sales, st):
    lat0 = math.radians(47.6)
    sx = np.radians(sales.lon.to_numpy()) * math.cos(lat0) * 6371000
    sy = np.radians(sales.lat.to_numpy()) * 6371000
    tx = np.radians(st.lon.to_numpy()) * math.cos(lat0) * 6371000
    ty = np.radians(st.lat.to_numpy()) * 6371000
    best = np.full(len(sales), np.inf)
    idx = np.zeros(len(sales), int)
    for k in range(len(st)):
        d = np.hypot(sx - tx[k], sy - ty[k])
        better = d < best
        best[better], idx[better] = d[better], k
    return best / MILE, idx


def absorb(df, cols, groups, rounds=50, tol=1e-9):
    """Residuals of cols after removing the fixed effects in groups (alternating projections)."""
    out = df[cols].astype(float).copy()
    for _ in range(rounds):
        before = out.to_numpy().copy()
        for g in groups:
            out -= out.groupby(df[g]).transform("mean")
        if np.max(np.abs(out.to_numpy() - before)) < tol:
            break
    return out


def ols_cluster(y, X, cluster, dof_fe):
    XtX = X.T @ X
    b = np.linalg.solve(XtX, X.T @ y)
    e = y - X @ b
    inv = np.linalg.inv(XtX)
    meat = np.zeros_like(XtX)
    for g in np.unique(cluster):
        m = cluster == g
        s = X[m].T @ e[m]
        meat += np.outer(s, s)
    n, k, G = len(y), X.shape[1] + dof_fe, len(np.unique(cluster))
    V = inv @ meat @ inv * (G / (G - 1)) * ((n - 1) / (n - k))
    return b, np.sqrt(np.diag(V))


def prepare():
    st = stations()
    s = pd.read_csv(SALES, dtype={"pin": str}, parse_dates=["sale_date"])
    dist, idx = nearest(s, st)
    s["miles"] = dist
    s["station"] = st.station.to_numpy()[idx]
    s["segment"] = st.segment.to_numpy()[idx]
    s["opened"] = st.opened.to_numpy()[idx]
    s = s[s.miles < RINGS[-1][1]].copy()
    s["ring"] = pd.cut(s.miles, [r[0] for r in RINGS] + [RINGS[-1][1]], right=False, labels=[r[2] for r in RINGS]).astype(str)
    s["event"] = np.floor((s.sale_date - s.opened).dt.days / 365.25).astype(int).clip(EVENT_MIN, EVENT_MAX)
    s["year"] = s.sale_date.dt.year
    for c in ("sqft_living", "year_built", "bedrooms", "baths", "grade", "condition"):
        s[c] = pd.to_numeric(s[c], errors="coerce")
    s = s.dropna(subset=["sqft_living", "year_built", "bedrooms", "baths", "grade", "condition"])
    s = s[(s.sqft_living >= 300) & (s.price > 0)].copy()
    s["ln_price"] = np.log(s.price)
    s["ln_sqft"] = np.log(s.sqft_living)
    s["age"] = (s.year - s.year_built).clip(lower=0)
    s["age2"] = s.age ** 2 / 100
    s["area_year"] = s.station + "|" + s.year.astype(str)
    s["area_ring"] = s.station + "|" + s.ring
    return s


def controls(s):
    X = s[["ln_sqft", "age", "age2", "bedrooms", "baths"]].copy()
    for c in ("grade", "condition"):
        d = pd.get_dummies(s[c].astype(int), prefix=c, drop_first=True, dtype=float)
        X = pd.concat([X, d], axis=1)
    return X


def fit(s, terms, repeat=False):
    """terms: DataFrame of the indicators of interest (same index as s). repeat: the same house's sales against each other
    (a fixed effect for each parcel; only the square of age is left of the house terms, the rest being fixed or absorbed)."""
    X = pd.concat([terms, s[["age2"]] if repeat else controls(s)], axis=1)
    cols = list(X.columns)
    groups = ["area_year", "area_ring"] + (["pin"] if repeat else [])
    d = pd.concat([X, s[["ln_price"] + groups]], axis=1)
    r = absorb(d, cols + ["ln_price"], groups, rounds=200)
    keep = [c for c in cols if r[c].abs().max() > 1e-9]
    n_fe = sum(s[g].nunique() for g in groups)
    b, se = ols_cluster(r.ln_price.to_numpy(), r[keep].to_numpy(), s.station.to_numpy(), n_fe)
    return pd.DataFrame({"term": keep, "coefficient": b, "se": se}).set_index("term").loc[[c for c in terms.columns if c in keep]]


def pct(df):
    df = df.copy()
    df["percent"] = (np.exp(df.coefficient) - 1) * 100
    df["percent_low"] = (np.exp(df.coefficient - 1.96 * df.se) - 1) * 100
    df["percent_high"] = (np.exp(df.coefficient + 1.96 * df.se) - 1) * 100
    return df.round(4)


def main():
    s = prepare()
    n = s.groupby(["segment", "station", "ring"]).size().rename("sales").reset_index()
    n["sales"] = n.sales.map(lambda v: "<10" if v < 10 else str(v))  # small counts masked (data policy)
    n.to_csv(HERE / "sample.csv", index=False, lineterminator="\n")
    print(f"{len(s):,} sales within 2 miles of a station, {s.station.nunique()} stations")

    ev = {}
    for ring in ("near", "middle"):
        for k in range(EVENT_MIN, EVENT_MAX + 1):
            if k in REFERENCE:
                continue
            ev[f"{ring}_{k}"] = ((s.ring == ring) & (s.event == k)).astype(float)
    es = pct(fit(s, pd.DataFrame(ev, index=s.index)))
    es = es.reset_index()
    es[["ring", "event_year"]] = es.term.str.split("_", expand=True)
    es["sales"] = [int(((s.ring == r) & (s.event == int(k))).sum()) for r, k in zip(es.ring, es.event_year)]
    es[["ring", "event_year", "coefficient", "se", "percent", "percent_low", "percent_high", "sales"]].to_csv(
        HERE / "event_study.csv", index=False, lineterminator="\n")

    def periods(sub, label_by=None):
        t = {}
        for ring in ("near", "middle"):
            for name, lo, hi in (("construction", -5, -1), ("first_5_years", 0, 4), ("later", 5, EVENT_MAX)):
                m = (sub.ring == ring) & sub.event.between(lo, hi)
                t[f"{ring}|{name}"] = m.astype(float)
        return pd.DataFrame(t, index=sub.index)

    # Repeat sales: houses sold at least twice, not rebuilt or renovated after their first sale in the sample.
    first = s.groupby("pin").year.transform("min")
    rs = s[(s.groupby("pin").pin.transform("size") >= 2) & (s.year_built <= first)
           & ~((s.year_renovated.astype(float) > first))].copy()
    print(f"repeat sales: {len(rs):,} sales of {rs.pin.nunique():,} houses")
    pd.set_option("display.width", 200)
    for tag, data, rep in (("", s, False), ("_repeat", rs, True)):
        pooled = pct(fit(data, periods(data), repeat=rep)).reset_index()
        pooled.to_csv(HERE / f"pooled{tag}.csv", index=False, lineterminator="\n")
        rows = []
        for seg, sub in data.groupby("segment"):
            if sub.station.nunique() < 2:  # one station area: no clusters to compare (SeaTac, Angle Lake)
                continue
            try:
                r = pct(fit(sub, periods(sub), repeat=rep)).reset_index()
            except np.linalg.LinAlgError:
                continue
            r.insert(0, "opening", seg)
            r["stations"] = sub.station.nunique()
            r["near_sales"] = int((sub.ring == "near").sum())
            rows.append(r)
        pd.concat(rows).to_csv(HERE / f"pooled_by_opening{tag}.csv", index=False, lineterminator="\n")
        print(tag or "all sales", pooled.to_string(index=False), sep="\n")
        print(pd.concat(rows)[lambda d: d.term.str.startswith("near")].to_string(index=False))


if __name__ == "__main__":
    main()
