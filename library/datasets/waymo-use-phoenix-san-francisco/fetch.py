"""Rebuild the six tables here from the original public files (about 150 MB in raw/, which git ignores; under two minutes).

    python library/datasets/waymo-use-phoenix-san-francisco/fetch.py

phoenix_airport.csv   monthly trips at Phoenix Sky Harbor by taxi, Uber or Lyft, and driverless car, from the airport's report
california_trips.csv  Waymo's monthly trips in California, and where they started while the state still published that
miles_by_area.csv     Waymo's driverless miles by quarter and area, from the running totals on its safety page
driving_totals.csv    all vehicles' daily miles in San Francisco and in the Phoenix area, copied by hand and checked against the files
fleet.csv             Waymo cars counted from its state filings, plus published counts copied by hand (PUBLISHED)
households.csv        households with and without a car, by year, from the Census Bureau

Needs pymupdf.
"""
import csv
import io
import json
import re
import urllib.request
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
AIRPORT = "https://www.skyharbor.com/media/fqngagpj/gt-master-trip-stats-jul-26.pdf"
CPUC = ("https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/consumer-protection-and-enforcement-division/documents/tlab/av-programs/")
FILINGS = ["2023-av-deployment---0601-0831.zip", "2023-av-deployment---0901-1130(2).zip", "2024-av-deployment---1201-0229(1).zip",
           "2024-av-deployment---0301-0531.zip", "av-deployment_jun_aug_2024_public.zip", "waymo-dep-sep-nov-2024-public_2a.zip",
           "waymo-dep-dec-2024--public_2.zip", "waymo-driverless-deployment-2025-q1.zip", "waymo-deployment-2025q2.zip"]
HUB = ("https://storage.googleapis.com/waymo-uploads/files/documents/safety/safety-impact-data/"
       "CSV1%20-%20RO%20Miles%20per%20Location%20202009-{}-2022benchmark.csv")
ENDS = ["202409", "202412", "202503", "202506", "202509", "202512", "202603", "202606", "202609"]
HPMS = ("https://dot.ca.gov/-/media/dot-media/programs/research-innovation-system-information/documents/hpms/hpms-2024-prd-a11y.pdf")
FHWA = "https://www.fhwa.dot.gov/policyinformation/statistics/2024/pdf/hm71.pdf"
TOTALS = [("San Francisco County", 7024530, HPMS, "Table 6", "7,024.53"),
          ("Phoenix--Mesa--Scottsdale urbanized area", 93040000, FHWA, "Table HM-71", "93,040"),
          ("Phoenix West--Goodyear--Avondale urbanized area", 10483000, FHWA, "Table HM-71", "10,483")]
ROSTERS = [("2024-02", "December 2023 to February 2024", "2024-av-pilot---1201-0229.zip"), ("2024-05", "March to May 2024", "2024-av-pilot---0301-0531(1).zip"),
           ("2024-08", "June to August 2024", "av-pilot_jun_aug_2024_public.zip"), ("2024-11", "September to November 2024", "sep_nov-2024-quarterly-pilot-data-reports.zip"),
           ("2025-03", "January to March 2025", "av-pilot---2025-q1.zip")]
AW, CC = "https://www.automotiveworld.com/analysis/waymo-confirms-fleet-size-now-exceeds-2000-robotaxis/", "https://carboncredits.com/?p=39367"
LBNL = "https://doi.org/10.21203/rs.3.rs-11092430/v1"
PUBLISHED = [("2025-08", "San Francisco depot", 875, "State filing, as reported by Vital City", "https://vitalcity-nyc.github.io/waymo-map/methodology.md"),
             ("2025-09", "San Francisco Bay Area", 800, "'More than'. Trade press, citing Waymo through TechCrunch; month is approximate", AW),
             ("2025-09", "Phoenix", 400, "'More than'. Same article", AW),
             ("2025-11", "Phoenix", 500, "Press estimate, not from Waymo", CC),
             ("2026-06", "United States", 3871, "Federal recall filing, as reported in a preprint", LBNL),
             ("2026-06", "San Francisco Bay Area", 1618, "Researchers' estimate from miles, assuming the 808 cars were all in the Bay Area", LBNL),
             ("2026-12", "United States", 7000, "'Over'. Company statement", "https://waymo.com/blog/2026/12/2026-year-in-review/")]
