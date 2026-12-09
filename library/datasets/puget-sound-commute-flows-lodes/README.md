---
title: Home-to-work commute flows between census tracts in King, Pierce and Snohomish counties, 2019 and 2024 (Census LODES)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: Public domain (U.S. government work)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-08
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Where people live and where they work, totalled by 2020 census tract for the 863 tracts of King, Pierce and Snohomish counties (the Seattle-Tacoma-Bellevue metro area), for 2019 and 2024. It comes from the Census Bureau's LEHD Origin-Destination Employment Statistics (LODES), which pairs each job's home census block with its work census block. We keep "primary jobs" (job type JT01): `TODO` quote the Census Bureau's definition from the OnTheMap documentation.

In 2024, 1,682,252 primary jobs were held by people who lived and worked in the three counties, up from 1,606,722 in 2019. They were spread over 288,926 home-tract and work-tract pairs. About 37% of these workers are in pairs with fewer than 10 workers, so commuting is widely dispersed at this scale.

Three files:
- `tract_flows.csv`: tract pairs with 10 or more workers (37,411 pairs and 1,056,779 workers in 2024). Smaller pairs are left out: the data policy asks that counts under 10 not be shown, and listing them as `<10` would make the file about 19 MB.
- `county_flows.csv`: exact flows between the three counties, including the workers left out of `tract_flows.csv`.
- `tracts.csv`: trip ends for every tract, and one point per tract for measuring distance.

To refresh it, run `python library/datasets/puget-sound-commute-flows-lodes/fetch.py` from the repository folder. It downloads about 35 MB into `raw/` (kept off Git) and also writes `raw/tract_flows_full_<year>.csv`, the exact tract flows the gravity model reads. Tested on 2026-12-08.

**Limits:**
- LODES records where a job is, not whether or how the person travels there. Remote and hybrid workers count at their employer's location, which matters more in 2024 than in 2019.
- The workplace is the location the employer reports for the job. `TODO` find the Census Bureau's note on how multi-site employers are placed. In 2024 the largest single pair is one tract in Redmond (53033022803; the crosswalk's `stplcname` places 51 of its 53 blocks in Redmond) with 1,807 workers who both live and work there; a person should check whether that is real.
- Only Washington residents working in Washington are included (the "main" file). People who live in Oregon or elsewhere are in the "aux" file, which we skip; they matter little for these three counties.
- The counts are protected against disclosure by the Census Bureau (LODES technical document, footnote 1), so small flows are approximate.
- Second source: the American Community Survey counts 2,132,242 employed residents in the three counties (2020-2024 average, [puget-sound-tract-population](../puget-sound-tract-population/README.md)). LODES has 1,808,569 residents with a primary job anywhere in Washington in 2024. The ACS figure is about 18% higher. `TODO` explain the gap from the documentation of each survey (for example, which kinds of work LODES leaves out).

Used by: [Commuter gravity model for the Seattle metro area, by census tract](../../analysis/puget-sound-commute-gravity-model/README.md); the tract points in tracts.csv are also the start and end points of [the tract travel times](../puget-sound-tract-travel-times/README.md); and [Commute car trips on each road](../../maps/puget-sound-commute-road-volumes/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Home block to work block job counts for Washington, primary jobs, 2019 and 2024 | U.S. Census Bureau, LODES version 8, `wa_od_main_JT01_2019.csv.gz` and `wa_od_main_JT01_2024.csv.gz`: https://lehd.ces.census.gov/data/lodes/LODES8/wa/od/ | Columns w_geocode, h_geocode, S000 | 2026-12-08 | TODO |
| Block-to-tract assignment and block internal points | U.S. Census Bureau, LODES version 8 geography crosswalk `wa_xwalk.csv.gz`: https://lehd.ces.census.gov/data/lodes/LODES8/wa/ | Columns tabblk2020, trct, blklatdd, blklondd | 2026-12-08 | TODO |
| File layout, job types (JT01 is "Primary Jobs"), "main" covers residence and workplace both in the state, 2020 census blocks, internal point is not a centroid, disclosure review | U.S. Census Bureau, "LODES Dataset Structure, Format Version 8.4", Rev. 20251203: https://lehd.ces.census.gov/data/lodes/LODES8/LODESTechDoc8.4.pdf | pp. 1, 4-5 (OD file structure), p. 11 (crosswalk, footnote 17) | 2026-12-08 | TODO |
| 2024 OD files exist for Washington, although the technical document lists years to 2023 | LODES8 Washington OD folder listing: https://lehd.ces.census.gov/data/lodes/LODES8/wa/od/ | File names `wa_od_main_JT01_<year>.csv.gz` | 2026-12-08 | TODO |
