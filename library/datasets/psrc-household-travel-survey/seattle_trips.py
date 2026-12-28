"""Trips that start and end in Seattle, by hour and kind of travel, from the PSRC Household Travel Survey (2023 and 2025).
Needs only Python; about 30 seconds.

    python library/datasets/psrc-household-travel-survey/seattle_trips.py

Asks PSRC's public survey service (see fetch.py) for those trips only and keeps them in raw/seattle_trips.json (not committed: no license is stated).
The robotaxi pooling model reads that file. Writes seattle_trips_by_hour.csv. "Seattle" means census tracts 1 to 121 of King County.

One survey record is one person's trip, so four people in one car are four records. To count groups, each record is divided by its number of travelers.
"""
import csv
import json
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw" / "seattle_trips.json"
URL = "https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/Household_Travel_Survey_Trips/FeatureServer/0/query?"
FIELDS = "survey_year,mode_class,travelers_total,depart_time_hour,depart_time_minute,duration_minutes,distance_miles,trip_weight,origin_tract_2020,dest_tract_2020"
WHERE = "survey_year>=2023 AND " + " AND ".join(f"{k}_tract_2020>=53033000100 AND {k}_tract_2020<53033012200" for k in ("origin", "dest"))
KINDS = {"Drive SOV": "car", "Drive HOV2": "car", "Drive HOV3+": "car", "Ride Hail": "Uber, Lyft or taxi", "Transit": "transit", "Walk": "walk", "Bike": "bike"}


def ask(**q):
    with urllib.request.urlopen(URL + urllib.parse.urlencode({"where": WHERE, "f": "json", **q}), timeout=60) as r:
        return json.load(r)


def trips():
    if not RAW.exists():
        n = ask(returnCountOnly="true")["count"]
        with ThreadPoolExecutor(4) as pool:
            parts = pool.map(lambda o: ask(outFields=FIELDS, orderByFields="ObjectId", resultOffset=o, resultRecordCount=1000)["features"], range(0, n, 1000))
            rows = [f["attributes"] for p in parts for f in p]
        assert len(rows) == n, (len(rows), n)
        RAW.parent.mkdir(exist_ok=True)
        RAW.write_text(json.dumps(rows))
    out = []
    for t in json.loads(RAW.read_text()):
        size = (t["travelers_total"] or "").split()[:1]
        if (t["trip_weight"] or 0) > 0 and t["depart_time_hour"] is not None and size and size[0].isdigit():
            out.append({**t, "kind": KINDS.get(t["mode_class"], "other"), "travelers": int(size[0])})
    return out


def main():
    rows, years = trips(), defaultdict(float)
    n, hours, seen = defaultdict(int), defaultdict(float), defaultdict(int)
    for t in rows:
        n[t["kind"]] += 1
        seen[int(t["depart_time_hour"]), t["kind"]] += 1
        years[t["survey_year"]] += t["trip_weight"]
        hours[int(t["depart_time_hour"]), t["kind"]] += t["trip_weight"] / 2  # each year's weights add up to a full weekday, so average the two
    kinds = sorted(n, key=n.get, reverse=True)
    with open(HERE / "seattle_trips_by_hour.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["hour", *kinds])
        w.writerows([h, *(round(hours[h, k] / 100) * 100 if seen[h, k] >= 10 else "<10 in survey" for k in kinds)] for h in range(24))
    print(len(rows), "weighted trips;", dict(n), {y: round(v) for y, v in years.items()})
    print("a weekday, people's trips:", {k: round(sum(hours[h, k] for h in range(24)), -3) for k in kinds})
    print("groups' trips by car, transit, Uber, Lyft and taxi:", round(sum(t["trip_weight"] / t["travelers"] for t in rows if t["kind"] in ("car", "transit", "Uber, Lyft or taxi")) / 2, -3))
    car = [t for t in rows if t["kind"] == "car" and 0 < (t["distance_miles"] or 0) < 25 and (t["duration_minutes"] or 0) >= 2]
    w = sum(t["trip_weight"] for t in car)
    print("car trips: average miles", round(sum(t["trip_weight"] * t["distance_miles"] for t in car) / w, 2), "minutes", round(sum(t["trip_weight"] * t["duration_minutes"] for t in car) / w, 1))


if __name__ == "__main__":
    main()
