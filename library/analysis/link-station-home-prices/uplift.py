"""How much land value might Ballard Link add near its stations? Today's assessed land values there, times the uplift measured
around past openings (land_values.py).

Run from the repository folder, after land_values.py:

    python library/analysis/link-station-home-prices/land_values.py   # first
    python library/analysis/link-station-home-prices/uplift.py

Parcels within half a mile of the preferred alternative's nine stations (the Ballard Link analysis's lines/preferred.csv) and
their appraised land values for the latest tax year in the Value History file. Each parcel is counted once, at its nearest new
station. The uplift is land_values.py's near-ring estimate for all parcels, first five years after opening and later, with
its 95% range. Also given: the same total for the near rings of the stations opened in 2009 to 2021, for scale.
This is gross capitalised value: the travel-time savings it partly reflects are already counted in the Ballard Link
appraisal, and value may have moved from elsewhere in the region (TAG Unit A2.2). It is a ceiling on what value capture could
raise, not a benefit to add.
Writes uplift.csv.
"""
import csv
import io
import math
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import estimate as est  # noqa: E402
import land_values as lv  # noqa: E402

BALLARD = HERE.parents[0] / "ballard-link-alternatives" / "lines" / "preferred.csv"
CACHE = HERE / "raw" / "land_values_ballard.csv"


def latest_values(pins):
    """The latest record of each parcel's appraised land value in each recent tax year."""
    best = {}
    with zipfile.ZipFile(lv.DATA / "Value_History.zip") as z:
        for r in csv.DictReader(io.TextIOWrapper(z.open("EXTR_ValueHistory_V.csv"), "latin-1")):
            pin = r["Major"].strip() + r["Minor"].strip()
            ty = int(r["TaxYr"] or 0)
            if pin in pins and ty >= 2024:
                cur = best.get((pin, ty))
                if cur is None or r["ChangeDate"] >= cur[0]:
                    best[(pin, ty)] = (r["ChangeDate"], float(r["ApprLandVal"] or 0))
    return pd.DataFrame([(k[0], k[1], v[1]) for k, v in best.items()], columns=["pin", "tax_year", "land_value"])


def main():
    b = pd.read_csv(BALLARD)
    b["station"] = b.station.str.replace(r" \(.*\)$", "", regex=True)
    pts = pd.read_csv(lv.DATA / "parcel_points.csv", dtype={"pin": str})
    miles, idx = est.nearest(pts, b.rename(columns={"lat": "lat", "lon": "lon"}))
    near = pts[miles < 0.5].assign(station=b.station.to_numpy()[idx[miles < 0.5]])
    print(f"{len(near):,} parcels within half a mile of a Ballard Link station")
    if not CACHE.exists():
        CACHE.parent.mkdir(exist_ok=True)
        latest_values(set(near.pin)).to_csv(CACHE, index=False, lineterminator="\n")
    v = pd.read_csv(CACHE, dtype={"pin": str}).merge(near[["pin", "station"]], on="pin")
    year = int(v.groupby("tax_year").pin.nunique().idxmax())  # the tax year nearly every parcel has
    v = v[v.tax_year == year]
    print(f"tax year {year}: {v.pin.nunique():,} parcels with a value")
    est_ = pd.read_csv(HERE / "land_values_pooled.csv")
    est_ = est_[(est_.parcels == "all parcels") & est_.term.str.startswith("near")].set_index("term")
    rows = []
    for station, g in list(v.groupby("station")) + [("all nine stations", v)]:
        total = float(g.land_value.sum())
        row = {"station": station, "parcels": len(g), "land_value_tax_year": year, "land_value_billion": round(total / 1e9, 3)}
        for term, label in (("near|first_5_years", "first_5_years"), ("near|later", "later")):
            e = est_.loc[term]
            for col, q in (("", "percent"), ("_low", "percent_low"), ("_high", "percent_high")):
                row[f"uplift_{label}{col}_billion"] = round(total * e[q] / 100 / 1e9, 3)
        rows.append(row)
    # for scale: today's land value near the stations opened by 2021
    c = pd.read_csv(lv.CACHE, dtype={"pin": str})
    p = lv.parcels()
    old = est.stations()
    old = set(old[old.opened.dt.year <= 2021].station)
    c = c[c.year == c.year.max()].merge(p[["pin", "station", "ring"]], on="pin")
    c = c[(c.ring == "near") & c.station.isin(old)]
    rows.append({"station": "for scale: near rings of the 19 stations opened 2009 to 2021", "parcels": len(c),
                 "land_value_tax_year": int(c.year.max()) + 1, "land_value_billion": round(float(pd.to_numeric(c.land_value).sum()) / 1e9, 3)})
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "uplift.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 220)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
