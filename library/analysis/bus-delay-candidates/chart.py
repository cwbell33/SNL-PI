"""Chart of Metro routes by riders' time lost and share of late arrivals.

    python library/analysis/bus-delay-candidates/chart.py

After candidates.py. Writes delay_candidates.png. RapidRide lines are left out: Metro measures them by spacing, not lateness.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).parent
PICK = ["40", "62", "106", "60", "36"]
OTHER = {"7": (0, 9), "44": (9, 0), "4": (9, 0), "160": (9, -9), "8": (0, -13), "70": (9, 0), "48": (9, 0), "150": (9, 0), "240": (9, -9), "45": (9, 0), "5": (-9, 5), "132": (9, 0), "75": (9, -6), "65": (9, 0), "128": (9, 0), "255": (9, 0)}


def main():
    d = pd.read_csv(HERE / "candidates.csv", dtype={"route": str}).dropna(subset=["late_pct"])
    d = d[d.weekday_riders >= 1000].set_index("route")
    fig, ax = plt.subplots(figsize=(11, 6.6), dpi=150)
    r = d.drop(PICK)
    ax.scatter(r.late_pct, r.rider_hours_lost, s=48, color="#a8a8a8", edgecolor="white", zorder=2)
    p = d.loc[PICK]
    ax.scatter(p.late_pct, p.rider_hours_lost, s=130, color="#257de0", edgecolor="white", zorder=3)
    for k in PICK:
        ax.annotate(f"Route {k}", (d.late_pct[k], d.rider_hours_lost[k]), xytext=(10, 9 if k == "36" else 0), textcoords="offset points", va="center", fontsize=12, fontweight="bold")
    for k, xy in OTHER.items():
        ax.annotate("160 (under 36)" if k == "160" else k, (d.late_pct[k], d.rider_hours_lost[k]), xytext=xy, textcoords="offset points", va="center", ha="right" if xy[0] < 0 else "center" if xy[0] == 0 else "left", fontsize=9, color="#555555")
    ax.set(xlim=(0, 34), ylim=(0, 570), xlabel="Late arrivals, percent (more than 5.5 minutes behind schedule)", ylabel="Rider hours lost to slow running, per weekday")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbbbbb")
    ax.tick_params(length=0, colors="#666666")
    ax.grid(color="#ececec", lw=.8)
    ax.set_axisbelow(True)
    fig.suptitle("Routes 40 and 62 lose riders the most time and often run late", x=.02, ha="left", fontsize=14, fontweight="bold")
    fig.text(.02, .02, "King County Metro routes with 1,000 or more weekday riders; RapidRide lines excluded. Late arrivals: Metro's rider dashboard, weekdays, December 2025 to November 2026.\n"
             "Hours lost: January 2027 timetable against light traffic, times riders counted on board, spring and summer 2026. Source: candidates.csv.", fontsize=8, color="#666666")
    fig.subplots_adjust(left=.075, right=.98, top=.92, bottom=.15)
    fig.savefig(HERE / "delay_candidates.png")


if __name__ == "__main__":
    main()
