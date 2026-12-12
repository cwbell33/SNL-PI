"""Standard errors for the mode-choice model by resampling home tracts (a cluster bootstrap).

The likelihood in mode_choice.py counts every commuter as an independent choice, but the
information really comes from a few hundred tract shares, which are themselves survey
estimates. Textbook standard errors would be far too small. Instead, this draws the fitted
tracts with replacement, refits every version, and repeats; the spread of the refitted
coefficients is the standard error, and their 2.5th and 97.5th percentiles the 95% interval.

Run from the repository folder, after mode_choice.py:

    python library/analysis/puget-sound-commute-mode-choice/bootstrap.py [draws]

Writes standard_errors.csv and ratio_intervals.csv next to this file.
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).parent))
import mode_choice as mc  # noqa: E402

DRAWS = next((int(a) for a in sys.argv[1:] if a.isdigit()), 500)
SEED = 2027


class Model:
    """One version's grouped binomial likelihood, with its gradient, on scaled features."""

    def __init__(self, d, version):
        X, ok = mc.design(d, version)
        self.lam = mc.NEST.get(version, 1.0)
        self.scale = np.maximum(np.abs(X).reshape(-1, X.shape[-1]).max(axis=0), 1e-9)
        self.X = X / self.scale
        self.ok = ok.astype(bool)
        self.oi, self.w = d["oi"], d["w"]
        self.n = len(d["names"])
        self.den = np.bincount(self.oi, weights=self.w, minlength=self.n)
        self.T, self.C = d["transit_n"], d["car_n"]

    def f_and_grad(self, t, tw):
        if self.X.ndim == 3:  # nested log-sum over the ways to reach transit: its gradient is the share-weighted features
            v, avail, e = mc.access(t, self.X, self.ok, self.lam)
            Xg = np.einsum("an,ank->nk", e, self.X)
        else:
            v, avail = mc.utility(t, self.X, self.ok)
            Xg = self.X
        P = avail / (1 + np.exp(-v))
        num = np.bincount(self.oi, weights=self.w * P, minlength=self.n)
        p = np.clip(np.divide(num, self.den, out=np.zeros(self.n), where=self.den > 0), 1e-9, 1 - 1e-9)
        f = -float((tw * (self.T * np.log(p) + self.C * np.log(1 - p))).sum())
        g_tract = np.divide(tw * (self.T / p - self.C / (1 - p)), self.den, out=np.zeros(self.n), where=self.den > 0)
        g = -(Xg.T @ (g_tract[self.oi] * self.w * P * (1 - P)))
        return f, g

    def fit(self, tw, start):
        res = minimize(self.f_and_grad, start, args=(tw,), jac=True, method="BFGS",
                       options={"maxiter": 3000, "gtol": 1e-7})
        return res.x


