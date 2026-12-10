"""Compare the map's commute trips per road with WSDOT and SDOT traffic counts.

Needs numpy, scipy, pyproj and matplotlib. Run from the repository folder, after
assign.py here and the fetch scripts of the two count datasets:

    python library/datasets/wsdot-traffic-counts-puget-sound/fetch.py
    python library/datasets/seattle-arterial-traffic-volumes-2024/fetch.py
    python library/maps/puget-sound-commute-road-volumes/compare_counts.py

Which counts are used:
- WSDOT: mainline count locations (no ramps or other related roadways) counted in
  both directions ("Bothways"). Matched to road segments within MATCH_M_WSDOT metres
  whose OpenStreetMap route number is the same highway.
- SDOT: arterial segments with a counted volume (not "Estimate") and not flagged
  COVID, with a total or unstated direction. Matched at the segment's midpoint to
  road segments within MATCH_M_SDOT metres running the same way (bearing within
  MAX_ANGLE degrees).
On a divided road each direction is a separate one-way OpenStreetMap way, often
split into several pieces, so the nearest one-way segment in each direction of
travel is taken and the two are added. Reversible lanes (I-5 express lanes) count
as two-way segments and are used only where nearer than the main lanes.

Commute trips here are vehicles: each commuter weighted by their home tract's
vehicles per worker (assign.py). Commuters as if all drove are kept for comparison.

Writes, next to this file:
- raw/count_comparison.csv (not committed, because it repeats WSDOT's counts): every
  matched count, with its count, the commute trips and the matched segments;
- count_fit.csv: summary by group and for each interstate (counts matched, correlation,
  median ratio), and SDOT's morning peak-hour counts against the commuters who leave
  home 7:00-7:59 a.m. (AMPK is taken to be the morning peak-hour volume; SDOT doesn't
  define it);
- figure-counts.png: commute trips against counts, on log scales;
- congestion_count_fit.csv (after equilibrium.py): peak-hour volumes with free-flow
  routing and at equilibrium (commuters only, and with background traffic), each against
  the counts. The background comes from these counts (background.py), so the fit with it
  is not an independent test.
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
from scipy.stats import spearmanr

HERE = Path(__file__).parent
RAW = HERE / "raw"
DATA = HERE.parent.parent / "datasets"
WSDOT = DATA / "wsdot-traffic-counts-puget-sound" / "raw" / "wsdot_traffic_counts.csv"
SDOT = DATA / "seattle-arterial-traffic-volumes-2024" / "seattle_arterial_traffic_volumes_2024.csv"
MATCH_M_WSDOT, MATCH_M_SDOT, MAX_ANGLE, STEP_M = 120, 40, 25, 15
INTERSTATES = {5, 82, 90, 182, 205, 405, 705}
US_ROUTES = {2, 12, 97, 101, 195, 395, 730}
to_m = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)


def osm_ref(route):
    n = int(route)
    return f"I {n}" if n in INTERSTATES else f"US {n}" if n in US_ROUTES else f"SR {n}"


def bearing(x, y):
    return math.degrees(math.atan2(x[-1] - x[0], y[-1] - y[0])) % 180


def angle_gap(a, b):
    d = abs(a - b) % 180
    return min(d, 180 - d)


def main():
    with open(RAW / "segments.csv", newline="", encoding="utf-8") as f:
        segs = list(csv.DictReader(f))
    lines = np.load(RAW / "segment_lines.npy", allow_pickle=True)  # our own file from assign.py
    trips = np.array([float(s["vehicles_total"]) for s in segs])  # commute vehicles (see assign.py)
    people = np.array([float(s["trips_total"]) for s in segs])  # commuters, as if all drove
    peak = None  # morning trips by people leaving home 7:00-7:59 a.m., from assign.py
    if (RAW / "morning_by_departure.npy").exists():
        bands = (RAW / "departure_bands.txt").read_text(encoding="utf-8").strip().split("\n")
        by_band = np.load(RAW / "morning_by_departure.npy")
        peak = by_band[bands.index("7:00 a.m. to 7:29 a.m.")] + by_band[bands.index("7:30 a.m. to 7:59 a.m.")]
    refs = [set(r.strip() for r in s["ref"].split(";")) if s["ref"] else set() for s in segs]
    ue = None  # peak-hour volumes from equilibrium.py: free-flow routes and with congestion
    if (RAW / "ue_segments.csv").exists():
        u = list(csv.DictReader(open(RAW / "ue_segments.csv", newline="", encoding="utf-8")))
        ue = (np.array([float(r["peak_aon"]) for r in u]), np.array([float(r["peak_ue"]) for r in u]),
              np.array([float(r.get("peak_background") or 0) for r in u]))

    # Sample every segment every STEP_M metres, so distance to a road is distance to its nearest sample.
    pts, owner, seg_bearing = [], [], np.zeros(len(segs))
    for i, ln in enumerate(lines):
        x, y = to_m.transform(ln[:, 1], ln[:, 0])
        x, y = np.asarray(x, float), np.asarray(y, float)
        seg_bearing[i] = bearing(x, y)
        for k in range(len(x) - 1):
            n = max(1, int(math.hypot(x[k + 1] - x[k], y[k + 1] - y[k]) // STEP_M))
            t = np.arange(n) / n
            pts.append(np.column_stack([x[k] + t * (x[k + 1] - x[k]), y[k] + t * (y[k + 1] - y[k])]))
            owner.append(np.full(n, i))
        pts.append(np.array([[x[-1], y[-1]]]))
        owner.append(np.array([i]))
    pts, owner = np.vstack(pts), np.concatenate(owner)
    tree = cKDTree(pts)

    # Travel heading (0-360) of one-way segments; None for two-way ones.
    heading = [None] * len(segs)
    for i, ln in enumerate(lines):
        ow = segs[i]["oneway"]
        if ow in ("yes", "true", "1", "-1"):
            x, y = to_m.transform(ln[:, 1], ln[:, 0])
            h = math.degrees(math.atan2(x[-1] - x[0], y[-1] - y[0])) % 360
            heading[i] = (h + 180) % 360 if ow == "-1" else h

    def match(x, y, radius, keep):
        """Segments to read at a point: on a divided road, the nearest one-way segment in each direction
        of travel (their trips are added); otherwise the nearest two-way segment."""
        cand = {}
        for k in tree.query_ball_point([x, y], radius):
            i = int(owner[k])
            if keep(i):
                d = math.hypot(pts[k, 0] - x, pts[k, 1] - y)
                if i not in cand or d < cand[i]:
                    cand[i] = d
        if not cand:
            return []
        oneway = sorted((d, i) for i, d in cand.items() if heading[i] is not None)
        twoway = sorted((d, i) for i, d in cand.items() if heading[i] is None)
        if twoway and (not oneway or twoway[0][0] <= oneway[0][0]):
            return [twoway[0][1]]
        first = oneway[0][1]
        other = next((i for _, i in oneway if abs((heading[i] - heading[first] + 180) % 360 - 180) > 90), None)
        return [first] + ([other] if other is not None else [])

    def peak_cols(used):
        if ue is None:
            return {}
        return {"peak_free_flow_routes": round(ue[0][used].sum()), "peak_equilibrium": round(ue[1][used].sum()),
                "peak_equilibrium_with_background": round((ue[1] + ue[2])[used].sum())}

    rows = []
    with open(WSDOT, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["RelatedRouteType"] or r["DirectionOfTravel"] != "Bothways":
                continue
            ref = osm_ref(r["StateRouteNumber"] or r["RouteIdentifier"][:3])
            x, y = to_m.transform(float(r["lon"]), float(r["lat"]))
            used = match(x, y, MATCH_M_WSDOT, lambda i: ref in refs[i])
            t, ways = trips[used].sum(), len(used)
            group = "WSDOT interstate" if ref.startswith("I ") else "WSDOT other state route"
            rows.append({"source": "WSDOT", "group": group, "id": f"{r['RouteIdentifier']} MP {r['AccumulatedRouteMile']}",
                         "road": ref, "count": int(r["AADT"]), "count_kind": "AADT", "segments_matched": ways,
                         "commute_trips": round(t), "commuters_if_all_drove": round(people[used].sum()), "count_am_peak_hour": "",
                         "commute_trips_leaving_7_to_8": round(peak[used].sum()) if peak is not None else "",
                         **peak_cols(used), "segments": ";".join(str(i) for i in used)})
    with open(SDOT, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["DATAQUALIT"] == "Estimate" or r["FLAGS"] == "COVID" or r["DIR_FLOW"] not in ("", "TOTAL"):
                continue
            if not r["wkt"] or not r["AWDT"] or int(r["AWDT"]) <= 0:
                continue
            coords = [tuple(map(float, p.split())) for p in
                      r["wkt"].replace("MULTILINESTRING ((", "").rstrip(")").split("), (")[0].split(", ")]
            x, y = to_m.transform([c[0] for c in coords], [c[1] for c in coords])
            x, y = np.asarray(x, float), np.asarray(y, float)
            cum = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
            half = cum[-1] / 2
            k = min(int(np.searchsorted(cum, half)), len(x) - 1)
            mx, my = (np.interp(half, cum, x), np.interp(half, cum, y))
            b = bearing(x, y)
            used = match(mx, my, MATCH_M_SDOT, lambda i: angle_gap(seg_bearing[i], b) <= MAX_ANGLE)
            t, ways = trips[used].sum(), len(used)
            rows.append({"source": "SDOT", "group": "SDOT arterial", "id": r["FLOWSEGID"], "road": r["STNAME_ORD"],
                         "count": int(r["AWDT"]), "count_kind": "AWDT", "segments_matched": ways,
                         "commute_trips": round(t), "commuters_if_all_drove": round(people[used].sum()), "count_am_peak_hour": int(r["AMPK"] or 0) or "",
                         "commute_trips_leaving_7_to_8": round(peak[used].sum()) if peak is not None else "",
                         **peak_cols(used), "segments": ";".join(str(i) for i in used)})

    with open(RAW / "count_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    summary = []
    groups = ["WSDOT interstate", "WSDOT other state route", "SDOT arterial"]
    interstates = sorted({r["road"] for r in rows if r["group"] == "WSDOT interstate"},
                         key=lambda x: int(x.split()[1]))
    for g in groups + ["All"] + interstates:
        sel = [r for r in rows if g == "All" or r["group"] == g or (g in interstates and r["road"] == g)]
        if len([r for r in sel if r["segments_matched"] > 0]) < 3:
            continue
        m = [r for r in sel if r["segments_matched"] > 0]
        c = np.array([r["count"] for r in m], float)
        t = np.array([r["commute_trips"] for r in m], float)
        pos = t > 0
        summary.append({"group": g, "counts": len(sel), "matched": len(m),
                        "spearman_rank_correlation": f"{spearmanr(c, t).statistic:.3f}",
                        "log_correlation_where_trips_over_0": f"{np.corrcoef(np.log(c[pos]), np.log(t[pos]))[0, 1]:.3f}",
                        "median_trips_to_count_ratio": f"{np.median(t / c):.3f}",
                        "share_with_no_commute_trips": f"{(~pos).mean():.3f}"})
    if peak is not None:  # SDOT's morning peak-hour counts against commuters leaving home 7:00-7:59
        m = [r for r in rows if r["source"] == "SDOT" and r["count_am_peak_hour"] and r["segments_matched"] > 0]
        c = np.array([r["count_am_peak_hour"] for r in m], float)
        t = np.array([r["commute_trips_leaving_7_to_8"] for r in m], float)
        pos = t > 0
        summary.append({"group": "SDOT arterial, morning peak hour vs. leaving home 7:00-7:59",
                        "counts": len([r for r in rows if r["source"] == "SDOT" and r["count_am_peak_hour"]]),
                        "matched": len(m), "spearman_rank_correlation": f"{spearmanr(c, t).statistic:.3f}",
                        "log_correlation_where_trips_over_0": f"{np.corrcoef(np.log(c[pos]), np.log(t[pos]))[0, 1]:.3f}",
                        "median_trips_to_count_ratio": f"{np.median(t / c):.3f}",
                        "share_with_no_commute_trips": f"{(~pos).mean():.3f}"})
    if ue is not None:  # free-flow routing against equilibrium, same peak-hour demand
        cg = []
        tests = [("WSDOT interstate", "count", lambda r: r["group"] == "WSDOT interstate"),
                 ("WSDOT other state route", "count", lambda r: r["group"] == "WSDOT other state route"),
                 ("SDOT arterial, all-day count", "count", lambda r: r["source"] == "SDOT"),
                 ("SDOT arterial, morning peak-hour count", "count_am_peak_hour",
                  lambda r: r["source"] == "SDOT" and r["count_am_peak_hour"])]
        for name, col, keep in tests:
            m = [r for r in rows if keep(r) and r["segments_matched"] > 0]
            c = np.array([r[col] for r in m], float)
            row = {"counts": name, "matched": len(m)}
            for key, label in (("peak_free_flow_routes", "free_flow"), ("peak_equilibrium", "equilibrium"),
                               ("peak_equilibrium_with_background", "equilibrium_with_background")):
                t = np.array([r[key] for r in m], float)
                row[f"rank_correlation_{label}"] = f"{spearmanr(c, t).statistic:.3f}"
                row[f"median_ratio_{label}"] = f"{np.median(t / c):.4f}"
            cg.append(row)
        with open(HERE / "congestion_count_fit.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(cg[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(cg)
        for r in cg:
            print(r)
    with open(HERE / "count_fit.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(summary)
    for s in summary:
        print(s)

    fig, ax = plt.subplots(figsize=(8, 7), dpi=150)
    styles = {"WSDOT interstate": ("#0072B2", "o"), "WSDOT other state route": ("#E69F00", "s"),
              "SDOT arterial": ("#009E73", "^")}
    for g, (color, marker) in styles.items():
        m = [r for r in rows if r["group"] == g and r["segments_matched"] > 0 and r["commute_trips"] > 0]
        ax.scatter([r["count"] for r in m], [r["commute_trips"] for r in m], s=10, alpha=0.5, color=color,
                   marker=marker, label=f"{g} ({len(m)})", linewidths=0)
    lim = (100, 400_000)
    for share, style in ((1, "-"), (0.25, "--")):
        ax.plot(lim, [v * share for v in lim], color="#555555", lw=0.8, ls=style)
    ax.text(130, 130 * 1.5, "commute vehicles = count", fontsize=8, color="#555555")
    ax.text(400, 400 * 0.25 * 1.5, "commute vehicles = a quarter of count", fontsize=8, color="#555555")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(*lim)
    ax.set_ylim(10, 1_000_000)
    ax.set_xlabel("Traffic count, vehicles per day (WSDOT 2025 AADT; SDOT 2024 snapshot AWDT)")
    ax.set_ylabel("Commute vehicle trips per weekday in this map (2024)")
    ax.set_title("Commute trips on the map against traffic counts\n"
                 "King, Pierce and Snohomish counties; locations with any commute trips", loc="left", fontsize=11)
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(True, which="major", color="#e5e5e5")
    fig.text(0.01, 0.005, "Sources: WSDOT Traffic Counts; SDOT 2024 Arterial Traffic Volumes; Census LODES 8; "
             "© OpenStreetMap contributors. Method: compare_counts.py.", fontsize=7, color="#555555")
    fig.savefig(HERE / "figure-counts.png", bbox_inches="tight", facecolor="white")
    print("Wrote raw/count_comparison.csv, count_fit.csv and figure-counts.png")


if __name__ == "__main__":
    main()
