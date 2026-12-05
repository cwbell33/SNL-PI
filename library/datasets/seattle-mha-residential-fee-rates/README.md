---
title: Seattle MHA payment rates by zone and fee area, codified 2023 and 2026 (SDCI)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: city
license: Public law or public record (MHA payment amounts set under Seattle Municipal Code chapters 23.58B and 23.58C, adjusted annually under SMC 23.58B.040 and 23.58C.040, as published by SDCI; cited facts)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-05
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Every Mandatory Housing Affordability payment rate the City publishes, for residential (MHA-R) and commercial (MHA-C) development, by zone or by fee area and suffix tier. Each rate appears both as codified in 2023 and as adjusted for 2026. For example, in 2026 a residential project in a Medium fee area with an (M) suffix pays $20.41 per square foot.

To refresh it, run `python library/datasets/seattle-mha-residential-fee-rates/fetch.py` from the repository folder, ideally after each March 1 inflation adjustment. It reads the City's web page directly, so it will stop with a message if the page layout changes.

Despite the folder name, the file covers both residential and commercial rates.

Used by: [Net housing effect of Seattle's MHA Accelerator fee cut](../../questions/mha-accelerator-housing-effect/README.md) (2026 rates in estimate.md, Step 1).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| MHA-R and MHA-C payment rates, codified 2023 and in effect from 2026-03-01 | Seattle Department of Construction and Inspections, "Mandatory Housing Affordability (MHA) Program": https://www.seattle.gov/sdci/codes/codes-we-enforce-(a-z)/mandatory-housing-affordability-(mha)-program | The four rate tables on the page | 2026-12-05 | TODO |
