"""Write one station file per Ballard Link case, for the transit map's transit_assign.py --new-line.

Run from the repository folder, after the Ballard Link Draft EIS dataset's locate_stations.py:

    python library/analysis/ballard-link-alternatives/build_lines.py

Each case picks one alternative in each of the four segments (CASES; only combinations the Draft EIS says connect, plus three
diagnostics marked as such). The line leaves the 1 Line at SODO and calls at the International District/Chinatown, Midtown,
Westlake, Denny, South Lake Union (not in DT-4), Seattle Center, Smith Cove, Interbay and Ballard stations of those
alternatives, placed by locate_stations.py.

Running times. The Draft EIS gives no station-to-station times for each alternative. Between consecutive stations the time is
a + d / v, with d the straight-line distance. v (speed between stops) is fitted, with a starting value of a, to the 1 Line's
scheduled times between its consecutive stations today (Sound Transit's timetable feed). a (starting, stopping and dwell) is then
set so that the preferred alternative takes 14 minutes from Westlake to Ballard, Sound Transit's figure for all Build Alternatives
(Draft EIS Appendix N.1, Table 3-11, outbound): with today's 1 Line values the line would take about 15 minutes even on straight
track, so Sound Transit expects it to run a little faster than the 1 Line does now. So alternatives differ in time only through
where their stations are and how many there are; a longer route between the same points (DT-2's 6th Avenue and Mercer Street,
SIB-2's 15th Avenue) is not counted, and nor is a moveable bridge's opening (IBB-3).

Station access: extra_access_min from the dataset (1.5 minutes at the deep International District/Chinatown stations of CID-1b
and CID-2b), and 0.75 minutes more on transfers between DT-3a's (and DT-4's) Westlake Station and the existing one (Appendix N.1,
p. 3-19: 0.5 to 1 minute longer than the other alternatives). Writes lines/<case>.csv and run_times.csv.
"""
import csv
import io
import math
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
LIB = HERE.parents[1]
EIS = LIB / "datasets" / "sound-transit-ballard-link-draft-eis"
GTFS = LIB / "datasets" / "puget-sound-tract-travel-times" / "raw" / "gtfs_sound_transit.zip"
ONE_LINE = "100479"
WESTLAKE_TO_BALLARD_MIN = 14.0
WESTLAKE_TRANSFER_EXTRA = {"DT-3a": 0.75, "DT-4": 0.75}  # DT-4 has DT-3a's Westlake Station (EIS p. 2-33)
NO_PENALTY = "no Westlake penalty"
PREFERRED = ("CID-3", "DT-3a", "SIB-1", "IBB-2b")
CASES = {  # one segment changed at a time where the connections allow; then the cheapest and dearest whole lines (EIS Table 2-5)
    "preferred": PREFERRED,
    "IBB-1a": ("CID-3", "DT-3a", "SIB-1", "IBB-1a"),
    "IBB-2a": ("CID-3", "DT-3a", "SIB-1", "IBB-2a"),
    "SIB-2+IBB-1b": ("CID-3", "DT-3a", "SIB-2", "IBB-1b"),
    "SIB-2+IBB-3": ("CID-3", "DT-3a", "SIB-2", "IBB-3"),
    "DT-4 (lowest cost)": ("CID-3", "DT-4", "SIB-1", "IBB-2b"),
    "CID-1a+DT-3b": ("CID-1a", "DT-3b", "SIB-1", "IBB-2b"),
    "CID-1b+DT-3b": ("CID-1b", "DT-3b", "SIB-1", "IBB-2b"),
    "CID-1c+DT-3b": ("CID-1c", "DT-3b", "SIB-1", "IBB-2b"),
    "CID-2a+DT-3b": ("CID-2a", "DT-3b", "SIB-1", "IBB-2b"),
    "CID-2b+DT-3b": ("CID-2b", "DT-3b", "SIB-1", "IBB-2b"),
    "CID-2c+DT-3b": ("CID-2c", "DT-3b", "SIB-1", "IBB-2b"),
    "CID-2a+DT-1": ("CID-2a", "DT-1", "SIB-1", "IBB-2b"),
    "CID-2a+DT-2+SIB-3": ("CID-2a", "DT-2", "SIB-3", "IBB-2b"),
    "highest cost": ("CID-1a", "DT-2", "SIB-3", "IBB-1a"),
    # Diagnostics, not combinations the Draft EIS studies: they split the difference between the preferred alternative and the
    # other Chinatown-ID stations (which come with DT-3b) into the Chinatown-ID part and the Downtown part.
    "diagnostic CID-3+DT-3b": ("CID-3", "DT-3b", "SIB-1", "IBB-2b"),
    "diagnostic CID-2a+DT-3a": ("CID-2a", "DT-3a", "SIB-1", "IBB-2b"),
    "diagnostic preferred without the Westlake transfer penalty": PREFERRED + (NO_PENALTY,),
}


def km(a, b):
    return 6371 * math.hypot(math.radians(b[0] - a[0]), math.radians(b[1] - a[1]) * math.cos(math.radians((a[0] + b[0]) / 2)))


def tosec(x):
    h, m, s = (int(v) for v in x.split(":"))
    return h * 3600 + m * 60 + s


