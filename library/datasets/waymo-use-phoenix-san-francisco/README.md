---
title: "Waymo trips and miles in Phoenix and San Francisco, 2023-2026"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "TODO: a maintainer should confirm. Small tables of totals from public reports by an airport, two California agencies, the federal government and Waymo. The files themselves are not copied here."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

How much people use Waymo in its two oldest markets, from the public records we could find.

- [phoenix_airport.csv](phoenix_airport.csv): **monthly trips at Phoenix's airport** by Waymo, Uber and Lyft, and taxis, January 2022 to July 2026. These are counts.
- [california_trips.csv](california_trips.csv): **Waymo's monthly trips in California,** August 2023 to September 2026, and how many started in San Francisco through December 2024. After that, the state's public files black out where trips start.
- [miles_by_area.csv](miles_by_area.csv): **Waymo's driverless miles by quarter and area,** through September 2026. Includes miles with no passenger.
- [fleet.csv](fleet.csv): **how many cars Waymo has.** 2024 to March 2025 are counted from its state filings. Later rows are published figures, each with its source and how solid it is.
- [households.csv](households.csv): **households with and without a car,** 2019 to 2025, for these areas, King County and the country.
- [driving_totals.csv](driving_totals.csv): all vehicles' daily miles in San Francisco and the Phoenix area, 2024.

To rebuild: `python library/datasets/waymo-use-phoenix-san-francisco/fetch.py`. It downloads about 150 MB into `raw/`, which is not committed.

**Limits:**

- **We found no public count of all Waymo trips in Phoenix.** Only the airport's.
- **January and February 2026 at the Phoenix airport look doubtful.** Waymo's count halves for two months, then recovers. February's figure, 22,013, is also exactly the taxi figure. We kept what the report says.
- **Waymo's areas changed in December 2025,** from depots to counties. Miles for that quarter are left blank because the two don't line up.
- **Waymo doesn't publish cars by city.** Its state filings listed each car through March 2025, but not where it worked. Phoenix figures are from the press.
- **Households:** the Census Bureau has no standard one-year release for 2020. The 2019 service returned nothing for King and Santa Clara counties (TODO).
- **Waymo reports its own trips and miles.** Uber and Lyft report theirs to the airport.

**Checks:** all four airport columns add up to the report's yearly totals. Trips by county add up to the state total within 25 trips in every month that has them.

Used by: [Waymo's share of trips](../../analysis/waymo-share-of-trips/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Airport trips by type | Phoenix Sky Harbor International Airport, Monthly Commercial Ground Transportation Report, July 2026: https://www.skyharbor.com/media/fqngagpj/gt-master-trip-stats-jul-26.pdf | Total, Taxi, Rideshare and Autonomous tables | 2026-12-28 | TODO |
| February 2026 Waymo and taxi counts are the same in earlier reports too | Same series, March 2026: https://www.skyharbor.com/media/a5ffgdhd/gt-master-trip-stats-mar-26.pdf | Taxi and Autonomous tables | 2026-12-28 | TODO |
| Waymo's California trips and where they start | California Public Utilities Commission, Autonomous Vehicle Programs: Quarterly Reporting: https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting | Waymo driverless deployment, monthly and tract files, 2023 to 2025 Q2 | 2026-12-28 | TODO |
| California trips from July 2025 | [Dataset](../waymo-california-monthly-miles/README.md) | monthly.csv | 2026-12-28 | TODO |
| Waymo's miles by area | Waymo Safety Impact Hub: https://waymo.com/safety/impact/ | "RO Miles per Location" file, one for each quarter from September 2024 to September 2026 | 2026-12-28 | TODO |
| San Francisco vehicle miles | Caltrans, 2024 California Public Road Data: https://dot.ca.gov/-/media/dot-media/programs/research-innovation-system-information/documents/hpms/hpms-2024-prd-a11y.pdf | Table 6, San Francisco total | 2026-12-28 | TODO |
| Phoenix area vehicle miles | Federal Highway Administration, Highway Statistics 2024: https://www.fhwa.dot.gov/policyinformation/statistics/2024/pdf/hm71.pdf | Table HM-71 | 2026-12-28 | TODO |
| Cars listed in Waymo's state filings, December 2023 to March 2025 | California Public Utilities Commission, same page as above | Waymo driverless pilot, per-vehicle files; different cars with miles | 2026-12-28 | TODO |
| 808 cars in January to March 2025; 3,871 in the June 2026 recall; 1,618 estimated in the Bay Area | Laarabi and Spurlock, Lawrence Berkeley National Laboratory, October 2026 preprint, not yet peer reviewed: https://doi.org/10.21203/rs.3.rs-11092430/v1 | "Waymo fleet size" | 2026-12-28 | TODO |
| 875 cars at the San Francisco depot, August 2025 | Vital City (secondary, reporting a state filing): https://vitalcity-nyc.github.io/waymo-map/methodology.md | Fleet counting | 2026-12-28 | TODO |
| More than 800 cars in the Bay Area and 400 in Phoenix, 2025 | Automotive World (secondary): https://www.automotiveworld.com/analysis/waymo-confirms-fleet-size-now-exceeds-2000-robotaxis/ | Article | 2026-12-28 | TODO |
| 500 cars in Phoenix, November 2025 | Carbon Credits (secondary): https://carboncredits.com/?p=39367 | Article | 2026-12-28 | TODO |
| Over 7,000 cars in all, December 2026 | [Dataset](../robotaxi-companies-and-city-rollouts/README.md) | figures.csv | 2026-12-28 | TODO |
| Households by number of cars | Census Bureau, American Community Survey one-year table B08201, 2019 and 2021 to 2025: https://www2.census.gov/programs-surveys/acs/summary_file/2025/table-based-SF/data/1YRData/acsdt1y2025-b08201.dat | Total, no vehicle and one vehicle, with 90% margins | 2026-12-28 | TODO |
