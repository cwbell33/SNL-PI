"""Rough costs of the C Line fixes from comparable projects, against what cline_package.py says they are worth.

    python library/analysis/puget-sound-bus-route-market-share/cline_costs.py

After cline_package.py. Planning-level estimates by us, not by an engineer or an agency. Each fix has a low, middle and high cost built
from unit costs with a source (COMPS); money is in the year of the source, not adjusted, except the 3rd Ave high case. Upkeep is
added at 2% of the capital cost a year (our assumption). The ramp fix works northbound only, so it gets only the northbound part of
the bridge stretch's value (from counted C Line riders on board; other routes assumed the same). Value at 25% recovered is half that
at 50%. Writes cline_costs.csv and cline_cost_comparables.csv.
"""
import pandas as pd

import cline_load_check as lc
import cline_package as cp
import cline_test as ct

MEMO = "SDOT memo to the Mayor, Executive Order 2026-01, 17 April 2026, Appendix C"
RAINIER, AURORA = 5.8 / 1.15, 1.2 / 0.6
COMPS = [["Rainier Ave S bus lane, 1.15 miles, with signals, queue jumps, paving, sidewalks and drainage", 5.8, "million", MEMO, "11% to 17% less transit travel time"],
         ["Aurora Ave N bus lane, 0.6 miles, red marking and signs, City crews", 1.2, "million", MEMO, ""],
         ["Aurora Ave N, 4.1 miles of bus lane changed to all day: signs, outreach, enforcement", 0.4, "million", MEMO, ""],
         ["Denny Way bus lanes, both phases, design to monitoring", 4.0, "million", MEMO.replace(", Appendix C", ", Budget"), "28% less time eastbound all day, 51% in the PM peak in the new lane (SDOT, December 2026)"],
         ["SDOT's budget for each listed corridor (including Westlake Ave and Blanchard/Lenora), from Rainier's cost over 3.5", 5.8 / 3.5, "million", MEMO, ""],
         ["I-205 bus on shoulder, Oregon, about 6 miles, finished January 2026", 2.2, "million", "Oregon DOT project page 23638", ""],
         ["I-5 southbound bus on shoulder, Vancouver, 2019 estimate", 6.13, "million", "The Columbian, 21 October 2019", ""],
         ["I-5 ramp meters, Vancouver, 2019 estimate", 6.11, "million", "The Columbian, 21 October 2019", ""],
         ["Widening a concrete bridge, per square foot: 350 low, 400 median, 450 high; no tax, engineering or contingency", 400, "dollars", "WSDOT Bridge Design Manual, Appendix 12.3-A1, costs of April 2025", ""],
         ["New bridge barrier, per foot: 220 low, 280 median, 350 high", 280, "dollars", "WSDOT Bridge Design Manual, Appendix 12.3-A1, costs of April 2025", ""]]
RAMP_FT = 2400  # from the split to SR 99, OpenStreetMap
M3, AVALON, WESTLAKE, BLANCHARD = 0.68, 0.45, 0.86, 0.66  # miles; the last two are the memo's corridors


def widen(width, sf, barrier, markup):
    return RAMP_FT * (width * sf + barrier) * markup / 1e6


# fix: (stretch, low, middle, high in $ million, how)
FIXES = {
    "Buses-first signal at the split (northbound)": ("bridge_sr99", 1.5, 3.5, 7.0, "our judgment between Aurora's lane, I-205's shoulder and Vancouver's ramp meters, plus a traffic and structural study"),
    "Instead: widen the ramp for a bus lane (northbound)": ("bridge_sr99", widen(12, 350, 220, 1.7), widen(13, 400, 280, 2.0), widen(14, 450, 350, 2.4),
                                                            "WSDOT unit costs over 2,400 feet, times 1.7 to 2.4 for tax, engineering, traffic control and contingency"),
    "3rd Ave: signals and faster boarding": ("third_ave", 11 * 0.1, M3 * RAINIER, 8.1 * 1.5, "11 signals at $0.1 million; Rainier per mile; the $8.1 million 2015 corridor budget plus half for inflation"),
    "Avalon Way: queue jumps and short bus lanes": ("waterfront_avalon", AVALON * AURORA, AVALON * RAINIER, 2 * AVALON * RAINIER, "Aurora per mile; Rainier per mile; twice that"),
    "Westlake Ave: finish and enforce bus lanes": ("south_lake_union", 5.8 / 3.5, (5.8 / 3.5 + WESTLAKE * RAINIER) / 2, WESTLAKE * RAINIER, "SDOT's corridor budget; midpoint; Rainier per mile"),
    "Blanchard and Lenora: bus priority, Denny to 3rd": ("denny_to_3rd", 5.8 / 3.5, (5.8 / 3.5 + BLANCHARD * RAINIER) / 2, BLANCHARD * RAINIER, "SDOT's corridor budget; midpoint; Rainier per mile"),
}


