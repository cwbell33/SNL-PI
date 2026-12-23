"""Download King County home sales, building details and parcel locations, and clean them into one table of ordinary home sales.

Run from the repository folder (standard library only):

    python library/datasets/king-county-assessor-home-sales/fetch.py --accept-rcw-disclaimer   # download, then clean
    python library/datasets/king-county-assessor-home-sales/fetch.py --clean-only              # clean what is in raw/

The Assessor's download page (https://info.kingcounty.gov/assessor/DataDownload/default.aspx) asks you to agree that, under
RCW 42.56.070(9), you will not release or use lists of individuals from these records for commercial purposes. Read it and pass
--accept-rcw-disclaimer only if you agree. Downloads, all into raw/ (not committed):
- the Assessor's Real Property Sales (about 150 MB zipped), Residential Building (about 22 MB) and Lookup files, and for the
  land value and new housing work Value History (about 555 MB), Parcel (32 MB), Condo Complex and Units (7 MB), Apartment
  Complex and Unit Breakdown (under 1 MB each), all with their .doc descriptions;
- King County GIS's address points (Addresses in King County), keeping only each primary address's parcel number (PIN),
  latitude and longitude (about 575,000 points, a few minutes through the ArcGIS service).
Cleaning writes raw/home_sales.csv: ordinary sales of houses and townhouses, one row per sale, with the building's details and
the parcel's location. Buyer and seller names are never read into it. See dictionary.md for the filters.
"""
import csv
import io
import json
import sys
import urllib.parse
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
ASSESSOR = "https://aqua.kingcounty.gov/extranet/assessor/{}.zip"
DESC = "https://info.kingcounty.gov/assessor/datadownload/desc/{}.doc"
FILES = ["Real Property Sales", "Residential Building", "Lookup", "Value History", "Parcel", "Condo Complex and Units",
         "Apartment Complex", "Unit Breakdown"]
POINTS = "https://services.arcgis.com/Ej0PsM5Aw677QF1W/arcgis/rest/services/ADDRESS_POINT_642/FeatureServer/0/query"
UA = {"User-Agent": "Mozilla/5.0 (research download)"}

# Filters for an ordinary home sale (codes from EXTR_LookUp.csv)
PRINCIPAL_USE = {"6"}        # LUType 2: RESIDENTIAL (condominiums, 2, are left out: no building details in these files)
PROPERTY_CLASS = {"8"}       # LUType 4: Res-Improved property
SALE_REASON = {"1"}          # LUType 5: None
SALE_INSTRUMENT = {"2", "3"}  # LUType 6: Warranty Deed, Statutory Warranty Deed
MIN_PRICE = 50_000
FIRST_YEAR = 1999


def get(url, path):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    print(f"  {path.name}: {path.stat().st_size / 1e6:.1f} MB")


def download_assessor():
    for name in FILES:
        stem = name.replace(" ", "_")
        get(ASSESSOR.format(urllib.parse.quote(name)), RAW / f"{stem}.zip")
        get(DESC.format(urllib.parse.quote(name)), RAW / f"{stem}.doc")


