---
title: What Seattle apartment buildings charge for parking, by neighborhood
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "TODO: a maintainer should confirm. Prices typed in from public pages with a few quoted words per row; building list drawn from King County Assessor public data. Each source keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: sample.py
---

## Summary

A small survey of posted parking prices. We drew 80 Seattle apartment buildings at random and looked up what each charges for a space. An assistant did the looking up online on December 28, 2026. Nobody phoned a building.

**The middle price is $220 a month.** With a sample this small, the true middle is likely between about $150 and $235. The middle half of prices runs from $150 to about $240.

![Posted parking prices at 26 Seattle apartment buildings, by neighborhood](parking_prices.svg)

| Neighborhood | Middle price | Range | Buildings with a price |
| --- | --- | --- | --- |
| Downtown and Belltown | $300 | $220 to $400 | 3 of 7 |
| South Lake Union, Queen Anne and Magnolia | $230 | $175 to $250 | 4 of 7 |
| Capitol Hill and Central Area | $150 | $48 to $225 | 3 of 8 |
| Ballard, Fremont and Greenwood | $150 | $90 to $185 | 3 of 8 |
| University District and Ravenna | $181 | $138 to $225 | 2 of 8 |
| Northgate, Lake City and Bitter Lake | $150 | $113 to $238 | 3 of 6 |
| Beacon Hill and Rainier Valley | $220 | $100 to $320 | 5 of 11 |
| West Seattle and Delridge | $163 | $153 to $200 | 3 of 8 |
| **All of Seattle** | **$220** | **$48 to $400** | **26 of 63** |

- **Don't rank neighborhoods from this.** Two to five prices each is too few. Downtown looks dearest, and that is about all the table can say.
- **Newer buildings charge more.** The middle is $225 in buildings from 2010 or later, and $150 in older ones.
- **Some buildings have no parking.** Five of the 63 say so.
- **Many don't post a price.** Another 25 have parking but show no price, and we found nothing on parking for 7.

## How the sample was drawn

- **The list:** every finished Seattle apartment building with 20 or more homes in the King County Assessor's records. That is 2,021 buildings with 148,580 homes.
- **The draw:** eight buildings in each of eight areas. Bigger buildings were likelier to be picked, so the result describes the typical home, not the typical building.
- **A second draw:** Beacon Hill and Rainier Valley, and West Seattle and Delridge, had one price each after the first round. We drew eight more in each. We decided that after seeing the first results.
- **What we set aside:** 17 of the 80 aren't ordinary apartments: a hotel, senior living, public housing and other income-limited housing. They stay in the table but not in the prices.
- **One price per building:** the price of a regular space. If a page gives a range, we use its middle. We left out electric car spaces, two-car spaces and prices for people who don't live there.
- **The citywide middle** counts each building for the homes it stands for. Counting every building once gives $193.

## Files

- [parking_prices.csv](parking_prices.csv): one row per sampled building, with the price, the page and a few words copied from it.
- [summary.csv](summary.csv): the table above.
- [sample.csv](sample.csv): the 80 buildings drawn.
- [buildings.csv](buildings.csv): all 2,021 buildings they were drawn from.
- [parking_prices.svg](parking_prices.svg): the chart.

Column meanings are in [dictionary.md](dictionary.md). Scripts: `sample.py` draws the sample, `summary.py` makes the table and chart, and `check.py` re-opens the pages.

**Check:** on December 28, 2026, `check.py` found the copied words on all 31 pages it opens. These include 16 of the 26 prices.

## Limits

- **Ten of the 26 prices are weaker.** We saw them only in search result excerpts, because the listing sites refuse scripts or the page has changed. They are marked "search excerpt only". Their middle is $150, against $225 for pages we read. Only one of the ten is downtown, so part of the gap may be real. A person should open those ten.
- **Posted is not paid.** Buildings may give free months of parking or bargain. We don't know how many renters take a space.
- **Buildings that post prices may differ** from those that don't. Large, professionally run ones post more often.
- **Buildings under 20 homes are missing.** Many of those have a few free or cheap spaces, or none.
- **Neighborhoods follow ZIP codes.** The Beacon Hill group takes in Yesler Terrace and Little Saigon, next to downtown. Its two dearest buildings are there.
- **Two buildings were matched by more than address:** AMLI South Lake Union (street corner, year and size) and The Commons at Ballard (name and number of homes). Velo and Ray is one listing for two joined buildings; we drew one of them.
- **Listings can be old or disagree.** Where they did, the note says so.

**Best next step:** phone or email the 25 buildings that have parking but no posted price. They are marked "parking, no price" in the table.

Used by: [what Seattle households might do](../../analysis/seattle-household-car-choices/README.md) and the [cost calculator](../../visualizations/driverless-taxi-cost-calculator/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Every price | Its own source_url in [parking_prices.csv](parking_prices.csv) | source_says | 2026-12-28 | TODO |
| Seattle apartment buildings, homes and year built | King County Assessor data download: https://info.kingcounty.gov/assessor/DataDownload/default.aspx | Apartment Complex and Parcel files | 2026-12-28 | TODO |
| ZIP codes missing from the assessor's file | King County property map service: https://gismaps.kingcounty.gov/arcgis/rest/services/Property/KingCo_PropertyInfo/MapServer/2 | ZIP5 | 2026-12-28 | TODO |
