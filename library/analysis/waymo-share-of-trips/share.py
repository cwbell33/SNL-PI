"""Waymo's share of trips in Phoenix and San Francisco: writes the three tables here and draws waymo_share.svg.

    python library/analysis/waymo-share-of-trips/share.py

San Francisco trips after December 2024 are estimated, because the state's public files stopped showing where trips start:
miles in the area divided by miles per trip in late 2024, the only quarter with both. The same step for all of California is
checked against the statewide count, which is still public. Needs matplotlib.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parent.parent / "datasets"
USE = DATA / "waymo-use-phoenix-san-francisco"
SF_TRIPS = 4380121          # all trips to, from and within San Francisco a day, by Bay Area residents, 2021 (city survey report)
MARICOPA = 4689558          # people, July 2025 (Census Bureau)
DAYS = {"03": 90, "06": 91, "09": 92, "12": 92}


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def save(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(name)
    for r in rows:
        print("  ", *r.values())


airport = {r["month"]: {k: int(v) for k, v in r.items() if k != "month"} for r in read(USE / "phoenix_airport.csv")}
rides = lambda r: r["waymo"] + r["uber_and_lyft"] + r["taxi"]
rows = []
for label, months in [("March to July", range(3, 8)), ("August to December", range(8, 13))]:
    for year in range(2022, 2027):
        part = [airport[f"{year}-{m:02d}"] for m in months if f"{year}-{m:02d}" in airport]
        if len(part) == len(months):
            t = {k: sum(p[k] for p in part) for k in ("waymo", "uber_and_lyft", "taxi")}
            rows.append({"months": label, "year": year, **t, "waymo_share": f"{t['waymo'] / sum(t.values()):.4f}"})
save("phoenix_airport_share.csv", rows)

state = {r["month"]: r for r in read(USE / "california_trips.csv")}
miles = {(r["quarter_end"], r["area"]): float(r["million_miles_this_quarter"]) * 1e6 for r in read(USE / "miles_by_area.csv") if r["million_miles_this_quarter"]}
since = {(r["quarter_end"], r["area"]): float(r["million_miles_since_2020"]) * 1e6 for r in read(USE / "miles_by_area.csv")}
quarter = lambda end: [f"{end[:4]}-{int(end[5:]) - i:02d}" for i in (2, 1, 0)]
late = [state[m] for m in quarter("2024-12")]
per_sf = miles["2024-12", "SAN_FRANCISCO"] / sum(int(r["san_francisco"]) + int(r["san_mateo"]) for r in late)
per_la = miles["2024-12", "LOS_ANGELES"] / sum(int(r["los_angeles"]) for r in late)
print(f"miles per trip, late 2024: San Francisco {per_sf:.2f}, Los Angeles {per_la:.2f}")
sf = []
for start, end in (("2023-09", "2023-12"), ("2024-01", "2024-03"), ("2024-04", "2024-06"), ("2024-07", "2024-09"), ("2024-10", "2024-12")):
    part = [state[m] for m in (quarter(end) if start != "2023-09" else quarter("2023-12"))]
    day = sum(int(r["san_francisco"]) for r in part) / DAYS[end[5:]]
    people = sum(int(r["passengers"]) for r in part) / sum(int(r["california"]) for r in part)
    sf.append({"quarter_end": end, "how": "counted", "trips_a_day": round(day), "trips_a_day_low": "", "trips_a_day_high": "", "share_of_all_trips": f"{day * people / SF_TRIPS:.4f}",
               "share_low": "", "share_high": "", "check_state_estimate_over_actual": ""})
for end in ("2025-03", "2025-06", "2025-09", "2026-03", "2026-06", "2026-09"):
    area = "SAN_FRANCISCO" if end < "2026" else "San Francisco"
    others = ["LOS_ANGELES"] if end < "2026" else ["San Mateo", "Santa Clara", "Los Angeles", "Orange"]
    a, b = miles[end, area] / per_sf, sum(miles.get((end, o), since.get((end, o), 0)) for o in others) / per_la  # an area listed for the first time counts in full
    ratio = (a + b) / sum(int(state[m]["california"]) for m in quarter(end))
    day = a / DAYS[end[5:]]
    # low: 13% fewer, the largest miss in the state check, and 1.25 people a trip; high: 13% more, and 1.63 (the lowest and highest recent counts)
    sf.append({"quarter_end": end, "how": "estimated", "trips_a_day": round(day), "trips_a_day_low": round(day * 0.87), "trips_a_day_high": round(day * 1.13),
               "share_of_all_trips": f"{day * 1.4 / SF_TRIPS:.4f}", "share_low": f"{day * 0.87 * 1.25 / SF_TRIPS:.4f}", "share_high": f"{day * 1.13 * 1.63 / SF_TRIPS:.4f}",
               "check_state_estimate_over_actual": f"{ratio:.3f}"})
save("san_francisco_share.csv", sf)

total = {r["area"]: int(r["vehicle_miles_per_day"]) for r in read(USE / "driving_totals.csv")}
region = {"San Francisco": total.pop("San Francisco County"), "Phoenix": sum(total.values())}
out = []
for city, areas in (("San Francisco", ("SAN_FRANCISCO", "San Francisco")), ("Phoenix", ("PHOENIX", "Maricopa"))):
    for end in ("2024-12", "2025-03", "2025-06", "2025-09", "2026-03", "2026-06", "2026-09"):
        day = next(miles[end, a] for a in areas if (end, a) in miles) / DAYS[end[5:]]
        out.append({"city": city, "quarter_end": end, "waymo_miles_a_day": round(day), "share_of_all_vehicle_miles": f"{day / region[city]:.5f}"})
save("share_of_driving.csv", out)
per_person = float(read(DATA / "nhts-2022-car-annual-miles" / "trips_per_person.csv")[1]["trips_per_person_per_day"])
ways = [miles[e, "Maricopa"] / DAYS[e[5:]] for e in ("2026-03", "2026-06", "2026-09")]
low, high = min(ways) / per_la, max(ways) / per_sf
print(f"Phoenix, 2026: {low:,.0f} to {high:,.0f} trips a day; of {MARICOPA * per_person:,.0f} trips by residents, {low * 1.25 / (MARICOPA * per_person):.2%} to {high * 1.63 / (MARICOPA * per_person):.2%}")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "svg.hashsalt": "waymo"})
BLUE, INK, GRAY = "#257de0", "#191919", "#666666"
fig, (p, s) = plt.subplots(1, 2, figsize=(10, 4.9))
odd = ("2026-01", "2026-02")
x = lambda m: int(m[:4]) + (int(m[5:]) - 0.5) / 12
months = [m for m in airport if m >= "2023"]
share = {m: 100 * airport[m]["waymo"] / rides(airport[m]) for m in months}
for part in ([m for m in months if m < "2026"], [m for m in months if m > "2026-02"]):
    p.plot([x(m) for m in part], [share[m] for m in part], color=BLUE, lw=2)
p.plot([x(m) for m in odd], [share[m] for m in odd], "o", mfc="white", mec=BLUE, ms=6)
p.annotate("January and February 2026\nlook doubtful", (x("2026-01"), share["2026-01"]), xytext=(2024.95, 1.2), color=GRAY, fontsize=9, arrowprops={"arrowstyle": "-", "color": GRAY, "lw": 0.8})
p.annotate(f"{share['2026-07']:.1f}%", (x("2026-07"), share["2026-07"]), xytext=(4, -3), textcoords="offset points", color=INK)
p.set_title("Phoenix airport: share of taxi,\nUber, Lyft and Waymo trips", loc="left", fontsize=11, color=INK)
p.set_ylim(0, 9)
p.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
qx = lambda e: int(e[:4]) + (int(e[5:]) - 1.5) / 12
for how, fill in (("counted", BLUE), ("estimated", "white")):
    part = [r for r in sf if r["how"] == how]
    s.bar([qx(r["quarter_end"]) for r in part], [100 * float(r["share_of_all_trips"]) for r in part], 0.18, color=fill, edgecolor=BLUE, lw=1.4, label=how.capitalize())
for r in sf:
    if r["share_low"]:
        s.plot([qx(r["quarter_end"])] * 2, [100 * float(r["share_low"]), 100 * float(r["share_high"])], color=INK, lw=1.2)
s.text(qx("2025-12"), 0.03, "no\ndata", ha="center", color=GRAY, fontsize=8.5)
s.set_title("San Francisco: share of all trips,\nby any means of travel", loc="left", fontsize=11, color=INK)
s.set_ylim(0, 1.2)
s.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}%")
s.legend(frameon=False, loc="upper left", fontsize=9.5)
for ax in (p, s):
    ax.set_xticks([2023, 2024, 2025, 2026], ["2023", "2024", "2025", "2026"], ha="left")
    ax.set_xlim(2022.95 if ax is p else 2023.6, 2027)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0, colors=INK)
    ax.yaxis.grid(True, color="#e6e6e6")
    ax.set_axisbelow(True)
fig.text(0.012, 0.945, "Waymo grew fast through 2025, then leveled off in both cities", fontsize=13.5, weight="bold", color=INK)
fig.text(0.012, 0.015, "Note the different scales. Lines on the right show the range of the estimate.\nSources: Phoenix Sky Harbor reports, to July 2026; California Public Utilities Commission and Waymo, to September 2026; city travel survey, 2021.", fontsize=8.5, color=GRAY)
fig.subplots_adjust(left=0.05, right=0.985, top=0.79, bottom=0.16, wspace=0.14)
fig.savefig(HERE / "waymo_share.svg", metadata={"Date": None})
if (USE / "raw").exists():
    fig.savefig(USE / "raw" / "chart.png", dpi=110)
