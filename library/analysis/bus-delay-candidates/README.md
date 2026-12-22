---
title: Which King County Metro routes lose the most time and run late most often? Candidates for a closer look, 2026
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
topic: transportation
level: county
kind: descriptive
code: [lost_time.py, candidates.py, segments.py, chart.py]
---

## Bottom line

- **Question:** Which bus routes have both a lot of riders losing time and a poor on-time record?
- **Answer so far:** Routes 40 and 62 stand out, then 106, 60 and 36. Route 62 is the best one to walk through next: it is second in time lost, and we found no bus project under way for it.
- **How sure we are:** Medium on the ranking, which uses Metro's own on-time data and counted riders. Low on causes, which this does not show.
- **Still open:** What causes the delay at each spot, and what fixing it would cost and be worth.

## Finding

![Metro routes by rider hours lost to slow running and share of late arrivals](delay_candidates.png)

We look at two kinds of delay:

- **Slow running:** extra time already built into the timetable, compared with trips in light traffic, multiplied by the riders on board.
- **Lateness:** arrivals more than 5.5 minutes behind that timetable, from December 2025 to November 2026.

They are nearly unrelated across routes (rank correlation 0.1 on 71 routes). Metro can make a slow route look on time by adding minutes to its timetable: Route 44 loses 379 rider hours a weekday but is on time 85% of the time. So on-time records alone would miss some of the worst routes. We keep routes that miss Metro's 80% on-time target, 54 of the 102 with both kinds of data, and rank them by time lost.

| Route | Weekday riders | Rider hours lost a weekday | Late | On time | Already under way |
| --- | --- | --- | --- | --- | --- |
| 40 (Ballard, Fremont, downtown) | 9,021 | 530 | 23% | 73% | City bus-lane project, nearly finished |
| **62 (Fremont, Dexter Ave, downtown)** | 7,471 | 428 | 22% | 74% | None found |
| 36 (Beacon Hill, downtown) | 8,235 | 306 | 17% | 79% | City project from an earlier study |
| 160 (Renton, Kent, Auburn) | 5,395 | 305 | 17% | 74% | Not checked |
| 106 (Renton, Rainier Valley, downtown) | 5,563 | 297 | 27% | 70% | Study finished October 2026, not funded |
| 8 (Capitol Hill, Denny Way) | 6,980 | 280 | 19% | 77% | Bus lane finished August 2026; 83% on time in November |
| 60 (Capitol Hill, Beacon Hill, West Seattle) | 6,736 | 271 | 22% | 73% | Metro and City study |

RapidRide lines are measured by how evenly buses are spaced, so they are not in this table. The E Line is the worst: spacing is within limits 74.5% of the time, and riders lose 412 hours a weekday. All routes are in [candidates.csv](candidates.csv).

### Where they lose it

From [segments.csv](segments.csv), between the stops where Metro sets times:

- **Route 62:** two-thirds of the loss is between 3rd Ave & Union St and Stone Way & N 45th St. That covers Dexter Ave, the Fremont Bridge area and Stone Way. Leaving downtown in the afternoon, a trip loses 11.5 minutes over about 4 miles.
- **Route 40:** the largest single loss is from Fremont to Ballard, 6 minutes a trip in the afternoon.
- **Route 106:** Martin Luther King Jr Way S and Rainier Ave S. Southbound is late 35% to 38% of the time from 9 a.m. to 7 p.m.
- **Route 60:** Broadway and First Hill, about a quarter of the loss, mostly southbound in the afternoon.
- **Route 36:** S Jackson St and the climb to Beacon Hill, about half the loss. Routes 60 and 36 share part of this.

### Which to walk through

1. **Route 62.** The largest loss with no project found.
2. **Route 106.** The worst on-time record of the big routes. Metro has 56 improvement ideas from its study, estimated to save 3 to 5 minutes a trip at busy times, and no money for them. The question here is whether to fund it.
3. **Route 60,** while its study is still open to influence.
4. **Route 40** later, once there is data from after its project. It was on time 77% of the time in November 2026, up from 70% in December 2025.

## Limitations

- **"Lost" time is not all traffic.** Busier trips also stop more and board more riders. Late-evening trips are the comparison.
- **Causes are not identified.** The next step for each route is its street layout, signals and stops.
- **Different dates are combined:** the January 2027 timetable, rider counts from March to August 2026, and on-time data to November 2026. Route 40's figures include its construction period, and its timetable may not yet reflect the finished lanes.
- **Late arrivals are not weighted by riders or by minutes.**
- **"None found" is from a web search,** not from asking the City or Metro.
- **King County Metro only.** Very small routes and those without rider counts are left out of the ranking.

**To rerun:** `lost_time.py`, `candidates.py`, `segments.py`, then `chart.py` (under a minute). They need the raw rider counts and timetable, which are not in the repository; each dataset's script downloads them.

## Sources

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| On-time and late shares by route | [king-county-metro-on-time-by-route](../../datasets/king-county-metro-on-time-by-route/README.md) (Metro's rider dashboard) | on_time_by_route.csv and the other two files | 2026-12-21 | TODO |
| Riders on board by stop | [puget-sound-bus-route-ridership-stb](../../datasets/puget-sound-bus-route-ridership-stb/README.md) | departingLoad, period 261 | 2026-12-21 | TODO |
| Timetable, January 2027 | Metro GTFS feed in [puget-sound-tract-travel-times](../../datasets/puget-sound-tract-travel-times/README.md) | stop_times.txt | 2026-12-21 | TODO |
| 80% target; late means more than 5.5 minutes | King County Metro, 2025 System Evaluation, https://kingcounty.gov/-/media/king-county/depts/metro/documents/about/data-and-reports/2025/system-evaluation.pdf | Report pages 5, 8 and 30 | 2026-12-21 | TODO |
| Route 106 study: 56 concepts, 3 to 5 minutes, unfunded | King County Metro, 21 October 2026, https://kingcountymetro.blog/2026/10/21/metro-completes-study-on-possible-transit-improvements-for-route-106/ | Whole post | 2026-12-21 | TODO |
| Route 60 study; City project from the Route 36 study | King County Metro, 16 January 2026, https://kingcountymetro.blog/2026/01/16/metro-studying-transit-improvements-on-route-60/ | Segments; excluded area | 2026-12-21 | TODO |
| Denny Way bus lane finished August 2026 | King County Metro, 9 December 2026, https://kingcountymetro.blog/2026/12/09/denny-ways-new-bus-lane-is-performing-well-learn-what-the-data-shows/ | Route 8 | 2026-12-21 | TODO |
| Route 40 project nearly finished | TODO: Seattle Department of Transportation project page, from a search summary, not opened, https://www.seattle.gov/transportation/projects-and-programs/programs/transit-program/transit-plus-multimodal-corridor-program/route-40---transit-plus | TODO | 2026-12-21 | TODO |
