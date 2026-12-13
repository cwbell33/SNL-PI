---
title: How 2010 and 2020 census tracts overlap, King, Pierce and Snohomish counties (Census relationship file)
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
retrieved: 2026-12-12
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

How the census tracts of 2010 and 2020 overlap in King, Pierce and Snohomish counties, from the Census Bureau's tract relationship file: 1,403 overlaps ([tract_relationships.csv](tract_relationships.csv)), and a grouping of tracts so that a group means the same area under either set of boundaries ([tract_groups.csv](tract_groups.csv)). It lets data published on 2010 tracts (the Census Transportation Planning Products' 2006-2010 and 2012-2016 releases) be compared with data on 2020 tracts (2017-2021 and later). With the 5% threshold below, the 718 tracts of the older releases and the 860 of the newer one fall into 703 shared groups; 22,388 pairs of groups carry commuters in both CTPP 2012-2016 and 2017-2021 (against 12,560 pairs matched by tract ID), covering 69% of the earlier release's workers.

To refresh it, run `python library/datasets/puget-sound-tract-crosswalk-2010-2020/fetch.py` from the repository folder. It downloads the national file (about 18.7 MB) into `raw/` (not committed) and rewrites both tables.

**Limits:**
- Overlap is by land area, not people or jobs, so a split tract can send most of its commuters to one part.
- The 5% rule for grouping is our choice (see the dictionary); a different threshold changes the groups.
- Boundary changes below the threshold are ignored.

Used by: the multi-year commute comparison (in progress).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Which 2010 and 2020 tracts overlap, and by how much land | US Census Bureau, 2020 Census Tract to 2010 Census Tract Relationship File, https://www2.census.gov/geo/docs/maps-data/data/rel2020/tract/tab20_tract20_tract10_natl.txt | GEOID_TRACT_20, GEOID_TRACT_10, AREALAND_TRACT_20, AREALAND_TRACT_10, AREALAND_PART | 2026-12-12 | TODO |
