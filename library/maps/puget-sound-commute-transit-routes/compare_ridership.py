"""Compare the model's morning commute boardings by route with King County Metro's
reported average weekday rides by route (fall 2024).

Needs numpy, scipy and matplotlib. Run from the repository folder, after transit_assign.py
here and the Metro ridership dataset's fetch.py:

    python library/maps/puget-sound-commute-transit-routes/compare_ridership.py

The two measure different things: the model counts only commuters between tracts,
boarding in the morning for 6:45-8:45 a.m. service; Metro counts every ride on an
average weekday. So the check is mainly whether the model ranks routes like the counts
do, and how the commute share varies.

Writes, next to this file:
- ridership_comparison.csv: each Metro route in either source, with both figures;
- ridership_fit.csv: routes matched, rank correlation, median and middle-half range of
  the ratio, by route group;
- figure-ridership.png: model boardings against Metro's rides, on log scales.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).parent
METRO = HERE.parent.parent / "datasets" / "king-county-metro-route-ridership" / "metro_route_ridership.csv"


def group(route):
    if route.endswith("Line"):
        return "RapidRide"
    n = int(route)
    return "DART and shuttles (600-999)" if n >= 600 else "Other Metro routes"


def main():
    import sys
    tag = sys.argv[1] if len(sys.argv) > 1 else ""  # for example _mode_choice
    metro = {r["route"]: int(r["rides_fall_2024"]) for r in csv.DictReader(open(METRO, encoding="utf-8"))}
    model = {r["route"]: int(r["morning_boardings"]) for r in csv.DictReader(open(HERE / f"route_totals{tag}.csv"))
             if r["agency_feed"] == "king_county_metro"}
    rows = []
    for route in sorted(set(metro) | set(model), key=lambda r: (r.endswith("Line"), r.zfill(4))):
        rows.append({"route": route, "metro_avg_weekday_rides_fall_2024": metro.get(route, ""),
                     "model_morning_commute_boardings": model.get(route, ""),
                     "ratio": f"{model[route] / metro[route]:.3f}" if route in metro and route in model and metro[route]
                     else ""})
    with open(HERE / f"ridership_comparison{tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    both = [r for r in rows if r["ratio"]]
    fit = []
    for g in ["All matched", "RapidRide", "Other Metro routes", "DART and shuttles (600-999)"]:
        sel = [r for r in both if g == "All matched" or group(r["route"]) == g]
        if len(sel) < 3:
            continue
        a = np.array([r["metro_avg_weekday_rides_fall_2024"] for r in sel], float)
        b = np.array([r["model_morning_commute_boardings"] for r in sel], float)
        q = np.percentile(b / a, [25, 50, 75])
        fit.append({"group": g, "routes": len(sel), "spearman_rank_correlation": f"{spearmanr(a, b).statistic:.3f}",
                    "median_ratio": f"{q[1]:.3f}", "ratio_25th": f"{q[0]:.3f}", "ratio_75th": f"{q[2]:.3f}",
                    "metro_rides": int(a.sum()), "model_boardings": int(b.sum())})
    fit.append({"group": "Metro routes without model riders", "routes": sum(1 for r in rows if r["route"] in metro
                and r["route"] not in model), "spearman_rank_correlation": "", "median_ratio": "", "ratio_25th": "",
                "ratio_75th": "", "metro_rides": sum(metro[r["route"]] for r in rows if r["route"] in metro
                                                     and r["route"] not in model), "model_boardings": 0})
    fit.append({"group": "Model routes not in Metro's table", "routes": sum(1 for r in rows if r["route"] in model
                and r["route"] not in metro), "spearman_rank_correlation": "", "median_ratio": "", "ratio_25th": "",
                "ratio_75th": "", "metro_rides": 0, "model_boardings": sum(model[r["route"]] for r in rows
                                                                           if r["route"] in model and r["route"] not in metro)})
    with open(HERE / f"ridership_fit{tag}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(fit[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(fit)
    for r in fit:
        print(r)

    fig, ax = plt.subplots(figsize=(8, 7), dpi=150)
    colors = {"RapidRide": "#d7301f", "Other Metro routes": "#0072B2", "DART and shuttles (600-999)": "#999999"}
    for g, c in colors.items():
        sel = [r for r in both if group(r["route"]) == g]
        ax.scatter([r["metro_avg_weekday_rides_fall_2024"] for r in sel],
                   [r["model_morning_commute_boardings"] for r in sel], s=22, color=c, alpha=0.75,
                   label=f"{g} ({len(sel)})", linewidths=0)
        for r in sel:
            if r["metro_avg_weekday_rides_fall_2024"] >= 8000 or r["route"] == "B Line":  # busiest, and one outlier
                ax.annotate(r["route"], (r["metro_avg_weekday_rides_fall_2024"], r["model_morning_commute_boardings"]),
                            xytext=(4, 3), textcoords="offset points", fontsize=8, color="#333333")
    lim = (20, 30_000)
    for share, style, label in ((1, "-", "model = Metro"), (0.25, "--", "model = a quarter of Metro")):
        ax.plot(lim, [v * share for v in lim], color="#555555", lw=0.8, ls=style)
        ax.text(lim[1] / 1.15, lim[1] * share * 1.12, label, fontsize=8, ha="right", color="#555555")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(*lim)
    ax.set_ylim(0.5, 30_000)
    ax.set_xlabel("Metro: average weekday rides, fall 2024 (all day, all trip purposes)")
    ax.set_ylabel("Model: morning commute boardings (commuters between tracts)")
    ax.set_title("Model boardings by route against King County Metro's ridership", loc="left", fontsize=11)
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(True, which="major", color="#e5e5e5")
    fig.text(0.01, 0.005, "Sources: King County Metro, 2025 System Evaluation, Table 18; model: transit_assign.py "
             "(LODES 2024, ACS 2020-2024, agency timetables for January 2027).", fontsize=7, color="#555555")
    fig.savefig(HERE / f"figure-ridership{tag}.png", bbox_inches="tight", facecolor="white")
    print("Wrote ridership_comparison.csv, ridership_fit.csv and figure-ridership.png")


if __name__ == "__main__":
    main()
