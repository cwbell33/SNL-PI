"""Net present value of five C Line fixes, with and without West Seattle light rail replacing the buses.

    python library/analysis/c-line-bus-priority/npv.py

Reads the costs and values in ../puget-sound-bus-route-market-share/cline_costs.csv (made by cline_costs.py there). Costs are paid in
2028 and benefits start in 2029, a year later; everything is discounted to 2028. Upkeep is 2% of the cost a year. "Worth" there is
the present value of 30 years of benefits at 7%, half the lost time recovered; here it is turned back into a yearly value.
Three futures: 30 years of today's bus service; West Seattle buses restructured in 2039 (the main case) or in 2035, when West
Seattle Link is due. After that year we count nothing for the bridge and Avalon Way, and drop the C Line's part of the other
stretches. Riders' time is valued two ways: from counted riders on board (the main case; counted_riders_check.csv) and from the
travel model. Bus hours saved are the same in both. Time riders spend getting on and off is taken off both riders' and bus time
(boarding_share.csv; corrected 2026-12-21, before that it was counted as time the fixes could recover); two more cases assume quicker
boarding, or take nothing off as before. No growth in riders is counted. Writes npv.csv (each fix) and npv_package.csv (all five).
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SRC = HERE.parent / "puget-sound-bus-route-market-share" / "cline_costs.csv"
START, YEARS = 2029, 30
FUTURES = {"buses unchanged for 30 years": None, "West Seattle buses change in 2039": 2039, "West Seattle buses change in 2035": 2035}
PACK = HERE.parent / "puget-sound-bus-route-market-share" / "cline_package.csv"
COUNTS = HERE / "counted_riders_check.csv"
STRETCH = {"Buses-first": "bridge_sr99", "Instead": "bridge_sr99", "3rd": "third_ave", "Avalon": "waterfront_avalon", "Westlake": "south_lake_union", "Blanchard": "denny_to_3rd"}
HOUR, BUS_HOUR, DAYS = 27.68, 270.983, 250  # value of a rider hour, cost of a bus hour, weekdays a year, as in cline_package.py
WEST = ("Buses-first", "Instead", "Avalon")  # fixes used only by West Seattle buses


def annuity(rate, years):
    return (1 - (1 + rate) ** -years) / rate


def worth(d, counted=True, boarding="main"):
    """Worth at counted riders (or the model's), less the time spent boarding."""
    v = pd.read_csv(PACK)
    v = v[v.lost_time_recovered_pct == 50].set_index(["fix", "who_gains"])
    c = pd.read_csv(COUNTS, index_col="stretch")
    b = pd.read_csv(HERE / "boarding_share.csv").set_index(["boarding", "stretch", "who_gains"]) / 100
    a = DAYS * annuity(.07, YEARS) / 1e6
    out = []
    for who, col, n in (("all buses there", "worth_all_buses_million", "all_buses"), ("C Line only", "worth_c_line_only_million", "c_line")):
        new = []
        for r in d.itertuples():
            s = next(x for k, x in STRETCH.items() if r.fix.startswith(k))
            k = getattr(r, col) / v.breaks_even_7pct_million[(s, who)]  # the northbound part, for the bridge
            hours = c[f"{'counted' if counted else 'model'}_{n}_hours"][s]
            less = c[f"model_{n}_hours"][s] - hours
            if boarding:
                cut = b.loc[(boarding, s, who)]
                less += hours * cut.rider_time_pct + v.bus_hours_saved_per_weekday[(s, who)] * cut.bus_time_pct * BUS_HOUR / HOUR
            new.append(getattr(r, col) - k * less * HOUR * a)
        out.append(new)
    return d.assign(worth_all_buses_million=out[0], worth_c_line_only_million=out[1])


def value(r, cost, recovered, end, rate):
    full, short = annuity(rate, YEARS), annuity(rate, YEARS if end is None else end - START)
    a, c = (x / annuity(.07, YEARS) * recovered / .5 for x in (r.worth_all_buses_million, r.worth_c_line_only_million))
    west = r.fix.startswith(WEST)
    benefit = a * short if west else (a - c) * full + c * short
    return benefit, cost * (1 + .02 * (short if west else full))


def main():
    d = pd.read_csv(SRC)
    d = d[~d.fix.str.startswith("All five")]
    rows = []
    bases = {"counted riders": worth(d), "counted riders, quicker boarding": worth(d, boarding="quicker boarding"),
             "counted riders, boarding not taken off": worth(d, boarding=None), "travel model": worth(d, counted=False)}
    for basis, r in [(k, r) for k, x in bases.items() for r in x.itertuples()]:
        for f, end in FUTURES.items():
            for rec in (.25, .5, .75):
                for level in ("low", "middle", "high"):
                    for rate in (.07, .031):
                        b, c = value(r, getattr(r, f"cost_{level}_million"), rec, end, rate)
                        rows.append([basis, r.fix, f, int(100 * rec), level, rate, b, c, b - c, b / c])
    n = pd.DataFrame(rows, columns=["riders_from", "fix", "future", "lost_time_recovered_pct", "cost", "discount_rate", "benefits_million", "costs_million", "npv_million", "benefit_cost"])
    n.round(2).to_csv(HERE / "npv.csv", index=False, lineterminator="\n")
    p = n[~n.fix.str.startswith("Instead")]
    keys = ["riders_from", "future", "lost_time_recovered_pct", "cost", "discount_rate"]
    out = []
    for name, q in (("all five", p), ("bridge signal and 3rd Ave", p[p.fix.str.startswith(("Buses-first", "3rd"))])):
        g = q.groupby(keys)[["benefits_million", "costs_million", "npv_million"]].sum().reset_index()
        g.insert(0, "package", name)
        out.append(g)
    t = pd.concat(out)
    t["benefit_cost"] = t.benefits_million / t.costs_million
    t.round(2).to_csv(HERE / "npv_package.csv", index=False, lineterminator="\n")
    x = n[(n.discount_rate == .07) & (n.cost == "middle") & (n.lost_time_recovered_pct < 75) & ~n.future.str.contains("2035")]
    print(x.pivot_table(index="fix", columns=["riders_from", "future", "lost_time_recovered_pct"], values="npv_million").round(1).to_string())
    print(t.pivot_table(index=["package", "discount_rate", "riders_from", "future"], columns=["lost_time_recovered_pct", "cost"], values="npv_million").round(1).to_string())
    print(t[(t.riders_from == "counted riders") & t.future.str.contains("2039") & (t.discount_rate == .07) & (t.cost == "middle")].round(2).to_string())


if __name__ == "__main__":
    main()
