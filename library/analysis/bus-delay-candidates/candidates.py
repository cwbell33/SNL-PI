"""Rank King County Metro routes for a closer look: riders' time lost to slow running, and the on-time record.

    python library/analysis/bus-delay-candidates/candidates.py

After lost_time.py. Joins on-time figures (king-county-metro-on-time-by-route, weekdays, December 2025 to November 2026). A route is a
candidate if it misses Metro's own 80% on-time target (RapidRide: 80% headway adherence). Candidates are ranked by rider hours lost a
weekday. Two kinds of delay: slow running already in the timetable (rider_hours_lost) and lateness on top of it (late_pct).
Writes candidates.csv.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
OTP = HERE.parents[1] / "datasets" / "king-county-metro-on-time-by-route" / "on_time_by_route.csv"


def main():
    r = pd.read_csv(HERE / "routes_lost_time.csv", dtype={"route": str}).set_index("route")
    o = pd.read_csv(OTP, dtype={"route": str}).set_index("route")
    d = r.join(o[["measure", "on_time_pct", "late_pct"]], how="left")
    d["misses_80_pct_target"] = d.on_time_pct.lt(80).map({True: "yes", False: "no"}).where(d.on_time_pct.notna(), "")
    d["riders_on_late_buses"] = (d.weekday_riders * d.late_pct / 100).round(0)
    d["rank_by_time_lost"] = d.rider_hours_lost.rank(ascending=False).astype(int)
    d = d.sort_values(["misses_80_pct_target", "rider_hours_lost"], ascending=False)
    d.to_csv(HERE / "candidates.csv", lineterminator="\n")
    c = ["weekday_riders", "rider_hours_lost", "lost_share_of_ride_pct", "mph", "pm_minutes_lost_per_trip", "on_time_pct", "late_pct", "riders_on_late_buses", "misses_80_pct_target", "rank_by_time_lost"]
    print(d.sort_values("rider_hours_lost", ascending=False)[c].head(42).to_string())
    x = d.dropna(subset=["late_pct"])
    x = x[x.weekday_riders > 500]
    print("rank correlation of late share and share of ride lost:", round(x.late_pct.corr(x.lost_share_of_ride_pct, method="spearman"), 2), len(x))


if __name__ == "__main__":
    main()
