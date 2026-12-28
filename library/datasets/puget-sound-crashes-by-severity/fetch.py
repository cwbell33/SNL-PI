"""Police-reported crashes by worst injury in King, Pierce and Snohomish counties, from the state's public crash portal. About 20 seconds.

    python library/datasets/puget-sound-crashes-by-severity/fetch.py

Writes crashes.csv (ten years, by kind of road) and serious_crash_vehicles.csv (vehicles in fatal and serious crashes).
"""
import csv
import json
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
SITE = "https://remoteapps.wsdot.wa.gov/highwaysafety/collision/data/portal/public/Api/CrashDataPortalService/"
COUNTIES = ["King", "Pierce", "Snohomish"]
ROADS = {"all": "", "state routes": "State Route"}
FIELDS = {"fatal": "FatalCrashes", "serious_injury": "SuspectedSeriousInjuryCrashes", "minor_injury": "SuspectedMinorInjuryCrashes",
          "possible_injury": "PossibleInjuryCrashes", "no_injury": "NoApparentInjuryCrashes", "all_crashes": "TotalCrashes"}


def get(call, **q):
    with urllib.request.urlopen(SITE + call + "?" + urllib.parse.urlencode(q), timeout=60) as r:
        d = json.loads(r.read())
    return json.loads(d) if isinstance(d, str) else d


def summary(job):
    county, roads = job
    rows = get("GetPublicPortalTenYearSummaryData", locationType="County", locationName=county, jurisdiction=ROADS[roads])
    return [{"county": county, "roads": roads, "year": r["CrashYear"], **{k: r[v] for k, v in FIELDS.items()}} for r in rows]


def serious(job):
    county, year = job
    r = get("GetPublicPortalTargetZeroData", rptCategory="Summary Reports", rptName="Fatal and Suspected Serious Injury", locationType="County",
            locationName=county, jurisdiction="", reportStartDate=f"{year}0101", reportEndDate=f"{year}1231")[0]
    return {"county": county, "year": year, "fatal_crashes": r["FatalCrashes"], "serious_injury_crashes": r["SuspectedSeriousInjuryCrashes"],
            "vehicles_in_them": r["NumberOfVehiclesInvolved"], "people_killed": r["Fatalities"], "people_seriously_injured": r["SuspectedSeriousInjuries"]}


def save(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        a = [r for rows in ex.map(summary, [(c, r) for c in COUNTIES for r in ROADS]) for r in rows]
        b = list(ex.map(serious, [(c, y) for c in COUNTIES for y in (2022, 2023, 2024)]))
    save("crashes.csv", a)
    save("serious_crash_vehicles.csv", b)
    print(len(a), len(b))
