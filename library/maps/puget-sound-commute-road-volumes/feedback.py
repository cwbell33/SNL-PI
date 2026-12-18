"""Scenario runs with feedback: congested driving times go back into where people commute (the
gravity model) and whether they drive (the mode-choice model), traffic is rerouted, and this repeats
until demand and times agree.

Needs everything equilibrium.py needs, plus the gravity model calibrated with congested times and
the mode-choice model fitted (each with its raw/ files), and the base run's skims:

    python library/maps/puget-sound-commute-road-volumes/equilibrium.py --skims-only
    python library/analysis/puget-sound-commute-gravity-model/model.py calibrate
    python library/analysis/puget-sound-commute-mode-choice/mode_choice.py
    python library/maps/puget-sound-commute-road-volumes/feedback.py my_scenario.csv [--loops 4]

The scenario CSV is the gravity model's: columns tract, added_population, added_jobs.

Method: the sequential procedure with feedback, averaging demand between loops by the method of
successive averages (Boyce, O'Neill and Scherr 2008). Each loop:
1. Driving cost between tracts = r5py's free-flow minutes + the delay the last road run found
   (its congested minus free-flow minutes; the base run's delay in loop 1).
2. Where people commute: the doubly constrained gravity model (exponential, with its 2024 beta for
   congested car time) for the base and the scenario trip ends. The base keeps the observed flows;
   the scenario adds the model's change, pivoting on the observed flows so the base year is
   reproduced exactly (scenario = observed + model scenario - model base, floored at zero).
3. Whether they drive: the mode-choice model's transit probability for each observed tract pair,
   shifted by the change in driving delay and in home and work densities; each pair's car trips are
   scaled by its change in the chance of driving. Pairs the mode-choice model has no transit trip
   for keep their car share.
4. Peak-hour car trips = commuters x each home tract's vehicles per worker and 7-8 a.m. share
   (equilibrium.car_trip_rates), averaged with the last loop's (weight 1/loop), and routed with
   background traffic by equilibrium.py --demand ... --skims.
It stops when the demand a loop's times produce differs from the demand just routed by less than
TOL (share of car trips moved), or after --loops loops. Loop 1 alone is the scenario without
feedback: base congestion, new trip ends.

Writes next to this file: feedback_<scenario>_loops.csv (each loop's change in demand and in
delay, vehicle-hours and average trip) and feedback_<scenario>_result.csv (base, without feedback
and with feedback: commuters between counties, peak-hour car trips, transit share, vehicle-hours).
Each loop's road run is in raw/ with suffix _<scenario>_loop<k>.
"""
import argparse
import csv
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
RAW = HERE / "raw"
LIB = HERE.parent.parent
sys.path.insert(0, str(LIB / "analysis" / "puget-sound-commute-gravity-model"))
sys.path.insert(0, str(LIB / "analysis" / "puget-sound-commute-mode-choice"))
sys.path.insert(0, str(HERE))
import model as gm  # noqa: E402  (the gravity model)
import mode_choice as mc  # noqa: E402
import equilibrium as eq  # noqa: E402

COST = "car_congested_min"
TOL = 0.01
MIN_TRIPS = 1e-3  # car trips below this between a pair of tracts are not routed


def sigmoid(v):
    return 1 / (1 + np.exp(-v))


def gravity_beta():
    for p in gm.read_csv(gm.HERE / "parameters.csv"):
        if (p["year"] == str(gm.BASE_YEAR) and p["beta_from_year"] == str(gm.BASE_YEAR) and p["cost"] == COST
                and p["deterrence"] == "exponential"):
            return float(p["beta"])
    sys.exit(f"No gravity calibration for {COST}: run the gravity model's calibrate after equilibrium.py --skims-only")


