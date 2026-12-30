"""Draw figure-diversion.png from results.csv and roads.csv: where drivers go, and which roads gain traffic.

Needs Python 3.9+ and matplotlib. Run from the repository folder, after run.py report:

    python library/analysis/i5-i90-toll-diversion/chart.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
FULL, HALF = "#0072B2", "#E69F00"  # colorblind-safe
CASES = (("toll100", "Full toll", FULL), ("toll50", "Half toll", HALF))
WENT = [("moved_to_other_roads", "Other roads"), ("left_outside_5_to_10", "Before 5 or after 10 a.m."),
        ("stopped_driving_otherwise", "Gave up the drive"), ("moved_to_transit", "Transit")]


def read(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


results = {r["case"]: r for r in read("results.csv")}
roads, busiest = {}, {}
for r in read("roads.csv"):  # each road in the direction that changes most under the full toll
    key = f"{r['road']}, {r['direction']}"
    roads[r["case"], key] = float(r["change_pct"])
    if r["case"] == "toll100" and abs(float(r["change"])) > abs(busiest.get(r["road"], (0, ""))[0]):
        busiest[r["road"]] = (float(r["change"]), key)
names = sorted((k for _, k in busiest.values()), key=lambda n: roads["toll100", n])

fig, ax = plt.subplots(1, 2, figsize=(11, 5.4), gridspec_kw={"width_ratios": [1, 1.3]})
for k, (case, label, color) in enumerate(CASES):
    at = [i + (0.2 if k == 0 else -0.2) for i in range(len(WENT))][::-1]
    x = [100 * float(results[case][w]) / float(results[case]["drivers_using_tolled_roads_before"]) for w, _ in WENT]
    ax[0].barh(at, x, 0.38, color=color, label=label)
    for a, b in zip(at, x):
        ax[0].text(max(b, 0) + 0.15, a, f"{b:.1f}%", va="center", fontsize=8.5)
    x = [roads[case, n] for n in names]
    at = [i + (0.2 if k == 0 else -0.2) for i in range(len(names))]
    ax[1].barh(at, x, 0.38, color=color)
    for a, b in zip(at, x):
        ax[1].text(b + (0.4 if b >= 0 else -0.4), a, f"{b:+.1f}%", va="center", ha="left" if b >= 0 else "right", fontsize=8.5)
ax[0].set_yticks(range(len(WENT))[::-1], [n for _, n in WENT])
ax[0].set_xlabel("Share of drivers who used I-5 or I-90 (%)")
ax[0].set_title("Where drivers leaving I-5 and I-90 go", loc="left", fontsize=11)
ax[1].set_yticks(range(len(names)), names)
ax[1].set_xlabel("Change in vehicles (%)")
ax[1].set_title("Traffic on major roads, by direction", loc="left", fontsize=11)
for a in ax:
    a.axvline(0, color="black", lw=0.8)
    a.grid(axis="x", alpha=0.25)
    a.set_axisbelow(True)
    a.margins(x=0.2)
    a.spines[["top", "right"]].set_visible(False)
ax[0].legend(frameon=False, fontsize=9, loc="lower right")
fig.text(0.01, 0.01, "SNL Policy Institute model. Weekdays, 5 to 10 a.m., I-5 and I-90 tolled toward Seattle. Fitted to WSDOT travel times (2024) and counts (2025), and to what "
         "happened\nwhen SR 520 was tolled (2011-2012). Commuters from Census LODES (2024) and our commute model.", fontsize=7.5, color="#444")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(HERE / "figure-diversion.png", dpi=160)
