"""Download Census LODES home-to-work flows and total them by census tract
for King, Pierce and Snohomish counties (the Seattle-Tacoma-Bellevue metro area).

Standard library only. Run from the repository folder:

    python library/datasets/puget-sound-commute-flows-lodes/fetch.py

It downloads into raw/ next to this file (Git ignores raw/; about 45 MB):
- wa_od_main_JT01_<year>.csv.gz: origin-destination file of primary jobs, one row
  per pair of 2020 census blocks (home block, work block), Washington residents
  working in Washington;
- wa_xwalk.csv.gz: the LODES geography crosswalk, which gives each block's tract
  and an internal point (latitude and longitude).

It writes:
- tract_flows.csv (committed): one row per year, home tract and work tract,
  both inside the three counties, for pairs with 10 or more workers. Smaller
  pairs are left out of this file (governance/data-policy.md asks that counts
  under 10 not be shown, and listing them as "<10" would make the file too big
  to commit); their total is in county_flows.csv and tracts.csv.
- county_flows.csv (committed): flows between the three counties, exact.
- tracts.csv (committed): one row per year and tract, with trip ends and the
  tract's point.
- raw/tract_flows_full_<year>.csv (not committed): the same flows with exact
  counts, which the gravity model reads.

Source: U.S. Census Bureau, LEHD Origin-Destination Employment Statistics (LODES)
version 8, https://lehd.ces.census.gov/data/lodes/LODES8/ ; file layout in
LODESTechDoc8.4.pdf in that folder.
"""
import csv
import gzip
import io
import shutil
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

YEARS = (2019, 2024)
COUNTIES = {"53033": "King", "53053": "Pierce", "53061": "Snohomish"}
BASE = "https://lehd.ces.census.gov/data/lodes/LODES8/wa/"
HERE = Path(__file__).parent
RAW = HERE / "raw"
HEADERS = {"User-Agent": "snl-policy-institute-data-script"}


def download(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    print(f"Downloading {url}")
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=300) as r, \
            open(dest.with_suffix(".part"), "wb") as f:
        shutil.copyfileobj(r, f)
    dest.with_suffix(".part").replace(dest)
    return dest


