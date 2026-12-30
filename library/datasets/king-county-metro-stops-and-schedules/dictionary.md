# Data dictionary

## stops.csv

One row per stop, in order, for a typical weekday trip each way starting in the 8 a.m., noon and 5 p.m. hours, on the RapidRide E Line, Route 44 and Route 270. 474 rows.

| Column | Meaning | Units |
| --- | --- | --- |
| route | E Line, 44 or 270 | text |
| direction | Where the trip is headed | text |
| starting_hour | Hour the trip starts: 8, 12 or 17 | hour |
| order | Order along the line | number |
| stop | Stop name | text |
| feet_from_start | Distance along the line from the first stop | feet |
| scheduled_minutes | Scheduled time from the first stop | minutes |

## trips_by_hour.csv

One row per route, direction and starting hour, Tuesday to Thursday.

| Column | Meaning | Units |
| --- | --- | --- |
| route | E Line, 44 or 270 | text |
| direction | Where the trip is headed | text |
| hour | Hour the trip starts. 24 and up are after midnight | hour |
| trips | Scheduled trips starting in that hour | trips |
| average_minutes | Average scheduled time, end to end | minutes |
