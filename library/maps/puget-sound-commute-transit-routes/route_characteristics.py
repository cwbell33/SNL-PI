"""Describe every transit route in the morning peak: frequency, scheduled speed, mode,
reliability where the agency reports it, and modelled crowding.

Needs numpy and pandas. Run from the repository folder, after transit_assign.py here
(for raw/ride_loads.csv) and the Metro ridership dataset's fetch.py:

    python library/maps/puget-sound-commute-transit-routes/route_characteristics.py

For each route, from the agencies' timetables (the same 6:45-8:45 a.m. route patterns
transit_assign.py builds, for Wednesday 13 January 2027):
- peak_trips_per_hour: trips per hour in the busier direction (first-stop departures in
  the two-hour window, halved); peak_headway_min = 60 / that;
- scheduled_speed_kmh: trip-weighted average over the route's patterns of straight-line
  distance between consecutive stops divided by scheduled running time (so it understates
  speed on winding routes);
- mode, is_rail (light rail, streetcar, monorail, commuter rail), is_bus, is_brt (RapidRide,
  Swift, and other lines branded as bus rapid transit in the route name), is_ferry.
From King County Metro's 2025 System Evaluation (Metro routes only): weekday percent of
trips late (headway adherence for RapidRide) and trip delivery.
From the transit model: morning commute boardings, commuters per trip at the route's
busiest point (on its own, before sharing with other lines), and the share of its passenger-km
on stretches between stops where all commuters exceed the combined capacity of every trip
serving that stretch (trips in the window times CAPACITY_PER_TRIP for each trip's mode). Those capacities are our assumptions, and the model
counts only morning commuters between tracts, so modelled crowding is a floor.

Crowding is also computed with riders beyond commuters between tracts added to Metro routes:
Metro's average weekday rides less the modelled commute rides, times the share of such trips
in the morning window from NHTS 2022 (see factor in main()).

Writes route_characteristics.csv next to this file, and raw/crowded_stretches.csv (the
stretches over capacity once Metro loads are scaled to its ridership, for transit_assign.py
--skims).
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

import transit_assign as ta  # same folder

HERE = Path(__file__).parent
METRO = HERE.parent.parent / "datasets" / "king-county-metro-route-ridership"
MIN_BOARDINGS_TO_SCALE = 50
NHTS = HERE.parent.parent / "datasets" / "nhts-2022-transit-time-of-day" / "transit_window_share.csv"
# Assumed passengers per vehicle trip before a trip counts as crowded (seated plus comfortable standing).
CAPACITY_PER_TRIP = {"bus": 60, "brt": 90, "streetcar": 120, "light rail": 600, "monorail": 250,
                     "commuter rail": 900, "ferry": 1000}
MODE = {0: "light rail", 1: "light rail", 2: "commuter rail", 3: "bus", 4: "ferry", 5: "streetcar", 12: "monorail"}
WINDOW_H = (ta.WINDOW[1] - ta.WINDOW[0]) / 60


def km(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


def mode_of(info):
    name = info["route"]
    m = MODE.get(info["type"], "bus")
    if m == "light rail" and ("Streetcar" in name or "streetcar" in name):
        m = "streetcar"
    if m == "bus" and (name.endswith(" Line") and info["agency"] == "king_county_metro" or name.startswith("Swift")
                       or "Stride" in name):
        m = "brt"
    return m


def main():
    stops, routes, patterns, _, _ = ta.load_feeds()
    patterns = [p for p in patterns if all(s in stops for s in p["stops"])]
    loads = defaultdict(dict)  # (route, direction, stop sequence) -> {position: riders}
    with open(HERE / "raw" / "ride_loads.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            loads[(r["route_key"], r["direction"])].setdefault(int(r["position"]), []).append(
                (r["from_stop"], r["to_stop"], float(r["riders"]), float(r["km"])))
    boardings = {(r["agency_feed"], r["route"]): float(r["morning_boardings"])
                 for r in csv.DictReader(open(HERE / "route_totals.csv", encoding="utf-8"))}
    rel = {r["route"]: r for r in csv.DictReader(open(METRO / "metro_route_reliability.csv", encoding="utf-8"))}
    rides = {r["route"]: r["rides_fall_2024"] for r in csv.DictReader(open(METRO / "metro_route_ridership.csv",
                                                                         encoding="utf-8"))}
    by_route = defaultdict(list)
    for p in patterns:
        by_route[p["route"]].append(p)
    # Riders beyond commuters, from Metro's counts: a Metro route's other riders over a weekday are
    # its average weekday rides less twice its modelled morning commute boardings (a commute is two
    # rides); the share of them riding in the morning window comes from NHTS 2022 (weekday public
    # transit trips other than home-based work starting 6:45-8:44). The route's modelled loads are
    # scaled up by those riders, spread along it like its commuters. Routes with fewer than
    # MIN_BOARDINGS_TO_SCALE modelled boardings, and other agencies' routes, keep commuters only.
    other_share = next(float(r["weighted_share"]) for r in csv.DictReader(open(NHTS, encoding="utf-8"))
                       if r["purpose"] == "other")
    factor = {}
    for key in by_route:
        info = routes.get(key, {})
        b = boardings.get((info.get("agency"), info.get("route")), 0)
        r = rides.get(info.get("route")) if info.get("agency") == "king_county_metro" else None
        if r and b >= MIN_BOARDINGS_TO_SCALE:
            factor[key] = 1 + other_share * max(float(r) - 2 * b, 0.0) / b
    # Crowding by stretch: all commuters on a pair of stops (every route and pattern serving it) against
    # the combined capacity of all trips serving it, so lines sharing a corridor share its riders.
    stretch_riders, stretch_cap = defaultdict(float), defaultdict(float)
    stretch_all = defaultdict(float)  # with riders beyond commuters on Metro routes
    for p in patterns:
        info = routes.get(p["route"], {"agency": "", "route": p["route"], "type": 3})
        n = (ta.WINDOW[1] - ta.WINDOW[0]) / p["headway"]
        for a, b in zip(p["stops"], p["stops"][1:]):
            stretch_cap[(a, b)] += n * CAPACITY_PER_TRIP[mode_of(info)]
    for (key, direction), positions in loads.items():
        for rows in positions.values():
            for a, b, riders, dist in rows:
                stretch_riders[(a, b)] += riders
                stretch_all[(a, b)] += riders * factor.get(key, 1.0)
    with open(HERE / "raw" / "crowded_stretches.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["from_stop", "to_stop", "riders_with_other_metro_riders", "commuters", "capacity"])
        for k, v in stretch_all.items():
            if v > stretch_cap[k]:
                w.writerow([k[0], k[1], round(v, 1), round(stretch_riders[k], 1), round(stretch_cap[k])])
    out = []
    for key, pats in by_route.items():
        info = routes.get(key, {"agency": key.split(":")[0], "route": key, "type": 3})
        mode = mode_of(info)
        trips_dir = defaultdict(float)
        speeds, weights = [], []
        for p in pats:
            n = (ta.WINDOW[1] - ta.WINDOW[0]) / p["headway"]
            trips_dir[p["dir"]] += n
            dist = sum(km(stops[a], stops[b]) for a, b in zip(p["stops"], p["stops"][1:]))
            run_h = float(np.sum(p["ride"])) / 60
            if run_h > 0:
                speeds.append(dist / run_h)
                weights.append(n)
        tph = max(trips_dir.values()) / WINDOW_H
        # Modelled crowding: commuters per trip on each stretch, against the assumed capacity.
        cap = CAPACITY_PER_TRIP[mode]
        max_per_trip, pkm, pkm_over, pkm_over_all = 0.0, 0.0, 0.0, 0.0
        for p in pats:
            n = (ta.WINDOW[1] - ta.WINDOW[0]) / p["headway"]
            for pos, rows in loads.get((key, p["dir"]), {}).items():
                for a, b, riders, dist in rows:
                    if pos < len(p["stops"]) - 1 and p["stops"][pos] == a and p["stops"][pos + 1] == b:
                        per_trip = riders / n
                        max_per_trip = max(max_per_trip, per_trip)
                        pkm += riders * dist
                        if stretch_riders[(a, b)] > stretch_cap[(a, b)]:
                            pkm_over += riders * dist
                        if stretch_all[(a, b)] > stretch_cap[(a, b)]:
                            pkm_over_all += riders * dist
        name = info["route"]
        m = rel.get(name, {}) if info["agency"] == "king_county_metro" else {}
        out.append({
            "agency_feed": info["agency"], "route": name, "mode": mode,
            "is_rail": int(mode in ("light rail", "streetcar", "monorail", "commuter rail")),
            "is_bus": int(mode in ("bus", "brt")), "is_brt": int(mode == "brt"), "is_ferry": int(mode == "ferry"),
            "patterns": len(pats), "peak_trips_per_hour": round(tph, 1), "peak_headway_min": round(60 / tph, 1),
            "scheduled_speed_kmh": round(float(np.average(speeds, weights=weights)), 1) if speeds else "",
            "metro_weekday_pct_late": m.get("weekday_pct_late", ""), "metro_late_measure": m.get("late_measure", ""),
            "metro_trip_delivery_pct": m.get("trip_delivery_pct", ""),
            "metro_avg_weekday_rides_fall_2024": rides.get(name, "") if info["agency"] == "king_county_metro" else "",
            "model_morning_boardings": round(boardings.get((info["agency"], name), 0)),
            "model_commuters_per_trip_at_busiest_point": round(max_per_trip, 1),
            "assumed_capacity_per_trip": cap,
            "model_share_of_passenger_km_over_capacity": f"{pkm_over / pkm:.3f}" if pkm else "",
            "metro_scale_factor": f"{factor[key]:.2f}" if key in factor else "",
            "share_of_passenger_km_over_capacity_with_other_metro_riders":
                f"{pkm_over_all / pkm:.3f}" if pkm else ""})
    out.sort(key=lambda r: -r["model_morning_boardings"])
    with open(HERE / "route_characteristics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"Wrote route_characteristics.csv ({len(out)} routes)")


if __name__ == "__main__":
    main()
