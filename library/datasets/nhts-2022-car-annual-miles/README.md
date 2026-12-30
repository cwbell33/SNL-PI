---
title: How many miles a year US household cars are driven, 2022 National Household Travel Survey
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
license: Public domain (U.S. government work)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

How many miles a year US household cars are driven, from the 2022 National Household Travel Survey, weighted to the country. Cars here means cars, vans, SUVs and pickups that nobody uses for business.

- **Many cars are driven little.** 33% go under 4,000 miles a year (95% interval 31% to 34%). Those cars cover only 3% of all miles.
- **Second cars are driven less.** In homes with two or more cars, half of the least-used ones go under 4,000 miles (48% to 52%).
- **Trips:** the average trip by a household driver is 11.5 miles and 24 minutes, or 29 miles an hour.

- **All travel:** people aged 5 and up make 2.28 trips a day, by any means, and 2.21 in metro areas of 3 million or more.

Files: [trips_per_person.csv](trips_per_person.csv), [share_by_annual_miles.csv](share_by_annual_miles.csv) and [driving_speed.csv](driving_speed.csv). To rerun: `python library/datasets/nhts-2022-car-annual-miles/fetch.py`. It downloads about 4.5 MB into `raw/`, which is not committed.

**Limits:**

- **Miles are the household's own guess,** often a round number. The average here is 13,900 a year. Total US miles divided by all vehicles gives about 11,300, so people may be guessing high. If so, more cars are driven little than this shows.
- **National, not Puget Sound.** Large metro areas look almost the same as the country.
- **2022 may still carry some pandemic effects.**
- 170 of the 12,653 cars, vans, SUVs and pickups not used for business have no mileage and are left out.

Used by: [riding in robotaxis or buying self-driving cars](../../analysis/driverless-fleet-vs-ownership/README.md) and [Waymo's share of trips](../../analysis/waymo-share-of-trips/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Miles a year, vehicle type, business use, metro size, trips and weights | Federal Highway Administration, 2022 NextGen National Household Travel Survey, public-use files: https://nhts.ornl.gov/media/2022/download/csv.zip | vehv2pub.csv: ANNMILES, VEHTYPE, VEHCOMMERCIAL, MSASIZE, WTHHFIN; tripv2pub.csv: DRVR_FLG, TRPTRANS, TRPMILES, TRVLCMIN, WTTRDFIN; perv2pub.csv: WTPERFIN | 2026-12-28 | TODO |
| What the codes mean | NHTS 2022 codebook: https://nhts.ornl.gov/media/2022/doc/codebook.xlsx | Vehicle and Trip sheets | 2026-12-28 | TODO |
| All vehicles average about 11,300 miles | [Dataset](../car-ownership-facts/README.md) | facts.csv, us_miles divided by us_vehicles | 2026-12-28 | TODO |
