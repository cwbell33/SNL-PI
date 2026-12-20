---
title: Did home prices, land values and building rise near new Link light rail stations? King County, 2009 to 2026 openings
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: regional
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: Hedonic difference in differences around station openings, with an event study and repeat sales
framework_source: Ransom (2018), Journal of Transport and Land Use 11(1), 387-404; meta-analyses by Debrezion, Pels and Rietveld (2007) and Mohammad, Graham, Melo and Anderson (2013)
code: [estimate.py, land_values.py, new_homes.py, uplift.py]
---

## Bottom line

- **Question:** When a Link light rail station opened in King County, did nearby houses and land gain value, and was more housing
  built? This is what land value capture, the Japanese and Hong Kong "rail plus property" model, would rest on.
- **Answer so far:** Land, yes; houses, not on average; and building moved towards stations.
  - **Land:** the Assessor's land values within half a mile rose about 11% against land 1 to 2 miles away in the first five
    years after opening (3% to 19%), and about 19% later, more for apartment, condominium and commercial land.
  - **Houses:** sale prices of existing houses within half a mile changed by about the same as farther out, within a few
    percent either way. Only the 2009 line shows a lasting rise (about 7%).
  - **Building:** the half-mile ring's share of homes built within 2 miles rose from 57% to 70% during construction and to
    75% later (stations opened by 2021).
  - **For Ballard Link:** land within half a mile of its nine stations is assessed at $23.5 billion. At the uplift measured
    here that is $2.5 billion more in the first years after opening ($0.7 to $4.4 billion) and $4.5 billion later. This is a
    ceiling on what value capture could raise, against a capital cost of about $20 billion, and not a benefit to add to the
    travel-time savings, which it partly repeats.
- **How sure we are:** Medium for houses and land on average, low for single openings and for the Ballard dollar figure.
  Land values are the Assessor's estimates, not prices, and why land rose while houses did not is unresolved (rezoning near
  stations is one candidate). For house sales: 180,000 sales and two methods agreeing; but openings since 2021 have only a few years of sales after them, and openings with two or three
  stations give unreliable margins of error.
- **Still open:** Condominiums and apartments, the land under them, and whether rezoning near stations raised land values
  (the land value capture question). Snohomish County (Lynnwood, Mountlake Terrace).

## Finding

**Data:** 572,513 ordinary sales of houses and townhouses in King County, 1999 to 2026 (the [home sales dataset](../../datasets/king-county-assessor-home-sales/README.md)),
of which 179,982 lie within 2 miles of one of 36 stations ([stations.csv](stations.csv): Sound Transit's opening dates; counts
by station and ring in [sample.csv](sample.csv)).

**Method:** each sale is assigned to its nearest station and a ring: near (within 0.5 mile), middle (0.5 to 1 mile) or
comparison (1 to 2 miles). The log price is compared between rings, year by year around the opening, with fixed effects for
each station area and year and each station area and ring, and the house's size, age, bedrooms, bathrooms, grade and
condition held constant. Repeat sales compare each house's own sales instead (houses sold at least twice and not rebuilt or
renovated in between). Standard errors are clustered by station area.

**Near homes against the comparison ring, all openings pooled** ([pooled.csv](pooled.csv), [pooled_repeat.csv](pooled_repeat.csv)):

| Period | All sales | Repeat sales |
| --- | --- | --- |
| Construction (5 years before opening) | +1.1% (-1.0 to +3.3) | +1.4% (-0.4 to +3.3) |
| First 5 years after opening | -2.2% (-5.3 to +1.1) | -1.2% (-4.4 to +2.1) |
| 5 or more years after | +0.2% (-5.7 to +6.4) | +1.6% (-5.0 to +8.7) |

The middle ring is within about 1% of the comparison ring throughout. Year by year ([event_study.csv](event_study.csv)) near
homes stay within about 5% of the comparison ring; the clearest departures are +5% four years before opening and -5% four
years after, and they are back near zero from year 6.

**By opening** ([pooled_by_opening.csv](pooled_by_opening.csv), [pooled_by_opening_repeat.csv](pooled_by_opening_repeat.csv)),
repeat sales:
- Westlake to Tukwila (2009, 11 stations): +3.5% during construction (0.1 to 6.9) and +7.0% five or more years after opening
  (1.1 to 13.3).
