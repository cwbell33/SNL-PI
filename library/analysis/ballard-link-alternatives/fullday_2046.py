"""Run the 2046 Sound Transit network, without Ballard Link and with each Ballard Link case on it, through the full-day model.

Run from the repository folder, after network_2046.py and the full-day model's fullday.py --calibrate (about an hour):

    python library/analysis/ballard-link-alternatives/fullday_2046.py [--workers=3] [--cases=base,ballard] [--land-use=2046]

With --against=base_split the cases are measured against that network instead of "base" (it must be among --cases), and
the three summary tables gain "_vs_base_split". With --land-use=2046 --zoning=<name> the 2046 homes and jobs also carry a zoning scenario (zoning_scenarios.py) and names gain
"_lu46_<name>". With --land-use=2046 every step uses 2046 homes and jobs (PSRC's LUV-it growth added to today's; the full-day model's
landuse.py) instead of today's, "today" means today's network with 2046 homes and jobs, and every output name gains "_lu46".

For each network in network_2046.py's CASES_2046 (lines/network_2046_<case>.csv):
1. The network for each part of the weekday, with skims (transit_assign.py --add-lines ... --more-service
   lines/network_2046_removed.csv; the morning one without --window, like the full-day model's _alld).
2. The full-day model (fullday.py) on those skims, with car ownership responding at the "main", "high" and "low" settings.
   Today's homes, jobs and calibration constants.
3. The main setting's trips of each part of the day routed on that part's network: weekday boardings on each line and at the
   Ballard Link stations.
4. Riders' net hours saved over the weekday (the full-day model's benefits.py): the 2046 base against today's network, and each
   Ballard case against the 2046 base.
Today's network ("today") is run through steps 2 and 3 for comparison. Writes fullday_2046.csv (weekday transit trips and
households, against today and against the 2046 base), fullday_2046_lines.csv (weekday boardings by line), fullday_2046_benefits.csv
(hours saved) and results/fullday_2046_<case>_<setting>.csv. Big files stay in raw/.
"""
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
FD = ROOT / "library" / "analysis" / "puget-sound-full-day-model"
TRANSIT = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes"
sys.path.insert(0, str(FD))
sys.path.insert(0, str(HERE))
import fullday  # noqa: E402
import core  # noqa: E402
from network_2046 import CASES_2046  # noqa: E402

REMOVED = HERE / "lines" / "network_2046_removed.csv"
LEVELS = ["main", "high", "low"]
LU = ""  # "_lu46" with --land-use=2046
AGAINST = "base"  # the network the Ballard cases are measured against (--against=); outputs gain "_vs_<it>" unless it is "base"


def use_land(lu):
    """lu is "" (today's homes and jobs), "_lu46" (PSRC's 2046) or "_lu46_<zoning>" (2046 with a zoning scenario,
    zoning_scenarios.py's raw/zoning_<zoning>.csv)."""
    if lu:
        zoning = lu[len("_lu46_"):] if lu.startswith("_lu46_") else ""
        core.set_land_use("2046" + (f":{HERE / 'raw' / f'zoning_{zoning}.csv'}" if zoning else ""))


def net(case, p=None):
    """The network's options; a case may have its own --more-service file (lines/network_2046_removed_<case>.csv) and, for each
    part of the day, a --speed-up file (lines/speed_<case>_<period>.csv), as the bus rapid transit case does."""
    own = HERE / "lines" / f"network_2046_removed_{case}.csv"
    args = ["--add-lines", HERE / "lines" / f"network_2046_{case}.csv", "--more-service", own if own.exists() else REMOVED]
    speed = HERE / "lines" / f"speed_{case}_{p}.csv"
    return args + (["--speed-up", speed] if p and speed.exists() else [])


def tags(case):
    stem = "_n46" if case == "base" else f"_n46_{case}"
    return {p: (stem if p == "peak" else f"{stem}_tp_{p}") for p in core.PERIODS}


def name(case, level, lu=None):
    lu = LU if lu is None else lu
    return f"n46{lu}_{level}" if case == "base" else f"n46{lu}_{case}_{level}"


def today_name(lu):
    return f"{lu.lstrip('_')}_today" if lu else "base"


def run(cmd):
    r = subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{cmd}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")


def tidy(tag):
    for f in (f"route_totals{tag}.csv", f"demand_summary{tag}.csv", f"pnr_lot_use{tag}.csv", f"new_line_stations{tag}.csv"):
        (TRANSIT / f).unlink(missing_ok=True)


def network(job):
    case, p = job
    tag = tags(case)[p]
    window = [] if p == "peak" else ["--window", fullday.WINDOWS[p]]
    run([TRANSIT / "transit_assign.py"] + net(case, p) + window + ["--skims", "--tag", tag])
    tidy(tag)
    return job


def route(job):
    """Route one part of the day's main-setting trips on its network; return boardings by line and at Ballard Link's stations."""
    case, p, lu = job
    tag = f"_n46{lu}_route_{case}_{p}"
    od = FD / "raw" / (f"od_{today_name(lu)}_{p}.csv" if case == "today" else f"od_{name(case, 'main', lu)}_{p}.csv")
    run([TRANSIT / "transit_assign.py"] + ([] if case == "today" else net(case, p)) + ["--window", fullday.WINDOWS[p], "--demand", od,
                                                                                     "--tag", tag])
    t = pd.read_csv(TRANSIT / f"route_totals{tag}.csv").assign(network=case, period=p)
    s = pd.read_csv(TRANSIT / "raw" / f"stop_boardings{tag}.csv")
    s = s[s.stop_key.str.contains(r"\((?:CID|DT|SIB|IBB)-", regex=True)].assign(network=case, period=p)
    tidy(tag)
    return t, s


