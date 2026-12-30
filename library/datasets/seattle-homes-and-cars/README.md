---
title: "Where Seattle's cars live: homes by type and cars owned, and houses by garage"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "Public records: US Census Bureau (public domain) and King County Assessor public data. TODO: a maintainer should confirm the county's terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

**Most second cars live at houses. Most one-car and car-free homes are apartments.**

| Seattle households, 2020 to 2024 | No car | One car | Two or more |
| --- | --- | --- | --- |
| House | 3,900 | 41,800 | 93,200 |
| Townhouse | 1,300 | 12,100 | 8,700 |
| Building with 2 to 4 homes | 2,600 | 9,700 | 6,300 |
| Building with 5 or more homes | 62,600 | 100,200 | 19,900 |
| **All homes** | **70,600** | **164,200** | **128,700** |

- Houses and townhouses are 79% of homes with two or more cars, and 33% of homes with one.

**About three in four houses have a garage or carport on record.** The shares below count each house once.

| On record with the county | Houses | Townhouses |
| --- | --- | --- |
| Detached garage | 27% | 2% |
| Garage in the basement | 27% | 48% |
| Attached garage | 17% | 4% |
| Carport only | 5% | 2% |
| None | 24% | 44% |

- The middle detached garage at a house is 300 square feet, about one car wide.

## Files

- [homes_and_cars.csv](homes_and_cars.csv): households by type of building and cars owned, with ranges.
- [cars_per_home.csv](cars_per_home.csv): cars per household, by type of building: 1.9 at houses, 1.4 at townhouses, 1.3 in buildings with 2 to 4 homes and 0.8 in larger ones.
- [garages.csv](garages.csv): houses and townhouses by the garage on record.

To rebuild: `python library/datasets/seattle-homes-and-cars/fetch.py` (about a minute; 80 MB into `raw/`, which is not committed).

## Limits

- **The household counts come from a sample.** Each has a range, usually a few percent for the large groups. Totals run within about 2.5% of the Census table in [car-ownership-facts](../car-ownership-facts/README.md).
- **Owning a car says nothing about where it is parked.** Neither source says who parks on the street.
- **Garages are as the assessor recorded them.** Some are now storage or living space, and new ones can be missing. "No garage" can still mean a driveway.
- **Houses with two kinds of garage are counted under one:** detached first, then basement, then attached. Buildings with more than one home are left out.
- **Seattle here means** the Census Bureau's seven sample areas made up of exactly the city's tracts.

Used by: [curb spaces by kind of home](../seattle-curb-spaces-by-home/README.md) and [what Seattle households might do](../../analysis/seattle-household-car-choices/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Households by building type and cars | Census Bureau, American Community Survey 2020-2024 public use file, Washington households: https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_hwa.zip | BLD, VEH, WGTP and its 80 replicate weights | 2026-12-28 | TODO |
| Which sample areas make up Seattle | Census Bureau tract to PUMA table: https://www2.census.gov/geo/docs/maps-data/data/rel2020/2020_Census_Tract_to_2020_PUMA.txt | PUMAs 23312 to 23318 | 2026-12-28 | TODO |
| Garages | King County Assessor data download: https://info.kingcounty.gov/assessor/DataDownload/default.aspx | Residential Building, Accessory and Parcel files; accessory type 1 is a detached garage and 2 a carport | 2026-12-28 | TODO |
