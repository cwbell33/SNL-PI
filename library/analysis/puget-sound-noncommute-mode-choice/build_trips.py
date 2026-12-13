"""Build the estimation file for the mode choice of trips other than commuting: one row per survey trip, with the car and transit trip that
the survey's origin and destination tracts would have at the trip's time of day.

Run from the repository folder, after the survey is downloaded (library/datasets/psrc-household-travel-survey/fetch.py) and the transit map has
period networks (transit_assign.py --window START,END --skims --tag _tp_<period>, six runs: see README):

    python library/analysis/puget-sound-noncommute-mode-choice/build_trips.py

Sample: PSRC household travel survey trips (2017-2025) that are
- on a weekday (Monday to Friday; our timetables are a weekday's),
- by car (drive alone, with one or with two or more others) or on transit (ride hail is left out),
- not to or from work (neither end's purpose is Work; business trips, Work-related, stay in),
- between two different tracts, both in the model's 863 tracts (2020 tract codes), over MIN_MILES (1.5) long, with a departure time,
- not in the 2021 wave (small, pandemic) unless --keep-2021.
Each trip gets: its period (early 5:00-6:44, peak 6:45-8:44, midday, PM 15:00-18:29, evening, night, as the transit map's networks); that period's
transit trip between the two tracts on foot (riding, waiting, walking, boardings, expected lateness; none where the network finds no trip); the
drive time (r5py's, plus the road model's 7-8 a.m. congestion delay in the peak and PM periods only: later and earlier periods are free flow); the work-end
style tract features of the destination (job density, distance to downtown, jobs) and the home-end density of the origin; and the household's vehicles,
adults, size and income. Writes raw/trips_estimation.csv (not committed: survey records) and sample_summary.csv (counts by step).
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
MODE = ROOT / "library" / "analysis" / "puget-sound-commute-mode-choice"
SURVEY = ROOT / "library" / "datasets" / "psrc-household-travel-survey" / "raw"
TRANSIT_RAW = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes" / "raw"
sys.path.insert(0, str(MODE))
import mode_choice as mc  # noqa: E402

MIN_MILES = 1.5
PERIODS = [("early", 300, 405), ("peak", 405, 525), ("midday", 525, 900), ("pm", 900, 1110), ("evening", 1110, 1320), ("night", 1320, 1740)]
CAR = {"Drive SOV", "Drive HOV2", "Drive HOV3+"}
INCOME = {"Under $25,000": 1, "$25,000-$49,999": 2, "$50,000-$74,999": 3, "$75,000-$99,999": 4, "$100,000-$199,999": 5, "$100,000 or more": 5,
          "$200,000 or more": 6}
steps = []


def step(name, df):
    steps.append({"step": name, "trips": len(df), "transit_trips": int((df.mode_class == "Transit").sum())})
    print(f"{name}: {len(df):,} trips, {steps[-1]['transit_trips']:,} on transit", flush=True)
    return df


def number(x, words):
    """'2 vehicles' -> 2; '0 (no vehicles)' -> 0; '8 or more vehicles' -> 8; unknown -> nan."""
    s = str(x).strip()
    return float(s.split()[0]) if s and s[0].isdigit() else np.nan


def tract_features():
    tr = {r["tract"]: r for r in csv.DictReader(open(mc.TRACTS, newline="", encoding="utf-8")) if r["year"] == "2024"}
    pop = {r["tract"]: r for r in csv.DictReader(open(mc.POP, newline="", encoding="utf-8"))}
    names = sorted(tr)
    land = np.array([max(float(pop[t]["land_area_sq_km"]), 0.05) if t in pop else 1.0 for t in names])
    people = np.array([float(pop[t]["population"]) if t in pop else 0.0 for t in names])
    jobs = np.array([float(tr[t]["jobs_held_by_any_wa_resident"].replace("<10", "5")) for t in names])
    lat = np.array([float(tr[t]["lat"]) for t in names])
    lon = np.array([float(tr[t]["lon"]) for t in names])
    km = 111.0 * np.hypot(lat - mc.DOWNTOWN[0], (lon - mc.DOWNTOWN[1]) * np.cos(np.radians(mc.DOWNTOWN[0])))
    f = pd.DataFrame({"ln_job_density": np.log(np.maximum(jobs / land, 1.0)), "ln_dist_downtown": np.log(np.maximum(km, 0.2)),
                      "ln_jobs_in_tract": np.log(np.maximum(jobs, 1.0)), "ln_pop_density": np.log(np.maximum(people / land, 1.0))}, index=names)
    return names, f


def main():
    keep_2021 = "--keep-2021" in sys.argv
    t = pd.read_csv(SURVEY / "trips.csv", dtype={"origin_tract_2020": str, "dest_tract_2020": str}, low_memory=False)
    step("all survey trips", t)
    t = step("weekday (Monday to Friday)", t[t.travel_dow.isin(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])])
    t = step("by car or transit (ride hail left out)", t[t.mode_class.isin(CAR | {"Transit"})])
    t = step("neither end is the workplace (Work)", t[(t.dest_purpose_cat != "Work") & (t.origin_purpose_cat != "Work")])
    for c in ("origin_tract_2020", "dest_tract_2020"):
        t[c] = t[c].str.replace(r"\.0$", "", regex=True)
    names, feat = tract_features()
    inm = set(names)
    t = step("both tracts in the model", t[t.origin_tract_2020.isin(inm) & t.dest_tract_2020.isin(inm)])
    t = step("different tracts", t[t.origin_tract_2020 != t.dest_tract_2020])
    t = step(f"over {MIN_MILES} miles", t[t.distance_miles > MIN_MILES])
    t = step("with a departure time", t[t.depart_time_hour.notna()])
    if not keep_2021:
        t = step("not the 2021 wave", t[t.survey_year != 2021])
    t = t.copy()
    m = t.depart_time_hour.astype(int) * 60 + t.depart_time_minute.fillna(0).astype(int)
    m = np.where(m < 300, m + 1440, m)
    t["period"] = [next(n for n, a, b in PERIODS if a <= x < b) for x in m]
    t["transit"] = (t.mode_class == "Transit").astype(int)
    # purpose: the end that is not home (or the destination when neither is home)
    t["purpose"] = np.where(t.dest_purpose_cat == "Home", t.origin_purpose_cat, t.dest_purpose_cat)
    # household
    h = pd.read_csv(SURVEY / "households.csv", dtype=str).drop_duplicates(["survey_year", "household_id"])
    h["survey_year"] = h.survey_year.astype(int)
    h["hh_vehicles"] = h.vehicle_count.map(lambda x: number(x, "")).fillna(np.nan)
    h["hh_adults"] = h.numadults.map(lambda x: number(x, ""))
    h["hh_size"] = h.hhsize.map(lambda x: number(x, ""))
    h["income_group"] = h.hhincome_broad.map(INCOME)
    t["household_id"] = t.household_id.astype(str)
    t = t.merge(h[["survey_year", "household_id", "hh_vehicles", "hh_adults", "hh_size", "income_group"]], on=["survey_year", "household_id"], how="left")
    t["zero_vehicle"] = (t.hh_vehicles == 0).astype(int)
    # drive time and delay
    times = pd.read_csv(mc.TIMES, dtype={"from_id": str, "to_id": str}).set_index(["from_id", "to_id"])
    key = pd.MultiIndex.from_arrays([t.origin_tract_2020, t.dest_tract_2020])
    car = times.car_min.reindex(key).to_numpy()
    tmin = times.transit_min.reindex(key).to_numpy()
    car = np.where(np.isnan(car), tmin, car)
    pos = {n: k for k, n in enumerate(names)}
    oi = np.array([pos[x] for x in t.origin_tract_2020])
    dj = np.array([pos[x] for x in t.dest_tract_2020])
    delay = mc.car_delay(names, oi, dj)
    t["car_min"] = car
    t["car_delay_min"] = np.where(t.period.isin(["peak", "pm"]), delay, 0.0)
    # destination and origin tract features
    t["ln_job_density_dest"] = feat.ln_job_density.to_numpy()[dj]
    t["ln_dist_downtown_dest"] = feat.ln_dist_downtown.to_numpy()[dj]
    t["ln_jobs_in_tract_dest"] = feat.ln_jobs_in_tract.to_numpy()[dj]
    t["ln_pop_density_orig"] = feat.ln_pop_density.to_numpy()[oi]
    # transit trip of the trip's own period
    cols = ["ride_min", "wait_min", "walk_min", "boardings", "mean_late_min"]
    for c in cols:
        t[c] = np.nan
    t["transit_ok"] = 0
    for name, _, _ in PERIODS:
        s = pd.read_csv(TRANSIT_RAW / f"transit_skims_tp_{name}.csv", dtype={"from_id": str, "to_id": str}).set_index(["from_id", "to_id"])
        s = s[s.boardings >= 1]
        sel = (t.period == name).to_numpy()
        k = pd.MultiIndex.from_arrays([t.origin_tract_2020[sel], t.dest_tract_2020[sel]])
        got = s.reindex(k)
        ok = got.boardings.notna().to_numpy()
        for c in cols:
            t.loc[sel, c] = got[c].to_numpy()
        t.loc[sel, "transit_ok"] = ok.astype(int)
    steps.append({"step": "transit trip found on the period's network", "trips": int(t.transit_ok.sum()),
                  "transit_trips": int(((t.transit_ok == 1) & (t.transit == 1)).sum())})
    print(steps[-1], flush=True)
    keepcols = ["trip_id", "survey_year", "household_id", "person_id", "trip_weight", "transit", "mode_class", "purpose", "dest_purpose_cat", "origin_purpose_cat",
                "origin_tract_2020", "dest_tract_2020", "period", "travel_dow", "depart_time_hour", "depart_time_minute", "distance_miles",
                "hh_vehicles", "hh_adults", "hh_size", "income_group", "zero_vehicle", "car_min", "car_delay_min", "transit_ok"] + cols + \
               ["ln_job_density_dest", "ln_dist_downtown_dest", "ln_jobs_in_tract_dest", "ln_pop_density_orig"]
    (HERE / "raw").mkdir(exist_ok=True)
    t[keepcols].to_csv(HERE / "raw" / "trips_estimation.csv", index=False, lineterminator="\n")
    pd.DataFrame(steps).to_csv(HERE / "sample_summary.csv", index=False, lineterminator="\n")
    # a first look: transit share by period and by vehicles, trips with a network option
    g = t.groupby("period").agg(trips=("transit", "size"), transit=("transit", "sum"), with_option=("transit_ok", "sum"))
    g["transit_share"] = (g.transit / g.trips).round(3)
    print(g.reindex([n for n, _, _ in PERIODS]).to_string())
    g2 = t.groupby("zero_vehicle").agg(trips=("transit", "size"), transit=("transit", "sum"))
    g2["transit_share"] = (g2.transit / g2.trips).round(3)
    print(g2.to_string())
    print("transit trips with no network option:", int(((t.transit == 1) & (t.transit_ok == 0)).sum()), "of", int(t.transit.sum()))
    print("hh_vehicles missing:", int(t.hh_vehicles.isna().sum()), " weight missing:", int(t.trip_weight.isna().sum()))


if __name__ == "__main__":
    main()
