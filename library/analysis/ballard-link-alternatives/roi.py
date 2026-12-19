"""Social return on each Ballard Link case: the long-run benefits to travellers against capital and operating costs, as a net present value.

Run from the repository folder, after fullday_benefits.py and the full-day model's induced.py:

    python library/analysis/ballard-link-alternatives/roi.py

Benefits, per weekday at today's demand, from the full-day model:
1. Transit riders' time saved (fullday_benefits.csv): faster rides, fewer or easier transfers, shorter walks and waits, for
   every commute and other trip, net of time lost, with people who switch from car counted at half their gain (log-sum).
2. Drivers' time saved on less crowded roads: each car trip taken off the road in a part of the day (the change in transit
   trips, since the model holds the number of trips fixed) saves the other vehicles that part of the day's marginal external
   delay (the road model's, as in the non-commute model's noncommute_externality.csv: model, low and high cases).
3. Trips that did not happen before by any mode, valued at their travel time times the value of time (as the analysis was
   asked to do; the usual convention, the rule of half, would count half of the user benefit instead). The survey shows no
   more trips where transit access is better (induced.py: -0.010 per unit of access, 95% interval -0.034 to +0.013), so the
   main case has none; the high case uses the top of the interval, applied to each tract's residents (population x 3.82
   weekday trips, 2023 survey), each trip worth the survey's average weekday transit trip, 66 minutes.
Hours are valued at $27.68 (USDOT personal travel scaled to Seattle incomes), constant in real terms.

Costs (2024 dollars): capital, the sum of the four segments' ranges (Draft EIS Table 2-4; midpoint, with the low and high ends
as cases), spread evenly over 2032 to 2041 (construction from 2032, opening 2042; Draft EIS fact sheet); operating and
maintenance, $120 to 130 million a year from 2042 (Draft EIS p. 2-53; $125 million used, the same for every case because the
EIS gives no figure by alternative). Not included: light rail vehicles (the EIS capital costs leave them out), bus service
saved or added, construction disruption, and anything after the analysis period (no residual value).

Discounting: to 2026, at a 7% real rate (main; reported as USDOT's current rate, under OMB Circular A-94, by secondary sources we
read: not yet checked in USDOT's guidance itself) and 3.1% (a sensitivity: Minnesota DOT's rate). Analysis period: 30 years of
operation (2042 to 2071), and 60 as a sensitivity.

Cases of the demand, each changed one at a time from the main case and then all together ("favourable"):
- year: 250 weekdays (main: weekends are not modelled) or 308 weekday-equivalents (King County Metro's 84.1 million bus trips
  in 2024, NTD, over 273,374 rides on an average fall 2024 weekday on the 122 routes in Metro's table: rough, as that table
  is not the whole system);
- demand: today's homes and jobs held flat (main), or scaled up by Sound Transit's 2046 forecast against ours at the new
  stations (3.5 times, fullday_stations_vs_sound_transit.csv) from opening.
break_even_hours_per_weekday is the net hours a weekday (at today's demand scale) that would make the NPV zero in that setting.
Writes roi.csv (every case and setting) and roi_main.csv (the main setting, with differences from the preferred alternative).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
FD = ROOT / "library" / "analysis" / "puget-sound-full-day-model"
NC = ROOT / "library" / "analysis" / "puget-sound-noncommute-mode-choice"
POP = ROOT / "library" / "datasets" / "puget-sound-tract-population" / "tract_population.csv"
sys.path.insert(0, str(FD))

VALUE = 27.68
BASE_YEAR, BUILD, OPEN = 2026, (2032, 2041), 2042
OM = {"low": 120e6, "main": 125e6, "high": 130e6}
YEAR_DAYS = {"main": 250, "with weekends": 84_304_835 / 273_374}  # NTD 2024 MB DO + MB PT + TB unlinked trips / Metro weekday rides
RATES = {"main": 0.07, "low rate": 0.031}
HORIZON = {"main": 30, "long": 60}
CASES = {"preferred": "preferred", "DT-4": "DT-4 (lowest cost)", "SIB-2_IBB-3": "SIB-2+IBB-3", "CID-2a_DT-3b": "CID-2a+DT-3b",
         "CID-2b_DT-3b": "CID-2b+DT-3b", "highest_cost": "highest cost"}


def drivers_hours(case):
    """Drivers' hours saved per weekday: the drop in car trips (rise in transit trips) in each part of the day times its delay."""
    base = pd.read_csv(FD / "fullday_base.csv")
    sc = pd.read_csv(HERE / "results" / f"fullday_{case}_main.csv")
    tr = lambda d: d[d.purpose != "households"].groupby("period").transit_trips.sum()
    dtr = (tr(sc) - tr(base)).fillna(0.0)
    ext = pd.read_csv(NC / "noncommute_externality.csv").set_index("period")
    return {k: float((dtr * ext[col].reindex(dtr.index).fillna(0.0)).sum() / 60)
            for k, col in (("model", "delay_saved_min_per_new_transit_trip"), ("low", "delay_saved_min_low"), ("high", "delay_saved_min_high"))}


