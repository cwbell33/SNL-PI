"""Replay the start of tolling on SR 520 (December 2011) to set how drivers respond to a toll on every lane.

    python library/analysis/i5-i90-toll-diversion/calibrate.py            # every setting in SETTINGS, about 25 minutes
    python library/analysis/i5-i90-toll-diversion/calibrate.py 0.8:0.4:0.8 ...        # sigma:weight:lam

Three things in diversion.py have no published value: how much drivers' opinions of roads differ (sigma), how strongly a dollar of
toll counts against its worth in minutes (weight), and how readily they stop driving (lam). This first makes the model match
the lake crossings before tolling (WSDOT's 5 to 10 a.m. volumes and rush-hour minutes on SR 520 and I-90, with other roads at
recent counts), then puts the 2012 toll on SR 520 (in 2024 dollars) and compares the change in traffic with WSDOT's
(../../datasets/sr-520-tolling-before-after). One home point per tract. Writes calibration.csv.
"""
import csv
import pickle
import sys

import numpy as np

import diversion as dv

SETTINGS = ["0.8:0.45:0.5", "0.8:0.45:0.125", "0.8:0.45:1", "0.8:1:0.5", "0.4:0.45:0.5"]
VOLUMES = dv.LIB / "datasets" / "sr-520-tolling-before-after" / "quarter_hour_volumes.csv"
# Before tolling: worst half hour of the morning, and 5 to 10 a.m. vehicles both ways (I-90: twice the westbound chart)
BEFORE_MINUTES = {"SR 520 Redmond to Seattle": 22.2, "SR 520 Seattle to Redmond": 27.3, "I-90 Issaquah to Seattle": 24.7}
BEFORE_COUNTS = {"SR 520 bridge": 26228, "I-90 bridge": 2 * 19658}


def measured():
    """WSDOT's change, 5 to 10 a.m., in percent and by slot: March 2012 against late 2011."""
    v = {}
    with open(VOLUMES, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = int(r["time"][:2]) * 60 + int(r["time"][3:])
            if r["after_period"] == "March 2012" and 300 <= m < 600:
                k = np.searchsorted(dv.SLOT_START, m, side="right") - 1
                v.setdefault((r["road"], r["direction"]), np.zeros((2, dv.T)))[:, k] += float(r["before_vehicles_per_hour"]) / 4, float(r["after_vehicles_per_hour"]) / 4
    return v


def row(name, sigma, weight, lam, before, after, more):
    r = {"case": name, "sigma": sigma, "weight": weight, "lam": lam}
    for road, line, ways in (("SR 520", "SR 520 bridge", ("Eastbound", "Westbound")), ("I-90", "I-90 bridge", ("Eastbound", "Westbound")), ("SR 522", "SR 522 at Kenmore", ("Eastbound", "Westbound"))):
        for w in ways:
            a, b = before.get((road, w)), after.get((road, w))
            r[f"{road} {w.lower()}, change_pct"] = "" if a is None else round(100 * (b.sum() / a.sum() - 1), 1)
            r[f"{road} {w.lower()}, change_pct by half hour or hour"] = "" if a is None else " ".join(f"{100 * (y / x - 1):.0f}" for x, y in zip(a, b))
    lost, won = before["SR 520", "Westbound"].sum() - after["SR 520", "Westbound"].sum(), after["I-90", "Westbound"].sum() - before["I-90", "Westbound"].sum()
    r["I-90 westbound gain as pct of SR 520 westbound loss"] = round(100 * won / lost)
    return {**r, **more}


def main():
    net = dv.Network()
    off, first = dv.link_toll(net, today520=False), dv.link_toll(net, today520=2012)
    fit = ({**dv.wsdot_peaks(net), **BEFORE_MINUTES}, {**{n: c[4] for n, c in dv.COUNTS.items()}, **BEFORE_COUNTS})
    v = measured()
    blank = {"gave_up_driving": "", "moved_to_transit": ""}
    rows = [row("WSDOT, March 2012 against late 2011", "", "", "", {k: x[0] for k, x in v.items()}, {k: x[1] for k, x in v.items()}, blank)]
    lines = {"SR 520": "SR 520 bridge", "I-90": "I-90 bridge", "SR 522": "SR 522 at Kenmore"}
    crossing = lambda x: {(road, w): t for road, line in lines.items() for w, t in zip(("Eastbound", "Westbound"), dv.across(net, x["traffic"], *dv.COUNTS[line][:3]))}
    s, last = None, None
    for setting in sys.argv[1:] or SETTINGS:
        sigma, weight, lam = map(float, setting.split(":"))
        if sigma != last:
            if s:
                s.close()
            s, last = dv.Solver(net, sigma, points=1, tag="_cal"), sigma
            saved = dv.RAW / f"fit_{sigma}.pickle"
            if not saved.exists():
                roads = dv.Roads(net)
                roads.cap[net.zone["SR 520 Redmond to Seattle"] | net.zone["SR 520 Seattle to Redmond"]] = 2 * 1900  # two lanes each way then
                r = s.solve(roads, off, "fixed", fit=fit, rounds=30, quiet=True)
                r = s.solve(r["roads"], off, "fixed", flow=r["flow"], rounds=10, quiet=True)
                with open(saved, "wb") as f:
                    pickle.dump(r, f)
            with open(saved, "rb") as f:  # our own file, written above
                free = pickle.load(f)
        base = s.save_base(free, off, "cal", weight)
        run = lambda toll: s.solve(free["roads"], toll, "elastic", flow=free["flow"], lam=lam, base=base, rounds=12, quiet=True, weight=weight)
        zero, new = run(off), run(first)  # the same run without a toll, so leftover movement isn't counted
        d = {k: round(float(new["stats"][k] - zero["stats"][k])) for k in ("other_change", "transit_change")}
        rows.append(row("Model", sigma, weight, lam, crossing(zero), crossing(new), {"gave_up_driving": d["other_change"], "moved_to_transit": d["transit_change"]}))
        print(rows[-1], flush=True)
    s.close()
    with open(dv.HERE / "calibration.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
