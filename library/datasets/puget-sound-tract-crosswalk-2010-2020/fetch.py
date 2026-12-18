"""Download the Census Bureau's 2010-to-2020 census tract relationship file and keep the part for King, Pierce and Snohomish counties.

Standard library only. Run from the repository folder:

    python library/datasets/puget-sound-tract-crosswalk-2010-2020/fetch.py

Source: https://www2.census.gov/geo/docs/maps-data/data/rel2020/tract/tab20_tract20_tract10_natl.txt (about 18.7 MB, US Census Bureau,
2020 Census Tract to 2010 Census Tract Relationship File). Every row is a piece of land that is in one 2020 tract and one 2010 tract.

Writes:
- tract_relationships.csv: the rows where either tract is in the three counties, with the land area of each tract and of the overlap.
- tract_groups.csv: one row per tract (2010 or 2020 vintage) with a group id, such that a tract's group holds every tract of the
  other vintage that shares a real part of it (at least GROUP_SHARE of either tract's land area, by connected groups). Flows
  between groups mean the same thing under 2010 and 2020 boundaries, so releases that use different tracts can be compared.
raw/ holds the national file (not committed).
"""
import csv
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
URL = "https://www2.census.gov/geo/docs/maps-data/data/rel2020/tract/tab20_tract20_tract10_natl.txt"
COUNTIES = ("53033", "53053", "53061")  # King, Pierce, Snohomish
GROUP_SHARE = 0.05  # assumption: an overlap counts if it is at least 5% of the land area of either tract


def main():
    RAW.mkdir(exist_ok=True)
    path = RAW / "tab20_tract20_tract10_natl.txt"
    if not path.exists():
        req = urllib.request.Request(URL, headers={"User-Agent": "snl-policy-institute-data-script"})
        with urllib.request.urlopen(req, timeout=300) as r:
            path.write_bytes(r.read())
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter="|"):
            t20, t10 = r["GEOID_TRACT_20"], r["GEOID_TRACT_10"]
            if t20[:5] in COUNTIES or t10[:5] in COUNTIES:
                rows.append({"tract_2020": t20, "tract_2010": t10, "land_area_2020_sqm": int(r["AREALAND_TRACT_20"] or 0),
                             "land_area_2010_sqm": int(r["AREALAND_TRACT_10"] or 0), "land_overlap_sqm": int(r["AREALAND_PART"] or 0)})
    with open(HERE / "tract_relationships.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for r in rows:
        find("2020:" + r["tract_2020"])
        find("2010:" + r["tract_2010"])
        ov = r["land_overlap_sqm"]
        if ov > 0 and (ov >= GROUP_SHARE * r["land_area_2020_sqm"] or ov >= GROUP_SHARE * r["land_area_2010_sqm"]):
            parent[find("2020:" + r["tract_2020"])] = find("2010:" + r["tract_2010"])
    roots = sorted({find(x) for x in list(parent)})
    ids = {root: f"G{k:04d}" for k, root in enumerate(roots, 1)}
    size = Counter(find(x) for x in parent)
    with open(HERE / "tract_groups.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["vintage", "tract", "group", "tracts_in_group"])
        for x in sorted(parent):
            vintage, tract = x.split(":")
            w.writerow([vintage, tract, ids[find(x)], size[find(x)]])
    print(f"{len(rows)} relationship rows, {len(roots)} groups, largest group {max(size.values())} tracts")


if __name__ == "__main__":
    main()
