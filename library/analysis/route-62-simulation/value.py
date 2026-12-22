"""What each tested change saves on Route 62, what it does to drivers, and whether it pays.

    python library/analysis/route-62-simulation/value.py

After simulate.py test. Each option is compared with today bus by bus, with the same traffic, riders and signal starting points. Riders
aboard are the average load along the simulated street; trips a weekday come from the timetable. The simulated rush hour stands for
its whole period (4 hours each morning and evening, 6 midday), which overstates harm to drivers in the quieter hours. Evenings and
weekends are left out. Costs are paid in 2028 and benefits run 30 years from 2029, discounted to 2028, as in the walkthrough.
Writes results.csv (minutes saved) and value.csv (dollars).
"""
import json
import math
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
LEGS = HERE.parent / "bus-delay-candidates" / "raw" / "legs.csv"
HOUR, DAYS, BUS_HOUR, YEARS = 27.68, 250, 270.983, 30  # as in the walkthrough
SPAN = {"AM": 4, "MID": 6, "PM": 4}  # hours in each of Metro's periods
PER_CAR = 1.5  # people in each car, our assumption
SIGNAL, CORRIDOR, UPKEEP = .1, 5.8 / 3.5, .02  # $ million per signal; SDOT's budget for a corridor; share of cost a year
PRICED = {"hold only": 9, "hold only, ordinary detection": 9, "longer cycles, hold only": 9, "nine signals": 9, "nine signals ordinary": 9, "early priority": 14, "ordinary priority": 14}  # signals with priority in each; no price found for moving stops, new sensors or faster boarding
KEY = ["part", "seed", "route", "direction", "due"]


def load():
    rows, cars = [], []
    for f in sorted((HERE / "raw" / "results").glob("*.json")):
        r, c = json.loads(f.read_text())
        rows += r
        cars.append(c)
    d = pd.DataFrame(rows, columns=["part", "seed", "option", "route", "direction", "due", "enter", "red", "finished", "dwell", "stops_made"])
    c = pd.DataFrame(cars, columns=["part", "seed", "option", "cars", "lost", "waiting"])
    d["minutes"] = [(max(e.values()) - min(e.values())) / 60 for e in map(json.loads, d.enter)]
    d["at_red"] = [sum(json.loads(x).values()) / 60 for x in d.red]
    return d, c


def main():
    d, c = load()
    legs = pd.read_csv(LEGS, dtype={"route": str, "direction": str})
    trips, aboard = {}, {}
    for b in json.loads((HERE / "raw" / "buses.json").read_text()):
        r, w = b["route"], b["direction"]
        for p in SPAN:
            use = [u[p][1] for s in b["stops"] for u in [b["use"].get(s[0], {})] if p in u]
            if use:
                names = {s[1] for s in b["stops"]}
                x = legs[(legs.route == r) & (legs.direction == w) & (legs.part == p) & (legs.from_stop.isin(names))]
                trips[r, w, p], aboard[r, w, p] = x.trips.max(), sum(use) / len(use)
    out, money = [], []
    for o in d.option.unique():
        first = "longer cycles" if o.startswith("longer cycles,") else "today"
        if o == first or o == "longer cycles":
            continue
        base = d[d.option == first].set_index(KEY)
        x = d[d.option == o].copy()
        x["saved"] = base.minutes.reindex(pd.MultiIndex.from_frame(x[KEY])).values - x.minutes
        x = x.dropna(subset=["saved"])
        run = x.groupby(["route", "direction", "part", "seed"]).saved.mean()
        k = c[c.option == o].set_index(["part", "seed"]).lost - c[c.option == first].set_index(["part", "seed"]).lost
        k = k.dropna()
        rider = {p: pd.Series(0.0, index=k[p].index) for p in SPAN if p in k}
        bus = {p: s.copy() for p, s in rider.items()}
        for (r, w, p), g in run.groupby(level=[0, 1, 2]):
            g = g.droplevel([0, 1, 2])
            y = base.loc[p].reset_index()
            y = y[(y.route == r) & (y.direction == w)]
            z = x[(x.route == r) & (x.direction == w) & (x.part == p)]
            out.append([o, r, {"0": "north", "1": "south"}[w] if r == "62" else {"0": "west", "1": "east"}[w] if r in ("31", "32") else "south", p, len(g), y.minutes.mean(), g.mean(), g.sem(), y.minutes.std(), z.minutes.std()])
            if (r, w, p) in trips:
                rider[p] += (g * trips[r, w, p] * aboard[r, w, p] / 60).reindex(rider[p].index).fillna(0)
                bus[p] += (g * trips[r, w, p] / 60).reindex(bus[p].index).fillna(0)
        day = lambda q: (sum(s.mean() for s in q.values()), math.sqrt(sum(s.sem() ** 2 for s in q.values())))
        ann = (1 - 1.07 ** -YEARS) / .07
        car = {p: k[p] * SPAN[p] for p in rider}
        worth = {p: (rider[p] * HOUR + bus[p] * BUS_HOUR) * DAYS / 1e6 * ann for p in rider}
        harm = {p: car[p] * PER_CAR * HOUR * DAYS / 1e6 * ann for p in rider}
        net = {p: worth[p] - harm[p] for p in rider}
        n = PRICED.get(o)
        cost = lambda v: v * (1 + UPKEEP * ann)
        low, high = (n * SIGNAL, max(CORRIDOR, n * SIGNAL)) if n else (None, None)
        riders = day(rider)[0] * HOUR * DAYS / 1e6 * ann  # leaving out Metro's bus hours, which count only if it shortens the timetable
        only = sum(trips["62", w, p] * run["62", w, p].mean() for w in "01" for p in SPAN) / sum(trips["62", w, p] for w in "01" for p in SPAN)
        money.append([o, min(len(s) for s in rider.values()), only, *day(rider), day(bus)[0], *day(car), *day(worth), *day(harm), *day(net), low, high, *([day(worth)[0] / cost(low), day(worth)[0] / cost(high), riders / cost(low), riders / cost(high)] if n else [None] * 4)])
    pd.DataFrame(out, columns=["option", "route", "direction", "part", "runs", "minutes_today", "minutes_saved", "standard_error", "spread_today", "spread_after"]).round(2).to_csv(HERE / "results.csv", index=False, lineterminator="\n")
    m = pd.DataFrame(money, columns=["option", "runs", "route_62_minutes_saved_a_trip", "rider_hours_a_weekday", "rider_hours_se", "bus_hours_a_weekday", "car_hours_added_a_weekday", "car_hours_se", "bus_benefit_million", "bus_benefit_se", "driver_cost_million", "driver_cost_se", "net_benefit_million", "net_benefit_se",
                                     "build_low_million", "build_high_million", "bus_benefit_per_dollar_low", "bus_benefit_per_dollar_high", "riders_only_per_dollar_low", "riders_only_per_dollar_high"])
    m.round(2).to_csv(HERE / "value.csv", index=False, lineterminator="\n")
    print({k: (int(v), round(aboard[k], 1)) for k, v in trips.items()})
    print(m.round(2).T.to_string())


if __name__ == "__main__":
    main()
