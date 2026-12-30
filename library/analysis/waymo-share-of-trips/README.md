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
- **Waymos against household cars:** about 3 to 4 Waymos for every 1,000 households with a car in San Francisco, 1 to 2 across its Bay Area service counties, and under half of one in Phoenix. [Details](#how-many-waymos-are-there-next-to-households-with-a-car).
- **Car ownership:** the share of households without a car in 2025 matches 2019 in both San Francisco (32%) and Phoenix (6%). Waymo is still too small for an effect to show.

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

### How many Waymos are there next to households with a car?

![Left: Waymos per 1,000 households with a car in the San Francisco Bay Area, 2024 to 2026. Right: share of households without a car in San Francisco, King County and the Phoenix area, 2019 to 2025](waymo_and_households.svg)

| | Waymos | Households with a car, 2025 | Waymos per 1,000 | One Waymo for every |
| --- | --- | --- | --- | --- |
| San Francisco city, September 2026 | 740 to 1,120, estimated | 256,564 | 2.9 to 4.4 | 230 to 350 households |
| Bay Area, three counties, September 2026 | 1,260 to 1,920, estimated | 1,143,586 | 1.1 to 1.7 | 600 to 910 households |
| Phoenix area, September 2026 | 500 to 760, estimated | 1,736,416 | 0.3 to 0.4 | 2,300 to 3,500 households |

- **The Bay Area ratio grew about sixfold in 18 months,** from 0.13 per 1,000 in early 2024 (146 cars) to 0.8 in August 2025 (875 cars). Since then the percentage growth has slowed.
- **One Waymo does the work of several household cars.** In San Francisco each makes roughly 19 to 29 trips a day, so counting cars understates its reach.
- **Even so, the ceiling is low today.** If every Waymo trip in the city replaced a household's car, at two rides a day each, that would cover about 4% of households with a car. The real number must be lower, since visitors and people without cars ride too.

**Has car ownership changed?**

| Households without a car | 2019 | 2021 | 2023 | 2025 |
| --- | --- | --- | --- | --- |
| San Francisco | 32.4% (±1.6) | 28.1% (±1.2) | 30.9% (±1.3) | 32.3% (±1.4) |
| Phoenix area | 5.8% (±0.3) | 4.8% (±0.3) | 5.2% (±0.4) | 5.8% (±0.4) |
| King County, no Waymo service | TODO: not retrieved | 10.2% (±0.6) | 11.9% (±0.7) | 12.3% (±0.7) |

The share without a car rose after 2021 in both cities, but that is not evidence of a Waymo effect. It only returned to its 2019 level, much of San Francisco's rise came before Waymo had many cars, and King County rose too without Waymo.

## What this means for Seattle

- **A ratio to watch:** Seattle has about 293,000 households with a car. San Francisco's rate today would mean roughly 840 to 1,290 Waymos here.

- **Expect years, not months.** Three years after opening to paying riders in San Francisco, Waymo is about 1.5% of driving there. Our rush-hour model's robotaxi case, 30% of cars, is a distant case, not a near one.
- **There is time to set rules,** such as a road charge and data reporting, before robotaxis matter much to traffic.
- **Ask for the data up front.** California used to publish where trips start, and stopped. Seattle would need that to see what is happening.

## Method and assumptions

1. **San Francisco through December 2024:** trips starting in the city, from state filings.
2. **San Francisco after that:** Waymo's miles in the area divided by 5.0 miles per trip, including empty miles. That is the ratio in October to December 2024, the only quarter with both.
3. **People, not cars:** trips times passengers per trip (1.25 to 1.63, the range in state filings; we use 1.4 after 2024), because the city counts trips by person.
4. **All trips in San Francisco:** 4.38 million a day in 2021, from the city's travel survey report.
5. **All of Phoenix:** miles divided by 5.0 to 9.6 miles per trip, the San Francisco and Los Angeles ratios. Compared with 4.69 million people making 2.21 trips a day.

6. **Waymos on the road:** through August 2025, cars listed in Waymo's state filings. For September 2026, Waymo's miles a day divided by 94 to 144 miles per car. The low rate is the Bay Area's in early 2025, when a filing lists 808 cars. The high rate is the whole country's in spring 2026. The 875 cars in August 2025 work out to 111. For Phoenix we use the high rate and the latest press figure, 500.
7. **Households with a car:** Census Bureau one-year survey. The Bay Area is San Francisco, San Mateo and Santa Clara counties. Phoenix is Maricopa County.

**Check on step 2:** the same method, applied to all of California, came within 6% of the state's own count in five of six quarters and 13% too high in the last. The ranges use 13% either way.

## Limitations

- **The San Francisco total is from 2021** and leaves out visitors, who use Waymo too. If total trips have grown, Waymo's share is lower than shown.
- **Waymo doesn't serve all of greater Phoenix.** Its share inside its service area would be higher.
- **Airport trips aren't typical.** People ride more and drive less to airports.
- **January and February 2026 airport counts look doubtful,** so we compare March to July.
- **Miles for October to December 2025 are missing,** because Waymo changed how it groups areas.
- **Waymo doesn't publish how many cars it has in each city.** The 2026 figures are our estimates. The state filings cover Waymo's pilot permit and don't say where each car works; we assume the Bay Area.
- **San Francisco city's cars are an average,** as if a car's time were split by miles. Cars move between the city and its suburbs all day.
- **Whole counties again.** Waymo doesn't serve all of any of these areas except San Francisco, so its ratio where it operates is higher.
- **Waymo only.** Zoox, Tesla and, in 2023, Cruise also carried riders.

## Open questions

- **What did riders do before?** Would they have driven, taken transit, walked or stayed home? We found no public survey of Waymo riders that asks.
- **Did transit or driving change** in the neighborhoods Waymo serves most?
- **When would ownership show up?** Worth checking again once Waymo passes a few percent of trips. Households with two cars dropping to one would likely come first, and the same census table shows it.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Waymo trips and miles; airport trips; all vehicle miles | [Dataset](../../datasets/waymo-use-phoenix-san-francisco/README.md) | The four trip and mile tables | 2026-12-28 | TODO |
| 4,380,121 trips a day to, from and within San Francisco | SFMTA, 2021 Travel Decisions Survey, Summary Report: https://sfmta.com/media/31192/download | Estimated Mode Share table; total from the SF-CHAMP model | 2026-12-28 | TODO |
| Trips per person | [Dataset](../../datasets/nhts-2022-car-annual-miles/README.md) | trips_per_person.csv | 2026-12-28 | TODO |
| Maricopa County population, 4,689,558 in 2025 | Census Bureau, county population totals 2020-2025: https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/totals/co-est2025-alldata.csv | POPESTIMATE2025 | 2026-12-28 | TODO |
| Empty miles, waiting time and passengers in California | [Dataset](../../datasets/waymo-california-monthly-miles/README.md) | monthly.csv | 2026-12-28 | TODO |
| Waymo's share of ride-app spending, June 2026 | The Rideshare Guy (secondary, reporting YipitData): https://therideshareguy.com/weekly-roundup-waymo-is-taking-a-real-bite-out-of-rideshare-and-drivers-feel-it-in-their-hours/ | Article | 2026-12-28 | TODO |
| Early Waymo riders took 11% more ride-app trips | YipitData: https://ask.yipitdata.com/insights/uber-riders-waymo-total-rideshare-growth | Chart and notes | 2026-12-28 | TODO |
| Freeway trips paused May to July 2026 | The Robotics Media (secondary): https://theroboticsmedia.com/article/waymo-restarts-freeway-robotaxi-trips-phoenix-construction-zones-july-2026 | Article, July 31, 2026 | 2026-12-28 | TODO |
| Waymo cars, and households with and without a car | [Dataset](../../datasets/waymo-use-phoenix-san-francisco/README.md) | fleet.csv, households.csv | 2026-12-28 | TODO |
| Seattle households with a car, about 293,000 | [Dataset](../../datasets/seattle-homes-and-cars/README.md) | homes_and_cars.csv | 2026-12-28 | TODO |
| 30% robotaxi case | [Rush-hour model](../autonomous-vehicle-congestion/README.md) | Scenarios | 2026-12-28 | TODO |
