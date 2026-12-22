"""Run the toll cases (after network.py, commuters.py and calibrate.py).

    python library/analysis/i5-i90-toll-diversion/run.py today            # match today's traffic first
    python library/analysis/i5-i90-toll-diversion/run.py <case> ...        # then any of the cases in CASES, or "all"
    python library/analysis/i5-i90-toll-diversion/run.py report            # tables from the saved cases

A case takes two to four minutes with 14 threads, and is saved in raw/case_<name>.pickle. "report" writes results.csv,
roads.csv, streets.csv, by_slot.csv, by_income.csv and today_fit.csv.
"""
import csv
import pickle
import sys
from collections import defaultdict

import numpy as np

import diversion as dv

SIGMA, LAM, WEIGHT = 0.8, 0.5, 0.45  # from calibrate.py
POINTS = 1  # home points per tract; "two_" before a case name runs it with two
SHARES = (0.25, 0.5, 0.75, 1.0, 1.5)
ALL = ["today", "nochange", "toll100", "toll50", "toll25", "toll75", "toll150", "flat", "with405", "quit_less", "quit_more", "today_fullweight", "nochange_fullweight", "toll100_fullweight",
       "today_sharp", "nochange_sharp", "toll100_sharp", "two_today", "two_nochange", "two_toll100"]


def settings(name):
    """What a case changes from the main one."""
    each = lambda f: (lambda t: {n: v * f for n, v in t.items()})
    flat = lambda f: (lambda t: {n: np.full(dv.T, (v * dv.SLOT_HOURS).sum() / dv.SLOT_HOURS.sum() * f) for n, v in t.items()})

    def with405(f):
        def tolls(t):
            mean = (t[dv.TOLLED[0]] + t[dv.TOLLED[1]]) / 2
            return {**{n: v * f for n, v in t.items()}, "I-405 Lynnwood to Bellevue": mean * f, "I-405 Tukwila to Bellevue": mean * f}
        return tolls

    main = {"tolls": each(1.0), "lam": LAM, "weight": WEIGHT, "power": 4.0, "today": "today", "zero": "nochange", "points": POINTS}
    if name.startswith("two_"):
        return {**settings(name[4:]), "points": 2, "today": "two_today", "zero": "two_nochange"}
    if name.endswith("_sharp"):
        return {**settings(name[:-6]), "power": 8.0, "today": "today_sharp", "zero": "nochange_sharp"}
    if name.endswith("_fullweight"):  # tolls count at their full worth in minutes
        return {**settings(name[:-11]), "weight": 1.0, "today": "today_fullweight", "zero": "nochange_fullweight"}
    change = {"today": {"tolls": None}, "nochange": {"tolls": each(0.0)}, "flat": {"tolls": flat(1.0)}, "with405": {"tolls": with405(1.0)},
              "quit_less": {"lam": LAM / 4}, "quit_more": {"lam": LAM * 2}, **{f"toll{round(100 * f)}": {"tolls": each(f)} for f in SHARES}}
    return {**main, **change[name]}


def save(name, r):
    with open(dv.RAW / f"case_{name}.pickle", "wb") as f:
        pickle.dump(r, f)


def load(name):
    with open(dv.RAW / f"case_{name}.pickle", "rb") as f:  # our own file, written above
        return pickle.load(f)


def main(names):
    net = dv.Network()
    today = dv.link_toll(net)
    if names == ["all"]:
        names = ALL
    s, points = None, None
    for name in names:
        c = settings(name)
        if c["points"] != points:
            if s:
                s.close()
            s, points = dv.Solver(net, SIGMA, points=c["points"]), c["points"]
        print(name, flush=True)
        if c["tolls"] is None:
            fit = (dv.wsdot_peaks(net), {n: x[4] for n, x in dv.COUNTS.items()})
            r = {"flow": None, "roads": dv.Roads(net, c["power"])}
            if name != "today" and (dv.RAW / "case_today.pickle").exists():
                r = load("today")
                r["roads"].power = dv.Roads(net, c["power"]).power
            r = s.solve(r["roads"], today, "fixed", flow=r["flow"], fit=fit, rounds=30, weight=c["weight"])
            r = s.solve(r["roads"], today, "fixed", flow=r["flow"], rounds=12, weight=c["weight"])  # settle with the fit held still
            r["toll"] = today
        else:
            b = load(c["today"])
            base = s.save_base(b, today, c["today"], c["weight"])
            toll = today + dv.link_toll(net, today520=False, extra=c["tolls"](dv.corridor_tolls())) - dv.link_toll(net, today520=False)
            r = s.solve(b["roads"], toll, "elastic", flow=b["flow"], lam=c["lam"], base=base, rounds=20, weight=c["weight"])
            r["toll"] = toll
        save(name, r)
    s.close()


if __name__ == "__main__":
    if sys.argv[1:] == ["report"]:
        import report
        report.main()
    else:
        main(sys.argv[1:])
