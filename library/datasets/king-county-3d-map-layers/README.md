---
title: "Terrain, water and large buildings for a 3D map of western King County"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: county
license: "Public domain (U.S. government work) for terrain and water. TODO: a maintainer should confirm terms for the City of Seattle building outlines, whose license text is only an accuracy disclaimer. Until then the building file isn't committed."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-30
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

The background for a 3D map: ground height, lakes and rivers, and Seattle's larger buildings. It runs from Federal Way to just north of the county line, and from Puget Sound to east of Issaquah.

- **terrain.csv:** ground height in meters, about every 130 meters.
- **water.csv:** outlines of lakes, rivers and Puget Sound.
- **raw/buildings.csv (not committed):** 2,323 Seattle buildings at least 16 meters tall. The script makes it.

To rebuild it: `python library/datasets/king-county-3d-map-layers/fetch.py`, under a minute. It needs numpy and pillow.

**Limits:**

- **For pictures, not measurement.** Shapes are simplified and small streams and ponds are left out.
- **Buildings are from 2015** and cover Seattle only. Newer towers are missing. Their heights are roof height minus our coarse ground height, so they can be off by several meters on hills.

Used by: [the 3D model of the network plan](../../analysis/driverless-network-plan/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Ground height | US Geological Survey, 3D Elevation Program: https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer | Elevation in meters | 2026-12-30 | TODO |
| Lakes, rivers and Puget Sound | US Census Bureau, TIGERweb: https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Hydro/MapServer/1 | Areal hydrography; NAME, AREAWATER | 2026-12-30 | TODO |
| Building outlines and roof heights | City of Seattle, Building Outlines 2015: https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Building_Outline_2015/FeatureServer/0 | BP99_APEX, outlines | 2026-12-30 | TODO |