def main():
    only = [a for a in sys.argv[1:] if not a.isdigit()]  # version names to redo; the rest of the two output files is kept
    d = mc.load()
    n = len(d["names"])
    weight = d["car_n"] + d["transit_n"]
    samples = dict(zip(("common", "all"), mc.fit_tracts(d)))
    published = {}
    for r in mc.read(mc.HERE / "parameters.csv"):
        published.setdefault(r["version"], []).append(float(r["value"]))
    draws = {}
    for key, sample in samples.items():  # the same seed for each sample, so common-tract draws are unchanged
        rng = np.random.default_rng(SEED)
        tracts = np.flatnonzero(sample)
        draws[key] = [np.bincount(rng.choice(tracts, len(tracts)), minlength=n).astype(float) for _ in range(DRAWS)]
    rows, ratio_rows = [], []
    for version, feats in mc.VERSIONS.items():
        if version not in published or version in mc.NO_BOOTSTRAP or (only and version not in only):
            continue
        key = "all" if version in mc.ALL_TRACTS else "common"
        m = Model(d, version)
        est = np.array(published[version])
        start = est * m.scale
        full = m.fit(samples[key].astype(float), start) / m.scale
        print(f"{version}: refit matches parameters.csv within {np.max(np.abs(full - est)):.2g}")
        boot = np.array([m.fit(tw, start) / m.scale for tw in draws[key]])
        se = boot.std(axis=0, ddof=1)
        lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
        for k, name in enumerate(["constant"] + feats):
            rows.append({"version": version, "parameter": name, "estimate": f"{est[k]:.5f}",
                         "bootstrap_se": f"{se[k]:.5f}", "ci95_low": f"{lo[k]:.5f}", "ci95_high": f"{hi[k]:.5f}",
                         "share_of_draws_with_same_sign": f"{np.mean(np.sign(boot[:, k]) == np.sign(est[k])):.3f}"})
            print(f"  {name:<28} {est[k]:>9.5f}  se {se[k]:.5f}  95% {lo[k]:>9.5f} to {hi[k]:>9.5f}")
        ride = next((f for f in ("ride_min", "ride_minus_car_min", "ride_minus_congested_car_min",
                                    "ride_minus_congested_car_plus_late_min") if f in feats), None)
        if ride:
            col = {f: k + 1 for k, f in enumerate(feats)}
            r = boot[:, col[ride]]
            er = est[col[ride]]
            ratios = {"a boarding, in minutes of riding": (boot[:, col["boardings"]] / r, est[col["boardings"]] / er)}
            if "wait_and_walk_min" in col:
                ratios = {"a minute waiting or walking, in minutes of riding": (boot[:, col["wait_and_walk_min"]] / r,
                                                                                 est[col["wait_and_walk_min"]] / er),
                          **ratios}
            if "wait_min" in col:
                ratios = {"a minute waiting, in minutes of riding": (boot[:, col["wait_min"]] / r, est[col["wait_min"]] / er),
                          "a minute walking, in minutes of riding": (boot[:, col["walk_min"]] / r, est[col["walk_min"]] / er),
                          **ratios}
            if "car_min" in col:
                ratios["a minute of driving, in minutes of transit riding (sign flipped)"] = (
                    -boot[:, col["car_min"]] / r, -est[col["car_min"]] / er)
            if "park_and_ride_constant" in col:
                ratios["driving to a park-and-ride rather than walking to transit, beyond its minutes, in minutes of "
                       "riding"] = (boot[:, col["park_and_ride_constant"]] / r, est[col["park_and_ride_constant"]] / er)
            if "drive_access_min" in col:
                ratios["a minute driving to a park-and-ride, in minutes of riding"] = (
                    (r + boot[:, col["drive_access_min"]]) / r, (er + est[col["drive_access_min"]]) / er)
            if "rail_min" in col:
                ratios["a minute riding rail, in minutes of riding a bus"] = (
                    (r + boot[:, col["rail_min"]]) / r, (er + est[col["rail_min"]]) / er)
            for name, (b, e) in ratios.items():
                lo_, hi_ = np.percentile(b, [2.5, 97.5])
                ratio_rows.append({"version": version, "measure": name, "estimate": f"{e:.2f}",
                                   "ci95_low": f"{lo_:.2f}", "ci95_high": f"{hi_:.2f}"})
    if only:  # keep the rows of the versions not redone
        for name, new in (("standard_errors.csv", rows), ("ratio_intervals.csv", ratio_rows)):
            keep = [r for r in mc.read(mc.HERE / name) if r["version"] not in only]
            if name == "standard_errors.csv":
                rows = keep + new
            else:
                ratio_rows = keep + new
    mc.write(mc.HERE / "standard_errors.csv", rows)
    mc.write(mc.HERE / "ratio_intervals.csv", ratio_rows)
    print(f"Wrote standard_errors.csv and ratio_intervals.csv ({DRAWS} draws of {int(samples['common'].sum())} "
          f"tracts, or {int(samples['all'].sum())} for versions fitted on all tracts)")


if __name__ == "__main__":
    main()
