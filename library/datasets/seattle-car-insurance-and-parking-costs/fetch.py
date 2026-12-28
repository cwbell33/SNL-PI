"""Build the three tables that come from public surveys. Needs only Python and 130 MB of space; about a minute.

    python library/datasets/seattle-car-insurance-and-parking-costs/fetch.py

garage_prices.csv    average posted monthly price at pay lots and garages, by survey year and area, from PSRC's parking inventory (public ArcGIS service)
parking_at_work.csv  share of Seattle residents and workers whose employer offers free or cheaper parking, from PSRC's household travel survey (same service)
home_garages.csv     share of homes in the Seattle metro area that come with a garage or carport, from the 2023 American Housing Survey (Census Bureau)
Downloads stay in raw/ (not committed).
"""
import csv
import io
import json
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
PSRC = "https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/%s/FeatureServer/0/query?"
AHS = "https://www2.census.gov/programs-surveys/ahs/2023/AHS%202023%20National%20PUF%20v1.1%20CSV.zip"


def ask(table, **q):
    with urllib.request.urlopen(PSRC % table + urllib.parse.urlencode({"returnGeometry": "false", "f": "json", **q}), timeout=60) as r:
        return json.load(r)


def rows(name, table, where, fields):
    raw = RAW / f"{name}.json"
    if not raw.exists():
        n = ask(table, where=where, returnCountOnly="true")["count"]
        page = lambda k: [f["attributes"] for f in ask(table, where=where, outFields=fields, orderByFields="ObjectId", resultOffset=k, resultRecordCount=1000)["features"]]
        with ThreadPoolExecutor(4) as pool:
            got = [r for part in pool.map(page, range(0, n, 1000)) for r in part]
        assert len(got) == n, f"{table}: got {len(got)} of {n}"
        raw.write_text(json.dumps(got))
    return json.loads(raw.read_text())


def save(name, out):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(name, *out, sep="\n  ")


def garages():
    lots = [r for r in rows("lots", "Regional_Parking_Inventory", "1=1", "year_of_survey,city,paylots_with_monthly_costs,min_cost_monthly,max_cost_monthly,avg_cost_monthly")
            if (r["paylots_with_monthly_costs"] or 0) > 0]
    out = []
    for area, name in (("Seattle", "Central Seattle"), ("University District", "University District"), ("Bellevue", "Bellevue"), ("Tacoma", "Tacoma"), ("Everett", "Everett")):
        for year in sorted({r["year_of_survey"] for r in lots}):
            g = [r for r in lots if (r["city"], r["year_of_survey"]) == (area, year)]
            n = sum(r["paylots_with_monthly_costs"] for r in g)
            out.append({"area": name, "year": year, "pay_lots_with_a_monthly_price": n, "average_dollars_a_month": round(sum(r["avg_cost_monthly"] * r["paylots_with_monthly_costs"] for r in g) / n),
                        "lowest": round(min(r["min_cost_monthly"] for r in g)), "highest": round(max(r["max_cost_monthly"] for r in g))})
    save("garage_prices.csv", out)


def work():
    people = rows("workers", "Household_Travel_Survey_Persons", "survey_year in (2023,2025) and commute_subsidy_parking<>'Missing Response'",
                  "household_id,survey_year,commute_subsidy_parking,person_weight,work_mode,work_jurisdiction")
    home = {h["household_id"]: h["home_jurisdiction"] for h in rows("homes", "Household_Travel_Survey_Households", "survey_year in (2023,2025)", "household_id,home_jurisdiction")}
    out = []
    for who, test in (("Lives in Seattle", lambda p: home.get(p["household_id"]) == "Seattle"), ("Works in Seattle", lambda p: p["work_jurisdiction"] == "Seattle")):
        for how in ("All workers", "Usually drive to work"):
            for year in (2023, 2025):
                g = [p for p in people if p["survey_year"] == year and test(p) and (how == "All workers" or (p["work_mode"] or "").startswith("Household vehicle"))]
                w = sum(p["person_weight"] or 0 for p in g)
                share = lambda word: f"{sum(p['person_weight'] or 0 for p in g if word in p['commute_subsidy_parking']) / w:.3f}"
                out.append({"group": who, "workers": how, "year": year, "people_in_survey": len(g), "free_parking": share("free (fully"), "discounted_parking": share("discounted"), "neither": share("Not offered")})
    save("parking_at_work.csv", out)


def homes():
    path = RAW / "ahs2023.zip"
    if not path.exists():
        with urllib.request.urlopen(AHS, timeout=100) as r:
            path.write_bytes(r.read())
    with zipfile.ZipFile(path).open("household.csv") as f:
        lines = csv.reader(io.TextIOWrapper(f, "latin1"))
        head = next(lines)
        metro = head.index("OMB13CBSA")
        got = [dict(zip(head, (x.strip("'") for x in r))) for r in lines if "42660" in r[metro]]  # Seattle-Tacoma-Bellevue
    weights = [k for k in head if k.startswith("REPWEIGHT") and k != "REPWEIGHT0"]
    out = []
    for name, test in (("Owners", lambda r: r["TENURE"] == "1"), ("Renters", lambda r: r["TENURE"] == "2"),
                       ("Renters in buildings with 5 or more apartments", lambda r: r["TENURE"] == "2" and r["BLD"] in ("06", "07", "08", "09")),
                       ("Renters in houses", lambda r: r["TENURE"] == "2" and r["BLD"] in ("02", "03"))):
        g = [r for r in got if test(r) and r["GARAGE"] in "12"]
        share = lambda k: sum(float(r[k]) for r in g if r["GARAGE"] == "1") / sum(float(r[k]) for r in g)
        p = share("WEIGHT")
        error = 1.96 * (4 / len(weights) * sum((share(k) - p) ** 2 for k in weights)) ** 0.5  # the survey's own 160 replicate weights
        out.append({"homes": name, "homes_in_survey": len(g), "weighted_homes": round(sum(float(r["WEIGHT"]) for r in g)), "garage_or_carport_share": f"{p:.3f}", "low": f"{p - error:.3f}", "high": f"{p + error:.3f}"})
    save("home_garages.csv", out)


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    garages()
    work()
    homes()