def read_gz_csv(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def shown(n):
    return "<10" if 0 < n < 10 else str(n)


def main():
    RAW.mkdir(exist_ok=True)
    xwalk = download(BASE + "wa_xwalk.csv.gz", RAW / "wa_xwalk.csv.gz")
    block_tract, block_point = {}, {}
    for row in read_gz_csv(xwalk):
        block_tract[row["tabblk2020"]] = row["trct"]
        block_point[row["tabblk2020"]] = (float(row["blklatdd"]), float(row["blklondd"]))

    flows_out, tracts_out, county_out = [], [], []
    # Weights for each tract's point: workers living plus jobs located in each block, latest year.
    point_weight = defaultdict(lambda: [0.0, 0.0, 0.0])  # tract -> [sum w*lat, sum w*lon, sum w]
    all_region_tracts = {t for t in block_tract.values() if t[:5] in COUNTIES}

    for year in YEARS:
        od = download(BASE + f"od/wa_od_main_JT01_{year}.csv.gz", RAW / f"wa_od_main_JT01_{year}.csv.gz")
        flows = defaultdict(int)
        res_all = defaultdict(int)   # workers living in the tract, any Washington workplace
        jobs_all = defaultdict(int)  # jobs in the tract, held by any Washington resident
        block_activity = defaultdict(int)
        for row in read_gz_csv(od):
            n = int(row["S000"])
            h_blk, w_blk = row["h_geocode"], row["w_geocode"]
            h, w = block_tract[h_blk], block_tract[w_blk]
            if h[:5] in COUNTIES:
                res_all[h] += n
            if w[:5] in COUNTIES:
                jobs_all[w] += n
            if h[:5] in COUNTIES and w[:5] in COUNTIES:
                flows[(h, w)] += n
            if year == YEARS[-1]:
                block_activity[h_blk] += n
                block_activity[w_blk] += n
        if year == YEARS[-1]:
            for blk, n in block_activity.items():
                t = block_tract[blk]
                if t[:5] in COUNTIES:
                    lat, lon = block_point[blk]
                    acc = point_weight[t]
                    acc[0] += n * lat
                    acc[1] += n * lon
                    acc[2] += n

        full = RAW / f"tract_flows_full_{year}.csv"
        with full.open("w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f, lineterminator="\n")
            wr.writerow(["home_tract", "work_tract", "workers"])
            for (h, w), n in sorted(flows.items()):
                wr.writerow([h, w, n])
                if n >= 10:
                    flows_out.append([year, h, w, n])
        county = defaultdict(lambda: [0, 0])  # (home county, work county) -> [all workers, in pairs under 10]
        for (h, w), n in flows.items():
            c = county[(COUNTIES[h[:5]], COUNTIES[w[:5]])]
            c[0] += n
            if n < 10:
                c[1] += n
        for (hc, wc), (n, small) in sorted(county.items()):
            county_out.append([year, hc, wc, n, small])

        origins, dests, intra = defaultdict(int), defaultdict(int), defaultdict(int)
        for (h, w), n in flows.items():
            origins[h] += n
            dests[w] += n
            if h == w:
                intra[h] += n
        for t in sorted(all_region_tracts):
            tracts_out.append({"year": year, "tract": t, "county": COUNTIES[t[:5]],
                               "workers_living_region_job": origins[t], "jobs_held_by_region_residents": dests[t],
                               "workers_same_tract": intra[t], "workers_living_any_wa_job": res_all[t],
                               "jobs_held_by_any_wa_resident": jobs_all[t]})
        total = sum(flows.values())
        print(f"{year}: {total:,} workers living and working in the three counties; "
              f"{len(flows):,} tract pairs; {sum(res_all.values()):,} residents with a Washington job")

    # Tract points: activity-weighted mean of block internal points; unweighted mean if a tract has no activity.
    plain = defaultdict(lambda: [0.0, 0.0, 0])
    for blk, t in block_tract.items():
        if t[:5] in COUNTIES:
            lat, lon = block_point[blk]
            p = plain[t]
            p[0] += lat
            p[1] += lon
            p[2] += 1
    point = {}
    for t in all_region_tracts:
        acc = point_weight.get(t)
        if acc and acc[2] > 0:
            point[t] = (acc[0] / acc[2], acc[1] / acc[2], "activity")
        else:
            p = plain[t]
            point[t] = (p[0] / p[2], p[1] / p[2], "block_mean")

    with (HERE / "tract_flows.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["year", "home_tract", "work_tract", "workers"])
        wr.writerows(flows_out)
    with (HERE / "county_flows.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["year", "home_county", "work_county", "workers", "workers_in_tract_pairs_under_10"])
        wr.writerows(county_out)
    count_cols = ["workers_living_region_job", "jobs_held_by_region_residents", "workers_same_tract",
                  "workers_living_any_wa_job", "jobs_held_by_any_wa_resident"]
    with (HERE / "tracts.csv").open("w", newline="", encoding="utf-8") as f:
        fields = ["year", "tract", "county"] + count_cols + ["lat", "lon", "point_method"]
        wr = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        wr.writeheader()
        for row in tracts_out:
            lat, lon, how = point[row["tract"]]
            row.update({c: shown(row[c]) for c in count_cols})
            row.update(lat=f"{lat:.6f}", lon=f"{lon:.6f}", point_method=how)
            wr.writerow(row)
    print(f"Wrote tract_flows.csv ({len(flows_out):,} rows), county_flows.csv and tracts.csv ({len(tracts_out):,} rows)")


if __name__ == "__main__":
    if sys.version_info < (3, 8):
        sys.exit("Needs Python 3.8 or later")
    main()
