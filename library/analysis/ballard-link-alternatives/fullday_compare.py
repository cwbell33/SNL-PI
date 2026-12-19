"""Full-day results for the Ballard Link cases against cost, and the full-day station boardings against Sound Transit's forecasts.

Run from the repository folder, after fullday_cases.py and compare.py:

    python library/analysis/ballard-link-alternatives/fullday_compare.py

Writes fullday_comparison.csv (main car-ownership setting, with the low and high settings' new trips; cost as in compare.py)
and fullday_stations_vs_sound_transit.csv (each new station's weekday boardings in the preferred alternative against Sound
Transit's 2046 daily boardings, Appendix N.1 Tables 3-12 to 3-15).
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ST_2046 = {"International District/Chinatown": 3200, "Midtown": 20200, "Westlake": 24500, "Denny": 11200, "South Lake Union": 8100,
           "Seattle Center": 8400, "Smith Cove": 3400, "Interbay": 4300, "Ballard": 12100}  # preferred alternative, project stations


def main():
    f = pd.read_csv(HERE / "fullday_cases.csv")
    cost = pd.read_csv(HERE / "comparison.csv")
    stem = pd.read_csv(HERE / "run_times.csv")
    stem["case_file"] = stem.file.str[:-4]
    cost = cost.merge(stem[["case", "case_file"]], on="case")
    m = f[f.ownership_setting == "main"].set_index("case")
    lo = f[f.ownership_setting == "low"].set_index("case").new_transit_trips
    hi = f[f.ownership_setting == "high"].set_index("case").new_transit_trips
    p = m.loc["preferred"]
    rows = []
    for case in m.index:
        c = cost[cost.case_file == case].iloc[0]
        rows.append({"case": c.case, "cost_billion_2024": c.cost_billion_2024, "cost_vs_preferred_billion": c.cost_vs_preferred_billion,
                     "new_weekday_transit_trips": int(m.loc[case].new_transit_trips), "low_to_high": f"{int(lo[case])} to {int(hi[case])}",
                     "vs_preferred": int(m.loc[case].new_transit_trips - p.new_transit_trips),
                     "vs_preferred_pct": round(100 * (m.loc[case].new_transit_trips / p.new_transit_trips - 1), 1),
                     "of_which_commutes": int(m.loc[case].new_commute_transit_trips),
                     "of_which_other_trips": int(m.loc[case].new_noncommute_transit_trips),
                     "households_giving_up_a_vehicle": int(m.loc[case].households_giving_up_a_vehicle),
                     "new_station_weekday_boardings": int(m.loc[case].new_station_weekday_boardings)})
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "fullday_comparison.csv", index=False, lineterminator="\n")
    print(out.to_string(index=False))
    s = pd.read_csv(HERE / "results" / "fullday_stations_preferred.csv")
    s["station"] = s.station.str.replace(r" \(.*\)", "", regex=True)
    s["sound_transit_daily_boardings_2046"] = s.station.map(ST_2046)
    s["ratio"] = (s.weekday_boardings / s.sound_transit_daily_boardings_2046).round(3)
    s = s.sort_values("sound_transit_daily_boardings_2046", ascending=False)
    rho = s.weekday_boardings.rank().corr(s.sound_transit_daily_boardings_2046.rank())
    tot = pd.DataFrame([{"station": "all nine (rank correlation; total ratio)", "weekday_boardings": s.weekday_boardings.sum(),
                         "weekday_alightings": s.weekday_alightings.sum(), "sound_transit_daily_boardings_2046": s.sound_transit_daily_boardings_2046.sum(),
                         "ratio": f"{rho:.2f}; {s.weekday_boardings.sum() / s.sound_transit_daily_boardings_2046.sum():.3f}"}])
    s = pd.concat([s, tot])
    s.to_csv(HERE / "fullday_stations_vs_sound_transit.csv", index=False, lineterminator="\n")
    print(s.to_string(index=False))


if __name__ == "__main__":
    main()