def northbound_share():
    d = pd.read_csv(cp.ms.RIDERS.parent / "stops" / "kcm_673_261.csv")
    trips = d.dailyBoardings.groupby([d.timeOfDay, d.direction]).sum() / d.tripBoardings.groupby([d.timeOfDay, d.direction]).sum()
    n = {(str(r.stopId), r.timeOfDay): r.departingLoad * trips[(r.timeOfDay, r.direction)] for r in d.itertuples()}
    way = {str(r.stopId): r.direction for r in d.itertuples()}
    h = {"I": 0.0, "O": 0.0}
    for (a, b), (s, m) in cp.lost_time().items():
        if s == "bridge_sr99":
            h[way[a]] += sum(n.get((a, t), 0.0) * m[p[-1]] for t, p in lc.PARTS.items())
    return h["I"] / (h["I"] + h["O"])


def main():
    north = northbound_share()
    v = pd.read_csv(cp.HERE / "cline_package.csv")
    v = v[v.lost_time_recovered_pct == 50].set_index(["fix", "who_gains"]).breaks_even_7pct_million
    upkeep = 1 + 0.02 * ct.ANNUITY(0.07)
    rows, tot = [], [0.0] * 5
    for name, (s, lo, mid, hi, how) in FIXES.items():
        k = north if s == "bridge_sr99" else 1.0
        c, a = v[(s, "C Line only")] * k, v[(s, "all buses there")] * k
        rows.append([name, lo, mid, hi, c, a, how])
        if not name.startswith("Instead"):
            tot = [x + y for x, y in zip(tot, (lo, mid, hi, c, a))]
    rows.append(["All five (with the signal, not the widening)", *tot, "sum"])
    d = pd.DataFrame(rows, columns=["fix", "cost_low_million", "cost_middle_million", "cost_high_million", "worth_c_line_only_million", "worth_all_buses_million", "cost_basis"])
    for label, w, share in (("all_buses_half", "worth_all_buses_million", 1), ("all_buses_quarter", "worth_all_buses_million", .5), ("c_line_only_half", "worth_c_line_only_million", 1)):
        d[f"benefit_cost_{label}_recovered"] = (d[w] * share / (d.cost_middle_million * upkeep)).round(2)
    d["benefit_cost_all_buses_quarter_high_cost"] = (d.worth_all_buses_million * .5 / (d.cost_high_million * upkeep)).round(2)
    d["benefit_cost_all_buses_half_high_cost"] = (d.worth_all_buses_million / (d.cost_high_million * upkeep)).round(2)
    d["pays_off_if_recovers_pct"] = (50 * d.cost_middle_million * upkeep / d.worth_all_buses_million).round(0)
    d.round(2)[[c for c in d if c != "cost_basis"] + ["cost_basis"]].to_csv(cp.HERE / "cline_costs.csv", index=False, lineterminator="\n")
    pd.DataFrame(COMPS, columns=["project", "cost", "unit", "source", "result"]).round(2).to_csv(cp.HERE / "cline_cost_comparables.csv", index=False, lineterminator="\n")
    print(f"northbound share of the bridge stretch {north:.2f}; upkeep factor {upkeep:.2f}")
    print(d.drop(columns="cost_basis").round(2).T.to_string())


if __name__ == "__main__":
    main()