- Eastside (2024, 8 stations): +3% during construction and +1% after, neither clearly different from zero. With all sales it
  is +10%, so the all-sales figure likely reflects which houses sold.
- Northgate (2021, 3 stations): about -4% in the first five years.
- The other openings have two or three stations each, so their margins of error are not reliable; Downtown Redmond's -20%
  rests on 96 near sales.

**What this means for a housing benefit:** existing houses near stations did not gain value on average, as Ransom (2018)
found for the Rainier Valley stations. This matches the land value literature, where light rail's effect on homes
varies widely and is often small. So a Japan-style rail-plus-property return would not come from existing houses: if it
exists here, it is in land that can be built more densely, which depends on zoning near stations. That is the "dependent
development" case the UK appraisal guidance allows as a benefit (TAG Unit A2.2).

## Land values and new building (2026-12-20)

**Land values** ([land_values.py](land_values.py); [land_values_pooled.csv](land_values_pooled.csv),
[land_values_event_study.csv](land_values_event_study.csv)). Each parcel within 2 miles of a station, followed through the
Assessor's appraised land value from 1999 to 2025 (192,160 parcels followed ten years or more; 5.0 million parcel-years), with
a fixed effect for each parcel and for each station area and year. Near (within half a mile) against 1 to 2 miles:

| Parcels | Construction (5 years before) | First 5 years after opening | 5 or more years after |
| --- | --- | --- | --- |
| All | +6.5% (0.1 to 13.3) | +10.6% (3.1 to 18.6) | +19.2% (9.7 to 29.5) |
| In single-family use | +5.5% (-2.6 to 14.2) | +9.7% (0.5 to 19.8) | +18.7% (7.6 to 30.9) |
| In other uses (apartments, condominiums, commercial) | +10.3% (0.7 to 20.8) | +14.5% (5.8 to 23.9) | +24.5% (10.2 to 40.7) |

Year by year, the gap opens two years before opening (+8%), stays between +4% and +12% through the first decade, and widens after that
(+18% to +34% at 10 to 12 years, which only the 2009 stations reach). The middle ring (0.5 to 1 mile) is within about 1% in
the first periods and +6% later.

**Why land but not houses?** Unresolved. Candidates: the Assessor values land by zoning and highest use, and much land near
stations was rezoned for denser building after the stations were planned, which would raise land values without raising the
price of the house standing on it; assessors' models may also respond to station proximity in their own way. A house's price
mixes land and building, so a 10% rise in land alone would show as a smaller rise in the house, but we find none.

**New building** ([new_homes.py](new_homes.py); [new_homes_by_period.csv](new_homes_by_period.csv),
[new_homes_by_station.csv](new_homes_by_station.csv)). Homes standing today by the year their building was built: houses and
townhouses, condominiums and apartments (162,428 homes within 2 miles of a station in the study years). The 19 stations opened
by 2021:

| Period | Homes built a year per station, within half a mile | 1 to 2 miles | Half-mile ring's share | Change in share (range) |
| --- | --- | --- | --- | --- |
| 6 to 10 years before opening | 72 | 55 | 57% | |
| Construction | 125 | 53 | 70% | +14 points (+4 to +26) |
| First 5 years after | 102 | 79 | 57% | 0 (-10 to +13) |
| Later | 134 | 45 | 75% | +18 points (+5 to +35) |

Without the five downtown tunnel stations the pattern is similar (+16 points during construction, +10 later, with a wider
range). Most of the added homes are apartments and, later, condominiums. Homes demolished for new buildings are missing from
the earlier years, which flatters the rise.

**What land value capture could raise around Ballard Link** ([uplift.py](uplift.py); [uplift.csv](uplift.csv)). Parcels
within half a mile of the preferred alternative's nine stations hold $23.5 billion of appraised land value (tax year 2026).
The uplift measured here would add $2.5 billion in the first years after opening ($0.7 to $4.4 billion) and $4.5 billion
later ($2.3 to $6.9 billion). Three stations (Westlake, Midtown and the Chinatown-International District) are next to existing
stations, so their land has less to gain; without them it is $1.6 and $2.9 billion. For scale, the near rings of the 19
stations opened from 2009 to 2021 hold $26.1 billion of land value today.

