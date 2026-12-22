# Data dictionary: WSDOT corridor performance

All figures are WSDOT's, copied unchanged from its dashboard charts. Weekdays only. An empty cell means WSDOT gave no value.

## travel_times.csv

One row per year, commute, time of day and lane type (309 rows).

| Column | Meaning | Units |
| --- | --- | --- |
| year | Calendar year, 2019 to 2024 (I-5: 2020 to 2024) | year |
| highway | I-5, I-90 or I-405 | name |
| commute | Start and end of the trip | name |
| time_of_day | Morning or Evening | text |
| lane_type | GP: regular lanes. HOV: carpool lanes. ETL: express toll lanes. Transit: bus trips. HOV/Reversible: I-5 express lanes | text |
| lane_note | WSDOT's note on which carpool lane was used, if any | text |
| average_peak_minutes | Average trip time at the slowest five minutes of the peak | minutes |
| p95_peak_minutes | 95th percentile trip time at that time: about one weekday in 20 is worse | minutes |
| posted_speed_minutes | Trip time at the speed limit | minutes |
| max_throughput_speed_minutes | Trip time at the speed where the road carries the most vehicles, about 85% of the limit | minutes |

## hov_reliability.csv

One row per year and carpool commute (50 rows). Includes SR 520.

| Column | Meaning | Units |
| --- | --- | --- |
| year | Calendar year, 2020 to 2024 | year |
| commute, time_of_day | Trip and peak | text |
| pct_of_peak_hour_at_45mph | How often the carpool lane averaged at least 45 mph in the peak hour | percent |
| met_standard | yes if at or above the state's 90% standard | yes/no |

## flow_in_congestion.csv

One row per year, location and five-minute slot from 05:00 to 20:55 (1,920 rows). WSDOT calls this throughput productivity.

| Column | Meaning | Units |
| --- | --- | --- |
| year | 2023 or 2024 | year |
| highway, location | Highway, direction, cross street and milepost | text |
| time | Start of the five-minute slot | 24-hour clock |
| pct_of_highest_flow | Vehicles carried as a share of the year's highest five-minute weekday flow there. 100 when traffic isn't congested, even if few cars are present | percent |

## severe_congestion.csv

One row per year, commute and five-minute slot (3,598 rows). Whole commutes, not single points.

| Column | Meaning | Units |
| --- | --- | --- |
| year | 2023 or 2024 | year |
| highway, commute | Highway, and start and end of the trip | name |
| time | Five-minute slot, 05:00 to 19:55 | 24-hour clock |
| pct_of_weekdays_under_36mph | Share of weekdays on which the trip averaged under 36 mph, which WSDOT calls severe congestion (60% of a 60 mph limit). The chart does not say which lanes; we take it to be the regular lanes | percent |

## Quirks

- **100% does not mean full.** At 5 a.m. the road is nearly empty and shows 100. Read only the values below 100, as flow lost while congested.
- **A low value is not proof that a queue cut the road's capacity.** The same reading appears where traffic is backed up from a bottleneck farther on.
- **I-5 at I-90, southbound:** the average while congested fell from 75% in 2023 to 61% in 2024. That is a large change for one year, so check it with WSDOT before relying on it.
- **I-405 at SR 169, southbound:** 100 all day in 2023, then below 100 for much of 2024. Treat it with the same care.
- **I-405, Bellevue to Tukwila:** WSDOT's file labels the special lane ETL in every year, but its text describes the same commute as an HOV route in 2024.
- **I-5 "Regular HOV lane" and "Reversible lanes" rows** show identical times on some trips. We use only the regular lane rows.
- **I-90 carpool trips** are measured over a slightly shorter distance than regular trips (14 minutes at the speed limit against 16). Compare each with its own `posted_speed_minutes`.

## Check against WSDOT's text

The dashboard's written highlights say seven of ten carpool commutes missed the standard in 2024, and that I-405 from Bellevue to Tukwila scored 11%, up from 8% in 2023. The downloaded table matches on all three.