class ModeShift:
    """The mode-choice model's transit probability on each observed tract pair, and how it moves when
    driving delay and densities change."""

    def __init__(self, zones):
        d = mc.load()
        version = mc.BEST
        theta = {p["parameter"]: float(p["value"]) for p in mc.read(mc.HERE / "parameters.csv")
                 if p["version"] == version}
        if not theta:
            sys.exit(f"No mode-choice parameters for {version}: run mode_choice.py")
        X, ok = mc.design(d, version)
        self.theta = theta
        # Transit's utility against driving (with park-and-ride, the nested log-sum over walking and driving to it). A
        # change in the drive to work or in densities moves both ways to transit alike, so it shifts the log-sum
        # by the same amount (also at the nest's limit, the better of the two); the drive to the lot is kept at base times.
        self.v0, ok = mc.utility(np.array([theta[f] for f in ["constant"] + mc.VERSIONS[version]]), X, ok,
                                 mc.NEST.get(version, 1.0))
        self.p0 = np.where(ok, sigmoid(self.v0), 0.0)
        self.ok = ok
        pos = {t: k for k, t in enumerate(zones)}
        conv = np.array([pos[t] for t in d["names"]])
        self.i, self.j = conv[d["oi"]], conv[d["dj"]]
        self.time_coef = next(theta[f] for f in ("ride_minus_congested_car_plus_late_min", "ride_minus_congested_car_min",
                                                 "ride_minus_car_min") if f in theta)
        self.workers = d["w"]

    def car_ratio(self, n, d_delay, d_ln_pop, d_ln_jobs):
        """Change in each pair's chance of driving, as an n x n matrix (1 where not modelled)."""
        dv = (-self.time_coef * d_delay[self.i, self.j] + self.theta["ln_population_density_home"] * d_ln_pop[self.i]
              + self.theta["ln_job_density_work"] * d_ln_jobs[self.j])
        p1 = np.where(self.ok, sigmoid(self.v0 + dv), 0.0)
        ratio = np.ones((n, n))
        ratio[self.i, self.j] = np.where(self.ok, (1 - p1) / np.maximum(1 - self.p0, 1e-9), 1.0)
        return ratio, p1

    def transit_share(self, T, p):
        """Transit share of commuters on the observed pairs, weighted by the flows T."""
        w = T[self.i, self.j]
        return float((w * p).sum() / w.sum())


