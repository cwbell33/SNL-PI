"""Draw forecast.png from forecast.csv. Needs matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
rows = list(csv.DictReader(open(HERE / "forecast.csv", encoding="utf-8")))
fig, ax = plt.subplots(figsize=(8, 4.8), dpi=160)
for path, name, color, width in (("slow", "Slow", "#56616d", 1.6), ("fast", "Fast", "#56616d", 1.6), ("middle", "Middle", "#101418", 3)):
    pts = [(int(r["year"]), float(r["dollars_per_mile_driven"])) for r in rows if r["path"] == path]
    ax.plot(*zip(*pts), color=color, lw=width)
    ax.annotate(f"{name}, \\${pts[-1][1]:.2f}", pts[-1], xytext=(10, -4), textcoords="offset points", color=color, weight="bold" if path == "middle" else "normal")
# from estimates.csv
for year, value, who, dx, dy in ((2028, .99, "Morgan Stanley", 9, -5), (2030, 1, "Goldman Sachs 2024: under \\$1", -45, 14), (2035, 1, "Goldman Sachs 2026: under \\$1", -150, 6), (2035, 1.295, "BCG and McKinsey", -105, 6)):
    ax.plot(year, value, "o", ms=7, mfc="#ffd84a", mec="#101418")
    ax.annotate(who, (year, value), xytext=(dx, dy), textcoords="offset points", fontsize=8.5)
ax.set(ylim=(0, 1.5), xlim=(2025.8, 2036.6), xticks=range(2026, 2036), ylabel="Dollars per mile driven (today's dollars)")
ax.yaxis.set_major_formatter(lambda v, _: f"\\${v:.2f}")
ax.grid(axis="y", color="#dde1e6"); ax.set_axisbelow(True)
for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
ax.set_title("Cost to run a driverless taxi: three what-if paths", loc="left", weight="bold")
fig.text(.01, .01, "Dots: published forecasts, which count costs differently. Source: our calculator, from Waymo figures of December 2026 and outside estimates.", fontsize=7.5, color="#56616d")
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(HERE / "forecast.png")
