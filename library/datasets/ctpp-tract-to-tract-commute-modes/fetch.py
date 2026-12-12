"""Download how workers get to work between census tracts, for King, Pierce and
Snohomish counties (Census Transportation Planning Products, 2017-2021 ACS 5-year
special tabulation).

Tables (flow tables, residence tract -> workplace tract):
- B302103: Means of Transportation to Work (18), workers 16 and over.
- B306201: Mean Travel Time to Work by Means of Transportation to Work (11), minutes.

Standard library only. Run from the repository folder:

    python library/datasets/ctpp-tract-to-tract-commute-modes/fetch.py

You need a free CTPP Data Portal account and API key (see README). Put the key in the
environment variable CTPP_API_KEY. Never write the key into a file or commit it.

Writes (all in raw/, which is not committed, until the terms are confirmed):
- raw/tract_flows_modes.csv: one row per origin tract and destination tract, with
  an estimate and a margin of error for each mode and for mean travel time.
- raw/groups.json: the variable labels the portal gave, for the dictionary.

Writes (committed):
- region_modes.csv: workers by mode summed over all tract pairs in the three counties.
- fetch_log.csv: pairs and workers returned for each origin county / destination county
  request, so a refresh can be compared with the last one.

The portal limits the size of a request, so this asks for one origin county and one
destination county at a time (9 requests per table) and joins the two tables.
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
API = "https://ctppdata.transportation.org/api"
YEAR = 2021  # the 2017-2021 dataset
STATE = "53"
COUNTIES = {"033": "King", "053": "Pierce", "061": "Snohomish"}
FLOW_TABLE = "B302103"
TIME_TABLE = "B306201"


def key():
    k = os.environ.get("CTPP_API_KEY", "").strip()
    if not k:
        sys.exit("Set the environment variable CTPP_API_KEY first (see README).")
    return k


def get(path, retries=4, **params):
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url, headers={"X-API-Key": key(), "User-Agent": "snl-policy-institute-data-script"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError) as e:
            code = getattr(e, "code", None)
            if code in (401, 403):
                sys.exit("The portal refused the key (HTTP %s). Check CTPP_API_KEY." % code)
            if attempt == retries - 1:
                raise
            time.sleep(5 * (attempt + 1))


def num(x):
    """The portal writes numbers as text, sometimes with thousands commas."""
    try:
        return int(float(str(x).replace(",", "")))
    except ValueError:
        return 0


def variables(group):
    return get(f"groups/{group}/variables", year=YEAR)["data"]


def pull(group, names, o_county, d_county):
    r = get(f"data/2021", get=",".join(names),
            **{"for": "tract:*", "in": f"state:{STATE} county:{o_county}",
               "d-for": "tract:*", "d-in": f"state:{STATE} county:{d_county}"},
            page=1, size=1000000)
    rows = r["data"]
    if len(rows) >= 1000000:
        sys.exit("Hit the page size; raise it or split the request.")
    return rows


def main():
    RAW.mkdir(exist_ok=True)
    vf = variables(FLOW_TABLE)
    vt = variables(TIME_TABLE)
    (RAW / "groups.json").write_text(json.dumps({FLOW_TABLE: vf, TIME_TABLE: vt}, indent=1), encoding="utf-8")
    flow_names = [v["name"] for v in vf]
    time_names = [v["name"] for v in vt]
    out_cols = (["origin_tract", "destination_tract"] + [n.lower() for n in flow_names]
                + [n.lower() for n in time_names])
    log = []
    totals = {}
    n_pairs = 0
    with open(RAW / "tract_flows_modes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(out_cols)
        for oc, oname in COUNTIES.items():
            for dc, dname in COUNTIES.items():
                flows = pull(FLOW_TABLE, flow_names, oc, dc)
                times = {r["geoid"]: r for r in pull(TIME_TABLE, time_names, oc, dc)}
                workers = 0
                for r in flows:
                    t = times.get(r["geoid"], {})
                    o = r["origin_geoid"].split("US")[-1]
                    d = r["destination_geoid"].split("US")[-1]
                    w.writerow([o, d] + [r.get(n.lower(), "") for n in flow_names]
                               + [t.get(n.lower(), "") for n in time_names])
                    workers += num(r.get("b302103_e1"))
                    for n in flow_names:
                        if "_e" in n:
                            totals[n] = totals.get(n, 0) + num(r.get(n.lower()))
                n_pairs += len(flows)
                log.append([oname, dname, len(flows), len(times), workers])
                print(f"{oname} -> {dname}: {len(flows)} pairs, {workers} workers", flush=True)
    labels = {v["name"]: v["label"] for v in vf}
    with open(HERE / "region_modes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["variable", "mode", "workers"])
        for n in flow_names:
            if "_e" in n:
                w.writerow([n, labels[n].strip(), totals[n]])
    with open(HERE / "fetch_log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["origin_county", "destination_county", "flow_rows", "time_rows", "total_workers"])
        w.writerows(log)
    print(f"{n_pairs} tract pairs written to {RAW / 'tract_flows_modes.csv'}")


if __name__ == "__main__":
    main()
