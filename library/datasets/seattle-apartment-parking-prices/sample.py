"""Draw a random sample of Seattle apartment buildings by neighborhood, for looking up what each charges for parking.

Run from the repository folder (Python 3, standard library): python library/datasets/seattle-apartment-parking-prices/sample.py
buildings.csv  every complete Seattle apartment building with 20 or more homes, from the King County Assessor (updated weekly)
sample.csv     eight buildings in each of eight areas, and eight more in two of them. A building's chance is proportional to its
               number of homes, so each sampled building stands for about the same number of homes in its area
If buildings.csv exists it is reused, so the same sample comes out. Delete it to start from the assessor's latest list.
Downloads stay in raw/, which is not saved to the repository."""
import csv
import io
import json
import random
import re
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
RAW.mkdir(exist_ok=True)
SMALLEST, PER_AREA, SEED = 20, 8, 20261228
AREAS = {
    "Downtown and Belltown": "98101 98104 98121 98134",
    "South Lake Union, Queen Anne and Magnolia": "98109 98119 98199",
    "Capitol Hill and Central Area": "98102 98112 98122",
    "Ballard, Fremont and Greenwood": "98103 98107 98117",
    "University District and Ravenna": "98105 98115",
    "Northgate, Lake City and Bitter Lake": "98125 98133 98155 98177",
    "Beacon Hill and Rainier Valley": "98108 98118 98144 98178",
    "West Seattle and Delridge": "98106 98116 98126 98136 98146",
}
# The first draw found one priced building in each of these two areas, so they got a second one.
SECOND_BATCH = ["Beacon Hill and Rainier Valley", "West Seattle and Delridge"]
AREA = {z: a for a, zips in AREAS.items() for z in zips.split()}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=100).read()


def table(name, url):
    file = RAW / name
    if not file.exists():
        file.write_bytes(get(url))
    z = zipfile.ZipFile(file)
    return csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="latin-1"))


def parcels(pins):
    where = "PIN in (" + ",".join(f"'{p}'" for p in pins) + ")"
    q = urllib.parse.urlencode({"f": "json", "where": where, "outFields": "PIN,ZIP5,ADDR_FULL,PROP_NAME", "returnGeometry": "false"})
    return [f["attributes"] for f in json.loads(get("https://gismaps.kingcounty.gov/arcgis/rest/services/Property/KingCo_PropertyInfo/MapServer/2/query?" + q))["features"]]


def save(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def buildings():
    site = "https://aqua.kingcounty.gov/extranet/assessor/"
    apartments = [a for a in table("apt.zip", site + "Apartment%20Complex.zip") if int(a["NbrUnits"] or 0) >= SMALLEST and a["PcntComplete"] == "100"]
    pins = {a["Major"] + a["Minor"] for a in apartments}
    city = {r["Major"] + r["Minor"]: r["DistrictName"].strip() for r in table("parcel.zip", site + "Parcel.zip") if r["Major"] + r["Minor"] in pins}
    inside = sorted(p for p in pins if city.get(p) == "SEATTLE")
    with ThreadPoolExecutor(4) as pool:
        map_rows = {r["PIN"]: r for rows in pool.map(parcels, [inside[i:i + 80] for i in range(0, len(inside), 80)]) for r in rows}
    clean = lambda s: re.sub(r"\s+", " ", s or "").strip()
    out = []
    for a in apartments:
        pin = a["Major"] + a["Minor"]
        if city.get(pin) != "SEATTLE":
            continue
        m = map_rows.get(pin, {})
        z = re.search(r"98\d{3}", a["Address"])
        z = z[0] if z and z[0] in AREA else clean(m.get("ZIP5"))
        out.append({"parcel": pin, "assessor_name": clean(a["ComplexDescr"]) or clean(m.get("PROP_NAME")), "address": re.sub(r" 98\d{3}$", "", clean(a["Address"])), "zip": z,
                    "area": AREA.get(z, ""), "homes": int(a["NbrUnits"]), "year_built": int(a["YrBuilt"] or 0)})
    out.sort(key=lambda r: (r["area"], r["year_built"], r["parcel"], r["address"]))
    save("buildings.csv", out)


if not (HERE / "buildings.csv").exists():
    buildings()
frame = [{**r, "homes": int(r["homes"])} for r in csv.DictReader(open(HERE / "buildings.csv", encoding="utf-8"))]


def draw(group, rng):
    """Systematic draw: bigger buildings are likelier, and the steps run from the oldest building to the newest."""
    step, at, run, out = sum(r["homes"] for r in group) / PER_AREA, 0, 0, []
    start = rng.random() * step
    for r in group:
        run += r["homes"]
        while at < PER_AREA and start + at * step < run:
            at += 1
            if r not in out:
                out.append(r)
    return out


rng, second, picked = random.Random(SEED), random.Random(SEED + 1), []
for area in AREAS:
    group = [r for r in frame if r["area"] == area]  # already sorted by year built
    one = draw(group, rng)
    picked += [{**r, "batch": 1} for r in one]
    AREAS[area] = (group, one)
for area in SECOND_BATCH:
    group, one = AREAS[area]
    picked += [{**r, "batch": 2} for r in draw([r for r in group if r not in one], second)]
save("sample.csv", picked)
for area, (group, _) in AREAS.items():
    print(f"{area}: {len(group)} buildings, {sum(r['homes'] for r in group)} homes, {sum(r['area'] == area for r in picked)} sampled")
print(len(frame), "buildings,", sum(r["homes"] for r in frame), "homes; no area:", sum(not r["area"] for r in frame), "; sampled", len(picked))
