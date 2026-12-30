---
title: "Crashes by worst injury in King, Pierce and Snohomish counties, 2016 to 2025"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: "TODO: a maintainer should confirm. State government data, no license stated on the portal."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Counts of police-reported crashes in each county and year, sorted by the worst injury in the crash. No record describes a single crash or person.

**What it shows:** in 2023 the three counties had 56,176 reported crashes. Of those, 286 killed someone and 1,414 more caused a serious injury. The fatal and serious crashes involved 1.65 vehicles each on average.

To rebuild: `python library/datasets/puget-sound-crashes-by-severity/fetch.py`. It takes a few seconds.

**Limits:**

- **Many minor crashes are never reported** to police, so they are missing here.
- **Recent years can still change** as the state finishes its records.
- **The portal carries a legal notice.** Under federal law (23 U.S.C. 148 and 407), safety data like this can't be used as evidence in lawsuits over road conditions.

Used by: [safety against delay](../../analysis/robotaxi-safety-vs-delay/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Crashes by county, year, kind of road and worst injury | Washington State Department of Transportation, Crash Data Portal: https://remoteapps.wsdot.wa.gov/crashdataportal | "10 Year Crash Summary", by county, for all roads and for state routes | 2026-12-28 | TODO |
| Vehicles, deaths and serious injuries in fatal and serious crashes, 2022 to 2024 | Same | "Fatal and Suspected Serious Injury", by county and year | 2026-12-28 | TODO |
