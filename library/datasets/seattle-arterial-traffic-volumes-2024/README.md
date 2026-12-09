---
title: Average weekday traffic on Seattle arterial streets, 2024 snapshot (SDOT)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "Open data, no restrictions (City of Seattle Open Data Policy). TODO: confirm that this City GIS open data item (Seattle GeoData, item b557859cd84a47d49364022b8583a25b) is covered; its own license text is only an accuracy disclaimer."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-08
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Vehicle traffic on Seattle's arterial streets, for 1,967 "flow segments", from the Seattle Department of Transportation's 2024 snapshot. Each segment has its average weekday daily traffic (AWDT), its average daily traffic (ADT), peak-hour volumes where measured, the date of the count and how it was obtained. The median segment carries about 8,500 vehicles a weekday; the busiest, the West Seattle Bridge eastbound, about 71,000.

**Read the dates.** It is a 2024 snapshot, not a 2024 count of every street. The City says the volumes come from spot studies adjusted for seasonal variation. 578 segments were counted in 2024 and 427 in 2023; the rest date back as far as 2013, and 204 are estimates (`DATAQUALIT`; see dictionary.md).

To refresh it, run `python library/datasets/seattle-arterial-traffic-volumes-2024/fetch.py` from the repository folder. Tested on 2026-12-08. The City calls this layer a one-time snapshot, so a later year would be a different layer.

**Limits:** the City's service doesn't define its fields, so some meanings in dictionary.md are inferred from the values (`TODO` find SDOT's field definitions). Segments on state routes are flagged with WSDOT counts (`FLAGS`), so they aren't independent of the WSDOT dataset.

Used by: [Commute car trips on each road](../../maps/puget-sound-commute-road-volumes/README.md) (check against traffic counts, all day and morning peak hour).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Traffic volumes and count details for 1,967 arterial flow segments | Seattle Department of Transportation, "2024 Arterial Traffic Volumes", City of Seattle GIS open data, ArcGIS service https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/2024_Arterial_Traffic_Volumes/FeatureServer/0 | Fields listed in dictionary.md | 2026-12-08 | TODO |
| Volumes come from spot studies adjusted for seasonal variation; a one-time 2024 snapshot with no refresh | Same item's description (ArcGIS item b557859cd84a47d49364022b8583a25b) | Description | 2026-12-08 | TODO |
| AWDT is the average Monday-to-Friday, 24-hour traffic on a roadway section | Seattle Department of Transportation, 2023 Traffic Report: https://seattle.gov/documents/Departments/SDOT/About/DocumentLibrary/Reports/2023_Traffic_Report.pdf | TODO page | 2026-12-08 | TODO |
