# Data dictionary

## transit_time_of_day.csv

One row per purpose and start hour (48 rows): weekday public-transit trips (bus, streetcar, subway or elevated rail, commuter rail) in the 2022 NHTS public trip file.

| Column | Meaning | Units |
| --- | --- | --- |
| purpose | `commute (home-based work)` (TRIPPURP 01, either direction) or `other` (every other purpose) | text |
| start_hour | Hour the trip started, local time (STRTTIME) | hh:00-hh:59 |
| weighted_share | Share of that purpose's weekday transit trips starting in the hour, with national trip weights (WTTRDFIN) | share (0-1) |
| unweighted_trips | Survey trips in the cell; `<10` where fewer than 10 | trips |

## transit_window_share.csv

One row per purpose (`commute (home-based work)`, `other`, `all`).

| Column | Meaning | Units |
| --- | --- | --- |
| purpose | As above, plus `all` | text |
| window | Start times counted: 6:45 to 8:44 a.m., the transit map's morning window | text |
| weighted_share | Weighted share of the purpose's weekday transit trips starting in the window | share (0-1) |
| ci95_low, ci95_high | 95% interval from 2,000 resamples of households (a household's trips aren't independent) | share (0-1) |
| unweighted_trips | Survey trips for the purpose | trips |
| unweighted_trips_in_window | Of those, starting in the window | trips |
