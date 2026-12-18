"""Do household income or household size belong in the commute mode-choice model?

Run from the repository folder, after the household income and size dataset's fetch.py (the terms themselves are added by mode_choice.py).
The screen and compare hold stage 1 at log_model_parameters_before_household.csv, the published fit before these terms were adopted (2026-12-16):

    python library/analysis/puget-sound-commute-mode-choice/household_fit.py screen          # compare the versions, point estimates
    python library/analysis/puget-sound-commute-mode-choice/household_fit.py compare E C     # one version against another, split by split
    python library/analysis/puget-sound-commute-mode-choice/household_fit.py final E 300     # one version, full fit with error bars

Both are properties of the home tract, so they enter where population density at home already does: stage 2, the fit to
each tract's transit share. (In stage 1 every home tract has its own baseline, which absorbs them.) Car ownership is left
out on purpose: whether a household owns a car depends partly on the transit service and walkability it has.

The versions and the rule for keeping a variable were written down, and committed, before any version was fitted.

- A  the current model
- B  A + ln(median household income)
- C  A + share of households under $50,000 + share at $150,000 or more (lets both ends of the income range differ)
- D  A + average household size
- E  C + D
- F  B + D

screen: stage 2 only, with stage 1 held at the published fit. Each version is scored on tracts it was not fitted to (five
folds of home tracts, repeated over five random splits): log-likelihood, and the error in predicted transit share in
percentage points, weighted by commuters. Each is also fitted on King County homes alone and on the other two counties alone.

A set of terms is kept only if all of the following hold:
1. it scores a higher held-out log-likelihood than the same model without it, on every one of the five splits;
2. it lowers the held-out error by at least 0.1 percentage points, averaged over the splits;
3. each of its coefficients has the same sign in King County and in the other two counties;
4. in the full fit with error bars (final), each of its coefficients has a 95% interval that excludes zero.
Household size is judged against A, and again on top of whichever income version is kept.

Outputs: household_model_screen.csv and household_model_coefficients.csv; final writes household_model_parameters_<X>.csv
and household_model_fit_<X>.csv. On 2026-12-16 version E was adopted as the current model (MODEL_REVIEW.md, section 12); these files are the record of the test.
"""
import csv
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import log_time_fit as lt  # noqa: E402

DATA = HERE.parents[1] / "datasets" / "puget-sound-tract-household-income-size" / "household_income_size.csv"
DENSITY = "ln_population_density_home"
PREVIOUS = "log_model_parameters_before_household.csv"  # stage 1 of the model without these terms, which the screen holds fixed
VERSIONS = {
    "A": [],
    "B": ["ln_median_income"],
    "C": ["under_50k", "from_150k"],
    "D": ["household_size"],
    "E": ["under_50k", "from_150k", "household_size"],
    "F": ["ln_median_income", "household_size"],
}
SPLITS, FOLDS = 5, 5


def setup():
    d, ks, y, tot = lt.load()
    return d, ks, y, tot


def _score(job):
    """Fit stage 2 for one version on one set of tracts. For a fold, return the held-out score; for a county group, the coefficients."""
    version, kind, split, fold = job
    g = lt._shared
    d, t1 = g["d"], g["t1"]
    lt.HOME = [DENSITY] + VERSIONS[version]
    X, ok = lt.lm.design(d, lt.PAIR + lt.HOME + ["park_and_ride_constant"])
    n = len(d["names"])
    _, usable = lt.mc.fit_tracts(d)
    if kind == "fold":
        folds = np.random.default_rng(split).integers(0, FOLDS, n)
        train, test = usable & (folds != fold), usable & (folds == fold)
    else:
        king = np.array([str(t).startswith("53033") for t in d["names"]])
        train = usable & {"all": np.ones(n, bool), "King County": king, "Pierce and Snohomish": ~king}[kind]
    th, _ = lt.stage2(d, X, ok, t1, train)
    if kind != "fold":
        return version, kind, dict(zip(lt.HOME, th[1 + len(lt.PAIR):-1]))
    p, has = lt.mc.tract_share(th, X, ok, d, 0.0)
    m = test & has & (d["car_n"] + d["transit_n"] > 0)
    T, C = d["transit_n"][m], d["car_n"][m]
    q = np.clip(p[m], 1e-9, 1 - 1e-9)
    ll = float((T * np.log(q) + C * np.log(1 - q)).sum())
    sq = float(((T + C) * (T / (T + C) - q) ** 2).sum())
    return version, split, ll, sq, float((T + C).sum())


