# Data dictionary: metro_route_ridership.csv

One row per King County Metro route in Table 18 of the 2025 System Evaluation (122 rows), in the report's order. Numbers are as printed, with thousands separators removed.

| Column | Meaning | Units |
| --- | --- | --- |
| route | Route number, or RapidRide line (`A Line` to `H Line`) | text |
| rides_fall_2023 | Average weekday rides, fall 2023 service period; blank where the report says N/A (new routes with no direct predecessor) | rides per weekday |
| rides_fall_2024 | Average weekday rides, fall 2024 service period | rides per weekday |
| change_in_rides | Change from fall 2023 to fall 2024, as printed | rides per weekday |
| platform_hours_fall_2023 | Platform hours, fall 2023 (`TODO` confirm the report's definition: per weekday) | hours |
| platform_hours_fall_2024 | Platform hours, fall 2024 | hours |
| change_in_platform_hours | Change, as printed | hours |

**Notes**

- For routes 630, 635 and 907 the printed change differs from the difference of the printed rides by 1 to 4, presumably from rounding in the report; the values are kept as printed.
- Routes 600 to 999 are mostly DART and community shuttle routes.
- Rides count boardings: the report defines its productivity measure as riders "who board a vehicle" per platform hour (measures table, PDF page 36), so a rider who transfers between two Metro routes presumably counts once on each (`TODO` confirm).

# Data dictionary: metro_route_reliability.csv

One row per Metro route in Table 15 (percent late, Appendix D) or Table 23 (trip delivery, Appendix J) of the 2025 System Evaluation (108 rows). Percentages as printed, without the % sign; blank where the report gives none.

| Column | Meaning | Units |
| --- | --- | --- |
| route | Route number (including `21X`) or RapidRide line | text |
| weekday_pct_late | Share of weekday trips late; for RapidRide, the share failing headway adherence (footnote 13) | percent |
| saturday_pct_late, sunday_pct_late | The same for Saturdays and Sundays; blank for routes without weekend service in the table | percent |
| late_measure | `on-time` or `headway adherence` (RapidRide) | text |
| unplanned_cancellations_pct | Unplanned trip cancellations | percent of scheduled trips |
| trip_delivery_pct | Trips delivered (100 minus cancellations) | percent of scheduled trips |

**Notes**

- `TODO` the report's methodology appendix says over which months the lateness and cancellation figures are measured, and what counts as late; record them here.
- The report says interlined routes (for example 65 and 67) show identical trip delivery rates, because a cancelled trip cancels both.
- DART routes are not in Table 15 (footnote 13).

## metro_route_history.csv

One row per route and period, from Appendix G (Appendix D in 2021) of the 2016 to 2022 System Evaluations.

| Column | Meaning | Units |
| --- | --- | --- |
| route | Route as numbered in that period (for example 8, 15X, E Line) | text |
| period | fall or spring and the year | text |
| weekday_rides | Average weekday rides on the route, rounded by Metro (to 100 in 2016-2019 editions) | rides |
| platform_hours | Average weekday platform hours, hours the vehicles are in service from leaving to returning to the base, layover included | hours |
| edition | The System Evaluation the value comes from (the newest that has the period) | year |
| rides_in_older_edition, hours_in_older_edition | The same figure in an older edition, if any (blank otherwise) | |

Quirks: the fall 2020 table (2021 edition) includes routes suspended during the pandemic, which have 0 rides and hours in fall 2020; the 2022 edition's table is for spring 2021 and spring 2022, not fall; the 2016 edition has spring and fall 2015 in a layout that does not parse for the fall, so fall 2015 comes from the 2017 edition (restated).
