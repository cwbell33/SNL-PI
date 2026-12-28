"""How long hired-car trips (Uber, Lyft, taxi) and bus and train trips are in the Puget Sound region, from the PSRC Household Travel Survey.
Needs only Python; takes about 10 seconds.

    python library/datasets/psrc-household-travel-survey/trip_length.py

Asks PSRC's public survey service (see fetch.py) for those trips only, keeps them in raw/ (not committed) and writes two small summaries,
ride_hail_trips.csv and transit_trip_length.csv. Weighted with trip_weight. Trips with no weight, no distance, under a minute, or over 60 miles
are left out. "Seattle" means census tracts 1 to 121 of King County, which are almost exactly the city. A bus or train trip counts once, from start
to end, even with a transfer. Ferries, paratransit and private shuttles are left out of it.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
URL = "https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/Household_Travel_Survey_Trips/FeatureServer/0/query?"
FIELDS = "trip_id,survey_year,household_id,distance_miles,duration_minutes,origin_tract_2020,mode_1,mode_2,mode_3,mode_4,trip_weight"
TRAIN, BUS, BOAT = ("Rail (", "Urban Rail", "Commuter rail"), ("Bus (public transit)",), ("ferry", "Ferry")


def trips(name, where):
    raw = HERE / "raw" / f"{name}.json"
    if not raw.exists():
        rows = []
        while True:
            q = {"where": where, "outFields": FIELDS, "orderByFields": "ObjectId", "resultOffset": len(rows), "resultRecordCount": 1000,
                 "returnGeometry": "false", "f": "json"}
            with urllib.request.urlopen(URL + urllib.parse.urlencode(q), timeout=60) as r:
                part = [f["attributes"] for f in json.load(r)["features"]]
            rows += part
            if len(part) < 1000:
                break
        raw.parent.mkdir(exist_ok=True)
        raw.write_text(json.dumps(rows))
    return [t for t in json.loads(raw.read_text()) if (t["trip_weight"] or 0) > 0 and 0 < (t["distance_miles"] or 0) <= 60 and (t["duration_minutes"] or 0) >= 1]


def median(pairs):
    pairs, half, seen = sorted(pairs), sum(w for _, w in pairs) / 2, 0
    for x, w in pairs:
        seen += w
        if seen >= half:
            return x


def summary(g):
    w = sum(t["trip_weight"] for t in g)
    mean = lambda k: sum(t[k] * t["trip_weight"] for t in g) / w
    mid = lambda k: median([(t[k], t["trip_weight"]) for t in g])
    return {"trips_in_survey": len(g), "households": len({t["household_id"] for t in g}), "average_miles": f"{mean('distance_miles'):.1f}",
            "median_miles": f"{mid('distance_miles'):.1f}", "average_minutes": f"{mean('duration_minutes'):.0f}",
            "median_minutes": f"{mid('duration_minutes'):.0f}", "miles_per_hour": f"{60 * mean('distance_miles') / mean('duration_minutes'):.0f}"}


def seattle(t):
    tract = str(t["origin_tract_2020"] or "")
    return tract.startswith("53033") and int(tract[5:]) < 12200


def uses(t, kinds):
    return any(k in (t[m] or "") for m in ("mode_1", "mode_2", "mode_3", "mode_4") for k in kinds)


def save(name, out):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(name, *(HERE / name).read_text().splitlines(), sep="\n")


def main():
    cars = trips("hired_car", "mode_class='Ride Hail'")
    save("ride_hail_trips.csv", [{"starts_in": place, "survey_years": label, **summary([t for t in cars if inside(t) and int(t["survey_year"]) in years])}
                                 for place, inside in (("Seattle", seattle), ("Rest of the region", lambda t: not seattle(t)))
                                 for label, years in (("2017-2019", (2017, 2019)), ("2023-2025", (2023, 2025)))])
    ride = [t for t in trips("transit", "mode_class='Transit' AND survey_year>=2023") if uses(t, TRAIN + BUS) and not uses(t, BOAT)]
    groups = [("All bus and train trips", "2023-2025", lambda t: True), ("All bus and train trips", "2023", lambda t: int(t["survey_year"]) == 2023),
              ("All bus and train trips", "2025", lambda t: int(t["survey_year"]) == 2025), ("Bus only", "2023-2025", lambda t: not uses(t, TRAIN)),
              ("Any train", "2023-2025", lambda t: uses(t, TRAIN)), ("Starts in Seattle", "2023-2025", seattle), ("Starts elsewhere", "2023-2025", lambda t: not seattle(t))]
    save("transit_trip_length.csv", [{"trips": what, "survey_years": label, **summary([t for t in ride if keep(t)])} for what, label, keep in groups])


if __name__ == "__main__":
    main()
