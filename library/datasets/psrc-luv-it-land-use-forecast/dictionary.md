# Data dictionary: PSRC LUV-it land use forecast

Both files are written by fetch.py into `raw/` and are not committed.

## raw/luv_it_tract_2010.csv

The published table, one row per 2010 census tract in King, Kitsap, Pierce and Snohomish counties (776 rows). Counts of
households, people or jobs; no missing values were found.

| Column | Meaning |
| --- | --- |
| County | County name |
| Tract | 11-digit 2010 tract GEOID |
| households_<year> | Households |
| HHPop_<year> | People in households |
| GQ_<year> | People in group quarters (dormitories, nursing homes, prisons and the like) |
| TotPop_<year> | All people (HHPop plus GQ) |
| AllJobs<year> | All jobs, including work not in covered employment (estimated by PSRC from the ACS) |
| F<yy>Con_Res, F<yy>Manuf_WTU, F<yy>Retail, F<yy>FIRES, F<yy>Gov, F<yy>Edu | Jobs by sector group, year <yy>: construction and resources; manufacturing, wholesale, transport and utilities; retail; finance, insurance, real estate and services; government; education |

Years: 2018, 2020, 2025, 2030, 2035, 2040, 2044 and 2050. 2020 is controlled to actual estimates at county, city and target
geographies; 2018 is the model's base year.

## raw/luv_it_growth_2024_2046_tract_2020.csv

One row per 2020 tract in King, Pierce and Snohomish counties that overlaps a 2010 tract with land (875 rows).

| Column | Meaning |
| --- | --- |
| tract_2020 | 11-digit 2020 tract GEOID |
| households_2024, households_2046 | Households |
| population_2024, population_2046 | All people (TotPop) |
| jobs_2024, jobs_2046 | All jobs (AllJobs) |
| households_growth, population_growth, jobs_growth | 2046 less 2024 |

How it is made:
- 2024 lies between 2020 and 2025, and 2046 between 2044 and 2050; each is interpolated in a straight line.
- Each 2010 tract's values are split among the 2020 tracts it overlaps by share of the 2010 tract's land (the tract
  crosswalk dataset). The shares of one 2010 tract are rescaled to add to one.
- Three water tracts with no land are left out (53033990100, 53061990002, 53061990100). At most 175 people live in them by 2050.

Quirk: the values are fractions after splitting; they are rounded to one decimal.
