"""Download PSRC's LUV-it land use forecast by 2010 census tract, and put its growth to 2046 on 2020 tracts.

Run from the repository folder (standard library only; about 0.7 MB from PSRC's ArcGIS data service):

    python library/datasets/psrc-luv-it-land-use-forecast/fetch.py

1. raw/luv_it_tract_2010.csv: the LUV-it tract summary table as published (households, household population, group quarters,
   total population and jobs by sector, 2018 to 2050), one row per 2010 tract in King, Kitsap, Pierce and Snohomish counties.
2. raw/luv_it_growth_2024_2046_tract_2020.csv: for each 2020 tract in King, Pierce and Snohomish counties, households, total
   population and jobs in 2024 and 2046 as LUV-it has them, and the growth between. 2024 is interpolated between 2020 and 2025
   and 2046 between 2044 and 2050, in a straight line. Each 2010 tract's values are split among the 2020 tracts it overlaps
   in proportion to land area (the tract crosswalk dataset's tract_relationships.csv).
Both stay in raw/ (not committed): PSRC publishes no terms that allow redistributing the table (see the README).
"""
import csv
import json
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
XWALK = HERE.parent / "puget-sound-tract-crosswalk-2010-2020" / "tract_relationships.csv"
URL = ("https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/LUV-it_Tract_2010_Summaries_2023/FeatureServer/0/"
       "query")
COUNTIES = {"53033", "53053", "53061"}  # King, Pierce, Snohomish: the travel model's region
MEASURES = {"households": "households_{y}", "population": "TotPop_{y}", "jobs": "AllJobs{y}"}


def download():
    rows, offset = [], 0
    while True:
        q = urllib.parse.urlencode({"where": "1=1", "outFields": "*", "returnGeometry": "false", "orderByFields": "ObjectId",
                                    "resultOffset": offset, "resultRecordCount": 500, "f": "json"})
        with urllib.request.urlopen(f"{URL}?{q}", timeout=120) as r:
            j = json.load(r)
        if "error" in j:
            raise SystemExit(f"PSRC service error: {j['error']}")
        batch = [f["attributes"] for f in j.get("features", [])]
        rows += batch
        if not j.get("exceededTransferLimit") and len(batch) < 500:
            break
        offset += len(batch)
    fields = [f for f in rows[0] if f not in ("ObjectId", "GlobalID")]
    RAW.mkdir(exist_ok=True)
    with open(RAW / "luv_it_tract_2010.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} tracts, {len(fields)} columns -> raw/luv_it_tract_2010.csv")
    return rows


def geoid(r):
    """11-digit 2010 tract GEOID from the table's County and Tract fields."""
    t = str(r["Tract"]).strip()
    if len(t) == 11:
        return t
    county = {"King": "033", "Kitsap": "035", "Pierce": "053", "Snohomish": "061"}.get(str(r["County"]).strip(), str(r["County"]).zfill(3)[-3:])
    return "53" + county + t.replace(".", "").zfill(6)[-6:]


def value(r, measure, year):
    """A measure in any year: published years as they are, others in a straight line between the two around them."""
    years = [2018, 2020, 2025, 2030, 2035, 2040, 2044, 2050]
    if year in years:
        return float(r[MEASURES[measure].format(y=year)] or 0)
    lo = max(y for y in years if y < year)
    hi = min(y for y in years if y > year)
    a, b = value(r, measure, lo), value(r, measure, hi)
    return a + (b - a) * (year - lo) / (hi - lo)


def to_2020(rows):
    share = defaultdict(list)  # 2010 tract -> [(2020 tract, share of its land)]
    with open(XWALK, newline="", encoding="utf-8") as f:
        for x in csv.DictReader(f):
            a10 = float(x["land_area_2010_sqm"])
            if a10 > 0 and float(x["land_overlap_sqm"]) > 0:
                share[x["tract_2010"]].append((x["tract_2020"], float(x["land_overlap_sqm"]) / a10))
    out = defaultdict(lambda: defaultdict(float))
    missing = 0
    for r in rows:
        g = geoid(r)
        if g[:5] not in COUNTIES:
            continue
        if g not in share:
            missing += 1
            continue
        tot = sum(s for _, s in share[g])
        for t20, s in share[g]:
            for m in MEASURES:
                for y in (2024, 2046):
                    out[t20][f"{m}_{y}"] += value(r, m, y) * s / tot
    cols = [f"{m}_{y}" for m in MEASURES for y in (2024, 2046)]
    with open(RAW / "luv_it_growth_2024_2046_tract_2020.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["tract_2020"] + cols + [f"{m}_growth" for m in MEASURES])
        for t in sorted(out):
            v = out[t]
            w.writerow([t] + [round(v[c], 1) for c in cols] + [round(v[f"{m}_2046"] - v[f"{m}_2024"], 1) for m in MEASURES])
    tot = {c: sum(v[c] for v in out.values()) for c in cols}
    print(f"{len(out)} 2020 tracts; {missing} 2010 tracts in the three counties not in the crosswalk")
    for m in MEASURES:
        a, b = tot[f"{m}_2024"], tot[f"{m}_2046"]
        print(f"  {m}: {a:,.0f} in 2024, {b:,.0f} in 2046 ({b / a - 1:+.1%})")


if __name__ == "__main__":
    to_2020(download())
