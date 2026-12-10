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
