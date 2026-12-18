"""Check the full-day model's Link boardings station by station against Sound Transit's counts.

Run from the repository folder, after the base run's trips have been routed for every part of the day (fullday.py --check, which
writes raw/stop_boardings_fd_base_<period>.csv next to transit_assign.py):

    python library/analysis/puget-sound-full-day-model/link_station_check.py
    python library/analysis/puget-sound-full-day-model/link_station_check.py --tag _fd_ap   # trips routed from access points
                                                                                          # (writes fullday_link_stations_ap.csv)

Adds up the model's weekday boardings on the 1 and 2 Lines at each station over the six parts of the day (quickest paths on the
clock), and sets them against Sound Transit's average weekday boardings in October 2026 (the dashboard month with the same stations
as the model's January 2027 timetable). Writes fullday_link_stations.csv (each station, with the model's boardings split by how
riders reached the platform: walking from where the trip starts, from a park-and-ride lot, off a bus, off another train, or off
another route such as the monorail) and prints the rank correlation, the total ratio and the ratio for groups of stations.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
RAW = ROOT / "library/maps/puget-sound-commute-transit-routes/raw"
ST = ROOT / "library/datasets/sound-transit-link-boardings/station_boardings_monthly.csv"
PERIODS = ["early", "peak", "midday", "pm", "evening", "night"]
LINK = {"sound_transit:100479", "sound_transit:2LINE"}
MONTH = (2026, 10)
# The timetable's stop names where Sound Transit's dashboard names the station differently.
RENAME = {"Westlake": "Westlake/Seattle", "Int'l Dist/Chinatown": "International District/Chinatown",
          "Univ of Washington": "University of Washington", "SODO": "Sodo", "Tukwila Int'l Blvd": "Tukwila International Blvd"}
GROUPS = {
    "downtown (Chinatown-ID to Westlake)": ["International District/Chinatown", "Pioneer Square", "Symphony", "Westlake/Seattle"],
    "Capitol Hill to Northgate": ["Capitol Hill", "University of Washington", "U District", "Roosevelt", "Northgate"],
    "north of Northgate": ["Pinehurst", "Shoreline South/148th", "Shoreline North/185th", "Mountlake Terrace", "Lynnwood City Center"],
    "SODO to Rainier Beach": ["Stadium", "Sodo", "Beacon Hill", "Mount Baker", "Columbia City", "Othello", "Rainier Beach"],
    "Tukwila to Federal Way": ["Tukwila International Blvd", "Angle Lake", "Kent Des Moines", "Star Lake", "Federal Way Downtown"],
    "SeaTac/Airport": ["SeaTac/Airport"],
    "2 Line only (Judkins Park to Redmond)": ["Judkins Park", "Mercer Island", "South Bellevue", "East Main", "Bellevue Downtown",
                                              "Wilburton", "Spring District", "BelRed", "Overlake Village", "Redmond Technology",
                                              "Marymoor Village", "Downtown Redmond"],
}


def main():
    import sys
    tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else "_fd_base"
    suffix = "" if tag == "_fd_base" else "_" + tag.split("_")[-1]
    model = pd.concat([pd.read_csv(RAW / f"stop_boardings{tag}_{p}.csv") for p in PERIODS])
    model = model[model.route_key.isin(LINK)]
    model["station"] = model.stop_name.replace(RENAME)
    parts = ["walk", "park_and_ride", "from_bus", "from_rail", "from_other"]
    split = model.groupby("station")[[f"boardings_{a}" for a in parts]].sum().round()
    split.columns = [f"model_{a}" for a in parts]
    m = model.groupby("station").boardings.sum().rename("model_weekday_boardings")
    st = pd.read_csv(ST)
    st = st[(st.year == MONTH[0]) & (st.month == MONTH[1])].set_index("station").average_weekday_boardings
    df = pd.concat([m, st.rename("sound_transit_average_weekday_boardings")], axis=1)
    missing = df[df.isna().any(axis=1)]
    if len(missing):
        print("not matched:\n", missing)
    df = df.dropna()
    df["ratio"] = (df.model_weekday_boardings / df.sound_transit_average_weekday_boardings).round(3)
    df = df.sort_values("sound_transit_average_weekday_boardings", ascending=False)
    df.model_weekday_boardings = df.model_weekday_boardings.round()
    df.join(split).reset_index(names="station").to_csv(HERE / f"fullday_link_stations{suffix}.csv", index=False, lineterminator="\n")
    rho = df.model_weekday_boardings.rank().corr(df.sound_transit_average_weekday_boardings.rank())
    print(f"{len(df)} stations; rank correlation {rho:.2f}; model {df.model_weekday_boardings.sum():,.0f} against "
          f"{df.sound_transit_average_weekday_boardings.sum():,.0f} (ratio {df.model_weekday_boardings.sum() / df.sound_transit_average_weekday_boardings.sum():.2f})")
    for g, names in GROUPS.items():
        x = df.loc[[n for n in names if n in df.index]]
        print(f"  {g}: model {x.model_weekday_boardings.sum():,.0f}, Sound Transit {x.sound_transit_average_weekday_boardings.sum():,.0f}, "
              f"ratio {x.model_weekday_boardings.sum() / x.sound_transit_average_weekday_boardings.sum():.2f}")
    print(df.to_string())


if __name__ == "__main__":
    main()
