"""How long Uber, Lyft and taxi trips are in the Puget Sound region, from the PSRC Household Travel Survey. Needs only Python; takes a few seconds.

    python library/datasets/psrc-household-travel-survey/ride_hail.py

Asks PSRC's public survey service (see fetch.py) for hired-car trips only, keeps them in raw/ (not committed) and writes ride_hail_trips.csv,
a small summary. Weighted with trip_weight. Trips with no weight, no distance, under a minute, or over 60 miles are left out.
"Seattle" means census tracts 1 to 121 of King County, which are almost exactly the city.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw" / "ride_hail.json"
URL = "https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/Household_Travel_Survey_Trips/FeatureServer/0/query?"
FIELDS = "trip_id,survey_year,household_id,distance_miles,duration_minutes,origin_tract_2020,trip_weight"


def trips():
    if not RAW.exists():
        rows = []
        while True:
            q = {"where": "mode_class='Ride Hail'", "outFields": FIELDS, "orderByFields": "ObjectId", "resultOffset": len(rows), "resultRecordCount": 1000,
                 "returnGeometry": "false", "f": "json"}
            with urllib.request.urlopen(URL + urllib.parse.urlencode(q), timeout=60) as r:
                part = [f["attributes"] for f in json.load(r)["features"]]
            rows += part
            if len(part) < 1000:
                break
        RAW.parent.mkdir(exist_ok=True)
        RAW.write_text(json.dumps(rows))
    return json.loads(RAW.read_text())


def median(pairs):
    pairs, half, seen = sorted(pairs), sum(w for _, w in pairs) / 2, 0
    for x, w in pairs:
        seen += w
        if seen >= half:
            return x


def main():
    ok = [t for t in trips() if (t["trip_weight"] or 0) > 0 and 0 < (t["distance_miles"] or 0) <= 60 and (t["duration_minutes"] or 0) >= 1]
    seattle = lambda t: str(t["origin_tract_2020"] or "").startswith("53033") and int(str(t["origin_tract_2020"])[5:]) < 12200
    out = []
    for place, inside in (("Seattle", seattle), ("Rest of the region", lambda t: not seattle(t))):
        for label, years in (("2017-2019", (2017, 2019)), ("2023-2025", (2023, 2025))):
            g = [t for t in ok if inside(t) and int(t["survey_year"]) in years]
            w = sum(t["trip_weight"] for t in g)
            mean = lambda k: sum(t[k] * t["trip_weight"] for t in g) / w
            out.append({"starts_in": place, "survey_years": label, "trips_in_survey": len(g), "households": len({t["household_id"] for t in g}),
                        "average_miles": f"{mean('distance_miles'):.1f}", "median_miles": f"{median([(t['distance_miles'], t['trip_weight']) for t in g]):.1f}",
                        "average_minutes": f"{mean('duration_minutes'):.0f}", "median_minutes": f"{median([(t['duration_minutes'], t['trip_weight']) for t in g]):.0f}",
                        "miles_per_hour": f"{60 * mean('distance_miles') / mean('duration_minutes'):.0f}"})
    with open(HERE / "ride_hail_trips.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(*(HERE / "ride_hail_trips.csv").read_text().splitlines(), sep="\n")


if __name__ == "__main__":
    main()
