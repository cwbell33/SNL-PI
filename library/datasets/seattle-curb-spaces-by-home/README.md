---
title: "How many curb parking spaces are in front of each kind of Seattle home"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "TODO: a maintainer should confirm. Our counts, made from City of Seattle open map services and King County lots. The maps themselves are not copied here."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: measure.py
---

## Summary

**A Seattle house has about two legal curb spaces in front. A townhouse has less than half of one, and a home in a duplex, triplex or fourplex about two thirds of one.**

![Legal curb spaces against cars owned, per home, by kind of home](curb_and_cars.svg)

| Kind of home | Curb spaces per home | If people park closer | Per lot or site | Cars per home | Spaces per car |
| --- | --- | --- | --- | --- | --- |
| House | 1.9 | 2.3 | 1.9 | 1.9 | About 1 |
| Townhouse | 0.4 | 0.5 | 3.5, shared by about 9 homes | 1.4 | 0.3 |
| Duplex, triplex or fourplex | 0.65 | 0.8 | 1.7, shared by 2 or 3 homes | 1.3 | 0.5 |
| Building with 5 or more homes | 0.1 | 0.1 | 3.4 | 0.8 | 0.1 |

- **Houses vary a lot.** About 23% have none or nearly none, 24% have one, 28% have two and 25% have three or more. Corner lots average 3.8.
- **A street driveway costs about one public space.** Mid-block houses average 1.9 spaces without a street driveway and 1.2 with one, on slightly wider lots.
- **A house with a second home on the lot** has about 2 spaces for both, or 0.9 each.
- **The curb has room for houses' cars, on average.** It has room for about 3 in 10 townhouse cars and half of multiplex cars. The rest need a driveway, a garage or someone else's curb.

## How we counted

We counted every block front in the city where a lot faces a street, 43,172 in all, by the city's own rules for parking studies ([Tip 135](https://www.seattle.gov/DPD/Publications/CAM/Tip135.pdf)):

1. Take off 20 feet by each crosswalk, marked or not, and 30 feet at stop signs.
2. Take off driveways and alleys, plus 5 feet on each side.
3. Count cars in each stretch left, using the city's table: 16 feet holds one, 32 holds two, 54 holds three.
4. Share those spaces among the lots behind them. Touching townhouse lots count as one site, so back units share with front ones.

**Two checks**

- **Aerial photos.** An assistant looked at 28 random fronts on King County's 2025 photos before seeing the computer's answer. Trees, gravel or short lengths hid six. On the other 22, the computer found 88 openings and 183 spaces; the photo reading found 81 and 217. So the map count runs low, by about 16% here. See [photo_check.csv](photo_check.csv).
- **An older field count.** The city's 2018 study averaged 22 unrestricted spaces a block, both sides, in four areas. Ours averages about 21, where parking is allowed.

The city's own map lists about 40% more spaces, because outside paid areas it divides block length by a car length and ignores driveways.

## Files

- [by_home.csv](by_home.csv), [by_lot.csv](by_lot.csv), [driveways.csv](driveways.csv), [by_area.csv](by_area.csv): the results.
- [photo_check.csv](photo_check.csv): the 28 fronts checked by eye.
- [curb_and_cars.svg](curb_and_cars.svg): the chart, drawn by `chart.py`.

To rebuild: run `fetch.py` (about 2 minutes, 36 MB into `raw/`, which is not committed), then `measure.py` (under a minute; needs shapely and numpy), then `chart.py`.

## Limits

- **This is supply, not empty space.** It doesn't say how many spaces are taken, or by whom. Curb spaces are public, not the home's own.
- **Hydrants aren't taken off.** The one city map we found is marked for approved use only. Each blocks about 30 feet, so true counts are a bit lower.
- **Bus stops and signs covering part of a front aren't taken off either.** Fronts the city marks "No Parking Allowed" count as zero.
- **Driveways may be out of date.** The city's map has no date we could find. New townhouses are the likeliest to be wrong.
- **Streets without curbs are counted like the rest.** Some there park nose-in on gravel, which fits more cars.
- **Narrow streets** may not really fit cars on both sides.
- **The eye check was one assistant, one pass.** A person should repeat it, ideally on foot on a few blocks.
- **Cars per home are for 2020 to 2024** and group homes slightly differently. "House" there may include some with a second home on the lot.

Used by: [what Seattle households might do](../../analysis/seattle-household-car-choices/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Counting rules and car table | City of Seattle, SDCI Tip 135, Parking Utilization Studies, October 2022: https://www.seattle.gov/DPD/Publications/CAM/Tip135.pdf | Pages 1 and 2 | 2026-12-28 | TODO |
| Block fronts, parking category and the city's rough space count | City of Seattle, Blockface: https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Blockface/FeatureServer/1 | BLOCKFACE_LENGTH, PARKING_CATEGORY, TOTAL_SPACES | 2026-12-28 | TODO |
| How the city makes that rough count | City of Seattle, Blockface Elements data sheet: https://www.seattle.gov/documents/departments/sdot/gis/blockface_elements%20od.pdf | CSM and PARKING_CATEGORY; the division by length is our reading of the numbers | 2026-12-28 | TODO |
| Driveways | City of Seattle, Driveways and Parking Lots: https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Driveways_and_Parking_Lots/FeatureServer/10 | Shapes | 2026-12-28 | TODO |
| Lots, homes on each and their use | City of Seattle, from King County records: https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Parcel_Boundary/FeatureServer/0 and https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/King_County_Tax_Parcel_Centroids_with_select_City_of_Seattle_geographic_overlays/FeatureServer/0 | LAND_USE_CODE, SF_UNITS, MF_UNITS | 2026-12-28 | TODO |
| Stop signs | City of Seattle, SDOT Street Signs: https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/SDOT_Street_Signs/FeatureServer/1 | SIGNTYPE R1-1 | 2026-12-28 | TODO |
| Aerial photos | King County 2025 aerial map service: https://gismaps.kingcounty.gov/arcgis/rest/services/BaseMaps/KingCo_Aerial_2025/MapServer | 28 fronts in photo_check.csv | 2026-12-28 | TODO |
| 22 spaces a block | City of Seattle, ADU Final Environmental Impact Statement, October 2018: https://seattle.gov/documents/Departments/Council/4-4_Transportation_Parking_ADU_FEIS_2018.pdf | Exhibit 4.4-2 | 2026-12-28 | TODO |
| Cars per home | [Dataset](../seattle-homes-and-cars/README.md) | cars_per_home.csv | 2026-12-28 | TODO |
