"""Download on-time performance by route from King County Metro's public rider dashboard, "The Dash".

    python library/datasets/king-county-metro-on-time-by-route/fetch.py

Asks the dashboard's public data service for the same tables as its On-time Performance page (standard library only, about 28 small
requests). Weekdays, December 2025 to November 2026. Three files: on_time_by_route.csv (one row per route, 12 months together) and
on_time_by_route_direction_time.csv (by direction and time of day, 12 months together);
on_time_by_route_month.csv has each month. Metro computes every percentage, so the
12-month figures are weighted by arrivals. RapidRide lines have headway adherence instead of on-time, and all days, because the
dashboard offers no weekday filter for them. If Metro changes the dashboard, the link on its Data and reports page changes too.
"""
import base64
import csv
import json
import time
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).parent
PAGE = "https://app.powerbigov.us/view?r=eyJrIjoiOTRmZGRhZjAtMzFmMy00NzU2LTg3MzctZWJkZjE3YjdlMWI4IiwidCI6ImJhZTUwNTlhLTc2ZjAtNDlkNy05OTk2LTcyZGZlOTVkNjljNyJ9"
API = "https://wabi-us-gov-iowa-api.analysis.usgovcloudapi.net/public/reports/querydata?synchronous=true"
MODEL, DATASET, REPORT = 316723, "916cf765-15ea-4ec4-920d-5b86e10f9870", "7bb38b67-d87f-4143-a341-08a08828e5f6"
VIEW = json.loads(base64.b64decode(PAGE.split("r=")[1] + "=="))["k"]  # the public link's own report id
MONTHS = ["Dec 2025"] + [f"{m} 2026" for m in "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov".split()]
E = {"m": "_Measures", "r": "Route Number", "w": "RouteName-I/O-Direction", "p": "DAY_PART_CD (distinct)", "t": "DP ON_TIME_PERFORMANCE_FIXED_RTE_MONTHLY", "e": "EDW DIM_DATE"}
ON, LATE, EARLY, HEAD = ("m", ". OTP - On-Time"), ("m", ". OTP - Late"), ("m", ". OTP - Early"), ("m", ". OTP - Headway Adherence")
ROUTE, WAY, PART, MONTH = ("r", "Route Name"), ("w", "COMPASS_DIR"), ("p", "Time Period"), ("e", "Month")


def ref(f):
    return {"Measure" if f[0] == "m" else "Column": {"Expression": {"SourceRef": {"Source": f[0]}}, "Property": f[1]}}


def isin(f, values):
    return {"Condition": {"In": {"Expressions": [ref(f)], "Values": [[{"Literal": {"Value": f"'{v}'"}}] for v in values]}}}


def ask(groups, measures, rapid, months=MONTHS):
    """Rows of (groups..., measures...) for these months together."""
    fields = [*groups, *measures]
    where = [isin(MONTH, months), isin(("r", "Custom"), ["RR" if rapid else "Non-RR"])] + ([] if rapid else [isin(("t", "Day Type"), ["Weekdays"])])
    q = {"Version": 2, "From": [{"Name": k, "Entity": v, "Type": 0} for k, v in E.items()], "Select": [{**ref(f), "Name": f"{f[0]}.{f[1]}"} for f in fields], "Where": where}
    bind = {"Primary": {"Groupings": [{"Projections": list(range(len(fields)))}]}, "DataReduction": {"DataVolume": 3, "Primary": {"Window": {"Count": 10000}}}, "Version": 1}
    body = {"version": "1.0.0", "queries": [{"Query": {"Commands": [{"SemanticQueryDataShapeCommand": {"Query": q, "Binding": bind}}]}, "QueryId": "",
                                             "ApplicationContext": {"DatasetId": DATASET, "Sources": [{"ReportId": REPORT}]}}], "cancelQueries": [], "modelId": MODEL}
    r = urllib.request.Request(API, json.dumps(body).encode(), {"Content-Type": "application/json", "X-PowerBI-ResourceKey": VIEW, "RequestId": str(uuid.uuid4()), "User-Agent": "transit-research"})
    d = json.load(urllib.request.urlopen(r, timeout=120))["results"][0]["result"]["data"]
    ds = d["dsr"]["DS"][0]
    if "odata.error" in str(ds)[:300] or "RT" in ds:
        raise SystemExit(f"the dashboard cut the answer short: {str(ds)[:300]}")
    order = {s["Value"]: i for i, s in enumerate(d["descriptor"]["Select"])}
    out, last, shape = [], None, None
    for row in ds["PH"][0]["DM0"]:
        shape = row.get("S", shape)
        same, null, c, vals = row.get("R", 0), row.get("Ø", 0), iter(row.get("C", [])), []
        for i, s in enumerate(shape):
            v = last[i] if same >> i & 1 else None if null >> i & 1 else row[s["N"]] if s["N"] in row else next(c)
            vals.append(v)
        last = vals
        named = [ds["ValueDicts"][s["DN"]][v] if "DN" in s and isinstance(v, int) else v for s, v in zip(shape, vals)]
        rec = [None] * len(fields)
        for s, v in zip(shape, named):
            rec[order[s["N"]]] = v
        out.append(rec)
    time.sleep(1)
    return out


def main():
    pct = lambda v: "" if v is None else round(100 * float(v), 1)
    for groups, name, head in (([ROUTE], "on_time_by_route.csv", ["route"]), ([ROUTE, WAY, PART], "on_time_by_route_direction_time.csv", ["route", "direction", "time_period"])):
        n = len(groups)
        rows = [[*r[:n], "on-time", *map(pct, r[n:])] for r in ask(groups, [ON, LATE, EARLY], False) if r[n] is not None]
        rows += [[*r[:n], "headway adherence", pct(r[n]), "", ""] for r in ask(groups, [HEAD], True) if r[n] is not None]
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow([*head, "measure", "on_time_pct", "late_pct", "early_pct"])
            w.writerows(sorted(rows, key=lambda r: [str(x) for x in r[:n]]))
        print(name, len(rows), "rows")
    rows = [[r[0], m, "on-time", *map(pct, r[1:])] for m in MONTHS for r in ask([ROUTE], [ON, LATE, EARLY], False, [m]) if r[1] is not None]
    rows += [[r[0], m, "headway adherence", pct(r[1]), "", ""] for m in MONTHS for r in ask([ROUTE], [HEAD], True, [m]) if r[1] is not None]
    with open(HERE / "on_time_by_route_month.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["route", "month", "measure", "on_time_pct", "late_pct", "early_pct"])
        w.writerows(sorted(rows, key=lambda r: (r[0], MONTHS.index(r[1]))))
    print("on_time_by_route_month.csv", len(rows), "rows")


if __name__ == "__main__":
    main()
