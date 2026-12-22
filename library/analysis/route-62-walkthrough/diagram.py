"""Map of where Route 62 loses riders' time, with the five fixes and their value.

    python library/analysis/route-62-walkthrough/diagram.py

After value.py. Uses raw/shapes.json (Metro's route line) and value.csv. Writes where_and_what.png.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).parent
BLUE, RED, GRAY = "#257de0", "#c0392b", "#b8b8b8"
# fix order in value.csv: latitude range on the map, plain name, what to do
ROWS = [(4, 47.6496, 47.6618, "Fremont and Stone Way", "Signal priority at 6 signals; fewer stops"),
        (3, 47.6452, 47.6496, "Fremont Bridge approaches", "Bus lanes up to the bridge on both sides"),
        (2, 47.6262, 47.6452, "Dexter Ave, Mercer St to the bridge", "Signal priority at 4 signals; keep the bus islands"),
        (1, 47.6186, 47.6262, "Dexter Ave, Denny Way to Mercer St", "Bus lanes and signal priority"),
        (0, 47.6139, 47.6186, "Blanchard and Lenora streets", "Bus lanes, shared with the C Line and Route 40")]


def main():
    shape = [p for p in json.loads((HERE / "raw" / "shapes.json").read_text())["0"] if p[0] < 47.665]
    v = pd.read_csv(HERE / "value.csv")
    j = pd.read_csv(HERE / "joint_blanchard_lenora.csv")
    j = j[(j.discount_rate == .07) & (j.cost == "middle") & (j.c_line_boarding == "main")].iloc[0]
    fig, ax = plt.subplots(figsize=(11, 8), dpi=150)
    k = .672  # a degree east over a degree north here
    X = lambda b: (b + 122.35) * k
    fine = []
    for a, b in zip(shape, shape[1:]):
        fine += [(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for t in range(8)]
    ax.plot([X(p[1]) for p in fine], [p[0] for p in fine], color=GRAY, lw=3, zorder=1)
    ys = [47.6590, 47.6485, 47.6380, 47.6265, 47.6160]
    left, cols = .0140, (.0140, .0450, .0535)
    for (i, lo, hi, name, what), y in zip(ROWS, ys):
        q = v.iloc[i]
        s = [p for p in fine if lo <= p[0] <= hi]
        hours = q.rider_hours_lost_not_boarding
        ax.plot([X(p[1]) for p in s], [p[0] for p in s], color=BLUE, lw=3 + hours / 6, solid_capstyle="butt", zorder=2)
        m = s[len(s) // 2]
        ax.plot([X(m[1]), left - .0008], [m[0], y], color="#999999", lw=.8, zorder=1.5)
        ax.text(cols[0], y + .0011, name, fontsize=11.5, fontweight="bold", va="center")
        ax.text(cols[0], y - .0008, what, fontsize=9.5, color="#444444", va="center")
        ax.text(cols[0], y - .0026, f"{hours:.0f} rider hours lost a weekday, {'all routes' if ',' in q.routes else 'Route 62'}, less boarding", fontsize=9, color="#666666", va="center")
        ax.text(cols[1], y, f"${q.cost_middle_million:.1f}M", fontsize=11.5, ha="center", va="center")
        ax.text(cols[2], y, f"${q.benefit_cost:.2f}", fontsize=13, fontweight="bold", ha="center", va="center", color=BLUE if q.npv_million > -.05 else RED)
        if i == 0:
            ax.text(cols[2], y - .0020, f"${j.benefit_cost:.2f} if one project\nserves all routes", fontsize=8.5, ha="center", va="center", color="#444444")
    ax.text(cols[1], 47.6638, "Cost to build", fontsize=9.5, ha="center", color="#444444")
    ax.text(cols[2], 47.6638, "Value per $1", fontsize=9.5, ha="center", color="#444444")
    for t, a, b, ha in (("Downtown", 47.6095, -122.3395, "right"), ("Fremont Bridge", 47.6478, -122.3512, "right"), ("Wallingford", 47.6638, -122.3420, "right"), ("Lake Union", 47.6335, -122.3385, "left")):
        ax.text(X(b), a, t, fontsize=9, ha=ha, va="center", color="#777777", style="italic")
    ax.set(xlim=(-.0055, .0580), ylim=(47.6070, 47.6655))
    ax.set_aspect("equal")
    ax.axis("off")
    fig.suptitle("Route 62: three of five fixes about break even; Blanchard and Lenora fall short even if shared", x=.03, y=.975, ha="left", fontsize=13.5, fontweight="bold")
    fig.text(.03, .02, "Thicker line: more rider hours lost. Value uses 30 years at 7%; middle cost estimates by the institute, not engineers. Blue: about even or better; red: costs more than it returns.\n"
             "January 2027 timetable; riders counted March to August 2026. North is up; simplified, to scale. Sources: King County Metro, Seattle Transit Blog, value.csv.", fontsize=8, color="#666666")
    fig.subplots_adjust(left=.02, right=.985, top=.94, bottom=.07)
    fig.savefig(HERE / "where_and_what.png")


if __name__ == "__main__":
    main()
