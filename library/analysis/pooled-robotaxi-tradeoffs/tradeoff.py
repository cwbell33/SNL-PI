"""Turns the simulated days in runs.csv into the trade-off tables and chart. Needs matplotlib. Seconds.

    python library/analysis/pooled-robotaxi-tradeoffs/tradeoff.py

Writes tradeoff.csv (each pooled run against the same day with every ride alone) and pooling.svg.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "datasets"
COST_PER_MILE = 1.16   # ../driverless-taxi-cost-forecast/README.md: what a robotaxi mile costs to provide now, empty miles included
PEOPLE = 1.30          # people per ride: seattle_trips.py, people's trips divided by groups' trips
read = lambda p: list(csv.DictReader(open(p)))
values = {r["subcategory"] or r["category"][:7]: float(r["dollars_per_person_hour_2023"]) for r in read(DATA / "usdot-value-of-travel-time" / "value_of_travel_time.csv")}
RIDING, WAITING = values["Personal"], values["Walking"]

runs = read(HERE / "runs.csv")
SAME = ("rides", "idle_cars_wait", "seed", "days_growing", "wait_weight")
alone = {tuple(r[k] for k in SAME): r for r in runs if float(r["longest_extra_minutes"]) == 0}
rows = []
for r in runs:
    if float(r["longest_extra_minutes"]) == 0:
        continue
    a = alone[tuple(r[k] for k in SAME)]
    d = lambda k: float(r[k]) - float(a[k])
    cut = lambda k: f"{d(k) / float(a[k]):.3f}"
    ride, wait, miles = d("average_extra_ride"), d("average_wait"), -d("vehicle_miles_per_ride")
    time = PEOPLE * (ride * RIDING + wait * WAITING) / 60
    rows.append({**{k: r[k] for k in ("rides", "willing_to_share", "longest_extra_minutes", "parties_at_once", "idle_cars_wait", "seed", "days_growing", "wait_weight", "matched_share")},
                 "change_in_cars": cut("cars"), "change_in_miles": cut("vehicle_miles_per_ride"), "change_in_empty_miles": cut("empty_miles_per_ride"),
                 "empty_share_alone": a["empty_share"], "empty_share_pooled": r["empty_share"], "change_in_cars_parked_midday": cut("parked_midday"), "change_in_cars_parked_at_night": cut("parked_night"),
                 "extra_ride_minutes": f"{ride:.2f}", "extra_wait_minutes": f"{wait:.2f}", "miles_saved_per_ride": f"{miles:.2f}",
                 "running_cost_saved_per_ride": f"{miles * COST_PER_MILE:.2f}", "riders_time_lost_per_ride": f"{time:.2f}"})
with open(HERE / "tradeoff.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(*r.values())

pick = lambda **q: next(r for r in runs if all(r[k] == str(v) for k, v in {"rides": 20000, "willing_to_share": 1, "parties_at_once": 2, "seed": 1, "days_growing": 4, "wait_weight": 0.25, **q}.items()))
base = pick(longest_extra_minutes=0, idle_cars_wait="at the curb")
print("alone, curb to lots:", {k: pick(longest_extra_minutes=0, idle_cars_wait="in lots")[k] for k in ("cars", "vehicle_miles_per_ride", "empty_miles_per_ride")})
month = [r for r in read(DATA / "waymo-california-monthly-miles" / "monthly.csv") if r["month"] in ("2026-04", "2026-05", "2026-06")]
trips = sum(float(r["trips"]) for r in month)
print("Waymo in California, April to June 2026, miles per trip:", {k: round(sum(float(r[k]) for r in month) / trips, 2) for k in ("miles_no_trip", "miles_to_pickup", "miles_with_passenger")})
pooled = pick(longest_extra_minutes=5, idle_cars_wait="at the curb")
real = {r["year"]: r for r in read(DATA / "chicago-pooled-rides" / "same_trips.csv")}
for year, r in real.items():  # the same ledger if matched riders lost as much time as Chicago's did
    lost = float(pooled["matched_share"]) * float(r["extra_minutes"])
    wait = float(pooled["average_wait"]) - float(base["average_wait"])
    print(f"with Chicago's {year} delay: {lost:.1f} minutes a ride, ${PEOPLE * (lost * RIDING + wait * WAITING) / 60:.2f} of riders' time")
change = lambda f: f(pooled) / f(base)
loaded, empty = change(lambda r: float(r["vehicle_miles_per_ride"]) - float(r["empty_miles_per_ride"])), change(lambda r: float(r["empty_miles_per_ride"]))
idle, pickup, riders = (sum(float(r[k]) for r in month) / trips for k in ("miles_no_trip", "miles_to_pickup", "miles_with_passenger"))
for what, f in (("stay the same", 1), ("fall with the number of cars", change(lambda r: float(r["cars"])))):
    new = [idle * f, pickup * empty, riders * loaded]
    print(f"Waymo's California miles if all rides were pooled and miles between trips {what}: {sum(new) / (idle + pickup + riders) - 1:.1%}, empty {sum(new[:2]) / sum(new):.0%}")
lots = pick(longest_extra_minutes=0, idle_cars_wait="in lots")
more = 20000 * (float(lots["vehicle_miles_per_ride"]) - float(base["vehicle_miles_per_ride"]))
print(f"lots instead of curbs, all rides alone: {more:,.0f} more miles a day, {more / float(base['parked_midday']):.0f} for each midday curb space freed")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["svg.hashsalt"] = "snl-pi"
INK, GRAY, BLUE, ORANGE = "#1a1a1a", "#666666", "#257de0", "#f47230"
fig, (p, s) = plt.subplots(1, 2, figsize=(10, 4.7), gridspec_kw={"width_ratios": [1.15, 1]})
bars = [("Alone, parked\nat the curb", base), ("Alone, parked\nin lots", pick(longest_extra_minutes=0, idle_cars_wait="in lots")),
        ("Pooled, parked\nin lots", pick(longest_extra_minutes=5, idle_cars_wait="in lots")), ("Pooled, parked\nat the curb", pick(longest_extra_minutes=5, idle_cars_wait="at the curb"))]
for k, (_, r) in enumerate(bars):
    total, empty = float(r["vehicle_miles_per_ride"]), float(r["empty_miles_per_ride"])
    p.bar(k, total - empty, 0.56, color=BLUE, edgecolor="white", label="With riders" if k == 0 else None)
    p.bar(k, empty, 0.56, bottom=total - empty, color=ORANGE, edgecolor="white", lw=1.5, label="Empty" if k == 0 else None)
    p.text(k, total + 0.08, f"{total:.1f} miles\n{int(r['cars']):,} cars", ha="center", color=INK, fontsize=9.5)
p.set_xticks(range(4), [b[0] for b in bars], fontsize=9)
p.set_ylim(0, 6.4)
p.legend(frameon=False, loc="upper right", fontsize=9.5, ncols=2)
p.set_title("Miles driven per ride, if every rider accepts sharing", loc="left", fontsize=11, color=INK)
want = [0, 10, 25, 50, 100]
got = [base] + [pick(longest_extra_minutes=5, willing_to_share=w, idle_cars_wait="at the curb") for w in (0.1, 0.25, 0.5, 1)]
for key, name, color, at in (("cars", "Cars needed", INK, (79, -34)), ("vehicle_miles_per_ride", "Miles driven", GRAY, (100, -20))):
    y = [100 * (float(r[key]) / float(base[key]) - 1) for r in got]
    s.plot(want, y, "-o" if key == "cars" else "--o", color=color, lw=2, ms=6)
    s.text(*at, f"{name}\n{y[-1]:.0f}%", ha="right", color=INK, fontsize=9.5)
s.set_ylim(-40, 2)
s.set_xlim(-3, 104)
s.set_xticks(want, [f"{w}%" for w in want])
s.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
s.set_xlabel("Riders who accept sharing", color=INK)
s.set_title("Change from pooling, cars parked at the curb", loc="left", fontsize=11, color=INK)
for ax in (p, s):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0, colors=INK)
    ax.yaxis.grid(True, color="#e6e6e6")
    ax.set_axisbelow(True)
s.axhline(0, color=INK, lw=0.8)
s.spines["bottom"].set_visible(False)
fig.text(0.012, 0.945, "Pooling cuts miles and cars a lot, but only if most riders accept it", fontsize=13.5, weight="bold", color=INK)
fig.text(0.012, 0.015, "Simulated day of 20,000 robotaxi rides inside Seattle. No ride gets more than 5 minutes longer. A best case: real Waymos drive far more empty miles.\nSources: our simulation, December 2026, from PSRC travel survey trips (2023, 2025) and the city's street network.", fontsize=8.5, color=GRAY)
fig.subplots_adjust(left=0.04, right=0.985, top=0.84, bottom=0.2, wspace=0.16)
fig.savefig(HERE / "pooling.svg", metadata={"Date": None})
if (HERE / "raw").exists():
    fig.savefig(HERE / "raw" / "chart.png", dpi=110)
