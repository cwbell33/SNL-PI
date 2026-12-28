"""Waymo's share of trips in Phoenix and San Francisco: writes the five tables here and draws waymo_share.svg and
waymo_and_households.svg.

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

# Waymo cars against households with a car. Cars in 2026 are miles a day divided by miles per car: the low rate is the Bay Area's in
# January to March 2025, when a state filing lists 808 cars; the high rate is the whole country's in April to June 2026.
homes = {(r["area"], r["year"]): r for r in read(USE / "households.csv")}
fleet = {(r["area"], r["month"]): int(r["cars"]) for r in read(USE / "fleet.csv")}
BAY = ("San Francisco County", "San Mateo County", "Santa Clara County")
with_car = lambda areas, year: sum(int(homes[a, year]["with_a_car"]) for a in areas)
slow = miles["2025-03", "SAN_FRANCISCO"] / DAYS["03"] / fleet["California pilot filing", "2025-03"]
fast = miles["2026-06", "All Locations (mileage blended)"] / DAYS["06"] / fleet["United States", "2026-06"]
print(f"miles a day per car: {slow:.0f} to {fast:.0f}; the 875 cars in August 2025 give {miles['2025-09', 'SAN_FRANCISCO'] / DAYS['09'] / 875:.0f}")
ratio = []
def compare(area, when, how, low, high, base):
    ratio.append({"area": area, "when": when, "how": how, "cars_low": round(low), "cars_high": round(high), "households_with_a_car": base, "per_1000_low": f"{1000 * low / base:.2f}",
                  "per_1000_high": f"{1000 * high / base:.2f}", "households_per_waymo_low": round(base / high), "households_per_waymo_high": round(base / low)})
for month in ("2024-02", "2024-05", "2024-08", "2024-11", "2025-03"):
    n = fleet["California pilot filing", month]
    compare("San Francisco Bay Area", month, "counted", n, n, with_car(BAY, month[:4]))
compare("San Francisco Bay Area", "2025-08", "counted", 875, 875, with_car(BAY, "2025"))
compare("Phoenix", "2025-11", "press estimates", fleet["Phoenix", "2025-09"], fleet["Phoenix", "2025-11"], with_car(["Maricopa County"], "2025"))
for area, key, base in (("San Francisco Bay Area", "San Francisco Bay Area", BAY), ("San Francisco city", "San Francisco", BAY[:1])):
    day = miles["2026-09", key] / DAYS["09"]
    compare(area, "2026-09", "estimated from miles", day / fast, day / slow, with_car(base, "2025"))
day = miles["2026-09", "Maricopa"] / DAYS["09"]  # Phoenix cars drive farther each day, so its low end is the latest press count
compare("Phoenix", "2026-09", "press estimate to miles", fleet["Phoenix", "2025-11"], day / fast, with_car(["Maricopa County"], "2025"))
save("waymos_per_household.csv", ratio)
seattle = sum(int(r["homes"]) for r in read(DATA / "seattle-homes-and-cars" / "homes_and_cars.csv") if r["home"] == "All homes" and r["cars"] != "No car")
city = next(r for r in ratio if r["area"] == "San Francisco city")
print(f"Seattle has {seattle:,} households with a car; at San Francisco's rate that is {seattle * float(city['per_1000_low']) / 1000:,.0f} to {seattle * float(city['per_1000_high']) / 1000:,.0f} Waymos")
trips = sf[-1]["trips_a_day"]
print(f"San Francisco: {trips * fast / (miles['2026-09', 'San Francisco'] / DAYS['09']):.0f} to {trips * slow / (miles['2026-09', 'San Francisco'] / DAYS['09']):.0f} trips a car a day. At two rides a day each, all of Waymo's trips cover {trips / 2:,.0f} households, {trips / 2 / with_car(BAY[:1], '2025'):.1%} of those with a car")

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

fig, (p, s) = plt.subplots(1, 2, figsize=(10, 4.9))
bay = [r for r in ratio if r["area"] == "San Francisco Bay Area"]
for r in bay:
    low, high = float(r["per_1000_low"]), float(r["per_1000_high"])
    counted = r["how"] == "counted"
    mid = (low + high) / 2
    p.bar(x(r["when"]), mid, 0.16, color=BLUE if counted else "white", edgecolor=BLUE, lw=1.4, label="Counted" if r is bay[0] else None if counted else "Estimated")
    if not counted:
        p.plot([x(r["when"])] * 2, [low, high], color=INK, lw=1.2)
    p.text(x(r["when"]), high + 0.03, f"{low:.1f}" if counted else f"{low:.1f} to {high:.1f}", ha="center", color=INK, fontsize=9.5)
p.set_title("Waymos for every 1,000 households\nwith a car, San Francisco Bay Area", loc="left", fontsize=11, color=INK)
p.set_xlim(2023.9, 2027)
p.set_ylim(0, 2)
p.set_xticks([2024, 2025, 2026], ["2024", "2025", "2026"], ha="left")
p.legend(frameon=False, loc="upper left", fontsize=9.5)
for area, name, color in ((BAY[0], "San Francisco", BLUE), ("King County", "King County, no Waymo service", GRAY), ("Maricopa County", "Phoenix area", "#f47230")):
    pts = [(int(y), 100 * float(r["share_without_a_car"]), 100 * float(r["plus_or_minus"])) for (a, y), r in homes.items() if a == area]
    solid = [q for q in pts if q[0] > 2020]
    if len(solid) < len(pts):
        s.plot([pts[0][0], solid[0][0]], [pts[0][1], solid[0][1]], color=color, lw=1.4, ls=":")
    s.plot([q[0] for q in solid], [q[1] for q in solid], color=color, lw=2)
    s.errorbar([q[0] for q in pts], [q[1] for q in pts], [q[2] for q in pts], fmt="o", ms=5, color=color, elinewidth=1)
    s.text(2019 if area != "King County" else 2021, pts[0][1] + (3.4 if area == "King County" else 2.1), name, color=INK, fontsize=9.5)
s.set_title("Share of households without a car", loc="left", fontsize=11, color=INK)
s.set_ylim(0, 40)
s.set_xlim(2018.7, 2025.4)
s.set_xticks([2019, 2021, 2022, 2023, 2024, 2025])
s.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
for ax in (p, s):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0, colors=INK)
    ax.yaxis.grid(True, color="#e6e6e6")
    ax.set_axisbelow(True)
fig.text(0.012, 0.945, "Waymos are still rare, and the share of households without a car matches 2019", fontsize=13.5, weight="bold", color=INK)
fig.text(0.012, 0.015, "Lines show the range or margin of error. No standard census release for 2020. Bay Area here is San Francisco, San Mateo and Santa Clara counties.\nSources: state filings by Waymo, 2024 to 2025; Waymo miles, September 2026; Census Bureau, 2019 to 2025.", fontsize=8.5, color=GRAY)
fig.subplots_adjust(left=0.05, right=0.985, top=0.79, bottom=0.16, wspace=0.14)
fig.savefig(HERE / "waymo_and_households.svg", metadata={"Date": None})
if (USE / "raw").exists():
    fig.savefig(USE / "raw" / "chart2.png", dpi=110)