ACS = "https://www2.census.gov/programs-surveys/acs/summary_file/{0}/table-based-SF/data/1YRData/acsdt1y{0}-b08201.dat"
ACS19 = "https://data.census.gov/api/access/data/table?id=ACSDT1Y2019.B08201&g="  # the bulk files here start in 2021; there is no standard 2020 release
PLACES = {"San Francisco County": "050XX00US06075", "San Mateo County": "050XX00US06081", "Santa Clara County": "050XX00US06085",
          "Maricopa County": "050XX00US04013", "King County": "050XX00US53033", "United States": "010XX00US"}
COUNTY = {"6075": "san_francisco", "6081": "san_mateo", "6085": "santa_clara", "6037": "los_angeles"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def get(url, name):
    path = RAW / name
    if not path.exists():
        RAW.mkdir(exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        path.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return path


def save(name, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows), "rows")


def number(text):
    text = (text or "").replace(",", "").strip()
    return float(text) if re.fullmatch(r"\d+(\.\d+)?", text) else None


def airport():
    import pymupdf
    pages = [p.get_text() for p in pymupdf.open(get(AIRPORT, "airport.pdf"))]
    out = defaultdict(dict)
    for title, col in (("Total Monthly Ground", "all_commercial"), ("Taxi Trips", "taxi"), ("RideshareTrips", "uber_and_lyft"), ("Autonomous Trips", "waymo")):
        text = next(p for p in pages if p.startswith(title) and "January" in p)
        cells = [c.strip() for c in text.split("\n")]
        totals = re.findall(r"[\d,]+", text.split("TOTAL")[1])[:5]
        sums = defaultdict(int)
        for m, name in enumerate(MONTHS, 1):
            i = cells.index(name) + 1
            for year in range(2022, 2027):
                if i < len(cells) and re.fullmatch(r"[\d,]+|-", cells[i]):
                    out[f"{year}-{m:02d}"][col] = int(cells[i].replace(",", "").replace("-", "0"))
                    sums[year] += out[f"{year}-{m:02d}"][col]
                    i += 1
        print(col, "yearly totals match the report:", [sums[y] == int(t.replace(",", "")) for y, t in zip(range(2022, 2027), totals)])
    save("phoenix_airport.csv", [{"month": m, **{c: out[m][c] for c in ("waymo", "uber_and_lyft", "taxi", "all_commercial")}} for m in sorted(out)])


def tables(blob):
    """Waymo's driverless monthly tables, looking inside zips within zips."""
    z = zipfile.ZipFile(blob)
    for n in z.namelist():
        if n.lower().endswith(".zip") and "waymo" in n.lower():
            yield from tables(io.BytesIO(z.read(n)))
        elif re.search(r"mon?thl?y?.*\.csv$", n.split("/")[-1], re.I) and not re.search("drivered|cruise", n, re.I):
            yield list(csv.DictReader(io.StringIO(z.read(n).decode("utf-8-sig", "replace"))))


def california():
    out = defaultdict(dict)
    with ThreadPoolExecutor(5) as pool:
        paths = list(pool.map(lambda f: get(CPUC + f, f), FILINGS))
    for p in paths:
        for rows in tables(p):
            for r in rows:
                if not (r["Year"] or "").strip():
                    continue
                d = out[f"{r['Year']}-{int(r['Month']):02d}"]
                if "Tract" in r:
                    n, c = number(r["TripsStart"]), COUNTY.get(r["Tract"].strip().lstrip("0")[:4])
                    if n is not None and c:
                        d[c] = d.get(c, 0) + int(n)
                else:
                    d.update(california=int(number(r["TotalTrips"])), passengers=int(number(r["TotalPassengersCarried"])))
    for r in csv.DictReader(open(HERE.parent / "waymo-california-monthly-miles" / "monthly.csv")):
        out[r["month"]] = {"california": int(r["trips"]), "passengers": int(r["passengers"])}
    rows = [{"month": m, **{c: out[m].get(c, "") for c in ("california", "passengers", *COUNTY.values())}} for m in sorted(out)]
    for r in rows:
        if r["san_francisco"] != "":
            gap = r["california"] - sum(r[c] or 0 for c in COUNTY.values())
            assert abs(gap) <= 25, (r, gap)
    save("california_trips.csv", rows)


def miles():
    rows, before = [], {}
    for end in ENDS:
        text = get(HUB.format(end), f"miles-{end}.csv").read_text()
        now = {r[0]: float(r[1]) for r in list(csv.reader(io.StringIO(text)))[1:]}
        same = before.keys() & now.keys()
        for area in sorted(now):
            rows.append({"quarter_end": f"{end[:4]}-{end[4:]}", "area": area, "million_miles_since_2020": f"{now[area]:.3f}",
                         "million_miles_this_quarter": f"{now[area] - before[area]:.3f}" if area in same else ""})
        before = now
    save("miles_by_area.csv", rows)


def totals():
    import pymupdf
    rows = []
    for area, value, url, table, printed in TOTALS:
        text = "\n".join(p.get_text() for p in pymupdf.open(get(url, "hpms.pdf" if url == HPMS else "hm71.pdf")))
        assert printed in text, area
        rows.append({"area": area, "year": 2024, "vehicle_miles_per_day": value, "source_url": url, "table": table})
    save("driving_totals.csv", rows)


def inside(blob, path=""):
    z = zipfile.ZipFile(blob)
    for n in z.namelist():
        if n.lower().endswith(".zip"):
            yield from inside(io.BytesIO(z.read(n)), path + n)
        else:
            yield path + n, z, n


def fleet():
    rows = []
    for end, label, name in ROSTERS:
        found = [(p, z, n) for p, z, n in inside(get(CPUC + name, name)) if re.search("waymo|38152", p, re.I) and re.search(r"driverless.*per.?vehicle.*\.csv$", n.split("/")[-1], re.I)]
        assert len(found) == 1, (name, [f[0] for f in found])
        _, z, n = found[0]
        table = list(csv.reader(io.StringIO(z.read(n).decode("utf-8-sig", "replace"))))
        cars = {table[0][j] for j in range(1, len(table[0])) if table[0][j].strip() and number(table[1][j])}  # one column per car, first row is its miles
        rows.append({"month": end, "area": "California pilot filing", "cars": len(cars), "note": f"Different cars listed, {label}. Counted by this script", "source_url": CPUC + name})
    rows += [dict(zip(("month", "area", "cars", "note", "source_url"), p)) for p in PUBLISHED]
    save("fleet.csv", sorted(rows, key=lambda r: r["month"]))


def households():
    rows = []
    for year in (2019, 2021, 2022, 2023, 2024, 2025):
        if year > 2019:
            lines = [line.split("|") for line in get(ACS.format(year), f"{year}-b08201.dat").read_text().split("\n")]
            table = {r[0]: dict(zip(lines[0], r)) for r in lines}
        for place, geo in PLACES.items():
            if year == 2019:
                d = json.loads(get(ACS19 + geo, f"2019-{geo}.json").read_text() or "null")
                if not d:
                    print("2019: nothing returned for", place)
                    continue
                r = dict(zip(*d["response"]["data"][:2]))
                v = [float(r[f"B08201_{c}"]) for c in ("001E", "002E", "002M", "003E")]
            else:
                r = table[geo.replace("XX00", "0000")]
                v = [float(r[f"B08201_{c}"]) for c in ("E001", "E002", "M002", "E003")]
            rows.append({"year": year, "area": place, "households": round(v[0]), "with_a_car": round(v[0] - v[1]), "with_two_or_more": round(v[0] - v[1] - v[3]),
                         "share_without_a_car": f"{v[1] / v[0]:.4f}", "plus_or_minus": f"{v[2] / v[0]:.4f}"})
    save("households.csv", rows)


if __name__ == "__main__":
    airport()
    california()
    miles()
    totals()
    fleet()
    households()
