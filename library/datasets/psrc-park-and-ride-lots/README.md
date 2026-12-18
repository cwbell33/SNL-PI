---
title: Park-and-ride lots, capacity and cars parked, King, Pierce and Snohomish counties, 2002-2025 (PSRC park-and-ride database)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: "TODO: a maintainer should confirm. PSRC publishes the layer openly on ArcGIS Online; its license field only explains how overlapping agency counts are handled and doesn't say whether the data may be republished. Until confirmed, only the script is committed; the data stays in raw/."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-10
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

The Puget Sound Regional Council's park-and-ride database: each lot's parking spaces and the number of cars parked there, by year from 2002, as reported by the region's transit agencies. This copy keeps King, Pierce and Snohomish counties (Kitsap is left out).

| Year | Lots | Spaces | Cars counted | Share of spaces used |
| --- | --- | --- | --- | --- |
| 2019 | 186 | 41,973 | 32,142 | 77% |
| 2020 | 186 | 38,869 | 9,326 | 24% |
| 2023 | 179 | 45,951 | 14,895 | 32% |
| 2024 | 171 | 44,105 | 16,197 | 37% |
| 2025 | 163 | 44,300 | 18,525 | 42% |

In 2025, 105 lots were permanent and 58 leased (often church or shopping-centre lots). 19 lots were at least 85% full, the level WSDOT treats as operating at capacity, including the Link garages at Lynnwood City Center (96%), Mountlake Terrace (98%), Angle Lake (94%), Tukwila International Boulevard (97%) and Shoreline South/148th (92%).

**The data isn't in the repository.** PSRC's terms don't say whether it may be republished, so `fetch.py` downloads it into `raw/` on your computer (Git ignores `raw/`). Run `python library/datasets/psrc-park-and-ride-lots/fetch.py` from the repository folder. Tested on 2026-12-10.

**Limits:**
- Occupancy is one count, or an average of counts, per lot and year; PSRC's dashboard has the details of how each agency counts (`TODO` open it). It is not a count of transit riders: some cars carry more than one, and some park for other reasons.
- Some counts exceed the lot's spaces (Sumner Red Apple Market: 113 cars, 48 spaces), probably cars parked outside marked stalls or a different count date.
- Some lots are reported by more than one agency; PSRC says it keeps King County Metro's, Kitsap Transit's, Pierce Transit's or Community Transit's figures before Sound Transit's.
- The coordinates are converted from Washington State Plane North (US feet), which we inferred from the values and checked against five known stations; PSRC's layer doesn't state the projection.

Used by: [Transit commuters on each route](../../maps/puget-sound-commute-transit-routes/README.md) (driving to transit) and the [commute mode-choice model](../../analysis/puget-sound-commute-mode-choice/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Park-and-ride lots with yearly capacity, occupancy and utilization, from the region's transit agencies, and the totals above | Puget Sound Regional Council, "Park_and_Ride" feature service, https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/Park_and_Ride/FeatureServer/0 (ArcGIS Online item 22216a92cbdc47eebf153e2398902738); dataset page https://www.psrc.org/park-and-ride-database | capacity, occupancy, utilization_rate, data_year; item description | 2026-12-10 | TODO |
| When lots are reported by several agencies, the counts from King County, Kitsap, Pierce and Community Transit come before Sound Transit's | Same item | licenseInfo | 2026-12-10 | TODO |
| A park-and-ride used at 85% or more is treated as operating at capacity | WSDOT Multimodal Mobility Dashboard, Central Puget Sound Interstate 5, park and rides, https://wsdot.wa.gov/about/data/multimodal-mobility-dashboard/dashboard/central-puget-sound/interstate5-cps/park-and-ride.htm | TODO (seen only in a search summary) | 2026-12-10 | TODO |
