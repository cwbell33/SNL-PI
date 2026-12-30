"""Draw where_the_difference_comes_from.png from line_by_line.csv. Needs matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
rows = list(csv.DictReader(open(HERE / "line_by_line.csv", encoding="utf-8")))
INK, MORE, LESS, MUTE = "#101418", "#c2410c", "#1f6fb2", "#56616d"
fig, axes = plt.subplots(2, 1, figsize=(8.4, 8), dpi=160, sharex=True)
base = next(int(r["dollars_a_year"]) for r in rows if r["car"] == "Standard new car" and r["line"] == "Total")
for ax, car, title in ((axes[0], "Tesla Cybercab", "Tesla Cybercab, as sold in December 2026"), (axes[1], "Standard car with self-driving added", "A standard new car with self-driving added (not sold yet)")):
    mine = [r for r in rows if r["car"] == car and r["case"] == "middle"]
    steps, at = [("Standard new car", 0, base, INK, f"\\${base:,}")], base
    for r in mine[:-1]:
        d = int(r["difference_from_standard"])
        if d:
            steps.append((r["line"], min(at, at + d), abs(d), MORE if d > 0 else LESS, f"{'+' if d > 0 else '−'}\\${abs(d):,}"))
            at += d
    total = int(mine[-1]["dollars_a_year"])
    steps.append(("Self-driving car", 0, total, INK, f"\\${total:,}"))
    for i, (name, left, width, color, text) in enumerate(steps):
        ax.barh(i, width, left=left, color=color, height=.62)
        ax.text(left + width + 120, i, text, va="center", fontsize=9, color=INK, weight="bold" if color == INK else "normal")
    ax.set_yticks(range(len(steps)), [s[0] for s in steps], fontsize=9)
    ax.invert_yaxis(); ax.set_xlim(0, 17500); ax.set_title(title, loc="left", fontsize=10.5, weight="bold")
    ax.xaxis.set_major_formatter(lambda v, _: f"\\${v:,.0f}"); ax.grid(axis="x", color="#dde1e6"); ax.set_axisbelow(True); ax.tick_params(length=0)
    for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
axes[1].set_xlabel("Dollars a year at 15,000 miles")
fig.suptitle("For the Cybercab, the subscription is the extra cost. For a regular car, it's lost value", x=.012, ha="left", fontsize=11.5, weight="bold")
fig.text(.012, .01, "Orange adds to the standard car's cost; blue takes away. Middle case of three. Our estimates: no one has owned a self-driving car long enough to know.\n"
         "Sources: AAA Your Driving Costs 2026; iSeeCars 2026 resale study; Cybercab terms and charging price as reported in December 2026;\n"
         "Wadud (2017) for the added equipment, insurance and fuel; Washington's electric car fees, 2026.", fontsize=7.4, color=MUTE)
fig.tight_layout(rect=(0, .06, 1, .985))
fig.savefig(HERE / "where_the_difference_comes_from.png")
