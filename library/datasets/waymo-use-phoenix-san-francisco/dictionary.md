# Data dictionary

## phoenix_airport.csv

Commercial trips to and from Phoenix Sky Harbor, by month.

| Column | Meaning |
| --- | --- |
| month | Year and month |
| waymo | The report's "Autonomous" trips. Waymo started limited airport service in late 2022 and full service in August 2024 |
| uber_and_lyft | The report's "Rideshare" trips |
| taxi | Taxi trips |
| all_commercial | The report's total, which also has hotel, parking, prearranged and other vans |

## california_trips.csv

Waymo's driverless service open to the public. A blank means the state's public file doesn't say.

| Column | Meaning |
| --- | --- |
| month | Year and month |
| california | Completed trips statewide |
| passengers | People carried. The count seems to change in April 2026 |
| san_francisco, san_mateo, santa_clara, los_angeles | Trips that started in that county |

## miles_by_area.csv

| Column | Meaning |
| --- | --- |
| quarter_end | Last month of the quarter |
| area | As Waymo names it: depots through September 2025, then counties. Maricopa is the Phoenix area's county. "San Francisco Bay Area", "Atlanta Area" and "All Locations" are sums |
| million_miles_since_2020 | Miles driven with nobody at the wheel since September 2020, in millions |
| million_miles_this_quarter | The difference from the quarter before. Blank for an area's first listing |

## driving_totals.csv

Miles driven a day by all vehicles in 2024, with the source and table.
