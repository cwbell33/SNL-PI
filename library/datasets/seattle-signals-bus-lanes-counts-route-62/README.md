---
title: City records of traffic signals, bus lanes and traffic counts around Route 62, Seattle, 2015-2026 (SDOT)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
topic: transportation
level: city
license: "Open data, no restrictions (City of Seattle Open Data Policy). TODO: confirm that these three City GIS layers are covered; the license text we saw is an accuracy disclaimer."
retrieved: 2026-12-21
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Three tables from the Seattle Department of Transportation's public map service, for one box from downtown to Wallingford:

- **signals.csv:** 270 traffic signals, with how each is controlled and what sensors it has.
- **bus_lanes.csv:** 354 stretches of bus lane, with hours and dates. 46 are planned, not built.
- **traffic_counts.csv:** 2,936 car counts by place and direction, January 2015 to October 2026.

To refresh, run `python library/datasets/seattle-signals-bus-lanes-counts-route-62/fetch.py`.

## Limits

- The City does not define the fields. Meanings marked *inferred* in [dictionary.md](dictionary.md) are ours.
- The signal table has no timing plans.
- Blank or `N` sensor fields may mean "not recorded". Some signals listed as using sensors show none.
- At least one count looks mislabeled: Florentia St, 2020, eastbound.

Used by: [Can signals make Route 62 faster cheaply?](../../analysis/route-62-simulation/README.md)

## Sources

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Signals | Seattle Department of Transportation, Traffic Signal Assemblies, https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Traffic_Signal_Assemblies_CDL/FeatureServer/0 | Fields in dictionary.md | 2026-12-21 | TODO |
| Bus lanes | Seattle Department of Transportation, Transit Lanes, https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Transit_Lanes/FeatureServer/1 | Fields in dictionary.md | 2026-12-21 | TODO |
| Traffic counts | Seattle Department of Transportation, Traffic Studies, https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Traffic_Studies/FeatureServer/0 | Volume counts from 2015 on | 2026-12-21 | TODO |