def download_points():
    rows, offset = {}, 0
    while True:
        q = urllib.parse.urlencode({"where": "PRIM_ADDR=1", "outFields": "PIN,LAT,LON", "returnGeometry": "false",
                                    "orderByFields": "OBJECTID", "resultOffset": offset, "resultRecordCount": 1000, "f": "json"})
        with urllib.request.urlopen(urllib.request.Request(f"{POINTS}?{q}", headers=UA), timeout=120) as r:
            j = json.load(r)
        if "error" in j:
            raise SystemExit(f"address point service error: {j['error']}")
        feats = j.get("features", [])
        for f in feats:
            a = f["attributes"]
            if a.get("PIN") and a.get("LAT") and a.get("LON"):
                rows.setdefault(str(a["PIN"]).zfill(10), []).append((float(a["LAT"]), float(a["LON"])))
        offset += len(feats)
        if not feats or not j.get("exceededTransferLimit"):
            break
        if offset % 50000 < 1000:
            print(f"  address points: {offset:,}", flush=True)
    with open(RAW / "parcel_points.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["pin", "lat", "lon", "address_points"])
        for pin, pts in sorted(rows.items()):
            w.writerow([pin, round(sum(p[0] for p in pts) / len(pts), 6), round(sum(p[1] for p in pts) / len(pts), 6), len(pts)])
    print(f"  parcel_points.csv: {len(rows):,} parcels from {offset:,} address points")


def read_zip(stem, member):
    z = zipfile.ZipFile(RAW / f"{stem}.zip")
    return csv.DictReader(io.TextIOWrapper(z.open(member), "latin-1"))


def clean():
    keep = ("ExciseTaxNbr", "Major", "Minor", "DocumentDate", "SalePrice", "PropertyType", "PrincipalUse", "SaleInstrument",
            "SaleReason", "PropertyClass", "SaleWarning")  # names (SellerName, BuyerName) are not kept
    sales, parcels_per_excise, steps = [], defaultdict(set), defaultdict(int)
    for r in read_zip("Real_Property_Sales", "EXTR_RPSale.csv"):
        r = {k: r[k].strip() for k in keep}
        steps["all sales records"] += 1
        parcels_per_excise[r["ExciseTaxNbr"]].add(r["Major"] + r["Minor"])
        y = int(r["DocumentDate"][-4:]) if r["DocumentDate"][-4:].isdigit() else 0
        if y < FIRST_YEAR:
            continue
        steps[f"from {FIRST_YEAR}"] += 1
        if r["PrincipalUse"] not in PRINCIPAL_USE or r["PropertyClass"] not in PROPERTY_CLASS:
            continue
        steps["residential, improved"] += 1
        if r["SaleReason"] not in SALE_REASON or r["SaleInstrument"] not in SALE_INSTRUMENT or r["SaleWarning"]:
            continue
        steps["warranty deed, no special reason or warning"] += 1
        if float(r["SalePrice"] or 0) < MIN_PRICE:
            continue
        steps[f"at least ${MIN_PRICE:,}"] += 1
        sales.append(r)
    sales = [r for r in sales if len(parcels_per_excise[r["ExciseTaxNbr"]]) == 1]
    steps["one parcel in the sale"] = len(sales)
    bldg = defaultdict(list)
    for b in read_zip("Residential_Building", "EXTR_ResBldg.csv"):
        bldg[b["Major"].strip() + b["Minor"].strip()].append(b)
    pts = {r["pin"]: r for r in csv.DictReader(open(RAW / "parcel_points.csv", newline="", encoding="utf-8"))}
    out = []
    for r in sales:
        pin = r["Major"] + r["Minor"]
        b = bldg.get(pin, [])
        if len(b) != 1 or pin not in pts:
            continue
        b = b[0]
        m, d, y = r["DocumentDate"].split("/")
        out.append({"pin": pin, "sale_date": f"{y}-{int(m):02d}-{int(d):02d}", "price": int(float(r["SalePrice"])),
                    "sqft_living": b["SqFtTotLiving"].strip(), "year_built": b["YrBuilt"].strip(),
                    "year_renovated": b["YrRenovated"].strip(), "bedrooms": b["Bedrooms"].strip(),
                    "baths": (int(b["BathFullCount"] or 0) + 0.75 * int(b["Bath3qtrCount"] or 0) + 0.5 * int(b["BathHalfCount"] or 0)),
                    "grade": b["BldgGrade"].strip(), "condition": b["Condition"].strip(), "stories": b["Stories"].strip(),
                    "living_units": b["NbrLivingUnits"].strip(), "lat": pts[pin]["lat"], "lon": pts[pin]["lon"]})
    steps["one residential building, with a location"] = len(out)
    with open(RAW / "home_sales.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    with open(HERE / "cleaning_steps.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "sales"])
        w.writerows(steps.items())
    for k, v in steps.items():
        print(f"  {k}: {v:,}")


def main():
    RAW.mkdir(exist_ok=True)
    if "--clean-only" not in sys.argv:
        if "--accept-rcw-disclaimer" not in sys.argv:
            raise SystemExit("Read the Assessor's disclaimer (see the top of this file) and pass --accept-rcw-disclaimer, or --clean-only.")
        download_assessor()
        download_points()
    clean()


if __name__ == "__main__":
    main()
