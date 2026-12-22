"""Where cars would go if I-5 and I-90 were tolled and nobody changed when, how or whether they travel.

Standard library only. First run the road model (see ../../maps/puget-sound-commute-road-volumes/README.md for its
inputs) with no toll and with one, from the repository folder. With --workers 13 each run takes about 20 minutes:

    python library/maps/puget-sound-commute-road-volumes/equilibrium.py --workers 13
    python library/maps/puget-sound-commute-road-volumes/equilibrium.py --workers 13 --toll-refs "I 5,I 90" --toll-min-per-km 0.60 --out _toll0.60

then:

    python library/analysis/i5-i90-full-congestion-pricing/rerouting.py

Writes rerouting.csv: 7-8 a.m. vehicle-km (commuters plus other traffic) by road, and all roads' vehicle-hours.
"""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE.parent.parent / "maps" / "puget-sound-commute-road-volumes" / "raw"
VALUE_OF_TIME = 24.91 * 313.689 / 255.657  # Cook and Li's mean, 2024 dollars an hour
NAMES = {"I 5": "I-5", "I 90": "I-90", "I 405": "I-405", "SR 520": "SR 520", "SR 99": "SR 99", "SR 522": "SR 522",
         "SR 167": "SR 167", "SR 900": "SR 900", "SR 509": "SR 509"}
FREEWAY = {"motorway", "trunk", "motorway_link", "trunk_link"}


def load(tag):
    km, hours = defaultdict(float), 0.0
    with open(RAW / f"ue_directions{tag}.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cars = float(r["volume_equilibrium"]) + float(r["background_volume"])
            hours += cars * float(r["equilibrium_min"]) / 60
            road = next((n for ref, n in NAMES.items() if ref in (r["ref"] or "").split(";")), None)
            if road in ("I-5", "I-90") and r["highway"] != "motorway":
                road = None
            km[road or ("Other freeways and ramps" if r["highway"] in FREEWAY else "Other streets")] += cars * float(r["km"])
    return km, hours


def main():
    base, base_hours = load("")
    out = []
    for path in sorted(RAW.glob("ue_directions_toll*.csv")):
        minutes = float(path.stem.split("_toll")[1])
        km, hours = load(f"_toll{path.stem.split('_toll')[1]}")
        per_mile = minutes * 1.609344 * VALUE_OF_TIME / 60
        for road in sorted(base, key=base.get, reverse=True):
            out.append([f"{per_mile:.2f}", road, round(base[road]), round(km[road]), f"{100 * (km[road] / base[road] - 1):.1f}"])
        out.append([f"{per_mile:.2f}", "All roads, vehicle-hours", round(base_hours), round(hours),
                    f"{100 * (hours / base_hours - 1):.1f}"])
    with open(HERE / "rerouting.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["toll_per_mile_2024_dollars", "road", "vehicle_km_no_toll", "vehicle_km_tolled", "change_pct"])
        w.writerows(out)


if __name__ == "__main__":
    main()
