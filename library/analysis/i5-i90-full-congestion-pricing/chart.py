"""Draw figure-profiles.png from profiles.csv: trip times today and with tolls, and the toll, through the peak.

Needs Python 3.9+ and matplotlib. Run from the repository folder, after model.py:

    python library/analysis/i5-i90-full-congestion-pricing/chart.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
SHOW = [("I-5", "Federal Way to Seattle", "Morning"), ("I-90", "Issaquah to Seattle", "Morning")]
NOW, PRICED = "#D55E00", "#0072B2"  # colorblind-safe

with open(HERE / "profiles.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

fig, ax = plt.subplots(2, 2, figsize=(9, 6.2), sharex=True, sharey="row", gridspec_kw={"height_ratios": [3, 2]})
for j, key in enumerate(SHOW):
    r = [x for x in rows if (x["highway"], x["commute"], x["time_of_day"]) == key and "05:00" <= x["departure"] < "11:30"]
    h = [int(x["departure"][:2]) + int(x["departure"][3:]) / 60 for x in r]
    ax[0, j].plot(h, [float(x["minutes_now"]) for x in r], color=NOW, lw=2.2, label="Today (model fitted to 2024)")
    ax[0, j].plot(h, [float(x["minutes_priced"]) for x in r], color=PRICED, lw=2.2, ls="--", label="Every general lane tolled")
    ax[1, j].step(h, [float(x["toll"]) for x in r], where="post", color=PRICED, lw=2)
    ax[0, j].set_title(f"{key[0]}, {key[1]}", loc="left", fontsize=11)
    ax[1, j].set_xlabel("Departure time (a.m.)")
    ax[1, j].set_xticks(range(5, 12), [f"{x}:00" for x in range(5, 12)])
    for a in ax[:, j]:
        a.grid(alpha=0.25)
        a.spines[["top", "right"]].set_visible(False)
ax[0, 0].set_ylabel("Trip time (minutes)")
ax[1, 0].set_ylabel("Toll, whole trip (2024 $)")
ax[0, 0].set_ylim(0)
ax[1, 0].set_ylim(0)
ax[0, 1].legend(frameon=False, fontsize=9, loc="upper right")
fig.suptitle("In the model, tolls that vary by half hour clear most of the queue", x=0.01, ha="left", fontsize=12.5)
fig.text(0.01, 0.005, "SNL Policy Institute model, main case: delay is a queue behind a bottleneck. Weekday mornings. Fitted to WSDOT 2024 "
         "travel times\n(Multimodal Mobility Dashboard, retrieved 2026-12-22), with driver preferences from Cook and Li (2025). "
         "Carpool lanes not modelled.", fontsize=8, color="#444")
fig.tight_layout(rect=(0, 0.05, 1, 0.97))
fig.savefig(HERE / "figure-profiles.png", dpi=150)
