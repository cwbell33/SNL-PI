---
title: "Seattle's streets as a routable network"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "TODO: a maintainer should confirm. City of Seattle open map service; no license text on the layer. Tract boundaries are federal and public domain."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Seattle's streets as corners and the streets between them, so a script can work out driving routes.

- [corners.csv](corners.csv): 22,514 corners, with location and census tract.
- [streets.csv](streets.csv): 32,562 streets between them, with length and kind.

To rebuild: `python library/datasets/seattle-street-network/fetch.py`. It takes under a minute.

**Limits:**

- **No one-way streets, turn bans or speeds.** The script ignores them, so routes are a little too direct.
- **Alleys, transit-only streets, trails and docks are left out.** So are two corners that no road joins to the rest.
- **Includes some streets just outside the city.** Those have no Seattle tract.

**Check:** routes over this network average 3.66 miles for the same trips that people in the region's travel survey reported at 3.38 miles.

Used by: [what pooling robotaxi rides would do](../../analysis/pooled-robotaxi-tradeoffs/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Corners, streets, length and kind | City of Seattle, Street Network Database: https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Street_Network_Database_SND/FeatureServer/0 | F_INTR_ID, T_INTR_ID, SND_FEACODE, ST_CODE, GIS_SEG_LENGTH | 2026-12-28 | TODO |
| Census tract of each corner | Census Bureau, TIGERweb 2020 census tracts: https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_Census2020/MapServer/6 | GEOID | 2026-12-28 | TODO |
