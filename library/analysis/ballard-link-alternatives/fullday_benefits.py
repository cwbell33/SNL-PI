"""For each Ballard Link case: riders' time saved over the whole weekday, net new transit trips, and cost.

Run from the repository folder, after fullday_cases.py (about 3 minutes a case, three at a time):

    python library/analysis/ballard-link-alternatives/fullday_benefits.py [--workers=3]

Time saved: library/analysis/puget-sound-full-day-model/benefits.py (every commute and other trip the full-day model has
today, net of time lost; minutes of riding at each trip's length). Net new transit trips: fullday_cases.py, main car-ownership
setting. Cost: compare.py's capital cost (sum of the segment ranges, Draft EIS Table 2-4, 2024 dollars).

Money: hours are valued at $27.68 (USDOT's $19.40 an hour for personal travel, scaled to Seattle's median household income, as
in the transit service priorities analysis) and a year is taken as 250 weekdays (an assumption: weekends and holidays are not
modelled, so this understates a year). Nothing is discounted: the table gives the yearly value and how many years of it the
extra cost of a case would buy, which is not a benefit-cost ratio, and the capital cost (midpoint of the range) per net new
weekday trip and per weekday hour saved. Writes fullday_benefits.csv.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "library" / "analysis" / "puget-sound-full-day-model"))
sys.path.insert(0, str(HERE))

VALUE_PER_HOUR = 27.68
WEEKDAYS = 250
CASES = ["preferred", "DT-4", "SIB-2_IBB-3", "CID-2a_DT-3b", "CID-2b_DT-3b", "diag_CID-2a_DT-3a", "highest_cost"]


def one(case):
    import benefits
    import core
    tags = {p: (f"_ble_{case}" if p == "peak" else f"_ble_tp_{case}_{p}") for p in core.PERIODS}
    r = benefits.time_savings(f"_ble_{case}", tags)
    r["case_file"] = case
    print("done", case, round(r["net_hours"]), flush=True)
    return r


def main():
    workers = next((int(x.split("=")[1]) for x in sys.argv[1:] if x.startswith("--workers=")), 3)
    with ProcessPoolExecutor(workers) as ex:
        res = pd.DataFrame(list(ex.map(one, CASES)))
    fdc = pd.read_csv(HERE / "fullday_comparison.csv")
    rt = pd.read_csv(HERE / "run_times.csv")
    rt["case_file"] = rt.file.str[:-4]
    fdc = fdc.merge(rt[["case", "case_file"]], on="case")
    df = fdc.merge(res, on="case_file")
    p = df[df.case_file == "preferred"].iloc[0]
    out = pd.DataFrame({
        "case": df.case, "cost_billion_2024": df.cost_billion_2024, "cost_vs_preferred_billion": df.cost_vs_preferred_billion,
        "net_new_weekday_transit_trips": df.new_weekday_transit_trips,
        "riders_net_hours_saved_per_weekday": df.net_hours.round(0),
        "of_which_commutes": df.commute_net_hours.round(0), "of_which_other_trips": df.other_trip_net_hours.round(0),
        "hours_gained": (df.commute_hours_gained + df.other_trip_hours_gained).round(0),
        "hours_lost": (df.commute_hours_lost + df.other_trip_hours_lost).round(0),
        "value_per_year_million": (df.net_hours * WEEKDAYS * VALUE_PER_HOUR / 1e6).round(1),
        "hours_vs_preferred": (df.net_hours - p.net_hours).round(0),
        "trips_vs_preferred": df.new_weekday_transit_trips - p.new_weekday_transit_trips,
    })
    mid = [None if pd.isna(c) else sum(float(x) for x in str(c).split(" to ")) / 2 for c in df.cost_billion_2024]
    out["capital_cost_per_net_new_weekday_trip_million"] = [None if m is None else round(m * 1e3 / t, 2) for m, t in zip(mid, df.new_weekday_transit_trips)]
    out["capital_cost_per_weekday_hour_saved_million"] = [None if m is None else round(m * 1e3 / h, 2) for m, h in zip(mid, df.net_hours)]
    extra = out.cost_vs_preferred_billion.astype(float) * 1e9
    dval = (df.net_hours - p.net_hours) * WEEKDAYS * VALUE_PER_HOUR
    out["years_of_extra_value_the_extra_cost_buys"] = [
        "" if pd.isna(e) or c == "preferred" else (round(e / v, 0) if v > 0 and e > 0 else ("saves money, more value" if e < 0 and v > 0 else
                                                     ("saves money, less value" if e < 0 else "costs more, less value")))
        for e, v, c in zip(extra, dval, df.case_file)]
    out.to_csv(HERE / "fullday_benefits.csv", index=False, lineterminator="\n")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
