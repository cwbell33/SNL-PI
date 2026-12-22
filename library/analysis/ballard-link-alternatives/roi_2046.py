"""Social return on Ballard Link built on the 2046 Sound Transit network, against that network without it.

Run from the repository folder, after fullday_2046.py:

    python library/analysis/ballard-link-alternatives/roi_2046.py [--land-use=2046]

With --against=base_split it measures against fullday_2046.py's run against that network (roi_2046_vs_base_split.csv).
With --land-use=2046 it reads fullday_2046.py's 2046-homes-and-jobs run and writes roi_2046_lu46.csv.

The same method as roi.py (its pv and evaluate: construction spread over 2032 to 2041, opening 2042, $125 million a year to run,
$27.68 an hour, 7% over 30 years in the main setting), with benefits measured against the 2046 network without Ballard Link
instead of today's network (fullday_2046_benefits.csv):
1. transit riders' net hours saved per weekday;
2. drivers' hours saved: the rise in transit trips in each part of the day (main car-ownership setting, against the 2046 base)
   times that part of the day's delay per car trip taken off the road (noncommute_externality.csv), as in roi.py.
Induced trips are left out: roi.py's main case has none, as the survey shows no more trips where transit access is better.

Capital (billions; the dollar years differ slightly):
- Ballard to Ballard, either frequency: the preferred alternative's Draft EIS range (2024 dollars, fullday_benefits.csv), as roi.py.
- Stub from Westlake: the second-tunnel report's total for its Alternative 2, $17.4 to $21.1 billion (2025 dollars; second-tunnel
  dataset, alternative_costs.csv). It counts the full project less the deferred SODO-Westlake segment, plus a maintenance
  facility, system upgrades and delay; the same $125 million a year to run is assumed.
- Seattle Center only: no cost in our documents, so no NPV; the table gives the present value of its benefits.

"Sound Transit 2046 demand" scales benefits by Sound Transit's 2046 forecast at the stations the case has (fullday_stations_vs_
sound_transit.csv) against our weekday boardings there on the 2046 network. The 2046 network is now in our model, so this ratio
is the part of the gap left: growth, recovery and the model's own undercount. Bus rapid transit (brt_scenario.py) uses its own capital range and running cost (brt_costs.csv), is built 2028 to 2030 and
opens in 2031 in the main setting, and is also given on Ballard Link's timing. Writes roi_2046.csv.
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TRANSIT = ROOT / "library" / "maps" / "puget-sound-commute-transit-routes"
NC = ROOT / "library" / "analysis" / "puget-sound-noncommute-mode-choice"
sys.path.insert(0, str(HERE))
import roi  # noqa: E402

PERIODS = ["early", "peak", "midday", "pm", "evening", "night"]
LU = ("_lu46" + next((f"_{x.split('=', 1)[1]}" for x in sys.argv[1:] if x.startswith("--zoning=")), "")
      if "--land-use=2046" in sys.argv else "")  # --zoning=<name>: a zoning scenario run of fullday_2046.py
AGAINST = next((x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--against=")), "base")
SUF = "" if AGAINST == "base" else f"_vs_{AGAINST}"
STUB_COST = (17.4, 21.1)
CASES = {"ballard": "Ballard Link, every 6 minutes (Sound Transit's plan)", "ballard_9min": "Ballard Link, every 9 minutes",
         "ballard_seattle_center": "to Seattle Center only, every 6 minutes", "ballard_stub": "stub from Westlake, every 6 minutes",
         "ballard_stub_split": "stub from Westlake, other lines split by demand",
         "brt": "bus rapid transit: RapidRide D Line with dedicated lanes, twice as often",
         "atgrade": "at-grade light rail on 15th Ave and 1st Ave (2014 study's Corridor C)",
         "ballard_dt4": "Ballard Link with Denny and South Lake Union merged (DT-4, lowest-cost whole line)"}
# Cost and schedule levers for the whole-line cases (recommendations): a further 15% or 30% off capital, opening in 2039 (Sound
# Transit's date before the May 2026 plan moved it to 2042, built 2032 to 2038), and the zoning "added" scenario's gain in riders'
# hours for the preferred line (fullday_2046_lu46_added_vs_base_split_benefits.csv), applied to all hours as an approximation.
LEVER_CASES = ("ballard", "ballard_dt4")
# Long life and car savings (2026-12-22): 100 years of operation instead of 30; or USDOT's residual value at the end of 30 years
# (capital times the share of its life left, straight-line, discounted from then; Benefit-Cost Analysis Guidance, 2026 update,
# Section 6.3); and car operating and ownership savings from car_savings_2046.py.
LIFE_YEARS = (60, 100)
ATGRADE_COST = (0.8, 1.2)  # Ballard to Downtown study (2014), Corridor C; matches Hilltop Tacoma Link per mile at the low end
BRT_TIMING = ((2028, 2030), 2031)  # built in three years, as the RapidRide G Line (funded 2021, opened 2024)


def drivers_hours(case):
    tr = lambda n: pd.read_csv(HERE / "results" / f"fullday_2046{LU}_{n}_main.csv").pipe(
        lambda d: d[d.purpose != "households"].groupby("period").transit_trips.sum())
    dtr = (tr(case) - tr(AGAINST)).fillna(0.0)
    ext = pd.read_csv(NC / "noncommute_externality.csv").set_index("period")
    return {k: float((dtr * ext[col].reindex(dtr.index).fillna(0.0)).sum() / 60)
            for k, col in (("model", "delay_saved_min_per_new_transit_trip"), ("low", "delay_saved_min_low"), ("high", "delay_saved_min_high"))}


def station_scale(case):
    """Sound Transit's 2046 boardings at the case's stations over ours on the 2046 network (main setting, whole weekday)."""
    st = pd.read_csv(HERE / "fullday_stations_vs_sound_transit.csv")
    st = st[~st.station.str.startswith("all nine")].set_index("station").sound_transit_daily_boardings_2046.astype(float)
    ours = pd.concat([pd.read_csv(TRANSIT / "raw" / f"stop_boardings_n46{LU}_route_{case}_{p}.csv") for p in PERIODS])
    ours = ours[ours.stop_key.str.contains(r"\((?:CID|DT|SIB|IBB)-", regex=True)]
    ours = ours.groupby(ours.stop_name.str.replace(r" \(.*\)$", "", regex=True)).boardings.sum()
    have = [s for s in ours.index if s in st.index]
    return float(st[have].sum() / ours[have].sum()), int(round(ours[have].sum())), int(st[have].sum())


def main():
    fb = pd.read_csv(HERE / f"fullday_2046{LU}{SUF}_benefits.csv").set_index("network")
    pref = pd.read_csv(HERE / "fullday_benefits.csv").set_index("case").loc["preferred"]
    eis = tuple(float(x) for x in str(pref.cost_billion_2024).split(" to "))
    dt4 = tuple(float(x) for x in str(pd.read_csv(HERE / "fullday_benefits.csv").set_index("case")
                                      .loc["DT-4 (lowest cost)"].cost_billion_2024).split(" to "))
    zon = HERE / f"fullday_2046{LU}_added{SUF}_benefits.csv"
    zoning = (float(pd.read_csv(zon).set_index("network").loc["ballard", "net_hours"]) / float(fb.loc["ballard", "net_hours"])
              if LU == "_lu46" and zon.exists() else None)
    cs_file = HERE / f"car_savings_2046{LU}{SUF}.csv"
    cs = pd.read_csv(cs_file).set_index("case") if cs_file.exists() else None
    rows = []
    for case, label in CASES.items():
        if case not in fb.index:
            continue
        brt = case == "brt"
        atgrade = case == "atgrade"
        if atgrade:  # atgrade_scenario.py: the study's cost range; Ballard Link's running cost; no Ballard Link stations
            cost, om = ATGRADE_COST, roi.OM["main"]
        elif brt:  # brt_scenario.py's costs; its own running cost; no Ballard Link stations
            bc = pd.read_csv(HERE / "brt_costs.csv").set_index("item").value
            cost = (float(bc["capital_low_million"]) / 1e3, float(bc["capital_high_million"]) / 1e3)
            om = float(bc["operating_change_per_year_million"]) * 1e6
        else:
            cost = {"ballard": eis, "ballard_9min": eis, "ballard_stub": STUB_COST, "ballard_stub_split": STUB_COST,
                    "ballard_dt4": dt4}.get(case)
            om = roi.OM["main"]
        riders = float(fb.loc[case, "net_hours"])
        drv = drivers_hours(case)
        scale, ours, st = (1.0, 0, 0) if brt or atgrade else station_scale(case)
        settings = {"main": {}, "capital at low end": {"capital": 0}, "capital at high end": {"capital": 1},
                    "3.1% discount rate": {"rate": "low rate"}, "60 years": {"horizon": "long"},
                    "with weekends": {"days": "with weekends"}, "Sound Transit 2046 demand": {"scale": scale},
                    "drivers low": {"drivers": "low"}, "drivers high": {"drivers": "high"},
                    "favourable (all of: low rate, 60 years, weekends, 2046 demand, drivers high)":
                        {"rate": "low rate", "horizon": "long", "days": "with weekends", "scale": scale, "drivers": "high"}}
        if brt:
            settings.pop("Sound Transit 2046 demand")
            settings["same timing as Ballard Link (open 2042)"] = {"timing": "ballard"}
            # An interim upgrade: benefits only until Ballard Link opens in 2042 (11 years), nothing left after.
            settings["only until Ballard Link opens (2031 to 2041)"] = {"years": 11}
        if atgrade:
            settings.pop("Sound Transit 2046 demand")
            settings["built in 5 years (open 2037)"] = {"timing": "five"}
        if cs is not None and case in cs.index:
            if not brt:  # rail structures; bus lanes and buses do not last this long
                settings["100 years of operation"] = {"years": 100}
                for life in LIFE_YEARS:
                    settings[f"residual value after 30 years, {life}-year life (USDOT method)"] = {"life": life}
            settings["car operating savings (USDOT $0.56 a mile)"] = {"car": "operating"}
            settings["car operating and ownership savings"] = {"car": "all"}
            if not brt:
                settings["100 years, car operating and ownership savings"] = {"years": 100, "car": "all"}
            fav = {"rate": "low rate", "days": "with weekends", "scale": scale, "drivers": "high", "car": "all"}
            if brt:
                settings["favourable (60 years), car operating and ownership savings"] = dict(fav, horizon="long")
            else:
                settings["favourable, 100 years, car operating and ownership savings"] = dict(fav, years=100)
        if case in LEVER_CASES:
            settings["3.5% over 60 years (the Ontario Line business case's settings)"] = {"rate_v": 0.035, "horizon": "long"}
            settings["capital 15% lower"] = {"cut": 0.15}
            settings["capital 30% lower"] = {"cut": 0.30}
            settings["open 2039 (built 2032 to 2038)"] = {"timing": "2039"}
            if zoning:
                settings[f"zoning near stations (riders' hours x{zoning:.3f})"] = {"zoning": zoning}
                settings["package: capital 30% lower, open 2039, zoning"] = {"cut": 0.30, "timing": "2039", "zoning": zoning}
                if cs is not None and case in cs.index:
                    settings["package, 100 years, car operating and ownership savings"] = {
                        "cut": 0.30, "timing": "2039", "zoning": zoning, "years": 100, "car": "all"}
        for name, s in settings.items():
            roi.BUILD, roi.OPEN = (BRT_TIMING if brt and s.get("timing") != "ballard"
                                   else ((2032, 2036), 2037) if s.get("timing") == "five"
                                   else ((2032, 2038), 2039) if s.get("timing") == "2039" else ((2032, 2041), 2042))
            cap = (cost[s["capital"]] if "capital" in s else sum(cost) / 2) * 1e9 * (1 - s.get("cut", 0.0)) if cost else 0.0
            hrs = riders + drv[s.get("drivers", "model")]
            rate = s.get("rate_v", roi.RATES[s.get("rate", "main")])
            years = s.get("years", roi.HORIZON[s.get("horizon", "main")])
            mult = s.get("scale", 1.0) * s.get("zoning", 1.0)
            pb, pc, po = roi.evaluate(cap, hrs, rate, years, roi.YEAR_DAYS[s.get("days", "main")], mult, om)
            if s.get("car"):  # car savings scale with riders, as the time benefits do
                c = cs.loc[case]
                per_year = (float(c.operating_savings_per_weekday_dollars) * roi.YEAR_DAYS[s.get("days", "main")]
                            + (float(c.ownership_savings_per_year_dollars) if s["car"] == "all" else 0.0)) * mult
                pb += roi.pv({y: per_year for y in range(roi.OPEN, roi.OPEN + years)}, rate)
            if s.get("life"):  # USDOT residual value, added to benefits
                pb += roi.pv({roi.OPEN + years: cap * (s["life"] - years) / s["life"]}, rate)
            rows.append({"case": label, "setting": name, "capital_billion": f"{cost[0]} to {cost[1]}" if cost else "TODO (not published)",
                         "transit_riders_hours_per_weekday": round(riders), "drivers_hours_per_weekday": round(drv[s.get("drivers", "model")], 1),
                         "ballard_station_weekday_boardings": ours, "sound_transit_2046_at_those_stations": st,
                         "pv_benefits_billion": round(pb / 1e9, 3),
                         "pv_capital_billion": round(pc / 1e9, 3) if cost else "", "pv_operating_billion": round(po / 1e9, 3),
                         "npv_billion": round((pb - pc - po) / 1e9, 3) if cost else "",
                         "benefit_cost_ratio": round(pb / (pc + po), 3) if cost else "",
                         "break_even_hours_per_weekday": round((pc + po) / (pb / hrs)) if cost and hrs > 0 and pb > 0 else ""})
        print(label, "riders", round(riders), "drivers", {k: round(v) for k, v in drv.items()}, "scale", round(scale, 2), flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(HERE / f"roi_2046{LU}{SUF}.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 250)
    print(df[df.setting.isin(["main", "Sound Transit 2046 demand"]) | df.setting.str.startswith("favourable")][
        ["case", "setting", "transit_riders_hours_per_weekday", "pv_benefits_billion", "npv_billion", "benefit_cost_ratio",
         "break_even_hours_per_weekday"]].to_string(index=False))


if __name__ == "__main__":
    main()
