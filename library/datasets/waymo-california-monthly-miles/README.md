---
title: Waymo's monthly trips and miles in California, with and without a passenger, 2025-2026 (CPUC)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: technology
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: state
license: "TODO: a maintainer should confirm. Public reports that California requires and the state posts for download, with no terms stated. Only the monthly totals are here; the files stay in raw/."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-27
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

California makes driverless taxi companies report every mile, split into three parts: waiting for a request, driving to a pickup, and carrying a passenger. These are Waymo's monthly totals for its driverless service there, July 2025 to September 2026, in [monthly.csv](monthly.csv).

| | Miles driven | Empty | Miles driven per mile with a passenger |
| --- | --- | --- | --- |
| All 15 months | 129.6 million | 44.1% | 1.79 |
| April to June 2026 | 28.1 million | 41.1% | 1.70 |
| July to September 2026 | 33.3 million | 47.9% | 1.92 |

- **The empty share fell, then rose.** It was lowest in April and May 2026 (40.7%) and reached 49.2% in September, the highest month here. Miles driven while waiting for a request nearly doubled from June to September. The files don't say why.
- **Waiting between trips rose too.** After dropping off a rider, a car waited 16 to 19 minutes for its next trip through June 2026, then 23 to 26 from July to September.
- **No wheelchair-accessible rides are reported.** All four fields on them are zero in every month. Waymo's notes say riders can arrange an accessible vehicle another way, so this means none in the driverless service, not none at all.
- **Stoppages are withheld.** Waymo also files a list of times its cars got stuck. The public version blanks out every detail.

**Limits:**
- Waymo reports these numbers itself. We found no independent check.
- California only, and only trips open to the public. Seattle's empty share could be higher or lower.
- "Empty" means no passenger. A taxi with a driver also drives empty, so this is not all extra traffic.
- Passengers per trip jump from 1.26 in March to 1.56 in April 2026. That looks like a change in counting. Don't compare passenger numbers across it.

**Check:** in every month, the three kinds of miles add up to Waymo's separately reported all-electric total within a mile.

Trips back to August 2023, and by county through 2024, are in [Waymo use in Phoenix and San Francisco](../waymo-use-phoenix-san-francisco/README.md).

Used by: [what driverless cars could do to rush-hour traffic](../../analysis/autonomous-vehicle-congestion/README.md) and [riding in robotaxis or buying self-driving cars](../../analysis/driverless-fleet-vs-ownership/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Trips, passengers, miles and waiting hours by month; wheelchair fields all zero | California Public Utilities Commission, Autonomous Vehicle Programs: Quarterly Reporting, Waymo driverless deployment, 2025 Q3 to 2026 Q3: https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting | "AV_Month" deployment file in each quarter's zip | 2026-12-27 | TODO |
| Riders can arrange a wheelchair-accessible vehicle in certain areas | Same page, 2026 Q3 zip | "Reference Key" file, row "Wheelchair Accessible Vehicle Trips" | 2026-12-27 | TODO |
| Stoppage details are blanked out | Same page, 2025 Q4 to 2026 Q3 zips | "Stoppage-Fleet" and "Stoppage-Incident" files | 2026-12-27 | TODO |
