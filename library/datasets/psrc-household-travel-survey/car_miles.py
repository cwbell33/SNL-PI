"""How far each household's cars go, in Seattle and the rest of the region, from the 2023 PSRC Household Travel Survey. Needs only Python; about 30 seconds.

    python library/datasets/psrc-household-travel-survey/car_miles.py

Asks PSRC's public survey service (see fetch.py) for 2023 households and their trips in household cars, keeps them in raw/ (not committed) and writes
car_miles_by_household.csv, and for Seattle car_miles_by_home_type.csv. A trip's miles are split between the household members aboard, who each report it. That avoids the "driver" answer, which is
missing for many trips. Miles a year = 365 x weighted miles a day / weighted households. The weights cover Monday to Thursday only, so this assumes other days
are alike. Only 2023 is used: many 2025 trips have no weight. Trips over 200 miles or under a minute are left out. low and high: 95% range from
resampling households 1,000 times. It says nothing about how far any one car goes, because each household reports only a few days.
"""
import csv
import json
import random
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
URL = "https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/Household_Travel_Survey_%s/FeatureServer/0/query?"


def ask(table, **q):
    with urllib.request.urlopen(URL % table + urllib.parse.urlencode({"returnGeometry": "false", "f": "json", **q}), timeout=60) as r:
        return json.load(r)


def rows(name, table, where, fields):
    raw = HERE / "raw" / f"{name}.json"
    if not raw.exists():
        n = ask(table, where=where, returnCountOnly="true")["count"]
        page = lambda k: [f["attributes"] for f in ask(table, where=where, outFields=fields, orderByFields="ObjectId", resultOffset=k, resultRecordCount=1000)["features"]]
        with ThreadPoolExecutor(4) as pool:
            got = [r for part in pool.map(page, range(0, n, 1000)) for r in part]
        assert len(got) == n, f"{table}: got {len(got)} of {n}"
        raw.parent.mkdir(exist_ok=True)
        raw.write_text(json.dumps(got))
    return json.loads(raw.read_text())


def main():
    homes = rows("car_homes_by_type", "Households", "survey_year=2023", "household_id,home_jurisdiction,vehicle_count,hh_weight,res_type")
    trips = rows("car_trips", "Trips", "survey_year=2023 and trip_weight>0 and (mode_1 like 'Household vehicle%' or mode_1='Other vehicle in household')",
                 "household_id,distance_miles,duration_minutes,mode_1,trip_weight,travel_dow,travelers_hh,driver")
    miles = {}
    for t in trips:
        if 0 < (t["distance_miles"] or 0) <= 200 and (t["duration_minutes"] or 0) >= 1:
            aboard = re.match(r"\d+", str(t["travelers_hh"]))  # each household member in the car reports the same trip, so split it between them
            miles[t["household_id"]] = miles.get(t["household_id"], 0) + t["trip_weight"] * t["distance_miles"] / max(1, int(aboard[0]) if aboard else 1)

    def summary(group, dice):
        each = lambda g: 365 * sum(x[2] for x in g) / sum(x[0] * x[1] for x in g)
        tries = sorted(each(dice.choices(group, k=len(group))) for _ in range(1000))
        w = sum(x[0] for x in group)
        return {"households_in_survey": len(group), "weighted_households": round(w), "cars_per_household": f"{sum(x[0] * x[1] for x in group) / w:.2f}",
                "miles_a_year_per_household": round(365 * sum(x[2] for x in group) / w), "miles_a_year_per_car": round(each(group)), "low": round(tries[24]), "high": round(tries[974])}

    CARS = (("1 car", lambda n: n == 1), ("2 or more cars", lambda n: n >= 2), ("Any car", lambda n: n >= 1))
    out, dice = [], random.Random(1)
    for place in ("Seattle", "Rest of the region"):
        for label, test in CARS:
            group = []
            for h in homes:
                n = int(h["vehicle_count"].split()[0])
                if (h["home_jurisdiction"] == "Seattle") == (place == "Seattle") and (h["hh_weight"] or 0) > 0 and test(n):
                    group.append((h["hh_weight"], n, miles.get(h["household_id"], 0)))
            out.append({"place": place, "household": label, **summary(group, dice)})
    save("car_miles_by_household.csv", out)

    kinds, by_type = {"House or townhouse": ("Single-family", "Townhouse"), "Apartment or condo": ("Building with",)}, []  # 247 Seattle homes gave no home type; nearly all own no car
    for kind, starts in kinds.items():
        for label, test in CARS:
            group = [(h["hh_weight"], n, miles.get(h["household_id"], 0)) for h in homes for n in [int(h["vehicle_count"].split()[0])]
                     if h["home_jurisdiction"] == "Seattle" and (h["hh_weight"] or 0) > 0 and str(h["res_type"]).startswith(starts) and test(n)]
            by_type.append({"home": kind, "household": label, **summary(group, dice)})
    save("car_miles_by_home_type.csv", by_type)


def save(name, out):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r)


if __name__ == "__main__":
    main()
