"""Features of the commute mode-choice model with time in logs (used by log_time_fit.py and scenario.py).

The earlier versions put minutes in linearly: a minute costs the same on a 30-minute and a 150-minute trip, which
over-penalises long trips and, in the CTPP refit, made a boarding look like a bonus (boarding_diagnostics.py). Here
the utility of transit against driving for a pair, for each way of reaching transit (on foot, or by driving to a
park-and-ride lot), is

    constant
    + b_ride * ln(riding minutes)          riding = in the vehicle + 3 x expected minutes late (+ the drive to the lot)
    + b_car * ln(driving minutes)          driving = free-flow + the road model's congestion delay
    + b_wait * waiting minutes at the morning boardings
    + b_off * mean of the waiting minutes at midday, in the PM peak, in the evening and at night
    + b_walk * walking minutes
    + b_board * boardings
    + b_job * ln(job density at work) + b_dist * ln(km from the work tract to downtown Seattle) + b_size * ln(jobs in the work tract)
    + b_pop * ln(population density at home)
    + b_pnr * (1 if reached by driving to a lot)

so the weight on a minute of riding on a trip is b_ride / riding minutes, which falls as the trip gets longer.
"""
import numpy as np

import mode_choice as mc

FEATURES = ["ln_ride_min", "ln_car_min", "wait_min", "wait_offpeak_mean_min", "walk_min", "boardings",
            "ln_job_density_work", "ln_dist_downtown_work", "ln_jobs_in_tract_work", "ln_population_density_home",
            "park_and_ride_constant"]
LATE = mc.LATE_MULTIPLIER


def riding_minutes(d):
    """Riding minutes for transit on foot and by car (the drive to the lot counts as riding), with lateness."""
    foot = d["ride_min"] + LATE * d["mean_late_min"]
    car = d["pnr_ride_min"] + d["pnr_drive_min"] + LATE * d["pnr_mean_late_min"]
    return foot, car


def design(d, features=FEATURES):
    """X (2 x pairs x (1 + features)) and ok (2 x pairs): the options are transit on foot, then transit by car. The
    constant is first. Feature names as in FEATURES, plus any key of d (for the car options, d['pnr_' + name] if it
    exists, as in mode_choice.design)."""
    n = len(d["w"])
    one, zero = np.ones(n), np.zeros(n)
    foot_ride, car_ride = riding_minutes(d)
    drive = d["car_min"] + d["car_delay_min"]
    special = {
        "ln_ride_min": (np.log(np.maximum(foot_ride, 1.0)), np.log(np.maximum(car_ride, 1.0))),
        "ln_car_min": (np.log(np.maximum(drive, 1.0)),) * 2,
        "ln_job_density_work": (d["ln_job_density_work"],) * 2,
        "ln_dist_downtown_work": (d["ln_dist_downtown_work"],) * 2,
        "ln_jobs_in_tract_work": (d["ln_jobs_in_tract_work"],) * 2,
        "ln_population_density_home": (d["ln_population_density_home"],) * 2,
        "park_and_ride_constant": (zero, one),
    }
    cols = [(one, one)]
    for f in features:
        cols.append(special[f] if f in special else (d[f], d["pnr_" + f]))
    Xw = np.column_stack([c[0] for c in cols])
    Xp = np.column_stack([c[1] for c in cols])
    return np.stack([Xw, Xp]), np.stack([d["ok_skim"], d["ok_pnr"]])


def reference_riding_minutes(d, theta, X, ok, lam=0.0):
    """Riding minutes of the option each pair would use (the better of the two at lam 0, else the share-weighted
    mean), to turn a utility change into minutes of riding at that trip's length."""
    foot, car = riding_minutes(d)
    _, _, w = mc.access(theta, X, ok, lam)
    return w[0] * foot + w[1] * car
