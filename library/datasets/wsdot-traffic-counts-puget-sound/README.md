---
title: State highway traffic counts (annual average daily traffic) in King, Pierce and Snohomish counties, 2025 (WSDOT)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: state
license: "TODO: a maintainer should confirm. WSDOT publishes the layer openly; its license text only disclaims liability and doesn't say whether the data may be republished. Until confirmed, only the script is committed; the data stays in raw/."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-08
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

The Washington State Department of Transportation's annual average daily traffic (AADT) at its count locations on state highways, for the 2,360 locations in King, Pierce and Snohomish counties. The current layer holds reporting year 2025. 1,058 locations are on highway main lines and counted in both directions; the rest are on ramps, collector-distributor roads and other related roadways, or counted in one direction. The highest is 252,000 vehicles a day, on I-5.

**The data isn't in the repository.** WSDOT's terms don't say whether it may be republished, so `fetch.py` downloads it into `raw/` on your computer (Git ignores `raw/`). Run `python library/datasets/wsdot-traffic-counts-puget-sound/fetch.py` from the repository folder. It keeps the locations inside the three counties using the Census Bureau's county boundaries. Tested on 2026-12-08.

**Limits:**
- AADT is an average over all days of the year, weekends included, so on commuter routes it is usually lower than a weekday average would be.
- WSDOT replaces the layer each year; a later download will hold a later year (column `ReportingYear`).
- Field meanings are from the field names and WSDOT's layer description; `TODO` find WSDOT's documentation for `RelatedRouteType` codes.

Used by: [Commute car trips on each road](../../maps/puget-sound-commute-road-volumes/README.md) (check against traffic counts).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Annual average daily traffic at state highway count locations, 2025, all directions of travel for the given location | Washington State Department of Transportation, "Traffic Counts" layer, https://data.wsdot.wa.gov/arcgis/rest/services/Shared/TrafficData/FeatureServer/0 (item description at .../MapServer/0/iteminfo) | AADT, ReportingYear and the fields in dictionary.md; description | 2026-12-08 | TODO |
| The layer's license text is a liability disclaimer | Same layer, item information | licenseInfo | 2026-12-08 | TODO |
| County boundaries used to keep locations in the three counties | U.S. Census Bureau, TIGERweb, State_County MapServer, Counties layer: https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1 | GEOID 53033, 53053, 53061 | 2026-12-08 | TODO |
