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

## fleet.csv

| Column | Meaning |
| --- | --- |
| month | Last month of the period, or month of the figure |
| area | Place or filing the count covers. The pilot filing doesn't say where each car works |
| cars | Waymo cars |
| note | How it was counted and how solid it is |
| source_url | Where it comes from |

## households.csv

| Column | Meaning |
| --- | --- |
| year | Survey year. No 2020 |
| area | County, or the United States |
| households | All households |
| with_a_car | Households with at least one car, van or light truck at home |
| with_two_or_more | Households with two or more |
| share_without_a_car | Households with none, as a share of all |
| plus_or_minus | 90% margin of error on that share |