def saved(job):
    case, lu, against = job
    use_land(lu)
    import benefits
    b = tags(against)
    if case == against:
        r = benefits.time_savings(b["peak"], b)
        r["against"] = "today"
    else:
        r = benefits.time_savings(tags(case)["peak"], tags(case), base_peak=b["peak"], base_period_tags=b)
        r["against"] = against
    r["network"] = case
    return r


def totals(out):
    tr = out[out.purpose != "households"]
    hh = out[out.purpose == "households"].set_index("group").trips.astype(float)
    return {"weekday_transit_trips": tr.transit_trips.astype(float).sum(),
            "commute_transit_trips": tr[tr.purpose.str.startswith("commute")].transit_trips.astype(float).sum(),
            "households_no_vehicle": hh["none"], "households_one_vehicle": hh["one"]}


def main():
    global LU, AGAINST
    a = sys.argv[1:]
    AGAINST = next((x.split("=", 1)[1] for x in a if x.startswith("--against=")), "base")
    suf = "" if AGAINST == "base" else f"_vs_{AGAINST}"
    if "--land-use=2046" in a:
        zoning = next((x.split("=", 1)[1] for x in a if x.startswith("--zoning=")), "")
        LU = "_lu46" + (f"_{zoning}" if zoning else "")
        use_land(LU)
    workers = next((int(x.split("=")[1]) for x in a if x.startswith("--workers=")), 3)
    cases = next((x.split("=", 1)[1].split(",") for x in a if x.startswith("--cases=")), list(CASES_2046))
    jobs = [(c, p) for c in cases for p in core.PERIODS if not (TRANSIT / "raw" / f"transit_skims{tags(c)[p]}.csv").exists()]
    with ProcessPoolExecutor(workers) as ex:
        list(ex.map(network, jobs))
    print("networks built", flush=True)

    rows = [dict(network="today", ownership_setting="", **totals(fullday.run(today_name(LU))))]
    if LU:  # keep the full-day model's own folder to today's land use
        (FD / f"fullday_{today_name(LU)}.csv").replace(HERE / "results" / f"fullday_2046{LU}_today.csv")
    for case in cases:
        for level in LEVELS:
            out = fullday.run(name(case, level), peak_tag=tags(case)["peak"], period_tags=tags(case), level=level,
                              write_od=(level == "main"))
            (FD / f"fullday_{name(case, level)}.csv").replace(HERE / "results" / f"fullday_2046{LU}_{case}_{level}.csv")
            rows.append(dict(network=case, ownership_setting=level, **totals(out)))
    df = pd.DataFrame(rows)
    for c in ("weekday_transit_trips", "commute_transit_trips", "households_no_vehicle"):
        df[f"{c}_vs_today"] = df[c] - df[c].iloc[0]
        base = df[df.network == AGAINST].set_index("ownership_setting")[c] if AGAINST in cases else None
        df[f"{c}_vs_2046_base"] = [(v - base[s]) if base is not None and n not in ("today",) and s in base else None
                                   for n, s, v in zip(df.network, df.ownership_setting, df[c])]
    df.round(0).to_csv(HERE / f"fullday_2046{LU}{suf}.csv", index=False, lineterminator="\n")
    print(df.round(0).to_string(index=False), flush=True)

    with ProcessPoolExecutor(workers) as ex:
        parts = list(ex.map(route, [(c, p, LU) for c in ["today"] + cases for p in core.PERIODS]))
        hours = list(ex.map(saved, [(c, LU, AGAINST) for c in cases]))
    r = pd.concat([t for t, _ in parts])
    lines = (r.groupby(["network", "agency_feed", "route", "route_type"]).morning_boardings.sum().unstack("network").fillna(0)
             .reset_index())
    lines = lines[["agency_feed", "route", "route_type", "today"] + cases].sort_values(cases[0], ascending=False)
    lines.round(0).to_csv(HERE / f"fullday_2046{LU}{suf}_lines.csv", index=False, lineterminator="\n")
    print(lines[lines.agency_feed == "sound_transit"].round(0).to_string(index=False))
    st = pd.concat([s for _, s in parts])
    ble = st.groupby("network").boardings.sum() if len(st) else pd.Series(dtype=float)
    h = pd.DataFrame(hours)
    h["ballard_station_weekday_boardings"] = h.network.map(ble).fillna(0).round(0)
    m = df[df.ownership_setting == "main"].set_index("network")
    h["net_new_weekday_transit_trips"] = [m.loc[n, "weekday_transit_trips_vs_today"] if n == AGAINST
                                          else m.loc[n, "weekday_transit_trips_vs_2046_base"] for n in h.network]
    cols = ["network", "against", "net_new_weekday_transit_trips", "net_hours", "commute_net_hours", "other_trip_net_hours",
            "commute_hours_gained", "commute_hours_lost", "other_trip_hours_gained", "other_trip_hours_lost",
            "ballard_station_weekday_boardings"]
    h[cols].round(0).to_csv(HERE / f"fullday_2046{LU}{suf}_benefits.csv", index=False, lineterminator="\n")
    print(h[cols].round(0).to_string(index=False))


if __name__ == "__main__":
    main()
