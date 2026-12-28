---
title: "Pooled Uber and Lyft rides in Chicago, 2019, 2024 and 2025"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "TODO: a maintainer should confirm. The city's data portal says 'See Terms of Use'. Only small tables of totals are committed, not trip records."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Chicago makes Uber, Lyft and similar companies report every trip, including whether the rider agreed to share and whether they were matched. That shows how pooling works with real people. Seattle has no public record like it.

| October, Monday to Thursday | 2019 | 2024 | 2025 |
| --- | --- | --- | --- |
| Riders who agreed to share | 15.8% | 6.1% | 5.5% |
| Of those, matched | 56% | 61% | 66% |
| Extra minutes when matched | 4.8 | 5.5 | 6.1 |
| Discount when matched | 24% | 34% | 63% |

- [by_year.csv](by_year.csv): rides, miles, minutes and fares for riders alone, unmatched and matched.
- [same_trips.csv](same_trips.csv): matched rides against rides alone between the same two community areas.
- [by_hour.csv](by_hour.csv): all rides and miles by day and hour, for one week in October 2025. Weekday rush hours (6 to 9 a.m. and 3 to 7 p.m.) hold 24% of the miles, and the rest of the weekday from 5 a.m. to 8 p.m. holds 28%.

To rebuild: `python library/datasets/chicago-pooled-rides/fetch.py`. It takes about 10 minutes, because the city's service is slow.

**Limits:**

- **Four days a year** for pooling, Monday to Thursday in the second week of October. Weekends may differ. The hourly table covers one full week.
- **Extra minutes are an estimate.** We compare averages between the same pair of areas, not the same trip. Matched rides may also happen at busier times. Waiting for pickup isn't recorded.
- **We can't see car miles saved.** The records don't link the riders who shared a car.
- **Fares are rounded to $2.50.** The 2025 discount is based on very low fares and may partly reflect rounding.
- **"Matched" is measured differently in 2019.** That year's table has no matched column, so we count rides whose car carried more than one booking before it emptied.
- **The drop since 2019 isn't only taste.** What the companies offered also changed over those years. TODO: when and where each offered pooled rides.

Used by: [what pooling robotaxi rides would do](../../analysis/pooled-robotaxi-tradeoffs/README.md) and [what a robotaxi charge would raise](../../analysis/robotaxi-charge-revenue/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| 2019 trips | City of Chicago, Transportation Network Providers - Trips (2018 - 2022): https://data.cityofchicago.org/d/m6dm-c72p | Totals by area, October 7 to 10 | 2026-12-28 | TODO |
| 2024 trips | City of Chicago, Transportation Network Providers - Trips (2023 - 2024): https://data.cityofchicago.org/d/n26f-ihde | Same, October 7 to 10 | 2026-12-28 | TODO |
| 2025 trips, column meanings and rounding | City of Chicago, Transportation Network Providers - Trips (2025 - ): https://data.cityofchicago.org/d/6dvr-xwnh | Same, October 6 to 9; all rides by hour, October 6 to 12; description | 2026-12-28 | TODO |
