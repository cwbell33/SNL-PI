"""What four sets of Route 62 fixes would cost and be worth.

    python library/analysis/route-62-walkthrough/value.py

After street_inventory.py. Planning-level costs by us, built from the unit costs in the C Line work (cline_cost_comparables.csv). For
each fix we add up the rider hours and bus hours lost on its stop-to-stop legs by every Metro route that uses them, take off the
share that is boarding (Route 62's share, by direction and part of the day), and assume a share of the rest is recovered: half where
buses get their own lane, a quarter where only signals and stops change (our assumption). Late evening is left out, as it is the
yardstick. Costs are paid in 2028, benefits run 30 years from 2029, all discounted to 2028; upkeep is 2% of the cost a year. No
growth in riders, no value for reliability, and no cost to drivers is counted. Writes value.csv and value_cases.csv.

The C Line and Route 40 use Blanchard and Lenora too. joint_blanchard_lenora.csv adds the C Line work's benefits there (npv.csv, counted
riders, half recovered, West Seattle buses changing in 2039) to Route 62's, for one project at the dearer of the two costs. Both leave out
boarding, each with its own estimate; "quicker boarding" uses the C Line work's case of 1.5 seconds a rider for its part only.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
CLINE = HERE.parent / "c-line-bus-priority" / "npv.csv"
LEGS = HERE.parent / "bus-delay-candidates" / "raw" / "legs.csv"
HOUR, DAYS, BUS_HOUR, YEARS = 27.68, 250, 270.983, 30  # as in the C Line work
RAINIER, AURORA, CORRIDOR, SIGNAL = 5.8 / 1.15, 1.2 / .6, 5.8 / 3.5, .1  # $ million: per mile, per mile, SDOT's budget per corridor, per signal
D, PARTS = "Dexter Ave N & ", {"AM": "am", "MID": "midday", "PM": "pm", "XEV": "evening"}
B = "7th Ave & Blanchard St"
# (from, to, direction and stretch of Route 62 whose boarding share applies)
DT_N, DT_S = ("0", "Downtown to Mercer St"), ("1", "Mercer St to downtown")
DX_N, DX_S = ("0", "Dexter Ave and Fremont Bridge"), ("1", "Fremont Bridge and Dexter Ave")
FR_N, FR_S = ("0", "Fremont to N 45th St"), ("1", "N 45th St to Fremont")


def chain(way, *stops):
    return [(a, b, way) for a, b in zip(stops, stops[1:])]


FIXES = {
    "Downtown: 3rd Ave to Denny Way": (
        chain(DT_N, "3rd Ave & Virginia St", B, D + "Denny Way") + chain(DT_S, "Dexter Ave & Denny Way", B, "3rd Ave & Virginia St"),
        .5, CORRIDOR, None, .73 * RAINIER, "SDOT's corridor budget; midpoint; Rainier per mile over 0.73 miles"),
    "Dexter Ave: Denny Way to Mercer St": (
        chain(DT_N, D + "Denny Way", D + "Harrison St", D + "Roy St") + chain(DT_S, D + "Roy St", D + "Republican St", "Dexter Ave & Denny Way"),
        .5, .47 * AURORA, None, .47 * RAINIER * 1.5, "Aurora per mile over 0.47 miles; midpoint; Rainier per mile plus half"),
    "Dexter Ave: Mercer St to the bridge": (
        chain(DX_N, *[D + x for x in ("Roy St", "Aloha St", "Galer St", "Newton St", "Crockett St", "Wheeler St", "4th Ave N")])
        + chain(DX_S, *[D + x for x in ("4th Ave N", "Wheeler St", "6th Ave N", "Crockett St", "Howe St", "Galer St", "Aloha St", "Roy St")]),
        .25, 4 * SIGNAL, None, CORRIDOR, "4 signals at $0.1 million; midpoint; SDOT's corridor budget"),
    "Fremont Bridge: bus lanes on both approaches": (
        chain(DX_N, D + "4th Ave N", D + "4th Ave N", "N 35th St & Fremont Ave N") + chain(DX_S, "Fremont Ave N & N 34th St", D + "4th Ave N")
        + [("Fremont Ave N & N 34th St", "Nickerson St & 3rd Ave N", DX_S), ("Nickerson St & Florentia St", "N 35th St & Fremont Ave N", DX_N),
           ("Westlake Ave N & Westlake Aly", "Fremont Pl N & N 36th St", DX_N), ("Fremont Ave N & N 34th St", "Westlake Ave N & Dexter Ave N", DX_S)],
        .5, 2 * (620 + 370) / 5280 * AURORA, CORRIDOR, 2 * CORRIDOR, "Aurora per mile over 990 feet each way; SDOT's corridor budget; twice that"),
    "Fremont and Stone Way: signals and stops": (
        chain(FR_N, "N 35th St & Fremont Ave N", "N 35th St & Troll Ave N", "N 35th St & Woodland Park Ave N", "Stone Way N & N 38th St", "Stone Way N & N 40th St", "Stone Way N & N 42nd St", "Stone Way N & N Allen Pl", "N 45th St & Stone Way N")
        + chain(FR_S, "Stone Way N & N 45th St", "Stone Way N & N 43rd St", "Stone Way N & N 40th St", "Stone Way N & N 38th St", "N 35th St & Stone Way N", "N 35th St & Troll Ave N", "Fremont Ave N & N 34th St"),
        .25, 6 * SIGNAL, CORRIDOR, 2 * CORRIDOR, "6 signals at $0.1 million; SDOT's corridor budget; twice that"),
}


def annuity(rate):
    return (1 - (1 + rate) ** -YEARS) / rate


def main():
    s = pd.read_csv(HERE / "stretches.csv", dtype={"direction": str}).set_index(["direction", "stretch"])
    d = pd.read_csv(LEGS, dtype={"route": str, "direction": str})
    d = d[d.part.isin(PARTS)]
    out, cases, used = [], [], set()
    for fix, (legs, share, low, mid, high, how) in FIXES.items():
        mid = (low + high) / 2 if mid is None else mid
        lost = rider = bus = mine = 0
        routes = set()
        for a, b, way in legs:
            x = d[(d.from_stop == a) & (d.to_stop == b)]
            if way[0] == "1":  # two stops share a name; the direction tells 62's apart
                x = x[(x.route != "62") | (x.direction == "1")]
            assert len(x), (a, b)
            assert not (set(x.index) & used), (a, b)
            used |= set(x.index)
            k = x.part.map({p: 1 - min(max(s.loc[way, f"boarding_{n}"] / s.loc[way, f"lost_{n}"], 0), 1) for p, n in PARTS.items()})
            lost += x.rider_hours_lost.sum()
            rider += (x.rider_hours_lost * k).sum()
            mine += (x.rider_hours_lost * k)[x.route == "62"].sum()
            bus += (x.bus_hours_lost * k).sum()
            routes |= set(x.route)
        year = lambda q: q * DAYS * (rider * HOUR + bus * BUS_HOUR) / 1e6
        for q in (share / 2, share, share * 1.5):
            for level, cost in (("low", low), ("middle", mid), ("high", high)):
                for rate in (.07, .031):
                    ben, tot = year(q) * annuity(rate), cost * (1 + .02 * annuity(rate))
                    cases.append([fix, 100 * q, "less" if q < share else "main" if q == share else "more", level, rate, ben, tot, ben - tot])
        ben, tot = year(share) * annuity(.07), mid * (1 + .02 * annuity(.07))
        out.append([fix, ", ".join(sorted(routes, key=lambda r: (len(r), r))), lost, rider, 100 * mine / rider, 100 * share, low, mid, high, ben, tot, ben - tot, ben / tot, 100 * share * tot / ben, how])
    o = pd.DataFrame(out, columns=["fix", "routes", "rider_hours_lost", "rider_hours_lost_not_boarding", "route_62_share_pct", "recovered_pct", "cost_low_million", "cost_middle_million", "cost_high_million", "benefits_million", "costs_with_upkeep_million", "npv_million", "benefit_cost", "pays_off_if_recovers_pct", "cost_basis"])
    c = pd.DataFrame(cases, columns=["fix", "recovered_pct", "recovery", "cost", "discount_rate", "benefits_million", "costs_million", "npv_million"])
    t = c.groupby(["recovery", "cost", "discount_rate"])[["benefits_million", "costs_million", "npv_million"]].sum().reset_index()
    t.insert(0, "fix", "All five")
    c = pd.concat([c, t])
    o.round(2).to_csv(HERE / "value.csv", index=False, lineterminator="\n")
    c.round(2).to_csv(HERE / "value_cases.csv", index=False, lineterminator="\n")
    v = pd.read_csv(CLINE)
    v = v[v.fix.str.startswith("Blanchard") & v.riders_from.isin(["counted riders", "counted riders, quicker boarding"]) & v.future.str.contains("2039") & (v.lost_time_recovered_pct == 50)]
    rows = []
    for rate in (.07, .031):
        for level in ("low", "middle", "high"):
            w = c[(c.fix == o.fix[0]) & (c.recovery == "main") & (c.cost == level) & (c.discount_rate == rate)].iloc[0]
            for how, basis in (("main", "counted riders"), ("quicker boarding", "counted riders, quicker boarding")):
                q = v[(v.cost == level) & ((v.discount_rate - rate).abs() < .002) & (v.riders_from == basis)].iloc[0]
                tot, ben = max(q.costs_million, w.costs_million), q.benefits_million + w.benefits_million
                rows.append([rate, level, how, q.benefits_million, w.benefits_million, tot, ben - tot, ben / tot])
    j = pd.DataFrame(rows, columns=["discount_rate", "cost", "c_line_boarding", "c_line_and_others_benefits_million", "route_62_benefits_million", "costs_million", "npv_million", "benefit_cost"])
    j.round(2).to_csv(HERE / "joint_blanchard_lenora.csv", index=False, lineterminator="\n")
    print(j.round(2).to_string())
    print(o.drop(columns="cost_basis").round(2).T.to_string())
    print(c.pivot_table(index=["fix", "discount_rate"], columns=["recovery", "cost"], values="npv_million").round(1).to_string())
    print("all five", o[["rider_hours_lost", "rider_hours_lost_not_boarding", "cost_middle_million", "benefits_million", "npv_million"]].sum().round(1).to_dict())


if __name__ == "__main__":
    main()
