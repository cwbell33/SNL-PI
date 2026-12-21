# Data dictionary

`raw/route_weekday_riders.csv` (not committed)

| Column | Meaning |
| --- | --- |
| agency | kcm (King County Metro), st (Sound Transit Express), ct (Community Transit) |
| route | Route number or RapidRide / Swift line name |
| period_code | The site's code for the service period |
| period | The dates that code covers |
| avg_weekday_riders | Average weekday riders on the route in the period |
| latest_for_route | True for the newest period the site has for the route |
| destinations | The site's description of the route |

`raw/stops/<agency>_<route>_<period>.csv` (not committed): the site's own download. One row per direction, stop and part of the day (AM 5 to 9, MID 9 to 3, PM 3 to 7, XEV 7 to 10, XNT 10 to 5), with boardings, alightings and passengers on board on leaving, per trip, and boardings and alightings per day.
