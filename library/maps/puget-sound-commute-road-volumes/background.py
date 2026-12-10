"""Background traffic: what the counts show beyond the modelled commuters, per lane, by road type.

Needs Python 3.9+ and numpy. Run from the repository folder, in this order:

    python library/maps/puget-sound-commute-road-volumes/equilibrium.py --no-background --out _commute_only
    python library/maps/puget-sound-commute-road-volumes/compare_counts.py
    python library/maps/puget-sound-commute-road-volumes/background.py
    python library/maps/puget-sound-commute-road-volumes/equilibrium.py

At each matched count location, background = counted peak-hour traffic minus the modelled
commuters at equilibrium (commute only), divided by the lanes there (both directions). The
median over a road type is the background per lane loaded onto every road of that type:
- arterials and collectors (primary, secondary, tertiary): SDOT's morning peak-hour counts
  (AMPK) on Seattle arterials;
- freeways (motorway, trunk): WSDOT's annual average daily traffic times the morning peak
  hour's share of a weekday's traffic on Seattle arterials (median AMPK / AWDT), since WSDOT's
  table has no hourly counts;
- ramps and other links take their main road type's value; local streets get none (they are
  not congested in the model).
A difference, not a ratio: a road the model leaves nearly empty still gets its background.

Check: WSDOT's counts on state routes that are arterials (primary, secondary), mostly
outside Seattle, are not used for those values, so they test whether Seattle's arterial
background holds in the suburbs.

Writes next to this file: background_by_road_type.csv and background_check.csv.
"""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
RAW = HERE / "raw"
SDOT_TYPES = ("primary", "secondary", "tertiary")
WSDOT_TYPES = ("motorway", "trunk")
LINKS = {"motorway_link": "motorway", "trunk_link": "trunk", "primary_link": "primary",
         "secondary_link": "secondary", "tertiary_link": "tertiary"}


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    vol, lanes, hw = defaultdict(float), defaultdict(float), {}
    for r in read(RAW / "ue_directions_commute_only.csv"):
        i = int(r["segment"])
        vol[i] += float(r["volume_equilibrium"])
        lanes[i] += float(r["lanes"])
        hw[i] = r["highway"]
    counts = read(RAW / "count_comparison.csv")
    sdot = [r for r in counts if r["source"] == "SDOT" and r["count_am_peak_hour"] and float(r["count"]) > 0]
    share = np.array([float(r["count_am_peak_hour"]) / float(r["count"]) for r in sdot])
    peak_share = float(np.median(share))
    print(f"Morning peak hour as a share of weekday traffic on Seattle arterials: {peak_share:.4f} "
          f"(middle half {np.percentile(share, 25):.4f} to {np.percentile(share, 75):.4f}, {len(share)} counts)")

    gaps = defaultdict(list)  # (source, road type) -> background per lane
    for r in counts:
        if not r["segments"]:
            continue
        segs = [int(x) for x in r["segments"].split(";")]
        kind = hw.get(segs[0])
        ln = sum(lanes[i] for i in segs)
        if kind is None or ln <= 0:
            continue
        if r["source"] == "SDOT":
            if not r["count_am_peak_hour"]:
                continue
            peak = float(r["count_am_peak_hour"])
        else:
            peak = float(r["count"]) * peak_share
        gaps[(r["source"], kind)].append((peak - sum(vol[i] for i in segs)) / ln)

    rows = []
    for kind, source in [(k, "SDOT") for k in SDOT_TYPES] + [(k, "WSDOT") for k in WSDOT_TYPES]:
        g = np.array(gaps[(source, kind)])
        rows.append({"highway": kind, "source": f"{source} counts", "counts_used": len(g),
                     "background_vehicles_per_lane_hour": round(max(float(np.median(g)), 0.0), 1),
                     "middle_half_low": round(float(np.percentile(g, 25)), 1),
                     "middle_half_high": round(float(np.percentile(g, 75)), 1),
                     "share_of_counts_below_commuters": f"{np.mean(g < 0):.2f}"})
    by = {r["highway"]: r for r in rows}
    for link, main_type in LINKS.items():
        rows.append({"highway": link, "source": f"same as {main_type}", "counts_used": 0,
                     "background_vehicles_per_lane_hour": by[main_type]["background_vehicles_per_lane_hour"],
                     "middle_half_low": "", "middle_half_high": "", "share_of_counts_below_commuters": ""})
    write(HERE / "background_by_road_type.csv", rows)
    for r in rows:
        print(r)

    check = [{"measure": "morning peak hour as a share of weekday traffic, Seattle arterials (median AMPK / AWDT)",
              "value": f"{peak_share:.4f}", "counts": len(share)}]
    for kind in ("primary", "secondary"):
        g = np.array(gaps[("WSDOT", kind)])
        if len(g):
            check.append({"measure": f"background per lane on WSDOT state routes classed {kind} (median), "
                                     f"against {by[kind]['background_vehicles_per_lane_hour']} from SDOT",
                          "value": f"{np.median(g):.1f}", "counts": len(g)})
    write(HERE / "background_check.csv", check)
    for r in check:
        print(r)


if __name__ == "__main__":
    main()
