"""Download the PSRC Household Travel Survey tables (trips, persons, households, and the variable and value lookups) and write the summary tables.

Run from the repository folder:

    python library/datasets/psrc-household-travel-survey/fetch.py            # download (about 20 minutes with 4 parallel requests) and summarise
    python library/datasets/psrc-household-travel-survey/fetch.py --summarise  # summaries only, from raw/

Source: the public ArcGIS feature services behind PSRC's survey portal, https://household-travel-survey-psregcncl.hub.arcgis.com/ (no login). Only the fields
this repository uses are kept; the survey's race, ethnicity, gender, sexuality, disability and age fields, exact coordinates (not in the public tables
anyway), zip codes and timestamps are not downloaded. The downloads go to raw/ (not committed: the terms are not stated, see README). Writes
transit_trips_by_hour.csv, transit_trips_by_period.csv, car_trips_by_hour.csv and trips_by_year_and_mode.csv, which are small counts and weighted shares.
"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
BASE = "https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/"
PAGE = 1000  # the service's maximum records per request
TABLES = {
    "Household_Travel_Survey_Trips": ["trip_id", "survey_year", "household_id", "person_id", "pernum", "tripnum", "daynum", "travel_dow",
                                      "depart_time_hour", "depart_time_minute", "arrival_time_hour", "arrival_time_minute", "duration_minutes",
                                      "distance_miles", "origin_purpose", "origin_purpose_cat", "origin_purpose_cat_5", "dest_purpose",
                                      "dest_purpose_cat", "dest_purpose_cat_5", "dest_is_home", "dest_is_work", "mode_1", "mode_2", "mode_3",
                                      "mode_4", "mode_class", "mode_class_5", "driver", "mode_acc", "mode_egr", "transit_quality_flag",
                                      "origin_county", "origin_tract_2010", "origin_tract_2020", "dest_county", "dest_tract_2010",
                                      "dest_tract_2020", "o_in_region", "d_in_region", "trip_weight"],
    "Household_Travel_Survey_Persons": ["person_id", "household_id", "survey_year", "pernum", "employment", "paid_work", "work_from_home",
                                        "telecommute_freq", "commute_freq", "work_mode", "work_county", "work_tract_2020", "work_in_region",
                                        "can_drive", "transit_freq", "commute_subsidy_1", "commute_subsidy_2", "commute_subsidy_3",
                                        "commute_subsidy_4", "commute_subsidy_5", "commute_subsidy_6", "commute_subsidy_7",
                                        "commute_subsidy_996", "commute_subsidy_998", "commute_subsidy_use_1", "commute_subsidy_use_2",
                                        "commute_subsidy_use_3", "commute_subsidy_use_4", "commute_subsidy_parking", "commute_subsidy_transit",
                                        "num_trips", "person_weight"],
    "Household_Travel_Survey_Households": ["household_id", "survey_year", "home_county", "home_tract_2020", "home_in_region", "hhincome_broad",
                                           "hhsize", "numworkers", "numadults", "vehicle_count", "res_type", "rent_own", "hh_weight"],
    "Household_Travel_Survey_Variables": ["variable", "hh", "person", "day", "trip", "vehicle", "description", "data_type", "logic"],
    "Household_Travel_Survey_Values": ["table_", "variable", "value", "label"],
}


def get(url, tries=6):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except Exception as e:  # network or service hiccup: wait and retry
            if k == tries - 1:
                raise
            time.sleep(2 * (k + 1))


def page(table, fields, offset):
    q = urllib.parse.urlencode({"where": "1=1", "outFields": ",".join(fields), "orderByFields": "ObjectId", "resultOffset": offset,
                                "resultRecordCount": PAGE, "returnGeometry": "false", "f": "json"})
    d = get(f"{BASE}{table}/FeatureServer/0/query?{q}")
    if "error" in d:
        raise RuntimeError(d["error"])
    return [f["attributes"] for f in d.get("features", [])]


def download(table, fields):
    n = get(f"{BASE}{table}/FeatureServer/0/query?where=1%3D1&returnCountOnly=true&f=json")["count"]
    offsets = list(range(0, n, PAGE))
    with ThreadPoolExecutor(4) as ex:
        pages = list(ex.map(lambda o: page(table, fields, o), offsets))
    rows = [r for p in pages for r in p]
    if len(rows) != n:
        raise RuntimeError(f"{table}: expected {n} rows, got {len(rows)}")
    out = RAW / (table.replace("Household_Travel_Survey_", "").lower() + ".csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in fields})
    print(f"{table}: {n:,} rows -> {out.name}", flush=True)


def read(name):
    with open(RAW / f"{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summarise():
    trips = read("trips")
    # trips by survey year and primary mode, unweighted (a trip is one record; flagged trips have no weight)
    cnt = defaultdict(int)
    for t in trips:
        cnt[(t["survey_year"], t["mode_class"])] += 1
    with open(HERE / "trips_by_year_and_mode.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["survey_year", "mode_class", "trips"])
        for (y, m), n in sorted(cnt.items()):
            w.writerow([y, m, n if n >= 10 else "<10"])
    # when transit trips start: share by hour, weighted, for trips to or from work and for other purposes, 2017-2025 pooled
    work = {"Work"}  # a commute-type trip: either end is the workplace (not "Work-related", which is business travel during the day)
    by = defaultdict(lambda: [0, 0.0])
    tot = defaultdict(float)
    for t in trips:
        if t["mode_class"] != "Transit" or t["depart_time_hour"] == "":
            continue
        grp = "work" if (t["dest_purpose_cat"] in work or t["origin_purpose_cat"] in work) else "other"
        wt = float(t["trip_weight"]) if t["trip_weight"] else 0.0
        by[(grp, int(t["depart_time_hour"]))][0] += 1
        by[(grp, int(t["depart_time_hour"]))][1] += wt
        tot[grp] += wt
    with open(HERE / "transit_trips_by_hour.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["purpose", "start_hour", "weighted_share", "unweighted_trips"])
        for grp in ("work", "other"):
            for h in range(24):
                n, wt = by.get((grp, h), [0, 0.0])
                w.writerow([grp, f"{h:02d}:00-{h:02d}:59", f"{wt / tot[grp]:.4f}" if tot[grp] else "", n if n >= 10 else "<10"])
    # the same, in the parts of the weekday the transit timetable is cut into (minutes after midnight)
    periods = [("early", 300, 405), ("peak", 405, 525), ("midday", 525, 900), ("pm", 900, 1110), ("evening", 1110, 1320), ("night", 1320, 1740)]
    per = defaultdict(lambda: [0, 0.0])
    ptot = defaultdict(float)
    for t in trips:
        if t["mode_class"] != "Transit" or t["depart_time_hour"] == "":
            continue
        grp = "work" if (t["dest_purpose_cat"] in work or t["origin_purpose_cat"] in work) else "other"
        m = int(t["depart_time_hour"]) * 60 + int(t["depart_time_minute"] or 0)
        m = m + 1440 if m < 300 else m  # trips after midnight belong to the night of the previous day
        name = next(n for n, a, b in periods if a <= m < b)
        wt = float(t["trip_weight"]) if t["trip_weight"] else 0.0
        for g in (grp, "all"):
            per[(g, name)][0] += 1
            per[(g, name)][1] += wt
            ptot[g] += wt
    with open(HERE / "transit_trips_by_period.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["purpose", "period", "weighted_share", "unweighted_trips"])
        for grp in ("work", "other", "all"):
            for name, a, b in periods:
                n, wt = per.get((grp, name), [0, 0.0])
                w.writerow([grp, name, f"{wt / ptot[grp]:.4f}" if ptot[grp] else "", n if n >= 10 else "<10"])
    # how busy the roads are through the weekday: car person-trips (drive alone or with others) by the hour they depart, Monday to Friday, weighted
    wk = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday"}
    car = {"Drive SOV", "Drive HOV2", "Drive HOV3+"}
    cw, cn = defaultdict(float), defaultdict(int)
    for t in trips:
        if t["mode_class"] in car and t["travel_dow"] in wk and t["depart_time_hour"] != "" and t["trip_weight"]:
            h = int(float(t["depart_time_hour"]))
            cw[h] += float(t["trip_weight"])
            cn[h] += 1
    tot_c = sum(cw.values())
    with open(HERE / "car_trips_by_hour.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["start_hour", "weighted_share", "ratio_to_7_to_8_am", "unweighted_trips"])
        for h in range(24):
            w.writerow([f"{h:02d}:00-{h:02d}:59", f"{cw[h] / tot_c:.4f}", f"{cw[h] / cw[7]:.3f}", cn[h] if cn[h] >= 10 else "<10"])
    print("wrote trips_by_year_and_mode.csv, transit_trips_by_hour.csv, transit_trips_by_period.csv and car_trips_by_hour.csv")


if __name__ == "__main__":
    if "--summarise" not in sys.argv:
        RAW.mkdir(exist_ok=True)
        for table, fields in TABLES.items():
            download(table, fields)
    summarise()
