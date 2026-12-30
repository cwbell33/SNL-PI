---
title: "Miles driven in each Washington county, 2023"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: state
license: "TODO: a maintainer should confirm. State government data, no license stated on the page."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

All driving on public roads in Washington's 39 counties, from the state's yearly report to the federal government. Ramps are left out.

**What it shows:** drivers covered 28.3 billion miles in King, Pierce and Snohomish counties in 2023, or 77.6 million a day. King County was 56% of that.

To rebuild: `python library/datasets/puget-sound-vehicle-miles/fetch.py`. It takes a few seconds and needs `openpyxl`.

**Limits:**

- **These are estimates,** built from traffic counts on a sample of roads.
- **2023 is the newest year** in the county file linked from the state's page. The statewide total has been updated since.

Used by: [what a robotaxi charge would raise](../../analysis/robotaxi-charge-revenue/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Lane miles and vehicle miles by county, 2023 | Washington State Department of Transportation, "HPMS miles and VMT by county": https://wsdot.wa.gov/sites/default/files/2024-10/DVMT-COrpt.xlsx , linked from https://wsdot.wa.gov/about/transportation-data/travel-data/annual-mileage-and-travel-information | Sheet "DVMT & Length by County" | 2026-12-28 | TODO |
