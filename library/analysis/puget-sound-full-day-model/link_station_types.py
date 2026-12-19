"""Sort Link stations into types for the station-type test: park-and-ride, airport, urban, other.

Run from the repository folder:

    python library/analysis/puget-sound-full-day-model/link_station_types.py

Rules, set before looking at how the model fits each station:
- park-and-ride: a lot of at least PNR_MIN_SPACES spaces in 2025 (PSRC park-and-ride database) within LOT_WALK_KM of the
  station, the same walk the transit network allows from a lot to a stop;
- airport: SeaTac/Airport;
- urban: of the rest, the denser half of Link stations, by population plus jobs per square kilometre in the tracts whose
  activity point lies within DENSITY_KM of the station (2020-2024 ACS population and land area; LODES 2024 jobs);
- other: the rest.
Writes link_station_types.csv. It records only whether a large lot is within the walk, not lot sizes: the PSRC lot data stay in
the dataset's uncommitted raw/ folder until their licence is confirmed.
"""
import math
import sys
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
DATA = ROOT / "library/datasets"
GTFS = DATA / "puget-sound-tract-travel-times/raw/gtfs_sound_transit.zip"
LOTS = DATA / "psrc-park-and-ride-lots/raw/park_and_ride_lots.csv"
POP = DATA / "puget-sound-tract-population/tract_population.csv"
JOBS = DATA / "puget-sound-commute-flows-lodes/tracts.csv"
PNR_MIN_SPACES = 300
LOT_WALK_KM = 0.4  # transit_assign.py LOT_WALK_KM
DENSITY_KM = 1.0
AIRPORT = "SeaTac/Airport"


def km(lat1, lon1, lat2, lon2):
    x = math.radians(lon2 - lon1) * math.cos(math.radians((lat1 + lat2) / 2))
    return 6371 * math.hypot(x, math.radians(lat2 - lat1))


def stations():
    with zipfile.ZipFile(GTFS) as z:
        trips = pd.read_csv(z.open("trips.txt"), dtype=str)
        times = pd.read_csv(z.open("stop_times.txt"), dtype=str, usecols=["trip_id", "stop_id"])
        stops = pd.read_csv(z.open("stops.txt"), dtype=str)
    ids = set(times[times.trip_id.isin(trips[trips.route_id.isin(["100479", "2LINE"])].trip_id)].stop_id)
    s = stops[stops.stop_id.isin(ids)].copy()
    s["lat"], s["lon"] = s.stop_lat.astype(float), s.stop_lon.astype(float)
    return s.groupby("stop_name")[["lat", "lon"]].mean().reset_index()


def main():
    st = stations()
    lots = pd.read_csv(LOTS, dtype={"data_year": str})
    lots = lots[(lots.data_year == "2025") & (lots.capacity >= PNR_MIN_SPACES)]
    pop = pd.read_csv(POP, dtype={"tract": str}).set_index("tract")
    jobs = pd.read_csv(JOBS, dtype={"tract": str})
    jobs = jobs[jobs.year == jobs.year.max()].set_index("tract")
    tr = jobs[["lat", "lon", "jobs_held_by_any_wa_resident"]].join(pop[["population", "land_area_sq_km"]], how="inner")
    tr["jobs"] = pd.to_numeric(tr.jobs_held_by_any_wa_resident, errors="coerce").fillna(5)  # "<10" read as 5
    rows = []
    for r in st.itertuples():
        spaces = int(sum(l.capacity for l in lots.itertuples() if km(r.lat, r.lon, l.lat, l.lon) <= LOT_WALK_KM))
        near = tr[[km(r.lat, r.lon, a, b) <= DENSITY_KM for a, b in zip(tr.lat, tr.lon)]]
        if not len(near):  # no tract point within reach: the nearest tract
            d = [km(r.lat, r.lon, a, b) for a, b in zip(tr.lat, tr.lon)]
            near = tr.iloc[[min(range(len(d)), key=d.__getitem__)]]
        dens = float((near.population.sum() + near.jobs.sum()) / near.land_area_sq_km.sum())
        rows.append({"station": r.stop_name, "lat": round(r.lat, 6), "lon": round(r.lon, 6), "large_lot_within_walk": spaces > 0,
                     "people_and_jobs_per_sq_km": round(dens)})
    df = pd.DataFrame(rows)
    cut = df.people_and_jobs_per_sq_km.median()
    df["type"] = ["airport" if s == AIRPORT else "park-and-ride" if p > 0 else "urban" if d >= cut else "other"
                  for s, p, d in zip(df.station, df.large_lot_within_walk, df.people_and_jobs_per_sq_km)]
    df.sort_values(["type", "station"]).to_csv(HERE / "link_station_types.csv", index=False, lineterminator="\n")
    print(f"density cut (median of {len(df)} stations): {cut:,.0f} people and jobs per sq km")
    print(df.sort_values("people_and_jobs_per_sq_km", ascending=False).to_string(index=False))


if __name__ == "__main__":
    sys.exit(main())
