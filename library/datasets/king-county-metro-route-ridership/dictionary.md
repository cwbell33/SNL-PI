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