This is gross capitalised value: part of it is the travel-time savings already in the Ballard Link appraisal, part may be value
moved from elsewhere in the region, and it is a stock, not a yearly flow. Under the UK appraisal guidance (TAG Unit A2.2) only
development that the line enables and that would not happen elsewhere counts as an added benefit. What it does show is the
scale available to a rail-plus-property approach: roughly a tenth to a fifth of the capital cost, if the uplift could be
captured, before discounting to when it arrives (around opening).

## Local fit

- **Agrees with earlier local work:** Ransom (2018), the one peer-reviewed study of Seattle's stations, found no lasting gain
  at six of the seven Rainier Valley stations. We find a small long-run gain on that line (with sales to 2026), and none
  on average across later openings.
- **Two methods agree:** all sales and repeat sales give the same pooled answer. The years six or more before opening are the
  reference, so a trend in them is not tested.

## Limitations

- **Houses and townhouses only:** condominiums are left out, as the Assessor's files used hold no unit details for them, and
  apartments and commercial land are not studied. Those are where most new homes near stations are built.
- **The comparison ring may be affected too:** homes 1 to 2 miles away also gain access to the station; if they gain as much,
  this method shows no difference.
- **Building details are today's**, not at the sale; repeat sales drop houses rebuilt or renovated since their first sale.
- **No lot size:** the all-sales estimates can mistake new townhouses on small lots for lower prices; repeat sales avoid this.
- **Few stations per opening** after 2009: clustered margins of error with two or three station areas are too narrow to
  trust.
- **Short follow-up:** openings from 2024 to 2026 have at most two years of sales after them.
- **Announcements:** prices may have moved when each line was approved (1996, 2008, 2016), long before construction; the
  reference years (six or more before opening) can include those.
- Snohomish County stations are left out (no data downloaded).
- **Land values are the Assessor's estimates**, made with mass-appraisal models by neighbourhood and zoning, not sale prices.
- **Present use and zoning are today's**, so the split by use reflects what land became, partly because of the stations.
- **New building counts only buildings standing today**, and mixed-use buildings the Assessor values as commercial are
  missing.

## Disclosure

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Home sales, building details and locations | [King County home sales dataset](../../datasets/king-county-assessor-home-sales/README.md) (King County Assessor; King County GIS) | home_sales.csv | 2026-12-20 | TODO |
| Appraised land values, present use, condominium and apartment units | [King County home sales dataset](../../datasets/king-county-assessor-home-sales/README.md) (Assessor's Value History, Parcel, Condo Complex and Units, Apartment Complex) | raw zip files | 2026-12-20 | TODO |
| Station opening dates | Sound Transit news releases and history page; one URL per station in [stations.csv](stations.csv) | page text | 2026-12-20 | TODO |
| Station locations | Sound Transit timetable feed (GTFS), via the [tract travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md) | stops.txt | 2026-12-08 | TODO |
| Rainier Valley stations: effect positive at one station, negative at two, small and insignificant at the rest | Ransom, M. R. (2018), "The effect of light rail transit service on nearby property values: Quasi-experimental evidence from Seattle", Journal of Transport and Land Use 11(1), 387-404, https://jtlu.org/index.php/jtlu/article/view/1096 | Abstract | 2026-12-20 | TODO |
| Meta-analysis of rail effects on property values: estimates vary, and published estimates lean towards significant results | Mohammad, S. I., Graham, D. J., Melo, P. C. and Anderson, R. J. (2013), Transportation Research Part A 50, 158-170, https://ideas.repec.org/a/eee/transa/v50y2013icp158-170.html | Abstract | 2026-12-20 | TODO |
| Meta-analysis of railway station effects on residential and commercial property values | Debrezion, G., Pels, E. and Rietveld, P. (2007), Journal of Real Estate Finance and Economics 35(2), 161-180, https://link.springer.com/article/10.1007/s11146-007-9032-z | Abstract (not opened in full: behind a login) | 2026-12-20 | TODO |
| Land value uplift counts as a benefit only for development a transport scheme enables ("dependent development"), net of displacement | UK Department for Transport, TAG Unit A2.2 Appraisal of Induced Investment Impacts (December 2026), https://assets.publishing.service.gov.uk/media/6899eafbe7be62b4f0643223/tag-unit-a2-2-induced-investment-unit-may-25.pdf | Sections 2.3.4, 3.1, 3.4.17 to 3.4.20; Appendix E | 2026-12-20 | TODO |
