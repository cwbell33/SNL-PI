---
title: How workers get to work between census tracts, King, Pierce and Snohomish counties, 2017-2021 (Census CTPP, tables B302103 and B306201)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: "TODO: the data are a Census Bureau special tabulation, but the CTPP Data Portal's own terms of use have not been read, so the pair file stays in raw/ (not committed)"
# retrieved: YYYY-MM-DD
retrieved: 2026-12-12
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

For every pair of census tracts in King, Pierce and Snohomish counties where the Census Transportation Planning Products (CTPP) program reports commuters, how many workers went from the home tract to the work tract by each way of getting to work: driving alone, carpools, bus, subway, light rail, commuter rail, ferry, bicycle, walking, other, and working from home. It is the 2017-2021 ACS 5-year special tabulation, table B302103, with the margin of error for each number. Table B306201 (mean travel time by mode) is fetched too, but it is mostly missing at tract-pair level.

What the file holds (the pairs are in `raw/tract_flows_modes.csv`, not committed):

| | |
| --- | --- |
| Tract pairs | 52,137 (860 home tracts) |
| Workers, all pairs | 1,806,484, including 306,925 who worked from home |
| Bus | 123,563 workers, in 5,395 pairs |
| All transit (bus, subway, commuter rail, light rail) | 144,525 workers; 6,252 pairs with any transit |
| Drove alone | 1,094,018 |

[region_modes.csv](region_modes.csv) has the totals by mode, and [fetch_log.csv](fetch_log.csv) the pairs and workers for each pair of counties.

**Why it is here.** The commute model fitted its mode choice to one transit share per home tract (ACS B08301), which cannot tell whether riders go to downtown or a suburb. This table gives the mode for each destination, so waiting, walking and transfer weights can be fitted from differences across destinations for the same home tract.

**Check against the ACS entry.** Across the 860 home tracts, the transit share of workers not at home is 9.7% here and 6.9% in `puget-sound-tract-commute-modes` (ACS 2020-2024). The two shares correlate at 0.86. The gap fits the different periods (2017-2021 and 2020-2024), but that is not tested.

To refresh it, set the environment variable `CTPP_API_KEY` and run `python library/datasets/ctpp-tract-to-tract-commute-modes/fetch.py` from the repository folder. Tested on 2026-12-12: a second run wrote a byte-identical pair file.

**Getting a key.** Create a free account at the CTPP Data Portal, then choose Manage API Keys and Generate New Key (steps from the API User Guide, section 2.2). Account creation and the portal's terms are for each member to do and accept themselves. Never write the key into a file.

**Earlier releases (2026-12-12).** `fetch_releases.py` also downloads the same table for the 2012-2016 (A302103), 2006-2010 (A302103) and Census 2000 (T30006) releases, to compare a pair with itself over time (raw/, not committed; same terms question). What they look like next to 2017-2021: 50,568 pairs and 1.54 million workers in 2012-2016, 52,126 and 1.65 million in 2006-2010, 64,216 and 0.72 million in 2000 (the 2000 file counts only part of the region's tracts), against 52,137 and 1.81 million in 2017-2021. Two cautions for any comparison: **(1) the categories come in a different order** in each release (for example walking is category 18 in 2012-2016 and 14 in 2006-2010; in 2000 the total is last), so match them by label (raw/labels.json), not position; **(2) tract boundaries differ**: 2017-2021 uses the 2020 tracts (all 860 origin tracts are in the current 863), but 2012-2016 and 2006-2010 use 718 tracts of which only 584 have the same ID in 2020, and the 2000 file uses 2000 tracts (480 of 663 the same). Only 12,560 pairs appear in both 2012-2016 and 2017-2021 by ID, partly from the boundary changes and partly because small flows are withheld in one release and not the other, so a comparison needs a crosswalk from old to new tracts and is limited to pairs large enough to appear in both.

**Limits:**
- Mean travel time is missing for most pairs (130 of 5,395 bus pairs have it), so it is not a usable travel-time measure. Use network times instead.
- Small flows are withheld by the program, flows are rounded, and 6.5% of pairs have modes that do not sum to the total. See the dictionary.
- The 2017-2021 estimates include pandemic years; transit use fell sharply in 2020.
- Margins of error are large for small flows, so a single pair says little; the value is in the many pairs for one home tract.
- Terms of use are unconfirmed (see `license`). Until a maintainer confirms, do not commit the pair file.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Tract-to-tract flows by means of transportation, 2017-2021 | CTPP Data API, https://ctppdata.transportation.org/api/data/2021 | Table B302103 (flow table, all geographies); API call in fetch.py | 2026-12-12 | TODO |
| Mean travel time by mode, same flows | CTPP Data API, https://ctppdata.transportation.org/api/data/2021 | Table B306201 | 2026-12-12 | TODO |
| How to get a key and request flows by origin and destination | CTPP API User Guide v3, https://ctppdata.transportation.org/CTPP_API_User_Guide_v3.pdf | Section 2.2 (key), section 4.5 (flow queries), section 5 (large requests) | 2026-12-12 | TODO |
| 2017-2021 dataset is the ACS 2017-2021 5-year special tabulation | CTPP Data API, https://ctppdata.transportation.org/api/datasets | Dataset with year 2021 | 2026-12-12 | TODO |
| Small flows are withheld (rule of 3) | CTPP status report, Spring 2023, linked from the CTPP mailing list archive (https://listserv.transportation.org/archives/list/ctpp@listserv.transportation.org/message/HR64QLTU6OE4DSJJIFUS7FX3W55JB7WI/attachment/15/CTPPStatusReport_Spring2023.pdf) | Not opened by me, only seen in a search summary; TODO: read it | 2026-12-12 | TODO |