def summary(path):
    return {r["measure"]: r["value"] for r in gm.read_csv(path)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("scenario", help="CSV of tract, added_population, added_jobs")
    ap.add_argument("--loops", type=int, default=4, help="most loops (default 4)")
    ap.add_argument("--max-iter", type=int, default=eq.MAX_ITER, help="most equilibrium rounds in each loop")
    ap.add_argument("--dry-run", action="store_true", help="write loop 1's demand and stop, without routing")
    args = ap.parse_args()
    name = Path(args.scenario).stem
    base_skims = RAW / "car_skims.npz"
    if not base_skims.exists():
        sys.exit("No base skims: run equilibrium.py --skims-only first")

    zones, lat, lon, county = gm.load_zones()
    n = len(zones)
    index = {z: i for i, z in enumerate(zones)}
    d = gm.distances(lat, lon)
    car = gm.load_costs(zones, d, skims=None)["car_min"]  # r5py free-flow minutes, gaps filled
    delay0 = gm.load_delay(zones, base_skims)
    beta = gravity_beta()
    T = gm.load_flows(gm.BASE_YEAR, index)
    np.fill_diagonal(T, 0.0)
    O, D = T.sum(axis=1), T.sum(axis=0)

    # Scenario trip ends, as in the gravity model's scenario command.
    pop = {r["tract"]: r for r in gm.read_csv(gm.POP / "tract_population.csv")}
    population = np.array([float(pop[z]["population"]) if z in pop else 0.0 for z in zones])
    land = np.array([max(float(pop[z]["land_area_sq_km"]), 0.05) if z in pop else 1.0 for z in zones])
    tr = {r["tract"]: r for r in gm.read_csv(gm.FLOWS / "tracts.csv") if r["year"] == str(gm.BASE_YEAR)}
    jobs = np.array([float(tr[z]["jobs_held_by_any_wa_resident"].replace("<10", "5")) for z in zones])
    per_resident = np.divide(O, population, out=np.full(n, O.sum() / population.sum()), where=population > 0)
    added_pop, added_jobs = np.zeros(n), np.zeros(n)
    for r in gm.read_csv(args.scenario):
        if r["tract"] not in index:
            sys.exit(f"Tract {r['tract']} is not in the model area")
        added_pop[index[r["tract"]]] += float(r.get("added_population") or 0)
        added_jobs[index[r["tract"]]] += float(r.get("added_jobs") or 0)
    O2 = O + added_pop * per_resident
    D2 = D + added_jobs
    D2 *= O2.sum() / D2.sum()
    d_ln_pop = np.log(np.maximum((population + added_pop) / land, 1.0)) - np.log(np.maximum(population / land, 1.0))
    d_ln_jobs = np.log(np.maximum((jobs + added_jobs) / land, 1.0)) - np.log(np.maximum(jobs / land, 1.0))

    rate = eq.car_trip_rates(zones)
    rates = np.array([rate[z] for z in zones])
    modes = ModeShift(zones)
    M_base = gm.balance(O, D, gm.deterrence(car + delay0, beta, "exponential"))
    base_car = T * rates[:, None]
    print(f"Base: {T.sum():,.0f} commuters between tracts, {base_car.sum():,.0f} peak-hour car trips; beta {beta:.4f}")

    def demand(delay):
        M = gm.balance(O2, D2, gm.deterrence(car + delay, beta, "exponential"))
        people = np.maximum(T + M - M_base, 0.0)
        ratio, p1 = modes.car_ratio(n, delay - delay0, d_ln_pop, d_ln_jobs)
        return people, people * rates[:, None] * ratio, p1

    loops, results = [], {}
    delay, C = delay0, None
    base_sum = summary(HERE / "congestion_summary.csv")
    for k in range(1, args.loops + 1):
        people, C_new, p1 = demand(delay)
        moved = float(np.abs(C_new - (base_car if C is None else C)).sum() / (base_car if C is None else C).sum())
        if k == 1:
            results["without feedback"] = (people, C_new, p1)
        elif moved < TOL:
            print(f"Loop {k}: demand moved {moved:.4f} < {TOL}; stopping")
            loops.append({"loop": k, "share_of_car_trips_moved": f"{moved:.4f}", "converged": "yes"})
            break
        C = C_new if C is None else C + (C_new - C) / k
        results["with feedback"] = (people, C, p1)
        path = RAW / f"feedback_demand_{name}_loop{k}.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["home_tract", "work_tract", "car_trips"])
            ii, jj = np.nonzero(C >= MIN_TRIPS)
            for a, b in zip(ii, jj):
                w.writerow([zones[a], zones[b], f"{C[a, b]:.4f}"])
        print(f"Loop {k}: {C.sum():,.0f} peak-hour car trips (demand moved {moved:.4f}); wrote {path.name}")
        if args.dry_run:
            return
        suffix = f"_{name}_loop{k}"
        subprocess.run([sys.executable, "-u", str(HERE / "equilibrium.py"), "--demand", str(path), "--out", suffix,
                        "--skims", "--max-iter", str(args.max_iter)], check=True)
        s = summary(HERE / f"congestion_summary{suffix}.csv")
        new_delay = gm.load_delay(zones, RAW / f"car_skims{suffix}.npz")
        w8 = C / C.sum()
        loops.append({"loop": k, "share_of_car_trips_moved": f"{moved:.4f}", "converged": "",
                      "peak_hour_car_trips": round(C.sum()),
                      "mean_delay_change_min": f"{(w8 * (new_delay - delay)).sum():+.3f}",
                      "vehicle_hours_equilibrium": s["vehicle_hours_equilibrium"],
                      "average_trip_minutes_equilibrium": s["average_trip_minutes_equilibrium"],
                      "final_relative_gap": s["final_relative_gap"]})
        if k == 1:
            results["without feedback"] += (s,)
        results["with feedback"] = (people, C, p1, s)
        delay = new_delay
    out = HERE / f"feedback_{name}_loops.csv"
    gm.write(out, [{**{f: "" for f in ("peak_hour_car_trips", "mean_delay_change_min", "vehicle_hours_equilibrium",
                                        "average_trip_minutes_equilibrium", "final_relative_gap")}, **r} for r in loops])

    rows = []
    base_tab = gm.county_table(T, county)
    tabs = {label: gm.county_table(v[0], county) for label, v in results.items()}
    for key, b in base_tab.items():
        rows.append({"measure": f"commuters, {key[0]} to {key[1]}", "base": round(b),
                     **{label: round(t[key]) for label, t in tabs.items()}})
    rows.append({"measure": "peak-hour car trips", "base": round(base_car.sum()),
                 **{label: round(v[1].sum()) for label, v in results.items()}})
    rows.append({"measure": "transit share of commuters on observed pairs", "base": f"{modes.transit_share(T, modes.p0):.4f}",
                 **{label: f"{modes.transit_share(v[0], v[2]):.4f}" for label, v in results.items()}})
    for m in ("vehicle_hours_equilibrium", "average_trip_minutes_equilibrium", "road_directions_over_capacity_equilibrium"):
        rows.append({"measure": m, "base": base_sum[m],
                     **{label: (v[3][m] if len(v) > 3 else "") for label, v in results.items()}})
    gm.write(HERE / f"feedback_{name}_result.csv", rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
