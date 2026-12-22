"""Draw what each change does for Route 62 riders and for drivers, and a map of the signals and stops.

    python library/analysis/route-62-simulation/chart.py

After value.py. Writes what_works.png and where.png.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import sumolib  # noqa: E402

import simulate as sim  # noqa: E402

HERE = Path(__file__).parent
BLUE, ORANGE, GRAY, INK, SOFT = "#257de0", "#f47230", "#b4b4b4", "#191919", "#666666"
ROWS = [("hold only, stops moved", "Hold greens at 9 signals,\nmove 3 stops past the signal"), ("hold only", "Hold greens at 9 signals"), ("nine signals", "Same 9 signals, also cutting\ncross-street greens short"),
        ("early priority", "Hold and cut short\nat all 14 signals"), ("stops moved", "Move 3 stops only"), ("faster boarding", "Board a third faster only\n(assumed)"),
        ("one stop fewer", "Drop 1 stop each way\non Stone Way only"), ("sensors", "Sensors at 2 fixed-time\nsignals only")]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK})
NUDGE = {"Stone Way at N 40th St": 6, "Stone Way at Bridge Way": -6, "Fremont Pl": 9, "N 34th St": -9, "Roy St": 4, "Mercer St": -3}  # label shifts, points


def bars():
    v = pd.read_csv(HERE / "value.csv").set_index("option")
    r = pd.read_csv(HERE / "results.csv", dtype={"route": str})
    fig, ax = plt.subplots(1, 2, figsize=(9.6, 5.6), sharey=True, gridspec_kw={"wspace": .08, "left": .24, "right": .97, "top": .84, "bottom": .15})
    trips = {("north", "AM"): 12, ("north", "MID"): 27, ("north", "PM"): 20, ("south", "AM"): 21, ("south", "MID"): 25, ("south", "PM"): 14}  # weekday trips, as in value.py
    for i, (o, _) in enumerate(ROWS):
        x = r[(r.option == o) & (r.route == "62")]
        w = [trips[d, p] for d, p in zip(x.direction, x.part)]
        se = sum((a * b) ** 2 for a, b in zip(w, x.standard_error)) ** .5 / sum(w)
        for a, m, e, form in ((ax[0], v.loc[o, "route_62_minutes_saved_a_trip"], se, "{:.1f}"), (ax[1], v.loc[o, "car_hours_added_a_weekday"], v.loc[o, "car_hours_se"], "{:.0f}")):
            a.barh(i, m, .56, color=BLUE if i == 0 else GRAY, zorder=2)
            a.plot([m - 2 * e, m + 2 * e], [i, i], color=INK, lw=1, zorder=3)
            a.text(max(m + 2 * e, 0) + (.05 if a is ax[0] else 18), i, form.format(m + 0).replace("-", "−").replace("−0.0", "0.0"), va="center", color=INK)
    ax[0].set_yticks(range(len(ROWS)), [n for _, n in ROWS])
    ax[0].invert_yaxis()
    ax[0].set_title("Minutes saved per Route 62 trip", loc="left", fontsize=10)
    ax[1].set_title("Hours of delay added for drivers, per weekday", loc="left", fontsize=10)
    ax[0].set_xlim(-.35, 1.9)
    ax[1].set_xlim(-190, 1000)
    for a in ax:
        a.axvline(0, color=SOFT, lw=.8, zorder=1)
        a.grid(axis="x", color="#e8e8e8", lw=.7, zorder=0)
        a.tick_params(length=0)
        a.spines[:].set_visible(False)
    fig.text(.02, .945, "In simulation, holding greens speeds Route 62 without slowing drivers", fontsize=13, weight="bold")
    fig.text(.02, .905, "Simulated weekday, Harrison St to N 45th St, compared with today's signals and stops", color=SOFT)
    fig.text(.02, .025, "Bars: average of 12 simulated runs for each part of the day (4 runs for all 14 signals). Black lines: 95% range from run to run; other model error is not included.\n"
             "Source: our simulation, with City of Seattle traffic counts (2015 to 2026), Metro's timetable and rider counts, and OpenStreetMap streets. December 2026.", fontsize=7.2, color=SOFT)
    fig.savefig(HERE / "what_works.png", dpi=170)


def where():
    net = sumolib.net.readNet(str(HERE / "raw" / "corridor.net.xml"))
    routes = json.loads((HERE / "raw" / "buses.json").read_text())
    fig, ax = plt.subplots(figsize=(7, 9))
    fig.subplots_adjust(left=.02, right=.98, top=.915, bottom=.06)
    for e in net.getEdges():
        ax.plot(*zip(*e.getShape()), color="#e3e3e3", lw=1, zorder=1)
    for b in routes:
        if b["route"] == "62":
            for i in b["edges"]:
                ax.plot(*zip(*net.getEdge(i).getShape()), color="#8a8a8a", lw=2.4, zorder=2)
            for s in b["stops"]:
                if f"{s[1]}|{b['direction']}" in sim.FAR:
                    x, y = sumolib.geomhelper.positionAtShapeOffset(net.getEdge(s[2]).getShape(), s[3])
                    side = 1 if b["direction"] == "0" else -1
                    ax.plot(x + 14 * side, y, "D", ms=7, color=ORANGE, mec="white", mew=1.2, zorder=5)
                    ax.annotate(f"{'North' if side > 0 else 'South'}bound stop", (x, y), xytext=(-14, 0), textcoords="offset points", ha="right", va="center", color=SOFT, fontsize=8)
    seen = set()
    for t in net.getTrafficLights():
        n = sim.label(t.getID())[0]
        if n not in sim.ALL or n in seen:
            continue
        seen.add(n)
        c = [k[0].getEdge().getToNode().getCoord() for k in t.getConnections()]
        x, y = sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)
        on = n in sim.NINE
        ax.plot(x, y, "o", ms=10 if on else 8, color=BLUE if on else "white", mec="white" if on else SOFT, mew=1.4, zorder=4)
        ax.annotate(n.replace("Stone Way at ", ""), (x, y), xytext=(11, NUDGE.get(n, 0)), textcoords="offset points", va="center", fontsize=8.5, color=INK if on else SOFT, weight="bold" if on else "normal", zorder=6)
    ax.plot([], [], "o", ms=9, color=BLUE, label="Hold the green for buses (9)")
    ax.plot([], [], "o", ms=8, color="white", mec=SOFT, mew=1.4, label=f"Leave as is ({len(seen) - 9})")
    ax.plot([], [], "D", ms=7, color=ORANGE, label="Move the stop past the signal (3)")
    ax.plot([], [], color="#8a8a8a", lw=2.4, label="Route 62")
    ax.legend(loc="center left", bbox_to_anchor=(0, .33), frameon=False, fontsize=9)
    ax.set_aspect("equal")
    a, b = ax.get_xlim()
    ax.set_xlim(a - 1100, b + 250)
    ax.axis("off")
    x0, y0 = ax.get_xlim()[0] + 60, ax.get_ylim()[0] + 250
    ax.plot([x0, x0 + 402.3], [y0, y0], color=INK, lw=2)
    ax.text(x0, y0 + 25, "¼ mile", fontsize=8)
    fig.text(.03, .955, "Nine signals and three stops to change on Route 62", fontsize=13, weight="bold")
    fig.text(.03, .93, "Dexter Ave, the Fremont Bridge and Stone Way", color=SOFT)
    fig.text(.03, .02, "Streets © OpenStreetMap contributors, retrieved December 2026. North is up; UTM zone 10 projection.\nShows the simulated area only, Denny Way to N 45th St. Signals and stops chosen from our simulation.", fontsize=7.2, color=SOFT)
    fig.savefig(HERE / "where.png", dpi=160)


if __name__ == "__main__":
    bars()
    where()
