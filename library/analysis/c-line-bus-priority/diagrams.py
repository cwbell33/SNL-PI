"""Diagrams for the C Line recommendation.

    python library/analysis/c-line-bus-priority/diagrams.py

After npv.py and counted_riders_check.py. Writes where_time_is_lost.png (from cline_stretches.csv), how_the_signal_works.png (a
drawing, not to scale) and net_value.png (from npv.csv). The map of the ramp comes from ramp_sketch.py in the market share analysis.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

HERE = Path(__file__).parent
SHARE = HERE.parent / "puget-sound-bus-route-market-share"
INK, SOFT, BLUE, ORANGE, RAMP = "#191919", "#666666", "#257de0", "#f47230", ("#76aeee", "#257de0", "#0f4a8f")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK})


def clean(ax):
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)


def where():
    d = pd.read_csv(SHARE / "cline_stretches.csv").set_index(["stretch", "direction"])
    names = [("south_lake_union", "South Lake Union\n(Westlake Ave)"), ("denny_to_3rd", "Denny Way to 3rd\n(Blanchard, Lenora)"), ("third_ave", "3rd Ave"),
             ("bridge_sr99", "West Seattle Bridge,\nSR 99, Alaskan Way"), ("waterfront_avalon", "Avalon Way and\nwaterfront blocks")]
    cols = [("north", "peak", "Northbound, morning\n(6:45 to 8:45 a.m.)"), ("north", "pm", "Northbound, afternoon\n(3:00 to 6:30 p.m.)"), ("south", "pm", "Southbound, afternoon\n(3:00 to 6:30 p.m.)")]
    fig, axes = plt.subplots(1, 3, figsize=(11, 5.2), dpi=150, sharey=True, sharex=True)
    y = [4, 3, 2, 1, 0]
    for ax, (way, part, title) in zip(axes, cols):
        v = [d.loc[(k, way), part] for k, _ in names]
        ax.barh(y, v, height=.42, color=BLUE)
        for a, b in zip(y, v):
            ax.text(b + .07, a, f"{b:.1f}", va="center", fontsize=10)
        ax.set_title(f"{title}\n{sum(v):.1f} minutes lost in all", loc="left", fontsize=10.5)
        ax.set(xlim=(0, 3.4), xticks=[0, 1, 2, 3], ylim=(-.6, 4.6))
        ax.grid(axis="x", color="#e6e6e6", lw=.8)
        ax.set_axisbelow(True)
        clean(ax)
    axes[0].set_yticks(y, [n for _, n in names])
    axes[1].set_xlabel("Minutes lost per one-way trip")
    fig.suptitle("Half the time lost on the morning trip downtown is lost at the West Seattle Bridge", x=.02, ha="left", fontsize=14, fontweight="bold")
    fig.text(.02, .02, "Stretches run north to south. Minutes lost: scheduled time beyond trips leaving 10 p.m. to 6 a.m. Source: King County Metro timetable (GTFS), cline_stretches.csv.", fontsize=8, color=SOFT)
    fig.subplots_adjust(left=.17, right=.98, top=.78, bottom=.15, wspace=.12)
    fig.savefig(HERE / "where_time_is_lost.png")


def vehicle(ax, x, y, bus=False):
    w, h = (1.15, .34) if bus else (.5, .28)
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=.07", fc=BLUE if bus else "#8c8c8c", ec="white", lw=1, zorder=5))
    if bus:
        ax.text(x, y, "BUS", color="white", ha="center", va="center", fontsize=7.5, fontweight="bold", zorder=6)


def signal():
    fig, axes = plt.subplots(2, 1, figsize=(11, 5.6), dpi=150)
    for ax, new in zip(axes, (False, True)):
        ax.set(xlim=(0, 16), ylim=(-.8, 1.75), aspect="equal", xticks=[], yticks=[])
        clean(ax)
        ax.add_patch(Rectangle((0, 0), 7.6, 1.3, fc="#ededed", ec="none"))
        ax.add_patch(Rectangle((0, .68), 7.6, .62, fc="#f6d3c2", ec="none"))
        ax.add_patch(Rectangle((7.6, 0), 6.1, .62, fc="#ededed", ec="none"))
        ax.add_patch(Rectangle((13.7, 0), 2.3, .62, fc="#dcdcdc", ec="none"))
        ax.plot([0, 7.6], [.65, .65], color="white", lw=2)
        ax.text(0, 1.42, "Bus lane on the bridge", fontsize=9, color=SOFT)
        ax.text(0, -.28, "Exit lane for cars", fontsize=9, color=SOFT)
        ax.text(8.0, -.28, "One-lane ramp, about 2,400 feet", fontsize=9, color=SOFT)
        ax.text(13.7, -.28, "Northbound SR 99", fontsize=9, color=SOFT)
        if not new:
            ax.set_title("Today: buses leave their lane and wait in the ramp queue", loc="left", fontsize=11, fontweight="bold")
            for x in (4.7, 5.4, 6.1, 6.8, 7.5, 8.2, 10.35, 11.05, 11.75, 12.45, 13.15):
                vehicle(ax, x, .31)
            vehicle(ax, 9.28, .31, True)
            vehicle(ax, 5.9, .99, True)
        else:
            ax.set_title("With a buses-first signal: cars wait on the exit lane, buses go first", loc="left", fontsize=11, fontweight="bold")
            for x in (1.9, 2.6, 3.3, 4.0, 4.7, 5.4, 6.1, 6.8):
                vehicle(ax, x, .31)
            for x in (11.4, 13.2):
                vehicle(ax, x, .31)
            vehicle(ax, 9.3, .31, True)
            vehicle(ax, 5.6, .99, True)
            ax.plot([7.3, 7.3], [.03, .62], color=ORANGE, lw=4, zorder=7)
            ax.annotate("Signal holds cars briefly", (7.3, .62), (8.1, 1.45), fontsize=9.5, fontweight="bold", va="center", arrowprops=dict(arrowstyle="-", color=INK, lw=.8))
            ax.annotate("", (8.55, .42), (6.3, .99), arrowprops=dict(arrowstyle="->", color=BLUE, lw=2, connectionstyle="arc3,rad=-.15"), zorder=4)
            ax.text(1.0, -.62, "The risk: if this queue grows past about 2,200 feet, it reaches the bridge's through lanes.", fontsize=9, color=INK)
    fig.suptitle("How buses could skip the queue for northbound SR 99", x=.02, ha="left", fontsize=14, fontweight="bold")
    fig.text(.02, .02, "Drawing of an idea, not to scale and not an engineering design. The number of vehicles is illustrative. Lengths: OpenStreetMap contributors (ODbL).", fontsize=8, color=SOFT)
    fig.subplots_adjust(left=.02, right=.98, top=.87, bottom=.05, hspace=.2)
    fig.savefig(HERE / "how_the_signal_works.png")


def net():
    n = pd.read_csv(HERE / "npv.csv")
    n = n[(n.riders_from == "counted riders") & n.future.str.contains("2039") & (n.cost == "middle") & (n.discount_rate == .07)]
    p = n.pivot(index="fix", columns="lost_time_recovered_pct", values="npv_million")
    names = {"3rd": "3rd Ave: signals and\nfaster boarding", "Buses-first": "Bridge: buses-first\nsignal", "Avalon": "Avalon Way: queue jumps\nand short bus lanes", "Westlake": "Westlake Ave: finish and\nenforce bus lanes",
             "Blanchard": "Blanchard and Lenora:\nbus priority"}
    fig, ax = plt.subplots(figsize=(11, 5.4), dpi=150)
    for i, k in enumerate(names):
        r = p[p.index.str.startswith(k)].iloc[0]
        y = len(names) - 1 - i
        ax.plot([r[25], r[75]], [y, y], color="#cccccc", lw=2, zorder=1)
        for q, c in zip((25, 50, 75), RAMP):
            ax.scatter(r[q], y, s=95, color=c, edgecolor="white", lw=1.5, zorder=3, label={25: "A quarter of lost time recovered", 50: "Half", 75: "Three quarters"}[q] if not i else None)
        f = lambda v: f"{'+' if v > 0 else '−'}${abs(v):.1f}M"
        ax.text(max(r[75], 0) + .35, y, f"{f(r[25])} / {f(r[50])} / {f(r[75])}", va="center", fontsize=9.5)
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(range(len(names)), list(names.values())[::-1])
    ax.set(xlim=(-5, 11), ylim=(-.6, 4.6), xlabel="Net present value, $ million (right of the line: worth more than it costs)")
    ax.set_xticks([-5, 0, 5, 10])
    ax.grid(axis="x", color="#e6e6e6", lw=.8)
    ax.set_axisbelow(True)
    clean(ax)
    fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.015, .925), ncol=3, frameon=False, fontsize=9.5)
    fig.suptitle("Only 3rd Ave and the bridge signal pay off if half the lost time comes back", x=.02, ha="left", fontsize=14, fontweight="bold")
    fig.text(.02, .02, "Lost time leaves out boarding. Middle cost estimate, 30 years at 7%, counted riders (spring and summer 2026), West Seattle buses changed in 2039. Our estimates. Source: npv.csv.", fontsize=8, color=SOFT)
    fig.subplots_adjust(left=.19, right=.98, top=.85, bottom=.17)
    fig.savefig(HERE / "net_value.png")


if __name__ == "__main__":
    where()
    signal()
    net()
