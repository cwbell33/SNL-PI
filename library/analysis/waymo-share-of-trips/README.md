---
title: "How much of all travel is Waymo in Phoenix and San Francisco?"
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
# kind: applied (uses an established framework) | descriptive
kind: descriptive
code: [share.py]
---

## Bottom line

- **Question:** What share of trips are taken by Waymo in Phoenix and San Francisco, and how has that changed?
- **Answer so far:** Less than 1% of all trips in either area. Its share grew fast through 2025, then leveled off in 2026 in both.
- **San Francisco:** about 0.7% of all trips (range 0.5% to 0.9%), up from 0.06% in late 2023.
- **Phoenix:** roughly 0.1% to 0.4% of the region's trips. At the airport, Waymo has 7% of taxi, Uber, Lyft and Waymo trips, up from 0.4% in 2023.
- **How sure we are:** High for the airport and for San Francisco through 2024, which are counts. Medium for San Francisco since. Low for all of Phoenix.
- **So:** it is too early to look for an effect on car ownership. A change this small would probably be lost in the surveys' normal error.

![Left: Waymo's share of taxi, Uber, Lyft and Waymo trips at Phoenix airport, 2023 to July 2026. Right: Waymo's share of all trips in San Francisco, late 2023 to September 2026](waymo_share.svg)

## Finding

### San Francisco

| | Waymo trips a day | Share of all trips | Share of all miles driven |
| --- | --- | --- | --- |
| October to December 2023 | 2,000 | 0.06% | |
| October to December 2024 | 12,600 | 0.4% | 0.9% |
| July to September 2025 | About 19,400 | About 0.6% | 1.4% |
| July to September 2026 | About 21,200 (18,400 to 23,900) | About 0.7% (0.5% to 0.9%) | 1.5% |

- **Trips a day grew sixfold in 2024, then slowed.** In 2026 we see almost no growth in the city itself.
- **Its share of driving is about twice its share of trips.** Everyone else's trips include walking and transit, and over 40% of Waymo's California miles have no passenger.

### Phoenix

**At the airport, March to July of each year:**

| | Waymo | Uber and Lyft | Taxi | Waymo's share |
| --- | --- | --- | --- | --- |
| 2023 | 9,306 | 2,023,814 | 156,700 | 0.4% |
| 2024 | 44,641 | 2,236,993 | 145,690 | 1.8% |
| 2025 | 172,971 | 2,325,772 | 115,978 | 6.6% |
| 2026 | 183,395 | 2,470,057 | 95,093 | 6.7% |

- **Waymo's jump came when it began serving every terminal,** in August 2024. Its share has stayed near 7% since.
- **Uber and Lyft kept growing.** Taxi trips fell 39% from 2023 to 2026. We can't tell how much of that is Waymo.
- **Across the region,** Waymo drove about 109,000 miles a day in July to September 2026, or 0.1% of all miles driven. That is down 18% from January to March.

### Is it taking rides from Uber and Lyft?

YipitData, a market research firm, estimates Waymo had about 15% of spending on ride apps in San Francisco and 16% in Phoenix in June 2026, slightly less than in January. That is spending, not trips. Its panel of 268 early Waymo riders took 11% more ride-app trips in total than a year earlier, while similar Uber riders took fewer. This hints that some Waymo trips are new, but the panel is small and unusually heavy users.

### Why did it level off?

We don't know. Possible reasons:

- **Freeway trips stopped** from May to late July 2026.
- **New cars went elsewhere.** Waymo's California trips still reached a record in September 2026, with more miles in Los Angeles and new counties.
- **Demand may be filling up** at today's prices. In California, cars waited longer between trips from July to September 2026.

## What this means for Seattle

- **Expect years, not months.** Three years after opening to paying riders in San Francisco, Waymo is about 1.5% of driving there. Our rush-hour model's robotaxi case, 30% of cars, is a distant case, not a near one.
- **There is time to set rules,** such as a road charge and data reporting, before robotaxis matter much to traffic.
- **Ask for the data up front.** California used to publish where trips start, and stopped. Seattle would need that to see what is happening.

## Method and assumptions

1. **San Francisco through December 2024:** trips starting in the city, from state filings.
2. **San Francisco after that:** Waymo's miles in the area divided by 5.0 miles per trip, including empty miles. That is the ratio in October to December 2024, the only quarter with both.
3. **People, not cars:** trips times passengers per trip (1.25 to 1.63, the range in state filings; we use 1.4 after 2024), because the city counts trips by person.
4. **All trips in San Francisco:** 4.38 million a day in 2021, from the city's travel survey report.
5. **All of Phoenix:** miles divided by 5.0 to 9.6 miles per trip, the San Francisco and Los Angeles ratios. Compared with 4.69 million people making 2.21 trips a day.

**Check on step 2:** the same method, applied to all of California, came within 6% of the state's own count in five of six quarters and 13% too high in the last. The ranges use 13% either way.

## Limitations

- **The San Francisco total is from 2021** and leaves out visitors, who use Waymo too. If total trips have grown, Waymo's share is lower than shown.
- **Waymo doesn't serve all of greater Phoenix.** Its share inside its service area would be higher.
- **Airport trips aren't typical.** People ride more and drive less to airports.
- **January and February 2026 airport counts look doubtful,** so we compare March to July.
- **Miles for October to December 2025 are missing,** because Waymo changed how it groups areas.
- **Waymo only.** Zoox, Tesla and, in 2023, Cruise also carried riders.

## Open questions

- **What did riders do before?** Would they have driven, taken transit, walked or stayed home? We found no public survey of Waymo riders that asks.
- **Did transit or driving change** in the neighborhoods Waymo serves most?
- **When would ownership show up?** Worth checking again once Waymo passes a few percent of trips.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Waymo trips and miles; airport trips; all vehicle miles | [Dataset](../../datasets/waymo-use-phoenix-san-francisco/README.md) | All four tables | 2026-12-28 | TODO |
| 4,380,121 trips a day to, from and within San Francisco | SFMTA, 2021 Travel Decisions Survey, Summary Report: https://sfmta.com/media/31192/download | Estimated Mode Share table; total from the SF-CHAMP model | 2026-12-28 | TODO |
| Trips per person | [Dataset](../../datasets/nhts-2022-car-annual-miles/README.md) | trips_per_person.csv | 2026-12-28 | TODO |
| Maricopa County population, 4,689,558 in 2025 | Census Bureau, county population totals 2020-2025: https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/totals/co-est2025-alldata.csv | POPESTIMATE2025 | 2026-12-28 | TODO |
| Empty miles, waiting time and passengers in California | [Dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv | 2026-12-28 | TODO |
| Waymo's share of ride-app spending, June 2026 | The Rideshare Guy (secondary, reporting YipitData): https://therideshareguy.com/weekly-roundup-waymo-is-taking-a-real-bite-out-of-rideshare-and-drivers-feel-it-in-their-hours/ | Article | 2026-12-28 | TODO |
| Early Waymo riders took 11% more ride-app trips | YipitData: https://ask.yipitdata.com/insights/uber-riders-waymo-total-rideshare-growth | Chart and notes | 2026-12-28 | TODO |
| Freeway trips paused May to July 2026 | The Robotics Media (secondary): https://theroboticsmedia.com/article/waymo-restarts-freeway-robotaxi-trips-phoenix-construction-zones-july-2026 | Article, July 31, 2026 | 2026-12-28 | TODO |
| 30% robotaxi case | [Rush-hour model](../autonomous-vehicle-congestion/README.md) | Scenarios | 2026-12-28 | TODO |
