---
title: "Driverless taxis: vehicles, partnerships, city rollouts, fares and costs, December 2026"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: technology
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
license: "TODO: a maintainer should confirm. Facts typed in from public pages, with a few quoted words per row; each page keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

Who runs driverless taxis in the US, in what vehicles, in which cities, and what is known about fares and costs, as of December 28, 2026. An assistant typed these in from public pages.

- [vehicles.csv](vehicles.csv): 19 pairs of a self-driving company and a vehicle, from cars carrying the public to announced plans.
- [cities.csv](cities.csv): 30 pairs of a company and a US city, with start date, who can ride, area, airport and depot operator.
- [figures.csv](figures.csv): 49 numbers on fleets, staffing, depots, fares, vehicle and running costs, and company finances.

Column meanings are in [dictionary.md](dictionary.md).

**Limits:**
- **This goes out of date fast.** Several cities opened or changed in the last two months.
- **Many rows rest on news and tracker sites.** `source_kind` says which. Most city rows come from one tracker, Robotaxi Atlas. Some of its pages were last checked in October, and its page on Motional was already out of date.
- **Company statements are not audited.** Only the Texas counts and the Zoox exemption come from public records.
- **Not complete.** The file covers taxi-style service in the US. Companies abroad share one row, and other testers are left out.

**Check:** `check.py` looks for each row's quoted words on its source page. On 2026-12-28 it found 89 of 98. The other 9 are on Uber, TechCrunch and GeekWire pages that refused the script; the same words were found in copies opened earlier that day. This shows the words are there, not that we read them correctly.

Used by: [driverless taxis today](../../analysis/driverless-taxi-landscape/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

Every row in the three tables has its own `source_url`. These are the ones used most, plus sources for cells that come from a second page.

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Vehicles authorized for driverless use in Texas, by company | Texas Department of Motor Vehicles, Automated Motor Vehicle Authorization Program: https://www.txdmv.gov/sites/default/files/body-files/AV_Program_Report_10292026.pdf | Company and Vehicle Summary Report, data as of 10/29/2026 | 2026-12-28 | TODO |
| Zoox vehicle description and exemption for up to 2,500 vehicles a year | National Highway Traffic Safety Administration, 91 FR, July 31, 2026: https://www.govinfo.gov/content/pkg/FR-2026-07-31/html/2026-15485.htm | Background; Terms and Conditions | 2026-12-28 | TODO |
| Waymo's fleet, rides and miles | Waymo: https://waymo.com/blog/2026/12/2026-year-in-review/ | Post, December 22, 2026 | 2026-12-28 | TODO |
| Waymo city start dates for Miami, Nashville, Denver, San Diego, Tampa and Las Vegas | Waymo blog, for example https://waymo.com/blog/2026/09/ride-in-denver-san-diego-tampa/ | Launch posts, January to September 2026 | 2026-12-28 | TODO |
| Other city dates, areas and airports | Robotaxi Atlas (secondary): https://www.robotaxiatlas.com/ | City and operator pages | 2026-12-28 | TODO |
| Moove runs Waymo's cars in Phoenix and Miami, Avis in Dallas, Element in San Diego | Automotive World (secondary): https://www.automotiveworld.com/news/waymo-leans-on-canada-firm-element-for-montreal-service/ | Article, October 19, 2026 | 2026-12-28 | TODO |
| Waymo seats up to four riders | Waymo: https://waymo.com/rides/ | Page text | 2026-12-28 | TODO |
| Obi's fare study | Robotaxi Atlas (secondary; Obi's own report refused our download): https://www.robotaxiatlas.com/waymo-vs-uber-price/ | Table and text | 2026-12-28 | TODO |
| Tesla fares by city | Robotaxi Price Index (secondary): https://robotaxiprice.com/tesla-robotaxi-price/ | Tables | 2026-12-28 | TODO |
