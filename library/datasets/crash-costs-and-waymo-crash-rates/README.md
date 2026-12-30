---
title: "What a crash costs, and how often Waymo's cars crash compared with people"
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
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

Two small tables typed in from published sources: the full cost of a crash by its worst injury, and Waymo's crash rates beside human drivers'.

**What it shows:** a fatal crash costs society about $12.9 million, and one with no injury about $15,000. An independent study found that per mile, Waymo's cars had 81% fewer injury crashes than people and 63% fewer crashes with no injury.

To re-check: `python library/datasets/crash-costs-and-waymo-crash-rates/check.py`. It finds all 15 rows in the sources in about 10 seconds.

**Limits:**

- **The crash costs are North Carolina's.** They follow a federal method and are in 2024 dollars. Washington's own values aren't posted publicly.
- **The independent study isn't peer reviewed yet.** It covers 50 million driverless miles from 2021 to 2024, and leaves out interstates and freeways.
- **It can't say anything about deaths.** Waymo had none in the study, but people would have had only about one over the same miles.
- **Results differ by city:** 76% fewer crashes in Phoenix, 35% fewer in San Francisco, and about the same as people in Austin, from only two crashes.
- **Rows marked Waymo are the company's own figures.** They are kept for comparison.

Used by: [safety against delay](../../analysis/robotaxi-safety-vs-delay/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Cost per crash by worst injury, 2024 dollars | North Carolina Department of Transportation, "2024 Standardized Crash Cost Estimates": https://connect.ncdot.gov/resources/safety/Documents/Crash%20Data%20and%20Information/2024%20Crash%20Costs.pdf | Table 1a | 2026-12-28 | TODO |
| Crash rates of Waymo's cars and human drivers | Teoh, Kidd and Riexinger, Insurance Institute for Highway Safety, preprint, July 2026: https://www.iihs.org/api/datastoredocument/bibliography/2374 | Tables 4, 5 and A2 | 2026-12-28 | TODO |
| Waymo's own rates through September 2026 | Waymo Safety Impact Hub: https://waymo.com/safety/impact/ | Serious injury or worse, and any injury reported; all locations | 2026-12-28 | TODO |
