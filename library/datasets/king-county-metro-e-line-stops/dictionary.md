# Data dictionary

## stops.csv

One row per stop, in order, for one weekday RapidRide E Line trip each way that starts between 7 and 8 a.m. 71 rows.

| Column | Meaning | Units |
| --- | --- | --- |
| direction | southbound runs to downtown Seattle, northbound to Aurora Village | text |
| order | Order along the line | number |
| stop | Stop name | text |
| feet_from_start | Distance along the line from the first stop | feet |
| scheduled_minutes | Scheduled time from the first stop | minutes |

## trips_by_hour.csv

One row per direction and starting hour, Tuesday to Thursday.

| Column | Meaning | Units |
| --- | --- | --- |
| hour | Hour the trip starts. 24 and up are after midnight | hour |
| trips | Scheduled trips starting in that hour | trips |
| average_minutes | Average scheduled time, end to end | minutes |