def gtfs():
    z = zipfile.ZipFile(GTFS)
    rd = lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8-sig")))
    stops = {r["stop_id"]: r for r in rd("stops.txt")}
    trips = {r["trip_id"] for r in rd("trips.txt") if r["route_id"] == ONE_LINE}
    by_trip = {}
    for r in rd("stop_times.txt"):
        if r["trip_id"] in trips:
            by_trip.setdefault(r["trip_id"], []).append(r)
    return stops, by_trip


def calibrate(stops, by_trip):
    """a and minutes per km from the 1 Line's median scheduled minutes between consecutive stations (both directions)."""
    times = {}
    for rows in by_trip.values():
        rows.sort(key=lambda r: int(r["stop_sequence"]))
        for x, y in zip(rows[:-1], rows[1:]):
            times.setdefault((x["stop_id"], y["stop_id"]), []).append(
                (tosec(y["arrival_time"]) - tosec(x["departure_time"]) + tosec(y["departure_time"]) - tosec(y["arrival_time"])) / 60)
    d, t = [], []
    for (sa, sb), v in times.items():
        pa, pb = stops[sa], stops[sb]
        d.append(km((float(pa["stop_lat"]), float(pa["stop_lon"])), (float(pb["stop_lat"]), float(pb["stop_lon"]))))
        t.append(float(np.median(v)))
    d, t = np.array(d), np.array(t)
    A = np.column_stack([np.ones_like(d), d])
    (a, per_km), *_ = np.linalg.lstsq(A, t, rcond=None)
    resid = t - A @ np.array([a, per_km])
    print(f"1 Line, {len(d)} station-to-station runs: minutes = {a:.2f} + {per_km:.2f} x km "
          f"(about {60 / per_km:.0f} km/h between stops; residual SD {resid.std():.2f} min)")
    return a, per_km


def sodo(stops):
    pts = [(float(s["stop_lat"]), float(s["stop_lon"])) for s in stops.values()
           if s["stop_name"] == "SODO" and s.get("location_type") in ("", "0", None)]
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def stations_of(case, st):
    seq = [r for a in case for r in st if r["alternative"] == a]
    return sorted(seq, key=lambda r: int(r["order"]))


def main():
    with open(EIS / "stations_located.csv", newline="", encoding="utf-8") as f:
        st = list(csv.DictReader(f))
    stops, by_trip = gtfs()
    a_fit, per_km = calibrate(stops, by_trip)
    j = sodo(stops)
    pref = stations_of(PREFERRED, st)
    pts = [(float(r["lat"]), float(r["lon"])) for r in pref]
    w = [r["station"] for r in pref].index("Westlake")
    legs = [km(p, q) for p, q in zip(pts[w:-1], pts[w + 1:])]
    a = (WESTLAKE_TO_BALLARD_MIN - per_km * sum(legs)) / len(legs)
    print(f"Preferred: Westlake to Ballard {sum(legs):.2f} km straight-line over {len(legs)} runs; with the 1 Line's {a_fit:.2f} minutes "
          f"a stop it would take {a_fit * len(legs) + per_km * sum(legs):.1f} minutes; {a:.2f} minutes a stop gives {WESTLAKE_TO_BALLARD_MIN}")
    (HERE / "lines").mkdir(exist_ok=True)
    summary = []
    for name, case in CASES.items():
        no_penalty = NO_PENALTY in case
        case = tuple(x for x in case if x != NO_PENALTY)
        dt = next(x for x in case if x.startswith("DT"))
        seq = stations_of(case, st)
        prev, rows, total = j, [], 0.0
        for r in seq:
            p = (float(r["lat"]), float(r["lon"]))
            t = a + per_km * km(prev, p)
            total += t
            penalty = r["station"] == "Westlake" and dt in WESTLAKE_TRANSFER_EXTRA and not no_penalty
            rows.append({"station": f"{r['station']} ({r['alternative']})", "lat": r["lat"], "lon": r["lon"],
                         "ride_from_prev_min": f"{t:.2f}", "extra_access_min": r["extra_access_min"],
                         "transfer_to": "Westlake" if penalty else "",
                         "transfer_extra_min": WESTLAKE_TRANSFER_EXTRA[dt] if penalty else "",
                         "line_name": "Ballard Link"})
            prev = p
        if name.startswith("diagnostic"):
            stem = "diag_" + ("preferred_no_westlake_penalty" if no_penalty else "_".join(case[:2]))
        else:
            stem = name.split(" (")[0].replace(" ", "_").replace("+", "_")
        fn = HERE / "lines" / (stem + ".csv")
        with open(fn, "w", newline="", encoding="utf-8") as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            wr.writeheader()
            wr.writerows(rows)
        iw = [r["station"] for r in seq].index("Westlake")
        summary.append({"case": name, "file": fn.name,
                        "alternatives": " ".join(case) + (" (no Westlake transfer penalty)" if no_penalty else ""),
                        "stations": len(seq), "sodo_to_ballard_min": round(total, 1),
                        "westlake_to_ballard_min": round(sum(float(x["ride_from_prev_min"]) for x in rows[iw + 1:]), 1)})
        print(summary[-1])
    with open(HERE / "run_times.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(summary[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(summary)


if __name__ == "__main__":
    main()
