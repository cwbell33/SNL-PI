---
title: Polls and votes on congestion charges, tolls, per-mile fees and taxes on large companies
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: state
license: "TODO: a maintainer should confirm. Numbers typed in from public pages, with a few quoted words per row; each page keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

How many people backed or opposed road charges, in polls and votes from Washington, New York, Sweden and the United Kingdom, plus one experiment in seven European countries. It also has two Washington votes on carbon pricing, two San Francisco votes on taxing ride-share and driverless-car companies, and two Seattle votes on taxing large employers. An assistant typed these in on December 28, 2026.

[polls.csv](polls.csv) has 33 rows. Each has a source and a few words copied from it. Column meanings are in [dictionary.md](dictionary.md).

**Check:** `python library/datasets/road-pricing-polls-and-votes/check.py` downloads each source and looks for the copied words. On December 28, 2026 it found 27 of 33. Siena College's page (2 rows) and the Seattle Times poll sheet (4 rows) refused the script, so a person should open those. The script can't tell whether a row reads its source correctly.

**Limits:**

- **Not a complete list.** These are the results we found, not every poll.
- **Questions differ.** Compare before and after within a place, not one place with another. Siena's New York question changed wording between December 2024 and March 2025.
- **Washington's pilot drivers were volunteers,** so they were friendlier than the public. Their "before" survey came just after the pilot started.
- **Washington's polls are old** (2015, 2017 and 2018). We found nothing newer.
- **Unsure answers change the totals.** The 2015 regional survey ran online and about a quarter picked "unsure." The 2018 Seattle phone poll had 4% to 5% who didn't know. Compare the shares of people with an opinion.
- **The 2018 poll reached mostly homeowners:** 73% of its Seattle respondents.
- **Three vote counts come from Wikipedia,** which cites official results. `TODO`: replace them with the official pages.
- **For the European experiment,** we kept only Germany, which had the highest approval. The paper has all seven countries.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Stockholm polls and vote | Eliasson (2014), CTS Working Paper 2014:7: https://www.transportportal.se/swopec/CTS2014-7.pdf | Pages 16 and 18 | 2026-12-28 | TODO |
| Gothenburg surveys | Börjesson, Eliasson and Hamilton (2014), CTS Working Paper 2014:14: https://www.transportportal.se/swopec/CTS2014-14.pdf | Table 1 | 2026-12-28 | TODO |
| Gothenburg vote | Börjesson and Kristoffersson (2014), CTS Working Paper 2014:25: https://www.transportportal.se/swopec/CTS2014-25.pdf | Page 4 | 2026-12-28 | TODO |
| New York, March 2025 | Siena College: https://sri.siena.edu/2025/03/10/hochul-with-a-big-lead-in-a-very-early-democratic-primary-look-gets-good-grades-from-voters-on-protecting-constitutional-rights-ensuring-quality-affordable-healthcare-but-no/ ; Quinnipiac: https://poll.qu.edu/images/polling/nyc/nyc03052025_nytv24.pdf | Headline; page 3 | 2026-12-28 | TODO |
| New York City, December 2024 | Streetsblog NYC (secondary), on Siena's poll: https://nyc.streetsblog.org/2025/03/10/siena-poll-support-for-congestion-pricing-keeps-rising | Article | 2026-12-28 | TODO |
| Washington per-mile polling and pilot surveys | Washington State Transportation Commission, final report volume 3, January 2020: https://waroadusagecharge.org/media/WSTC-Final-Report-Vol-3-WEB-2020_03.pdf | File pages 83 and 122 | 2026-12-28 | TODO |
| Puget Sound poll, December 2015 | Transportation Futures Task Force: https://www.psrc.org/sites/default/files/2022-03/transportation-futures-2015-survey.pdf | File pages 19 to 21 | 2026-12-28 | TODO |
| Seattle and King County, December 2018 | Elway Research for The Seattle Times, results sheet: https://assets.documentcloud.org/documents/5689669/Times-TRANSPO-TOPLINE.pdf | Page 3, questions 17C, 17E and 17G; page 5 | 2026-12-28 | TODO |
| San Francisco, 2019 | Copy of the city's final results: https://osvtac.github.io/osv-results-demo/2019-11-05/index.html | Proposition D | 2026-12-28 | TODO |
| San Francisco, 2024 | Streetsblog SF (secondary): https://sf.streetsblog.org/2024/11/14/mixed-news-for-local-measures . `TODO`: the exact official count | Proposition L | 2026-12-28 | TODO |
| Seattle, February 2025 | Bloomberg Tax (secondary): https://news.bloombergtax.com/daily-tax-report-state/seattle-enacts-employer-tax-on-pay-over-1-million-for-housing | Article | 2026-12-28 | TODO |
| Seattle, November 2025 | Northwest Progressive Institute, near-final results: https://www.nwprogressive.org/weblog/2025/11/the-november-2025-results-are-mostly-in-how-do-they-compare-to-our-general-election-polling.html | Proposition 2 | 2026-12-28 | TODO |
| Edinburgh vote and Washington's carbon votes | Wikipedia (secondary): https://en.wikipedia.org/wiki/Edinburgh_congestion_charge , https://en.wikipedia.org/wiki/2016_Washington_Initiative_732 and https://en.wikipedia.org/wiki/2024_Washington_Initiative_2117 | Results tables | 2026-12-28 | TODO |
| European experiment | Frondel, Helmers and Sommer (2025), TRR 391 Working Paper 2: https://eldorado.tu-dortmund.de/bitstreams/ff50c8d8-5cb9-4dec-8d5d-04160553170f/download | Tables 4 and 6 | 2026-12-28 | TODO |
