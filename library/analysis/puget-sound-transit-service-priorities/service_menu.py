"""A menu of bus service additions for each time of day, from the highest to the lowest benefit per dollar.

Run from the repository folder, after off_peak_existing_riders.py:

    python library/analysis/puget-sound-transit-service-priorities/service_menu.py

Each option is one step on one Metro route in one part of the weekday (early 5:00-6:45, morning peak, midday, PM peak, evening, night): fill the gaps
between buses that are longer than 30 minutes, or longer than 15 (on its own where no gap is over 30, otherwise as a second step priced as the extra over
the 30-minute step). Waiting saved is worked out stop by stop, and gaps over 15 minutes are valued as riders who plan around the timetable
(off_peak_existing_riders.py); ratio_all_users_random is the same option if riders turned up at random however long the gap. gap_at_busiest_stop is "no"
or "partly" where some or all of the gaps are only on a branch or part of the route (the benefit allows for that); what_to_add says which gaps the plan fills; for a second step it is the whole 15-minute plan, including the first step's trips. Benefit is the clock time saved for the
riders already on the route, plus half the minutes saved for the new riders it draws (the non-commute model's response; the commute model's for work trips in the
early and peak bands), plus the drivers' time: new riders take cars off the road, which speeds the other vehicles on those roads in the peak hour (the road model's
marginal external delay for each tract pair; off_peak_existing_riders.py), all valued at $27.68 an hour; cost is the added revenue hours at the NTD cost per hour.
ratio_all_users is benefit over cost with drivers; ratio_all_users_low takes the drivers' time at a quarter (a linear delay curve instead of the road model's exponent
of 4) and ratio_all_users_high counts hours busier than 7-8 a.m. as such (the model case caps every hour at the 7-8 a.m. congestion); ratio_riders leaves drivers out; ratio_perceived counts the time at 1.64 times (the commute model's morning waiting weight, an assumption). Within a part of the day the options are ranked by benefit per dollar, with running totals
(a rough guide to what a budget buys: options are not independent where a route's steps depend on each other, which the steps respect, nor across
routes that share stops). Writes service_menu.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
VALUE = 27.68
PERCEIVED = 1.64
ORDER = {"early": 0, "peak": 1, "midday": 2, "pm": 3, "evening": 4, "night": 5}


def main():
    d = pd.read_csv(HERE / "off_peak_existing_riders.csv", dtype={"route": str})
    a = d[d.target_headway_min == 30].set_index(["route", "band"])
    b = d[d.target_headway_min == 15].set_index(["route", "band"])
    cols = ["cost_dollars", "added_revenue_hours", "clock_hours_saved", "rider_hours", "rider_hours_random", "driver_hours", "driver_hours_low", "driver_hours_high", "new_trips", "new_trips_low", "new_trips_high"]
    rows = []
    for k, r in b.iterrows():
        prev = a.loc[k] if k in a.index else None
        inc = {c: r[c] for c in cols}
        step, now, what, gap = "to 15 minutes", r.headway_now_min, r.what_to_add, r.gap_at_busiest_stop
        if prev is not None:
            inc = {c: r[c] - prev[c] for c in cols}
            step, now = "from 30 to 15 minutes", 30.0
            if prev.gap_at_busiest_stop != "yes":  # the second step can't be bought without the first
                gap = prev.gap_at_busiest_stop
        rows.append({"route": k[0], "band": k[1], "step": step, "headway_now_min": now, "what_to_add": what, "gap_at_busiest_stop": gap, "weekday_rides": r.weekday_rides, **inc})
    for k, r in a.iterrows():
        rows.append({"route": k[0], "band": k[1], "step": "to 30 minutes", "headway_now_min": r.headway_now_min, "what_to_add": r.what_to_add, "gap_at_busiest_stop": r.gap_at_busiest_stop, "weekday_rides": r.weekday_rides,
                     **{c: r[c] for c in cols}})
    m = pd.DataFrame(rows)
    m = m[m.cost_dollars > 1].copy()
    m["total_hours"] = m.rider_hours + m.driver_hours
    m["ratio_riders"] = m.rider_hours * VALUE / m.cost_dollars
    m["ratio_clock_with_new_riders"] = m.ratio_riders
    m["ratio_all_users"] = m.total_hours * VALUE / m.cost_dollars
    m["ratio_all_users_low"] = (m.rider_hours + m.driver_hours_low) * VALUE / m.cost_dollars
    m["ratio_all_users_high"] = (m.rider_hours + m.driver_hours_high) * VALUE / m.cost_dollars
    m["ratio_perceived"] = m.total_hours * PERCEIVED * VALUE / m.cost_dollars
    m["ratio_all_users_random"] = (m.rider_hours_random + m.driver_hours) * VALUE / m.cost_dollars
    m["cost_per_new_trip"] = np.where(m.new_trips > 0.01, m.cost_dollars / m.new_trips, np.nan)
    m = m.assign(o=m.band.map(ORDER)).sort_values(["o", "ratio_all_users"], ascending=[True, False]).drop(columns="o")
    m["rank_in_band"] = m.groupby("band").cumcount() + 1
    m["cumulative_cost_dollars"] = m.groupby("band").cost_dollars.cumsum()
    m["cumulative_hours_saved"] = m.groupby("band").total_hours.cumsum()
    m["cumulative_new_trips"] = m.groupby("band").new_trips.cumsum()
    out = m[["band", "rank_in_band", "route", "step", "headway_now_min", "weekday_rides", "added_revenue_hours", "cost_dollars", "clock_hours_saved",
             "new_trips", "new_trips_low", "new_trips_high", "rider_hours", "driver_hours", "total_hours", "ratio_riders", "driver_hours_low", "driver_hours_high", "ratio_all_users", "ratio_all_users_low", "ratio_all_users_high",
             "ratio_perceived", "ratio_all_users_random", "cost_per_new_trip",
             "cumulative_cost_dollars", "cumulative_hours_saved", "cumulative_new_trips", "gap_at_busiest_stop", "what_to_add"]].round(3)
    out.to_csv(HERE / "service_menu.csv", index=False, lineterminator="\n")
    print(len(out), "options;", out.groupby("band").size().reindex(list(ORDER)).to_dict())
    for band in ORDER:
        g = out[out.band == band]
        print(f"{band}: {len(g)} options, {(g.ratio_all_users >= 1).sum()} at 1 or more, {(g.ratio_all_users >= 0.5).sum()} at 0.5 or more; "
              f"lowest {g.ratio_all_users.min():.3f}; median {g.ratio_all_users.median():.3f}")


if __name__ == "__main__":
    main()
