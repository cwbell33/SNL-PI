# Data dictionary: commute modes between census tracts (CTPP 2017-2021)

Census Transportation Planning Products (CTPP), the special tabulation of the 2017-2021 American Community Survey 5-year estimates, flow tables between the tract where workers live and the tract where they work. Region: tracts in King, Pierce and Snohomish counties (WA), both ends. Universe: workers 16 years and over.

The pair file is `raw/tract_flows_modes.csv`. It is not committed (terms not yet confirmed, see README); `fetch.py` rebuilds it. Committed: `region_modes.csv` and `fetch_log.csv`.

## raw/tract_flows_modes.csv

One row per pair of origin (home) tract and destination (work) tract that the portal returned: 52,137 rows, 860 origin tracts. Pairs the portal did not return have no row; that does not mean zero workers (see "Missing and suppressed" below).

| Column | Meaning | Units |
| --- | --- | --- |
| origin_tract | 11-digit GEOID of the home tract | GEOID |
| destination_tract | 11-digit GEOID of the work tract | GEOID |
| b302103_e1 to _e18 | Estimated workers by means of transportation (below) | workers |
| b302103_m1 to _m18 | Margin of error for the same estimate, written as text such as `+/-38` | workers |
| b306201_e1 to _e11 | Mean travel time to work by means of transportation (below) | minutes |
| b306201_m1 to _m11 | Margin of error for the same | minutes |

**B302103 (Means of Transportation to Work, 18 categories).** _e1 is the total and the rest are parts of it; `Total` includes people who worked from home.

| Code | Mode |
| --- | --- |
| _e1 | Total |
| _e2 | Drove alone |
| _e3 to _e7 | Carpool of 2, 3, 4, 5-or-6, 7-or-more |
| _e8 | Bus |
| _e9 | Subway or elevated rail |
| _e10 | Long-distance train or commuter rail |
| _e11 | Light rail, streetcar or trolley |
| _e12 | Ferryboat |
| _e13 | Bicycle |
| _e14 | Walked |
| _e15 | Taxicab |
| _e16 | Motorcycle |
| _e17 | Other means |
| _e18 | Worked from home |

**B306201 (Mean Travel Time to Work by Means of Transportation, 11 categories).** _e1 total; _e2 drove alone; _e3 2-person carpool; _e4 3-or-more-person carpool; _e5 bus; _e6 subway, elevated rail, light rail, streetcar or trolley; _e7 long-distance train, commuter rail or ferry; _e8 bicycle; _e9 walked; _e10 taxi, motorcycle or other; _e11 worked from home.

## region_modes.csv

The three counties together: workers by B302103 mode, summed over all pairs in the file. Margins of error are not summed. `fetch_log.csv` lists, for each origin county and destination county, the number of pairs and workers returned.

## Missing and suppressed

- **Travel time is mostly missing.** The portal returns `N` for most pairs: of 5,395 pairs with bus workers, only 130 have a bus mean travel time; of 43,093 pairs with drive-alone workers, 3,120 do. `(X)` also appears. `N` probably means the portal had no estimate for that cell and `(X)` that it does not apply, following Census Bureau table conventions. TODO: confirm in the CTPP documentation. Do not use B306201 as a measure of travel time for most pairs.
- **Small flows are not returned.** The CTPP program drops flows built on too few sample observations (the CTPP status report calls it the rule of 3). Only 20,768 of the 35,910 pairs in the LODES dataset (2019, pairs of 10 or more workers) are in this file, though this file has 52,137 pairs in all. TODO: read the CTPP documentation on exactly what is withheld.
- **Estimates are rounded, and parts do not always add up.** 45,691 of 52,137 pair totals (88%) are multiples of 5; the smallest total is 4 and 6,446 pairs have a total under 10. In 3,398 pairs (6.5%) the modes (_e2 to _e18) do not sum to the total (_e1). Margins of error are large for small flows: a flow of 20 workers has a margin of ±38.
- **Number formats.** Estimates are text; some include a thousands comma (`1,085`) and `fetch.py` handles this.

## Quirks

- Same-tract pairs (origin = destination) are included: 860 of them. Most workers there live and work in one tract, including those who work at home.
- Age of the data: 2017-2021 five-year estimates span the 2020 pandemic years. Transit shares are higher than in the 2020-2024 ACS table in the `puget-sound-tract-commute-modes` entry: the origin-tract transit share among workers not at home averages 9.7% here and 6.9% there, with a correlation across the 860 tracts of 0.86.
- Tract boundaries are the 2010 tracts used by the 2017-2021 ACS; the 2020-2024 ACS uses the 2020 tracts. 860 origin tracts here against 863 in the ACS entry.
