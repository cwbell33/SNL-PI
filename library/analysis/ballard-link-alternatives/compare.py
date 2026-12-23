"""Set each Ballard Link case's commuters and time saved against its cost, and the station pattern against Sound Transit's forecasts.

Run from the repository folder, after run_cases.py:

    python library/analysis/ballard-link-alternatives/compare.py

Cost of a case: the sum of its four segments' capital cost ranges (Draft EIS Table 2-4, 2024 dollars). The EIS warns that the
ranges partly reflect which alternatives connect in the next segment, so they are not meant to be added; the sum for the
preferred alternative ($19.0 to 21.5 billion) is close to the EIS's own end-to-end figure ($19.1 to 21.5 billion, Table 2-5).
Midpoints are used for the differences. Diagnostic cases have no cost.

Benefits (from run_cases.py): new transit commuters between tracts, and commuters' net hours saved per weekday morning (time
gained minus time lost, in minutes of riding at each trip's length). Both are for morning commutes between census tracts
with today's homes, jobs and buses, so they are a small part of what the line would carry in 2046; they are for comparing
cases, not for a benefit-cost ratio.

Writes comparison.csv (one row per case, with differences from the preferred alternative) and stations_vs_sound_transit.csv
(each new station's morning commuters boarding plus leaving, preferred alternative, against Sound Transit's 2046 daily boardings).
"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
EIS = HERE.parents[1] / "datasets" / "sound-transit-ballard-link-draft-eis"


def read(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(p, rows):
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def main():
    alts = {r["alternative"]: r for r in read(EIS / "alternatives.csv")}
    cases = read(HERE / "cases.csv")
    pref = next(c for c in cases if c["case"] == "preferred")
    out = []
    for c in cases:
        codes = c["alternatives"].split(" (")[0].split()
        diag = c["case"].startswith("diagnostic")
        lo = sum(float(alts[a]["cost_low_billion_2024"]) for a in codes)
        hi = sum(float(alts[a]["cost_high_billion_2024"]) for a in codes)
        mid = (lo + hi) / 2
        plo = sum(float(alts[a]["cost_low_billion_2024"]) for a in pref["alternatives"].split())
        phi = sum(float(alts[a]["cost_high_billion_2024"]) for a in pref["alternatives"].split())
        n, h = float(c["new_transit_commuters"]), float(c["net_commuter_hours_saved_per_weekday"])
        n0, h0 = float(pref["new_transit_commuters"]), float(pref["net_commuter_hours_saved_per_weekday"])
        out.append({"case": c["case"], "alternatives": c["alternatives"],
                    "cost_billion_2024": "" if diag else f"{lo:.1f} to {hi:.1f}",
                    "cost_vs_preferred_billion": "" if diag else round(mid - (plo + phi) / 2, 2),
                    "new_transit_commuters": int(n), "vs_preferred": int(n - n0),
                    "net_commuter_hours_saved_per_weekday": round(h), "hours_vs_preferred": round(h - h0),
                    "hours_vs_preferred_pct": round(100 * (h - h0) / h0, 1),
                    "hours_lost_per_weekday": round(float(c["hours_lost_per_weekday"])),
                    "peak_hour_car_trips_change": c["peak_hour_car_trips_change"],
                    "sodo_to_ballard_min": c["sodo_to_ballard_min"]})
        print(out[-1])
    write(HERE / "comparison.csv", out)

    # station pattern: preferred alternative against Sound Transit's 2046 daily boardings (Appendix N.1, Tables 3-12 to 3-15)
    st = {(r["table"], r["station"], r["case"]): r["daily_boardings_2046"] for r in read(EIS / "st_station_boardings_2046.csv")
          if r["access_mode"] == "Total"}
    ours = {}
    for r in read(HERE / "results" / "stations_preferred.csv"):
        if r["new_station"] == "True":
            ours[r["station"].split(" (")[0]] = float(r["morning_boardings"]) + float(r["morning_alightings"])
    pairs = [("International District/Chinatown", ("3-12", "International District/Chinatown (proposed)", "CID-3")),
             ("Midtown", ("3-13", "Midtown", "DT-3a")), ("Westlake", ("3-13", "Westlake (proposed)", "DT-3a")),
             ("Denny", ("3-13", "Denny", "DT-3a")), ("South Lake Union", ("3-13", "South Lake Union", "DT-3a")),
             ("Seattle Center", ("3-13", "Seattle Center", "DT-3a")), ("Smith Cove", ("3-14", "Segment, all stations", "SIB-1")),
             ("Interbay", ("3-15", "Interbay", "IBB-2b")), ("Ballard", ("3-15", "Ballard", "IBB-2b"))]
    rows = [{"station": s, "model_morning_commuters_on_and_off": round(ours[s]), "sound_transit_daily_boardings_2046": int(st[k]),
             "ratio": round(ours[s] / int(st[k]), 3)} for s, k in pairs]
    a = np.array([r["model_morning_commuters_on_and_off"] for r in rows], float)
    b = np.array([r["sound_transit_daily_boardings_2046"] for r in rows], float)
    rows.append({"station": "all nine (rank correlation; total ratio)", "model_morning_commuters_on_and_off": round(a.sum()),
                 "sound_transit_daily_boardings_2046": int(b.sum()), "ratio": f"{spearman(a, b):.2f}; {a.sum() / b.sum():.3f}"})
    write(HERE / "stations_vs_sound_transit.csv", rows)
    for r in rows:
        print(r)

    # Do the alternatives differ in the same direction? Each segment's new stations, ours (morning commuters on and off) against
    # Sound Transit's daily boardings at the project stations of that segment, for the cases that change that segment.
    seg_st = {"CID/SODO": ("3-12", "International District/Chinatown (proposed)"), "DT": ("3-13", "Segment, project stations"),
              "SIB": ("3-14", "Segment, all stations"), "IBB": ("3-15", "Segment, all stations")}
    names = {"CID/SODO": {"International District/Chinatown"}, "DT": {"Midtown", "Westlake", "Denny", "South Lake Union", "Seattle Center"},
             "SIB": {"Smith Cove"}, "IBB": {"Interbay", "Ballard"}}
    st_case = {(t, s, c): v for (t, s, c), v in st.items()}
    seg_rows = []
    for c in cases:
        if c["case"].startswith("diagnostic"):
            continue
        codes = c["alternatives"].split()
        stem = next(r["file"][:-4] for r in read(HERE / "run_times.csv") if r["case"] == c["case"])
        on_off = {}
        for r in read(HERE / "results" / f"stations_{stem}.csv"):
            if r["new_station"] == "True":
                on_off[r["station"].split(" (")[0]] = float(r["morning_boardings"]) + float(r["morning_alightings"])
        for seg, (t, s) in seg_st.items():
            a = next(x for x in codes if alts[x]["segment"] == seg)
            col = next((k[2] for k in st_case if k[0] == t and k[1] == s and a in k[2].replace(" and ", " ").split()
                        and "phased" not in k[2]), None)
            seg_rows.append({"case": c["case"], "segment": seg, "alternative": a,
                             "model_morning_commuters_on_and_off": round(sum(v for k, v in on_off.items() if k in names[seg])),
                             "sound_transit_daily_boardings_2046": st_case.get((t, s, col), "")})
    write(HERE / "segments_vs_sound_transit.csv", seg_rows)


if __name__ == "__main__":
    main()
