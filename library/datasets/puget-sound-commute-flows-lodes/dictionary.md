# Data dictionary: commute flows by census tract (LODES)

All three files cover the 863 2020 census tracts in King (FIPS 53033), Pierce (53053) and Snohomish (53061) counties, Washington. Counts are LODES primary jobs (job type JT01) held by Washington residents with a Washington job. A "worker" below means one such job. Years: 2019 and 2024.

Tract codes are 11-digit GEOIDs: state (2 digits), county (3) and tract (6), for example `53033008102`.

## tract_flows.csv

One row per year, home tract and work tract, both in the three counties, **for pairs with 10 or more workers only**.

| Column | Meaning | Units |
| --- | --- | --- |
| year | LODES data year | year |
| home_tract | Tract of the home census block | GEOID |
| work_tract | Tract of the work census block | GEOID |
| workers | Primary jobs held by people living in home_tract with the job in work_tract (LODES S000, summed over block pairs) | jobs |

Rows where home_tract equals work_tract are people who live and work in the same tract.

## county_flows.csv

One row per year, home county and work county. Exact counts.

| Column | Meaning | Units |
| --- | --- | --- |
| year | LODES data year | year |
| home_county | County of residence: King, Pierce or Snohomish | name |
| work_county | County of the job | name |
| workers | All primary jobs for this county pair | jobs |
| workers_in_tract_pairs_under_10 | The part of `workers` in tract pairs with fewer than 10 workers, which tract_flows.csv leaves out | jobs |

## tracts.csv

One row per year and tract. Counts of 1 to 9 are written `<10`.

| Column | Meaning | Units |
| --- | --- | --- |
| year | LODES data year | year |
| tract | Tract GEOID | GEOID |
| county | King, Pierce or Snohomish | name |
| workers_living_region_job | Workers living in the tract with a job anywhere in the three counties (the model's trip origins, before removing same-tract workers) | jobs |
| jobs_held_by_region_residents | Jobs in the tract held by people living anywhere in the three counties (the model's trip destinations, before removing same-tract workers) | jobs |
| workers_same_tract | Workers who live and work in this tract | jobs |
| workers_living_any_wa_job | Workers living in the tract with a job anywhere in Washington | jobs |
| jobs_held_by_any_wa_resident | Jobs in the tract held by anyone living in Washington | jobs |
| lat, lon | The tract's point, in decimal degrees: the mean of its census blocks' internal points, weighted by workers living plus jobs located in each block in 2024 | degrees |
| point_method | `activity` for the weighted point; `block_mean` (unweighted mean of block points) for the three water-only tracts with no workers or jobs | text |

The point is the same in both years. A block's internal point is guaranteed to be inside the block but is not its centroid (LODES technical document, footnote 17).

## Notes

- **Totals.** 2019: 1,606,722 workers living and working in the three counties, 33,150 of them in their own tract (plus 157 tracts with 1-9). 2024: 1,682,252 and 40,276 (plus 37 tracts with 1-9).
- **Outside the region.** Jobs in the three counties held by Washington residents living elsewhere (for example Kitsap or Thurston counties) are in `jobs_held_by_any_wa_resident` but not in the flows. In 2024 that is 1,952,821 - 1,682,252 = 270,569 jobs. Residents with jobs elsewhere in Washington: 1,808,569 - 1,682,252 = 126,317.
- **Water tracts.** 53033990100, 53061990002 and 53061990100 have no workers or jobs.
- **How it was cut down.** The raw block-pair files are about 15 MB each; fetch.py keeps only pairs with both ends in the three counties and totals them by tract. The full tract flows, including pairs under 10, are written to `raw/` for the model and are not committed.
- **Adding years.** Add the year to `YEARS` in fetch.py. The tract points are always taken from the last year in `YEARS`.
