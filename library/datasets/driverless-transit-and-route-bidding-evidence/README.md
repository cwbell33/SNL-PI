---
title: "Driverless transit projects, and research on bidding out bus routes"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
license: "TODO: a maintainer should confirm. Short tables of published facts, typed in with credit."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-29
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

Two small tables typed in from published sources: where driverless transit stands, and what studies found about contracting out bus service.

**What it shows:** driverless buses are only starting. Norway approved one with no safety driver in April 2026. Singapore cancelled its public-route pilot in October 2026. Jacksonville's shuttle stops on January 1, 2027.

To re-check: `python library/datasets/driverless-transit-and-route-bidding-evidence/check.py`. It finds all 14 rows in their sources in a few seconds.

**Limits:**

- **We read only the abstracts of the six studies.** The full papers are behind paywalls. `TODO`: a member with library access should read them.
- **This is not a full list of projects.** We picked cases with a clear lesson for this region.
- **Several project rows come from news stories,** not from the agencies.

Used by: [driverless buses and route bidding](../../analysis/transit-automation-and-route-bidding/README.md) and [who should run driverless transit](../../questions/driverless-transit-and-route-bidding/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Status of each project | One page per row, linked in projects.csv | The words in page_says | 2026-12-29 | TODO |
| Finding of each study | One page per row, linked in studies.csv | Abstract | 2026-12-29 | TODO |
