"""Access points inside each tract: one per census block group, placed where its workers and jobs are.

Run from the repository folder, after the LODES dataset's fetch.py (its raw/ folder has the block-level files):

    python library/maps/puget-sound-commute-transit-routes/access_points.py

The transit network otherwise starts and ends every trip at its tract's single activity point. With
`transit_assign.py --access-points access_points.csv`, trips start and end instead at these points, split by their weights, so
people in a large tract can walk to a station at its edge.

For every tract in the LODES tract table (2024), each block group gets one point: the mean of its blocks' internal points (LODES
crosswalk), weighted by each block's workers living there plus jobs located there (LODES 2024 main origin-destination file, all
jobs, both ends in Washington). Its weight is the same count, as a share of the tract's. Block groups with no workers or jobs are
left out; a tract with none keeps its own point. Writes access_points.csv (committed: derived from public-domain LODES counts,
rounded to whole people and jobs).
"""
import csv
import gzip
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
LODES = HERE.parents[1] / "datasets" / "puget-sound-commute-flows-lodes"
YEAR = "2024"


def main():
    tracts = {r["tract"]: r for r in csv.DictReader(open(LODES / "tracts.csv", newline="", encoding="utf-8")) if r["year"] == YEAR}
    block = {}
    with gzip.open(LODES / "raw" / "wa_xwalk.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["trct"] in tracts:
                block[r["tabblk2020"]] = (r["trct"], r["bgrp"], float(r["blklatdd"]), float(r["blklondd"]))
    weight = defaultdict(float)
    with gzip.open(LODES / "raw" / f"wa_od_main_JT01_{YEAR}.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n = float(r["S000"])
            if r["h_geocode"] in block:
                weight[r["h_geocode"]] += n
            if r["w_geocode"] in block:
                weight[r["w_geocode"]] += n
    bg = defaultdict(lambda: [0.0, 0.0, 0.0])  # weight, weighted lat, weighted lon
    tract_of = {}
    for b, (t, g, lat, lon) in block.items():
        w = weight.get(b, 0.0)
        if w > 0:
            bg[g][0] += w; bg[g][1] += w * lat; bg[g][2] += w * lon
            tract_of[g] = t
    by_tract = defaultdict(list)
    for g, (w, la, lo) in bg.items():
        by_tract[tract_of[g]].append((g, la / w, lo / w, w))
    rows = []
    for t in sorted(tracts):
        pts = by_tract.get(t) or [(t, float(tracts[t]["lat"]), float(tracts[t]["lon"]), 1.0)]
        total = sum(p[3] for p in pts)
        for g, la, lo, w in sorted(pts):
            rows.append([t, g, f"{la:.6f}", f"{lo:.6f}", round(w), f"{w / total:.4f}"])
    with open(HERE / "access_points.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["tract", "point_id", "lat", "lon", "workers_and_jobs", "share_of_tract"])
        wr.writerows(rows)
    print(f"{len(rows)} access points in {len(tracts)} tracts")


if __name__ == "__main__":
    main()