def induced_trips(case, b_high):
    import accessibility
    a0 = pd.read_csv(FD / "accessibility.csv", dtype={"tract": str}).set_index("tract")
    a1 = accessibility.compute(f"_ble_{case}").set_index("tract").reindex(a0.index)
    pop = pd.read_csv(POP, dtype={"tract": str}).set_index("tract").population.reindex(a0.index).fillna(0)
    inp = pd.read_csv(FD / "induced_trip_inputs.csv").set_index("measure").value
    dA = (a1.access_transit - a0.access_transit).fillna(0.0)
    trips = float((pop * inp["weekday_trips_per_resident_2023"] * (np.exp(b_high * dA) - 1)).sum())
    return trips, trips * inp["mean_weekday_transit_trip_minutes_2023"] / 60


def pv(stream, rate):
    return sum(v / (1 + rate) ** (y - BASE_YEAR) for y, v in stream.items())


def evaluate(capital, hours_per_weekday, rate, horizon, days, scale, om):
    years_build = range(BUILD[0], BUILD[1] + 1)
    cap = {y: capital / len(years_build) for y in years_build}
    ops = {y: om for y in range(OPEN, OPEN + horizon)}
    ben = {y: hours_per_weekday * scale * days * VALUE for y in range(OPEN, OPEN + horizon)}
    pc, po, pb = pv(cap, rate), pv(ops, rate), pv(ben, rate)
    return pb, pc, po


def main():
    fb = pd.read_csv(HERE / "fullday_benefits.csv").set_index("case")
    ind = pd.read_csv(FD / "induced_trip_parameters.csv").set_index("term")
    b_high = float(ind.loc["access_transit", "coefficient"] + 1.96 * ind.loc["access_transit", "robust_se"])
    st = pd.read_csv(HERE / "fullday_stations_vs_sound_transit.csv")
    tot = st[st.station.str.startswith("all nine")].iloc[0]
    scale_2046 = float(tot.sound_transit_daily_boardings_2046) / float(tot.weekday_boardings)
    rows = []
    for case, label in CASES.items():
        f = fb.loc[label]
        lo, hi = (float(x) for x in str(f.cost_billion_2024).split(" to "))
        riders = float(f.riders_net_hours_saved_per_weekday)
        drv = drivers_hours(case)
        itrips, ihours = induced_trips(case, b_high)
        settings = {"main": {}, "capital at low end": {"capital": lo}, "capital at high end": {"capital": hi},
                    "3.1% discount rate": {"rate": "low rate"}, "60 years": {"horizon": "long"}, "with weekends": {"days": "with weekends"},
                    "Sound Transit 2046 demand": {"scale": scale_2046}, "drivers low": {"drivers": "low"}, "drivers high": {"drivers": "high"},
                    "induced trips high": {"induced": True},
                    "favourable (all of: low rate, 60 years, weekends, 2046 demand, drivers high, induced high)":
                        {"rate": "low rate", "horizon": "long", "days": "with weekends", "scale": scale_2046, "drivers": "high", "induced": True}}
        for name, s in settings.items():
            cap = s.get("capital", (lo + hi) / 2) * 1e9
            hrs = riders + drv[s.get("drivers", "model")] + (ihours if s.get("induced") else 0.0)
            pb, pc, po = evaluate(cap, hrs, RATES[s.get("rate", "main")], HORIZON[s.get("horizon", "main")], YEAR_DAYS[s.get("days", "main")],
                                  s.get("scale", 1.0), OM["main"])
            rows.append({"case": label, "setting": name, "transit_riders_hours_per_weekday": round(riders),
                         "drivers_hours_per_weekday": round(drv[s.get("drivers", "model")], 1),
                         "induced_trips_per_weekday": round(itrips) if s.get("induced") else 0,
                         "induced_trip_hours_per_weekday": round(ihours) if s.get("induced") else 0,
                         "pv_benefits_billion": round(pb / 1e9, 3), "pv_capital_billion": round(pc / 1e9, 3), "pv_operating_billion": round(po / 1e9, 3),
                         "npv_billion": round((pb - pc - po) / 1e9, 3), "benefit_cost_ratio": round(pb / (pc + po), 3),
                         "break_even_hours_per_weekday": round((pc + po) / (pb / hrs)) if hrs > 0 and pb > 0 else ""})
        print(label, "drivers", {k: round(v) for k, v in drv.items()}, "induced (high)", round(itrips), "trips", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "roi.csv", index=False, lineterminator="\n")
    m = df[df.setting == "main"].set_index("case")
    p = m.loc["preferred"]
    m["npv_vs_preferred_billion"] = (m.npv_billion - p.npv_billion).round(3)
    m["pv_benefits_vs_preferred_billion"] = (m.pv_benefits_billion - p.pv_benefits_billion).round(3)
    m["pv_costs_vs_preferred_billion"] = ((m.pv_capital_billion + m.pv_operating_billion) - (p.pv_capital_billion + p.pv_operating_billion)).round(3)
    m.reset_index().to_csv(HERE / "roi_main.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 250)
    print(m[["transit_riders_hours_per_weekday", "drivers_hours_per_weekday", "pv_benefits_billion", "pv_capital_billion", "pv_operating_billion",
             "npv_billion", "benefit_cost_ratio", "npv_vs_preferred_billion"]].to_string())
    print(df[df.case == "preferred"][["setting", "pv_benefits_billion", "npv_billion", "benefit_cost_ratio"]].to_string(index=False))


if __name__ == "__main__":
    main()
