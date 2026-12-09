# Data dictionary: tract_population.csv

One row per 2020 census tract in King, Pierce and Snohomish counties, Washington (863 tracts). Population and employment are American Community Survey 5-year estimates for 2020-2024: averages over those five years, not a count for one year.

| Column | Meaning | Units |
| --- | --- | --- |
| acs_period | ACS 5-year period | years |
| tract | 11-digit tract GEOID (state, county, tract) | GEOID |
| county | King, Pierce or Snohomish | name |
| population | Total population (B01003_001) | people |
| population_moe | 90% margin of error of population | people |
| employed_residents | Civilian employed population 16 years and over, by where they live (B23025_004) | people |
| employed_residents_moe | 90% margin of error of employed_residents | people |
| land_area_sq_km | Land area, from the 2020 Census Gazetteer (ALAND, square metres / 1,000,000) | km² |
| water_area_sq_km | Water area, from the same file (AWATER) | km² |

**Notes**

- Totals: population 4,061,920 (King 2,287,171; Pierce 930,319; Snohomish 844,430). Employed residents 2,132,242.
- Three water-only tracts (53033990100, 53061990002, 53061990100) have population 0. The Census Bureau reports a special code instead of a margin of error where none can be computed; those codes are kept as delivered.
- Tract margins of error are large: often 15-20% of the estimate. Use the estimates for sums and rates over many tracts rather than for comparing two tracts.
- Second source: these employed residents can be compared with LODES workers by home tract in [puget-sound-commute-flows-lodes](../puget-sound-commute-flows-lodes/README.md). The ACS figure is about 18% higher than LODES's 1,808,569 residents with a Washington primary job in 2024; the two measure different things (see that dataset's limits).
- To add a variable, add it to `VARIABLES` in fetch.py.
