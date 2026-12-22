# Data dictionary: raw/positions.csv

One row per new report from a bus. Not committed.

| Column | Meaning | Units |
| --- | --- | --- |
| vehicle | Metro's number for the bus | id |
| route | Route, translated from Metro's route id | text |
| direction | 0 or 1, as in Metro's timetable. Route 62: 0 northbound, 1 southbound | code |
| trip | Trip in Metro's timetable | id |
| start_date | Service day of the trip | YYYYMMDD |
| time | When the bus reported | seconds since 1 January 1970, UTC |
| lat, lon | Position | degrees, WGS 84 |
| status | In transit to, arriving at, or stopped at a stop | code |
| stop_id | The stop that status refers to | id |
| stop_sequence | That stop's place in the trip | count |
