"""What kinds of homes Seattle's cars live at, and how many houses have a garage. Needs only Python; about a minute, 80 MB into raw/ (not committed).

    python library/datasets/seattle-homes-and-cars/fetch.py

homes_and_cars.csv  Seattle households by type of building and cars owned, from the Census Bureau's 2020-2024 sample of households (ACS public use file)
cars_per_home.csv   cars per household, by type of building, from the same sample
garages.csv         Seattle houses and townhouses by the garage the King County Assessor has on record
"""
import csv
import io
import urllib.request
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
COUNTY = "https://aqua.kingcounty.gov/extranet/assessor/"
FILES = {"csv_hwa.zip": "https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_hwa.zip", "Parcel.zip": COUNTY + "Parcel.zip",
         "Accessory.zip": COUNTY + "Accessory.zip", "Residential_Building.zip": COUNTY + "Residential%20Building.zip"}
SEATTLE = {f"233{n}" for n in range(12, 19)}  # the seven census areas (2020 PUMAs) made up of exactly Seattle's tracts, 1 to 121.02
TYPES = {"02": "House", "03": "Townhouse", "04": "Building with 2 to 4 homes", "05": "Building with 2 to 4 homes", "06": "Building with 5 or more homes",
         "07": "Building with 5 or more homes", "08": "Building with 5 or more homes", "09": "Building with 5 or more homes"}  # anything else: boats, RVs, mobile homes
ORDER = ["House", "Townhouse", "Building with 2 to 4 homes", "Building with 5 or more homes", "Other", "All homes"]
CARS = ["No car", "One car", "Two or more cars"]


def download(name):
    if not (RAW / name).exists():
        with urllib.request.urlopen(FILES[name], timeout=100) as r:
            (RAW / name).write_bytes(r.read())


def read(name, columns):
    """The first CSV in a zip, keeping some columns."""
    z = zipfile.ZipFile(RAW / name)
    inner = next(n for n in z.namelist() if n.endswith(".csv"))
    lines = csv.reader(io.TextIOWrapper(z.open(inner), "latin1"))
    head = next(lines)
    at = [head.index(c) for c in columns]
    for r in lines:
        yield [r[i].strip() for i in at]


def save(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)


def homes():
    weights = ["WGTP"] + [f"WGTP{n}" for n in range(1, 81)]
    total, asked, fleet = defaultdict(lambda: [0] * 81), Counter(), defaultdict(lambda: [0] * 81)
    for area, cars, building, *w in read("csv_hwa.zip", ["PUMA", "VEH", "BLD"] + weights):
        if area not in SEATTLE or cars == "":  # blank: empty homes and group quarters
            continue
        w = [int(x) for x in w]
        for k in (TYPES.get(building.zfill(2), "Other"), "All homes"):
            key = k, CARS[min(int(cars), 2)]
            asked[key] += 1
            total[key] = [a + b for a, b in zip(total[key], w)]
            fleet[k] = [a + int(cars) * b for a, b in zip(fleet[k], w)]
    add = lambda keys: [sum(x) for x in zip(*(total[k] for k in keys))]
    spread = lambda v: 1.96 * (4 / 80 * sum((x - v[0]) ** 2 for x in v[1:])) ** 0.5  # the survey's own 80 replicate weights
    out = []
    for t in ORDER:
        for c in CARS:
            v, every = add([(t, c)]), add([("All homes", c)])
            part = [a / b for a, b in zip(v, every)]
            out.append({"home": t, "cars": c, "homes_in_survey": asked[t, c], "homes": v[0], "homes_plus_or_minus": round(spread(v)),
                        "share_of_homes_with_these_cars": f"{part[0]:.3f}", "share_plus_or_minus": f"{spread(part):.3f}"})
    save("homes_and_cars.csv", out)
    each = {t: [a / b for a, b in zip(fleet[t], add([(t, c) for c in CARS]))] for t in ORDER}
    save("cars_per_home.csv", [{"home": t, "cars": fleet[t][0], "cars_per_home": f"{each[t][0]:.2f}", "plus_or_minus": f"{spread(each[t]):.2f}"} for t in ORDER])


def garages():
    use = {"2": "House", "29": "Townhouse"}  # the parcel's present use
    parcels = {a + b: use[u] for a, b, city, u in read("Parcel.zip", ["Major", "Minor", "DistrictName", "PresentUse"]) if city.upper() == "SEATTLE" and u in use}
    extra, sizes = defaultdict(set), {}
    for a, b, kind, size in read("Accessory.zip", ["Major", "Minor", "AccyType", "Size"]):
        if a + b in parcels and kind in ("1", "2"):  # 1: detached garage, 2: carport
            extra[a + b].add(kind)
            if kind == "1" and int(size or 0) > 0:
                sizes[a + b] = max(int(size), sizes.get(a + b, 0))
    count = Counter()
    for a, b, units, under, joined in read("Residential_Building.zip", ["Major", "Minor", "NbrLivingUnits", "SqFtGarageBasement", "SqFtGarageAttached"]):
        k = a + b
        if k not in parcels or units != "1":
            continue
        # one answer per house, detached first, since that is the kind that could become a backyard home without touching the house
        kind = "Detached garage" if "1" in extra[k] else "Garage in the basement" if int(under or 0) else "Attached garage" if int(joined or 0) else "Carport only" if "2" in extra[k] else "No garage on record"
        count[parcels[k], kind] += 1
    out = []
    for t in ("House", "Townhouse"):
        n = sum(v for (h, _), v in count.items() if h == t)
        for kind in ("Detached garage", "Garage in the basement", "Attached garage", "Carport only", "No garage on record"):
            s = sorted(v for k, v in sizes.items() if parcels[k] == t) if kind == "Detached garage" else []
            out.append({"home": t, "garage": kind, "buildings": count[t, kind], "share": f"{count[t, kind] / n:.3f}", "middle_square_feet": s[len(s) // 2] if s else ""})
    save("garages.csv", out)


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(download, FILES))
    homes()
    garages()
