"""Check the full-day model's Link boardings against Sound Transit's counts.

Run from the repository folder, after the base run's route check (fullday.py writes fullday_routes_base.csv and
fullday_routes_base_weighted.csv):

    python library/analysis/puget-sound-full-day-model/link_check.py

The model's weekday boardings on the 1 and 2 Lines together (the two lines share the stations from Chinatown-ID to Lynnwood, and
the model's quickest-path routing puts a rider on whichever comes first, so only their sum means much) against Sound Transit's
average weekday boardings in the months after the 2 Line began crossing Lake Washington (late March 2026): April, May and August
2026. June and July are left out because of the FIFA World Cup, which Sound Transit names as the main reason June rose.
The model network is the January 2027 timetable, with the same Link lines and stations.
Writes fullday_link_check.csv.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ST = HERE.parents[1] / "datasets" / "sound-transit-link-boardings" / "link_boardings_monthly.csv"
MONTHS = [(2026, 4), (2026, 5), (2026, 8)]


def main():
    st = pd.read_csv(ST)
    st = st[[(y, m) in MONTHS for y, m in zip(st.year, st.month)]]
    actual = float(st.average_weekday_boardings.mean())
    rows = []
    for suffix, label in (("", "quickest on the clock"), ("_weighted", "waits and walks weighted")):
        r = pd.read_csv(HERE / f"fullday_routes_base{suffix}.csv")
        model = float(r[(r.agency == "sound_transit") & r.route.isin(["1 Line", "2 Line"])].model_weekday_boardings.sum())
        rows.append({"routing": label, "model_weekday_boardings_1_and_2_lines": round(model),
                     "sound_transit_average_weekday_boardings": round(actual),
                     "months": "; ".join(f"{y}-{m:02d}" for y, m in MONTHS), "ratio_model_to_actual": round(model / actual, 3)})
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "fullday_link_check.csv", index=False, lineterminator="\n")
    print(out.to_string(index=False))
    print(st[["year", "month", "average_weekday_boardings"]].to_string(index=False))


if __name__ == "__main__":
    main()
