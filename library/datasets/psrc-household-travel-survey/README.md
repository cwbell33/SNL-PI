---
title: Household travel survey trips, workers and households, central Puget Sound, 2017-2025 (PSRC Regional Travel Study)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: TODO
# retrieved: YYYY-MM-DD
retrieved: 2026-12-13
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

The Puget Sound Regional Council's household travel survey, five waves (2017, 2019, 2021, 2023, 2025): 229,253 trips, 29,179 people and 14,890 households in King, Pierce, Snohomish and Kitsap counties, each trip with its purpose, mode, departure time and the census tracts of its two ends, each worker with their work tract and the commute benefits their employer offers (transit passes, parking), each household with its home tract, income and vehicles. 15,828 trips are on transit (7%). `fetch.py` downloads the tables from PSRC's public data portal and keeps only the fields this repository uses (no race, ethnicity, gender, sexuality, disability, age or coordinates).

It is here to answer what the commute-only data cannot: when transit riders actually travel, for each purpose, locally rather than nationally; how non-commute trips choose between car and transit; and whether employer transit passes and parking subsidies explain the differences between work destinations that the commute model cannot see.

**Local timing of transit trips** ([transit_trips_by_period.csv](transit_trips_by_period.csv), weighted): of trips with a workplace at one end (7,194 trips; both directions of the commute), 24% start in the morning peak (6:45-8:44), 37% in the PM peak (15:00-18:29), 16% before the peak, 15% midday, 5% in the evening and 3% at night; of all other transit trips (8,634), 11% start in the morning peak, 44% midday, 31% in the PM peak, 9% in the evening, 3% early and 1% at night. The national survey (NHTS 2022; [dataset](../nhts-2022-transit-time-of-day/README.md)) puts 15.5% of non-commute transit trips in the morning peak window, against 11% here.

**Limits:**
- **License not stated.** The portal lists no license or terms for these tables (`license: TODO`). Per the repository's data policy, the downloads stay in `raw/` (not committed); only the script and small summary tables are committed. A maintainer may want to ask PSRC about redistribution.
- **A sample of households, not of all trips.** 7,194 and 8,634 transit trips are enough for shares by part of the day but thin for any single tract pair; model fits need pooling across years.
- **2021 is small and pandemic-affected** (10,013 trips, 330 of them transit). **2025 is only partly weighted:** 12,861 of its 38,980 trips have no weight (every trip in 2017 to 2023 has one), so shares weighted by `trip_weight` leave out a third of the 2025 trips; 442 of the 15,828 transit trips have none.
- **Tracts:** 12,188 trips (5%) lack a 2020 tract at one end or both; 15,535 of the transit trips have both. The survey records both 2010 and 2020 tract definitions.
- **Employer benefit answers** are often `Missing Response` (for the transit benefit 15,143 of 29,179 persons), so their use needs care.
- **Boardings are not counted.** A trip on transit is one record whatever the transfers; I did not check how PSRC records them (the table has linked-trip fields that were not downloaded).
- Weights are PSRC's; I have not checked how they were built.

**Uber, Lyft and taxi trips** ([ride_hail_trips.csv](ride_hail_trips.csv), weighted): those starting in Seattle in 2023 and 2025 averaged 5.7 miles, and half were under 3.3. That is only 123 trips by 77 households, and times are as people reported them. `trip_length.py` rebuilds it in seconds.

**Length of bus and train trips** ([transit_trip_length.csv](transit_trip_length.csv), weighted, 2,814 trips): 7.3 miles on average in 2023 and 2025, and half were under 4.5. The two years differ: 8.0 miles in 2023, 6.7 in 2025.

**How far household cars go** ([car_miles_by_household.csv](car_miles_by_household.csv), weighted, 2023): about 6,700 miles a year per car in Seattle (95% range 5,900 to 7,600) and 7,800 in the rest of the region. One-car Seattle homes average 7,500; homes with two or more average 6,200 per car. Probably low: the weights cover Monday to Thursday only, trips over 200 miles are left out, and people forget trips. By home type ([car_miles_by_home_type.csv](car_miles_by_home_type.csv)), one-car apartment homes average 8,300 miles and one-car houses 6,800, but the ranges overlap too much to call that a real gap. `car_miles.py` rebuilds both in about 30 seconds.

**Trips inside Seattle** ([seattle_trips_by_hour.csv](seattle_trips_by_hour.csv), weighted, 2023 and 2025): about 1.4 million trips by car, 740,000 on foot and 200,000 by transit on a weekday, counting each person. Hours are as people reported them, and cells from fewer than 10 survey trips are hidden. `seattle_trips.py` rebuilds it in seconds.

Used by: [what pooling robotaxi rides would do](../../analysis/pooled-robotaxi-tradeoffs/README.md), [what Seattle households might do](../../analysis/seattle-household-car-choices/README.md), [what rides cost in Seattle](../../analysis/driverless-fleet-vs-ownership/README.md) and [the existing-riders off-peak estimate](../../analysis/puget-sound-transit-service-priorities/README.md) (timing of transit trips by part of the day). Next: a non-commute mode-choice model.

To rerun: `python library/datasets/psrc-household-travel-survey/fetch.py` from the repository folder (about 20 minutes, 126 MB into `raw/`; `--summarise` rebuilds the three summary tables from `raw/` alone). Tested 2026-12-13.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Survey years, the public data portal and its tables | PSRC Household Travel Survey Program: https://www.psrc.org/household-travel-survey-program ; portal: https://household-travel-survey-psregcncl.hub.arcgis.com/ | Program page; portal "About the Survey Data" | 2026-12-13 | TODO |
| Trips, persons, households, variables and values tables (public access, no license stated) | PSRC ArcGIS feature services: https://services6.arcgis.com/GWxg6t7KXELn1thE/arcgis/rest/services/ (Household_Travel_Survey_Trips, _Persons, _Households, _Variables, _Values) | FeatureServer layer 0, query endpoint; item metadata (access public, license none) | 2026-12-13 | TODO |
| Variable meanings, employer commute benefits, tract fields | PSRC HTS codebook 2023 (v2): https://www.psrc.org/sites/default/files/2024-12/PSRC-HTS-Codebook-2023-v2.xlsx | Variable list; fields commute_subsidy_*, origin_tract_*, dest_tract_*, trip_weight | 2026-12-13 | TODO |
| Share of transit trips by part of the day | This dataset: fetch.py | transit_trips_by_period.csv | 2026-12-13 | TODO |
