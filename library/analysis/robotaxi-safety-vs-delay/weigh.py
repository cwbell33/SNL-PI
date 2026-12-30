"""Puts crashes and delay in dollars for each robotaxi price. Seconds. Run traffic.mjs first if the traffic model changes.

    python library/analysis/robotaxi-safety-vs-delay/weigh.py

Writes weighed.csv (each price against no charge), against_today.csv (each price against today, without robotaxis), tests.csv (the proposal under other assumptions) and per_mile.csv.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "datasets"
COUNTIES = ("King", "Pierce", "Snohomish")
YEAR = "2023"                    # the newest year with miles driven by county
HOUR, PEOPLE = 19.40, 1.3        # federal value of an hour of personal travel; people per car, our assumption
EMPTY, MORNINGS = 0.45, 250      # robotaxi miles with no rider, as in the traffic model; weekday mornings a year


def rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


cost = {r["worst_injury"]: float(r["dollars_per_crash_2024"]) for r in rows(DATA / "crash-costs-and-waymo-crash-rates/crash_costs.csv")}
rates = {r["worst_injury"]: r for r in rows(DATA / "crash-costs-and-waymo-crash-rates/waymo_rates.csv") if r["source"] == "IIHS" and r["place"] == "all"}
crashes = {k: sum(int(r[k]) for r in rows(DATA / "puget-sound-crashes-by-severity/crashes.csv") if r["year"] == YEAR and r["roads"] == "all") for k in cost}
miles = sum(float(r["vehicle_miles_per_year"]) for r in rows(DATA / "puget-sound-vehicle-miles/county_miles.csv") if r["county"] in COUNTIES)
serious = [r for r in rows(DATA / "puget-sound-crashes-by-severity/serious_crash_vehicles.csv") if r["year"] == YEAR]
VEHICLES = sum(int(r["vehicles_in_them"]) for r in serious) / sum(int(r["fatal_crashes"]) + int(r["serious_injury_crashes"]) for r in serious)


def per_mile(which="ratio", vehicles=1.0, fatal=True):
    """Crash cost of a mile driven by a person and by a robotaxi, dollars."""
    human = {k: crashes[k] * cost[k] / miles * vehicles for k in cost if fatal or k != "fatal"}
    robot = sum(v * float(rates["none" if k == "no_injury" else "nonfatal injury"][which]) for k, v in human.items())
    return sum(human.values()), robot


def crash_cost(r, person, robot, highways=True):
    """Crash cost of a morning. If not `highways`, robotaxis are only as safe as people there."""
    fast = 0 if highways else float(r["robotaxi_highway_miles"])
    return person * (float(r["other_miles"]) + fast) + robot * (float(r["robotaxi_miles"]) - fast)


def delay_cost(r, people=PEOPLE):
    return HOUR * people * (float(r["other_delay"]) + (1 - EMPTY) * float(r["robotaxi_delay"]))


def weigh(r, none, case=(), people=PEOPLE):
    kw = dict(case)
    highways = kw.pop("highways", True)
    p, q = per_mile(**kw)
    year = MORNINGS / 1e6
    delay = (delay_cost(none, people) - delay_cost(r, people)) * year
    safety = (crash_cost(none, p, q, highways) - crash_cost(r, p, q, highways)) * year
    # everything travelers gain or lose: commuters' time and trips given up, with the charge returned, and other drivers' time
    travel = (float(r["traveler_gain"]) + float(r["charges_paid"]) - float(none["traveler_gain"]) + HOUR * people * (float(none["not_commuting_delay"]) - float(r["not_commuting_delay"]))) * year
    return {"delay_saved_million": round(delay, 1), "crash_costs_added_million": round(-safety, 1), "delay_less_crashes_million": round(delay + safety, 1),
            "travelers_net_gain_million": round(travel, 1), "travelers_less_crashes_million": round(travel + safety, 1)}


def save(name, out):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0], lineterminator="\n")
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    traffic = rows(HERE / "traffic.csv")
    usual = "as the model has it"
    none = {r["robotaxi_share_of_car_trips"]: r for r in traffic if r["price"] == "none"}
    save("weighed.csv", [{"robotaxi_share_of_car_trips": s, "price": r["price"], "riders_lost_go": r["riders_lost_go"], "robotaxi_miles_change": round(float(r["robotaxi_miles"]) - float(none[s]["robotaxi_miles"])),
                          "other_miles_change": round(float(r["other_miles"]) - float(none[s]["other_miles"])), **weigh(r, none[s])} for r in traffic if (s := r["robotaxi_share_of_car_trips"]) and r["price"] != "none"])
    p, q = per_mile()
    out = []
    for r in traffic:
        before = {"other_miles": r["miles_before"], "robotaxi_miles": 0, "other_delay": r["delay_before"], "robotaxi_delay": 0, "robotaxi_highway_miles": 0}
        person, robot = MORNINGS * float(r["other_miles"]), MORNINGS * float(r["robotaxi_miles"]) * float(rates["nonfatal injury"]["ratio"])
        fewer = {k: round(crashes[k] / miles * (MORNINGS * float(r["miles_before"]) - person - robot), 1) for k in ("fatal", "serious_injury")}
        out.append({"robotaxi_share_of_car_trips": r["robotaxi_share_of_car_trips"], "price": r["price"], "riders_lost_go": r["riders_lost_go"],
                    "crash_costs_avoided_million": round((crash_cost(before, p, q) - crash_cost(r, p, q)) * MORNINGS / 1e6, 1), "delay_saved_million": round((delay_cost(before) - delay_cost(r)) * MORNINGS / 1e6, 1),
                    "fatal_crashes_avoided": fewer["fatal"], "serious_injury_crashes_avoided": fewer["serious_injury"],
                    "hours_of_delay_saved": round(MORNINGS * PEOPLE * (float(r["delay_before"]) - float(r["other_delay"]) - (1 - EMPTY) * float(r["robotaxi_delay"])))})
    save("against_today.csv", out)
    cases = {
        "Our middle case": ({}, PEOPLE),
        "Robotaxis no safer than people on highways": ({"highways": False}, PEOPLE),
        "Crash rates at the study's less favorable end": ({"which": "ratio_high"}, PEOPLE),
        "Crash rates at the study's more favorable end": ({"which": "ratio_low"}, PEOPLE),
        "Leave out deaths": ({"fatal": False}, PEOPLE),
        "Each car removed prevents every crash it would be in": ({"vehicles": VEHICLES}, PEOPLE),
        "One person per car": ({}, 1.0),
        "An hour is worth twice as much": ({}, 2 * PEOPLE),
    }
    pick = [("0.05", "0.10 to 1.00"), ("0.05", "0.10 to 0.25"), ("0.3", "0.10 to 1.00"), ("0.3", "0.10 to 0.25")]
    save("tests.csv", [{"robotaxi_share_of_car_trips": s, "price": p, "test": name, **weigh(next(r for r in traffic if r["robotaxi_share_of_car_trips"] == s and r["price"] == p and r["riders_lost_go"] == usual), none[s], tuple(c.items()), people)}
                       for s, p in pick for name, (c, people) in cases.items()])
    out = []
    for name, c in {"middle": {}, "less favorable to robotaxis": {"which": "ratio_high"}, "each car removed prevents every crash it would be in": {"vehicles": VEHICLES}}.items():
        p, q = per_mile(**c)
        out.append({"case": name, "person_driving_cents": round(100 * p, 1), "robotaxi_cents": round(100 * q, 1), "saved_per_robotaxi_mile_if_it_replaces_driving_cents": round(100 * ((1 - EMPTY) * p - q), 1),
                    "share_of_rides_that_must_replace_driving_pct": round(100 * q / (1 - EMPTY) / p)})
    save("per_mile.csv", out)
    print({k: round(v * cost[k] / 1e9, 2) for k, v in crashes.items()}, "vehicles", round(VEHICLES, 2))