def screen():
    import os
    d, *_ = setup()
    with open(HERE / PREVIOUS, newline="", encoding="utf-8") as f:
        published = {r["term"]: float(r["coefficient"]) for r in csv.DictReader(f)}
    state = {"d": d, "t1": np.array([published[f] for f in lt.PAIR]), "PAIR": lt.PAIR, "HOME": lt.HOME}
    workers = max(1, (os.cpu_count() or 4) - 2)
    jobs = [(v, "fold", s, k) for v in VERSIONS for s in range(SPLITS) for k in range(FOLDS)]
    totals = {}
    for v, s, ll, sq, w in lt.parallel(_score, jobs, workers, state):
        t = totals.setdefault((v, s), [0.0, 0.0, 0.0])
        t[0] += ll; t[1] += sq; t[2] += w
    rows = []
    for v in VERSIONS:
        ll = np.array([totals[v, s][0] for s in range(SPLITS)])
        base = np.array([totals["A", s][0] for s in range(SPLITS)])
        err = np.array([100 * np.sqrt(totals[v, s][1] / totals[v, s][2]) for s in range(SPLITS)])
        err0 = np.array([100 * np.sqrt(totals["A", s][1] / totals["A", s][2]) for s in range(SPLITS)])
        rows.append({"version": v, "added": " + ".join(VERSIONS[v]) or "(current model)",
                     "held_out_log_likelihood": round(float(ll.mean()), 1), "gain_over_A": round(float((ll - base).mean()), 1),
                     "splits_better_than_A": "" if v == "A" else int((ll > base).sum()),
                     "held_out_error_points": round(float(err.mean()), 2), "error_change_points": round(float((err - err0).mean()), 2)})
        print(rows[-1], flush=True)
    lt.write(HERE / "household_model_screen.csv", rows)
    groups = ["all", "King County", "Pierce and Snohomish"]
    out = []
    for v, kind, coef in lt.parallel(_score, [(v, k, 0, 0) for v in VERSIONS for k in groups], workers, state):
        for term, c in coef.items():
            out.append({"version": v, "fitted_on": kind, "term": term, "coefficient": round(float(c), 3)})
            print(out[-1], flush=True)
    lt.write(HERE / "household_model_coefficients.csv", out)


def compare(version, against):
    """Held-out scores of one version against another on each split: the rule's check of household size on top of the income terms kept."""
    import os
    d, *_ = setup()
    with open(HERE / PREVIOUS, newline="", encoding="utf-8") as f:
        published = {r["term"]: float(r["coefficient"]) for r in csv.DictReader(f)}
    state = {"d": d, "t1": np.array([published[f] for f in lt.PAIR]), "PAIR": lt.PAIR, "HOME": lt.HOME}
    jobs = [(v, "fold", s, k) for v in (version, against) for s in range(SPLITS) for k in range(FOLDS)]
    totals = {}
    for v, s, ll, sq, w in lt.parallel(_score, jobs, max(1, (os.cpu_count() or 4) - 2), state):
        t = totals.setdefault((v, s), [0.0, 0.0, 0.0])
        t[0] += ll; t[1] += sq; t[2] += w
    rows = []
    for s in range(SPLITS):
        a, b = totals[version, s], totals[against, s]
        rows.append({"version": version, "against": against, "split": s + 1, "gain_in_held_out_log_likelihood": round(a[0] - b[0], 1),
                     "error_change_points": round(100 * (np.sqrt(a[1] / a[2]) - np.sqrt(b[1] / b[2])), 3)})
        print(rows[-1], flush=True)
    lt.write(HERE / f"household_model_compare_{version}_{against}.csv", rows)


def final(version, draws):
    d, ks, y, tot = setup()
    out = Path(tempfile.mkdtemp())
    (out / "raw").mkdir()
    lt.HOME = [DENSITY] + VERSIONS[version]
    lt.HERE = out
    lt.final(d, ks, y, tot, draws)
    shutil.copy(out / "log_model_parameters.csv", HERE / f"household_model_parameters_{version}.csv")
    shutil.copy(out / "log_model_fit.csv", HERE / f"household_model_fit_{version}.csv")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "screen":
        screen()
    elif a[0] == "compare":
        compare(a[1], a[2])
    elif a[0] == "final":
        final(a[1], int(a[2]) if len(a) > 2 else 0)
