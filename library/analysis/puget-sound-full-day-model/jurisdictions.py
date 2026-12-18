"""Each tract's jurisdiction (city, or unincorporated county), for the jurisdiction-dummy test.

Run from the repository folder, after the LODES dataset's fetch.py:

    python library/analysis/puget-sound-full-day-model/jurisdictions.py

A tract's jurisdiction is the place (LODES crosswalk, 2020 census place) holding most of its workers and jobs (LODES 2024 main
file, both ends counted); blocks outside any place count as "Unincorporated <county>". Jurisdictions with fewer than MIN_TRACTS
tracts are pooled as "Smaller cities, <county>", so every dummy rests on several tracts. Seattle is the base in the fits.
Writes tract_jurisdictions.csv.
"""
import csv
import gzip
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
LODES = HERE.parents[1] / "datasets" / "puget-sound-commute-flows-lodes"
MIN_TRACTS = 8


def main():
    tracts = {r["tract"] for r in csv.DictReader(open(LODES / "tracts.csv", newline="", encoding="utf-8")) if r["year"] == "2024"}
    block = {}
    with gzip.open(LODES / "raw" / "wa_xwalk.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["trct"] in tracts:
                county = r["ctyname"].split(" County")[0]
                place = r["stplcname"].split(" city, WA")[0].split(" CDP, WA")[0] if r["stplc"] != "9999999" and "city" in r["stplcname"] else ""
                block[r["tabblk2020"]] = (r["trct"], place or f"Unincorporated {county}", county)
    weight = defaultdict(float)
    with gzip.open(LODES / "raw" / "wa_od_main_JT01_2024.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for g in (r["h_geocode"], r["w_geocode"]):
                if g in block:
                    weight[g] += float(r["S000"])
    per = defaultdict(Counter)
    county_of = {}
    for b, (t, j, c) in block.items():
        per[t][j] += weight.get(b, 0.0) + 1e-6  # tiny weight so empty tracts still get the place of their blocks
        county_of[t] = c
    first = {t: per[t].most_common(1)[0][0] for t in per}
    n = Counter(first.values())
    rows = []
    for t in sorted(first):
        j = first[t]
        pooled = j if (n[j] >= MIN_TRACTS or j.startswith("Unincorporated")) else f"Smaller cities, {county_of[t]}"
        rows.append([t, county_of[t], j, pooled])
    with open(HERE / "tract_jurisdictions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["tract", "county", "jurisdiction", "jurisdiction_group"])
        w.writerows(rows)
    groups = Counter(r[3] for r in rows)
    print(f"{len(rows)} tracts, {len(groups)} groups")
    for g, k in groups.most_common():
        print(f"  {g}: {k}")


if __name__ == "__main__":
    main()
