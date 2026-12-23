"""An at-grade light rail alternative to Ballard Link: the 2014 Ballard to Downtown study's Corridor C on the 2046 network.

Run from the repository folder, after network_2046.py and the tract travel-time dataset's fetch.py:

    python library/analysis/ballard-link-alternatives/atgrade_scenario.py

Corridor C ("15th Avenue/At-Grade", Ballard to Downtown Seattle Transit Expansion Study, Sound Transit and City of Seattle,
May 2014): light rail at grade in its own lane on 1st Ave, Elliott Ave W and 15th Ave W and NW, with a new 70-foot movable
bridge over Salmon Bay, from downtown to NW 85th St (1st Ave option). Stations in the study's vicinities: 1st @ Stewart,
1st @ Bell, 1st @ Broad, 1st N @ Republican, Elliott @ Prospect, 15th W @ Dravus, 15th NW @ Market, 15th NW @ NW 65th and
15th NW @ NW 85th, each placed at the mean of King County Metro's stops of that name (1st @ Stewart at the 1st Ave & Pine St
stop, a block south, as Metro has no stop at Stewart St).
- Running time: the study's midpoints, 17 minutes from Market St to downtown (15 to 19) and 4.5 more to NW 85th St (4 to 5),
  split between stations by straight-line distance.
- Headways: every 6 minutes at peak (the most a street-running line is held to here, as Rainier Valley's 10 trains an hour)
  and 10 off-peak, and at night as often as Link.
- Network: the 2046 base with trains split by demand, plus this line. Buses, the D Line included, stay as they are.
Writes lines/network_2046_atgrade.csv.
Costs (roi_2046.py): capital $0.8 billion to $1.2 billion, the study's estimate for Corridor C (its dollar year is not stated),
which matches Sound Transit's Hilltop Tacoma Link extension per mile ($306.7 million for 2.4 miles at grade, R2026-17) at
the low end; running cost taken as Ballard Link's $125 million a year (no figure for the corridor).
"""
import csv
import io
import math
import re
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
GTFS = HERE.parents[1] / "datasets" / "puget-sound-tract-travel-times" / "raw" / "gtfs_king_county_metro.zip"
STATIONS = [("LRT 1st Ave & Stewart St", r"^1st Ave & Pine St"), ("LRT 1st Ave & Bell St", r"^1st Ave & Bell St"),
            ("LRT 1st Ave & Broad St", r"^1st Ave & Broad St"), ("LRT 1st Ave N & Republican St", r"^1st Ave N & Republican St"),
            ("LRT Elliott Ave W & W Prospect St", r"^Elliott Ave W & W Prospect St"),
            ("LRT 15th Ave W & W Dravus St", r"^15th Ave W & W Dravus St"), ("LRT 15th Ave NW & NW Market St", r"^15th Ave NW & NW Market St"),
            ("LRT 15th Ave NW & NW 65th St", r"^15th Ave NW & NW 65th St"), ("LRT 15th Ave NW & NW 85th St", r"^15th Ave NW & NW 85th St")]
MARKET = 6  # index of the Market St station
DOWNTOWN_TO_MARKET_MIN, MARKET_TO_85TH_MIN = 17.0, 4.5
HEADWAY = {"peak": 6.0, "offpeak": 10.0}


def km(a, b):
    return 6371 * math.hypot(math.radians(b[0] - a[0]), math.radians(b[1] - a[1]) * math.cos(math.radians(a[0])))


def main():
    with zipfile.ZipFile(GTFS) as z:
        stops = list(csv.DictReader(io.TextIOWrapper(z.open("stops.txt"), "utf-8-sig")))
    pts = []
    for name, pat in STATIONS:
        m = [(float(s["stop_lat"]), float(s["stop_lon"])) for s in stops if re.search(pat, s["stop_name"])]
        if not m:
            raise SystemExit(f"no stop for {name}")
        pts.append((sum(p[0] for p in m) / len(m), sum(p[1] for p in m) / len(m)))
    legs = [km(a, b) for a, b in zip(pts[:-1], pts[1:])]
    south, north = legs[:MARKET], legs[MARKET:]
    rides = [None] + [DOWNTOWN_TO_MARKET_MIN * d / sum(south) for d in south] + [MARKET_TO_85TH_MIN * d / sum(north) for d in north]
    with open(HERE / "lines" / "network_2046_base_split.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    night = next(r["night_headway_min"] for r in rows if r["line"] == "1 Line")
    fields = list(rows[0])
    for k, ((name, _), p, t) in enumerate(zip(STATIONS, pts, rides)):
        rows.append({**{c: "" for c in fields}, "line": "Ballard at-grade light rail", "agency": "sound_transit", "route_type": 0,
                     "order": k + 1, "station": name, "lat": f"{p[0]:.6f}", "lon": f"{p[1]:.6f}",
                     "ride_from_prev_min": "" if t is None else f"{t:.2f}", "peak_headway_min": HEADWAY["peak"],
                     "offpeak_headway_min": HEADWAY["offpeak"], "night_headway_min": night})
    with open(HERE / "lines" / "network_2046_atgrade.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(STATIONS)} stations, {sum(legs) / 1.609344:.1f} miles, {sum(r for r in rides if r):.1f} minutes end to end")


if __name__ == "__main__":
    main()
