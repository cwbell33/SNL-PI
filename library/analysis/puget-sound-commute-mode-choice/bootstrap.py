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

DRAWS = int(sys.argv[1]) if len(sys.argv) > 1 else 500
SEED = 2027


class Model:
    """One version's grouped binomial likelihood, with its gradient, on scaled features."""

    def __init__(self, d, version):
        X, ok = mc.design(d, version)
        self.scale = np.maximum(np.abs(X).max(axis=0), 1e-9)
        self.X = X / self.scale
        self.ok = ok.astype(float)
        self.oi, self.w = d["oi"], d["w"]
        self.n = len(d["names"])
        self.den = np.bincount(self.oi, weights=self.w, minlength=self.n)
        self.T, self.C = d["transit_n"], d["car_n"]

    def f_and_grad(self, t, tw):
        P = self.ok / (1 + np.exp(-np.clip(self.X @ t, -30, 30)))
        num = np.bincount(self.oi, weights=self.w * P, minlength=self.n)
        p = np.clip(np.divide(num, self.den, out=np.zeros(self.n), where=self.den > 0), 1e-9, 1 - 1e-9)
        f = -float((tw * (self.T * np.log(p) + self.C * np.log(1 - p))).sum())
        g_tract = np.divide(tw * (self.T / p - self.C / (1 - p)), self.den, out=np.zeros(self.n), where=self.den > 0)
        g = -(self.X.T @ (g_tract[self.oi] * self.w * P * (1 - P)))
        return f, g

    def fit(self, tw, start):
        res = minimize(self.f_and_grad, start, args=(tw,), jac=True, method="BFGS",
                       options={"maxiter": 3000, "gtol": 1e-7})
        return res.x


def main():
    d = mc.load()
    n = len(d["names"])
    weight = d["car_n"] + d["transit_n"]
    common = np.bincount(d["oi"], weights=d["w"] * d["ok_r5"], minlength=n) > 0
    common &= np.bincount(d["oi"], weights=d["w"] * d["ok_skim"], minlength=n) > 0
    common &= weight > 0
    tracts = np.flatnonzero(common)
    published = {}
    for r in mc.read(mc.HERE / "parameters.csv"):
        published.setdefault(r["version"], []).append(float(r["value"]))
    rng = np.random.default_rng(SEED)
    draws = [np.bincount(rng.choice(tracts, len(tracts)), minlength=n).astype(float) for _ in range(DRAWS)]
    rows, ratio_rows = [], []
    for version, feats in mc.VERSIONS.items():
        m = Model(d, version)
        est = np.array(published[version])
        start = est * m.scale
        full = m.fit(common.astype(float), start) / m.scale
        print(f"{version}: refit matches parameters.csv within {np.max(np.abs(full - est)):.2g}")
        boot = np.array([m.fit(tw, start) / m.scale for tw in draws])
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
            ratios = {"a minute waiting or walking, in minutes of riding": (boot[:, col["wait_and_walk_min"]] / r,
                                                                             est[col["wait_and_walk_min"]] / er),
                      "a boarding, in minutes of riding": (boot[:, col["boardings"]] / r, est[col["boardings"]] / er)}
            if "car_min" in col:
                ratios["a minute of driving, in minutes of transit riding (sign flipped)"] = (
                    -boot[:, col["car_min"]] / r, -est[col["car_min"]] / er)
            if "rail_min" in col:
                ratios["a minute riding rail, in minutes of riding a bus"] = (
                    (r + boot[:, col["rail_min"]]) / r, (er + est[col["rail_min"]]) / er)
            for name, (b, e) in ratios.items():
                lo_, hi_ = np.percentile(b, [2.5, 97.5])
                ratio_rows.append({"version": version, "measure": name, "estimate": f"{e:.2f}",
                                   "ci95_low": f"{lo_:.2f}", "ci95_high": f"{hi_:.2f}"})
    mc.write(mc.HERE / "standard_errors.csv", rows)
    mc.write(mc.HERE / "ratio_intervals.csv", ratio_rows)
    print(f"Wrote standard_errors.csv and ratio_intervals.csv ({DRAWS} draws of {len(tracts)} tracts)")


if __name__ == "__main__":
    main()
