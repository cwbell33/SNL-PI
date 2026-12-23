"""Route shares and fit before and after the downtown and income corrections (income_variant.py), King County Metro routes.

    python library/analysis/puget-sound-bus-route-market-share/corrected_share.py

After trip_tables.py --income and route_potential.py 1.5,1.5,5 --income. Writes corrected_share.csv (every route: its riders
against the model, 1.0 being a typical route, and its share of competitive potential riders, before and after) and
corrected_fit.csv (how well modelled riders match counted ones, which neither version was fitted to).
"""
import numpy as np
import pandas as pd

import market_share as ms


def main():
    r = pd.read_csv(ms.RIDERS, dtype={"route": str, "period_code": str})
    real = r[(r.agency == "kcm") & (r.period_code == "261")].set_index("route").avg_weekday_riders
    out, fit = {}, []
    for label, tag in (("before", "_weighted"), ("after", "_weighted_income")):
        m = ms.potential(tag)
        q = m[m.a == "kcm"].groupby("route")[["potential", "potential_3.7x", "model_riders"]].sum()
        q["real"] = real
        q = q.dropna()
        k = q.real / q.model_riders
        out[f"riders_against_model_{label}"] = (k / k.median()).round(2)
        out[f"share_of_competitive_pct_{label}"] = (100 * q.real / q["potential_3.7x"]).round(1)
        out[f"share_of_all_pct_{label}"] = (100 * q.real / q.potential).round(1)
        e = np.log(k)
        fit.append([label, len(q), round(q.model_riders.rank().corr(q.real.rank()), 3), round(q.model_riders.sum() / q.real.sum(), 2), round(e.std(), 3),
                    round(float(np.average((e - np.average(e, weights=q.real)) ** 2, weights=q.real)) ** 0.5, 3)])
    d = pd.DataFrame(out)
    d.insert(0, "changed_since_count", [x in ms.CHANGED for x in d.index])
    d.to_csv(ms.HERE / "corrected_share.csv", lineterminator="\n")
    f = pd.DataFrame(fit, columns=["version", "routes", "rank_correlation", "model_over_real_total", "sd_ln_gap", "sd_ln_gap_weighted_by_riders"])
    f.to_csv(ms.HERE / "corrected_fit.csv", index=False, lineterminator="\n")
    print(f.to_string(index=False))
    print(d.loc[["C Line", "40", "70", "H Line", "D Line", "E Line", "62", "G Line", "7", "36"]].to_string())


if __name__ == "__main__":
    main()
