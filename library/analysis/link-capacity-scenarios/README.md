---
title: Link light rail capacity through downtown Seattle: trains, riders and headroom under a second tunnel, interlining, a Ballard stub and a core short-turn line
type: analysis
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
# kind: applied (uses an established framework) | descriptive
kind: applied
framework: Line capacity as trains an hour times cars a train times passengers a car, against riders at the busiest point of each stretch
framework_source: Transit Capacity and Quality of Service Manual, 3rd edition, TCRP Report 165 (Transportation Research Board, 2013), rail chapters
code: [capacity.py]
---

## Bottom line

- **Question:** Where does Link run out of room through downtown Seattle and north to Northgate? Could cheaper steps (a short-turn line in the core, or a Ballard stub ending at Westlake) do what a second downtown tunnel does?
- **Answer so far:** Today the tightest limit is the ventilation zones in the tunnels north of Westlake, not the downtown tunnel or the street-level tracks. Those zones allow 20 trains an hour, and today's 2026 service runs 15.
  - A short-turn line between Stadium and Northgate could add the missing 5 trains an hour now, with about 20 more vehicles. That gives Westlake to Northgate the same capacity the second tunnel would.
  - The second tunnel's capacity gain is south of downtown: the 1 Line from Rainier Valley no longer shares the existing tunnel.
  - A Ballard stub works on capacity if the 20 trains an hour north of Westlake are split by demand.
  - On today's homes and jobs, demand would have to grow by about two and a half to three times before trains fill in the plans Sound Transit studied. Rainier Valley fills soonest wherever the 1 Line shares the existing tunnel. Interlining without upgrades fills at well under twice today's demand.
- **How sure we are:** Medium on the limits, which come from Sound Transit's December 2025 study. Low on the riders, which are our model's, on today's homes and jobs, at an unsourced 194 passengers a car.
- **On the 2046 network (2026-12-20):** with Tacoma Dome, Everett and West Seattle Link open and riders from the full-day model, the tightest stretch moves south. Without the second tunnel, three lines every 9 minutes fill the 1 Line south of SODO at today's homes and jobs (Beacon Hill to SODO, 107% full). Sound Transit's plan with the tunnel runs the 1 Line every 6 minutes there (79%). The stub leaves it at every 9 minutes (108%). See "Capacity on the 2046 network".
- **Still open:** primary sources for passengers a car, for the Rainier Valley limit and for turnback times.

## Finding

Riders updated 2026-12-18 to the full-day model with jurisdiction terms (see its README). Before that change, the busiest stretch was Capitol Hill to Westlake at 46% full, and Rainier Valley's headroom was 2.2 times today's riders in 2026 and 3.3 with the second tunnel.

[capacity.py](capacity.py)(capacity.py) counts the trains an hour on every stretch between two Link stations for each plan in [scenarios.csv](scenarios.csv). It compares them with Sound Transit's limits from the [second-tunnel dataset](../../datasets/sound-transit-second-downtown-tunnel-assessment/README.md), and their capacity (4 cars of 194 passengers) with modelled riders in the busiest hour. Each corridor's tightest stretch is in [capacity_summary.csv](capacity_summary.csv), and every stretch in [capacity_by_stretch.csv](capacity_by_stretch.csv).

**The limits** (Sound Transit's feasibility assessment, December 2025):
- **20 trains an hour today** (one every 3 minutes) in the existing downtown tunnel. The same limit applies in the ventilation zones between Capitol Hill and the University of Washington, and between Roosevelt and the Maple Leaf portal (report p. 30).
- **9 minutes per line:** without upgrades, the most often three lines could each run (p. v).
- **30 trains an hour** (each line every 6 minutes) is what the forecast needs. It requires new train control, ventilation, traction power, platforms and crossovers. For the zones north of Westlake, the report calls extra ventilation shafts "theoretically possible, but not practical" (p. 29).
- **Rainier Valley:** we use 10 trains an hour. Secondary sources say this is SDOT's limit on Martin Luther King Jr. Way; we have no primary source yet.

**Headroom.** "Growth to full" is how many times today's riders would fill the trains on the tightest stretch, at 194 a car. A dash means the plan doesn't run that corridor.

| Plan | Trains an hour, Westlake to Northgate | Growth to full, Westlake to Northgate | Growth to full, south of SODO | Growth to full, north of Northgate | Growth to full, Westlake to Ballard | Breaks a limit? |
| --- | --- | --- | --- | --- | --- | --- |
| A. 2026 service | 15 | 2.1 | 1.8 | 3.2 | – | no |
| B. 2026 plus a core short-turn line | 20 | 2.8 | 1.8 | 3.2 | – | no |
| C. ST3 with the second tunnel | 20 | 2.8 | 2.9 | 4.3 | 5.1 | no |
| D. ST3 plus a core short-turn line | 25 | 3.5 | 2.9 | 4.3 | 5.1 | **yes**: 25 trains an hour north of Westlake |
| E. Interlining without upgrades | 13.3 | 1.8 | 1.6 | 2.9 | 3.4 | no |
| F. Interlining with upgrades | 20 | 2.8 | 2.4 | 4.3 | 5.1 | no, with upgrades |
| G. Ballard stub without upgrades, every line every 9 minutes | 20 | 2.8 | 1.6 | 2.9 | 5.1 | no |
| G2. Ballard stub without upgrades, 1 Line every 6 minutes and 2 and 3 Lines every 12 | 20 | 2.8 | 2.4 | 2.2 | 5.1 | no |
| H. Ballard stub with upgrades | 30 | 4.1 | 2.4 | 4.3 | 5.1 | no, but needs ventilation work the report calls not practical |

Reading it:

1. **North of Westlake, the second tunnel adds no capacity.**
   - With the second tunnel, the 2 and 3 Lines run every 6 minutes through the existing tunnel and on to Northgate. That's 20 trains an hour, the ventilation limit.
   - Today's two lines every 8 minutes are 15 trains an hour. A third service in the core adds the missing 5.
   - So **the short-turn line (B) gives Westlake to Northgate the same capacity the second tunnel would (C)**, years sooner.
   - The short-turn line needs about 5 four-car trains (20 vehicles, [short_turn_fleet.csv](short_turn_fleet.csv)). That comes from the timetable's 23 to 24 minutes between Stadium and Northgate and an assumed 5 minutes to reverse at each end.
   - It would use the Northgate pocket track, which Sound Transit says is the only place to store a failed train between Stadium and Lynnwood (p. 29). Running a train there every 12 minutes costs that storage.
2. **The short-turn line does not help south of downtown or north of Northgate.** Rainier Valley stays at the 1 Line's 7.5 trains an hour. Once the second tunnel opens, the short-turn line no longer fits (D breaks the limit).
3. **What the second tunnel does add is south of downtown.** The 1 Line from Rainier Valley gets its own tunnel. It can run every 6 minutes (the street-level limit) without taking slots from the 2 and 3 Lines. In every plan that keeps a single tunnel, three lines share 20 trains an hour.
4. **A Ballard stub works on capacity if trains are split by demand (G2).** The 1 Line runs every 6 minutes, as often as Rainier Valley allows, and the 2 and 3 Lines every 12.
   - Westlake to Northgate then matches the second tunnel. Rainier Valley gets the same trains (10 an hour) but fills sooner, at 2.4 times today's riders against 2.9. With the second tunnel, some riders from the south leave the 1 Line in our Ballard run rather than change trains to reach the existing tunnel.
   - North of Northgate (2 and 3 Lines only) and the 2 Line across the lake have half the trains. They fill at 2.2 to 2.3 times today's demand, against 4.3 to 4.4 times with the second tunnel.
   - Splitting all three lines equally (G) does the opposite: it squeezes Rainier Valley instead.
   - The stub line itself, every 6 minutes, has room for about five times our modelled riders.
5. **Interlining without upgrades (E) is the only plan worse than today's service** on its tightest stretch.
6. **Sound Transit's forecast is far above ours.** At 3.3 times our riders (its 2046 boardings at the Ballard Link stations against ours), every plan except D and H runs above 194 a car on its tightest stretch. That's 1.2 times on Westlake to Northgate even with the second tunnel (column `load_factor_at_st_2046_scale`).
   - Taken at face value, this means Westlake to Northgate needs more than the 20 trains an hour the ventilation zones allow. The second tunnel does not change that.
   - A crowded car holds about 250, which is 1.29 times 194. At that load, plans B, C, F, G and G2 still fit on Westlake to Northgate.

**Ballard stub feasibility** (Sound Transit's study, Alternative 2):
- **Operations:** it works in the operational model under ideal conditions with upgraded signals (p. 29). The 1 Line from Tacoma would turn back at Northgate.
- **Maintenance facility:** it needs its own, of 7.3 to 10 acres, likely on a 13-acre site at Interbay. It also needs 40 vehicles, 28 of them in service every 6 minutes (Appendix C).
- **Cost:** $17.4 to 21.1 billion against $21.4 billion for the full project, a saving of $0.3 to 4 billion by its table (its summary says $0 to 4 billion). That includes $1.2 to 2.4 billion for a delay of two to four years.
- **Running three lines north of Westlake every 6 minutes needs ventilation work.** Splitting 20 trains an hour by demand, as in G2, avoids that work in our capacity count. Sound Transit's own costs nonetheless include $1 to 3 billion of system upgrades for the stub.

## Local fit

- **Limits:** Sound Transit's own operational modelling (OpenTrack simulations and capacity analysis) for the Seattle tunnels. Its practical headways add 25% to the theoretical separation between trains (p. 15).
- **Riders:** from the [full-day model](../puget-sound-full-day-model/README.md) on the January 2027 timetable. That model ranks Metro's routes much as Metro's counts do (rank correlation 0.83 over 106 routes), but its total is about 1.32 times Metro's. Against Sound Transit's October 2026 station counts it has 73% of Link's boardings, with a rank correlation of 0.72: too few at walk-up stations and too many at bus hubs ([full-day model](../puget-sound-full-day-model/README.md#local-fit)).
- **Today's busiest stretch is Roosevelt to U District** in the morning, at about 5,600 riders in the busiest hour. That's 49% of the capacity of 15 four-car trains an hour.
- **Busiest hour:** the morning peak window's riders times 1.074, the busiest hour of departures to work against the window's average (ACS). For the afternoon we use the period's average hour, with no adjustment.

## Capacity on the 2046 network (2026-12-20)

`capacity_2046.py` repeats the count on the 2046 Sound Transit network built for the Ballard Link work. Riders are the full-day
model's trips on each network (main setting, today's homes and jobs); trains are each line's peak headway
([capacity_2046_summary.csv](capacity_2046_summary.csv), [capacity_2046_by_stretch.csv](capacity_2046_by_stretch.csv)). The cases
are those of the [Ballard Link analysis](../ballard-link-alternatives/README.md): no Ballard Link (three lines every 9 minutes),
Sound Transit's plan (the 1 Line through the second tunnel to Ballard, all lines every 6), the same every 9, Seattle Center only,
and a stub from Westlake every 6 with the other lines every 9.

Share of capacity used in the busiest hour, on the tightest stretch of each corridor:

| Corridor | No Ballard | Sound Transit's plan | Same, every 9 min | Seattle Center only | Stub |
| --- | --- | --- | --- | --- | --- |
| South of SODO (Beacon Hill to SODO) | 107% | 79% | 110% | 79% | 108% |
| SODO to Chinatown-ID | 61% | 30% | 39% | 30% | 63% |
| Existing downtown tunnel | 51% | 31% | 45% | 30% | 53% |
| Westlake to Northgate (Capitol Hill to Westlake) | 47% | 49% | 70% | 49% | 49% |
| North of Northgate | 40% | 29% | 43% | 29% | 41% |
| New tunnel, SODO to Westlake | | 81% | 108% | 80% | |
| Westlake to Ballard (Westlake to Denny) | | 53% | 71% | 51% | 41% |

- **South of SODO binds first.** On today's network Beacon Hill to SODO carries 3,200 riders in the busiest hour, 55% of
  capacity. On the 2046 network it carries 5,500: Tacoma Dome Link brings riders who now take Pierce County's express buses. At
  a train every 9 minutes that is more than the trains hold, before any growth to 2046.
- **What the second tunnel buys is mostly frequency on the 1 Line south of downtown.** With the tunnel the 1 Line runs every 6
  minutes (the most Rainier Valley allows) and the stretch is 79% full; the new tunnel itself is 81% full at its busiest.
- **No plan breaks a train limit.** Three lines every 9 minutes use exactly the 20 trains an hour north of Westlake.
- **The stub doesn't help the south.** It leaves the 1 Line every 9 minutes. Splitting the 20 trains north of Westlake by
  demand (the 1 Line every 6, the 2 and 3 Lines every 12, as in plan G2 above) would; that split hasn't been run on the 2046
  network, and the no-Ballard base would gain from it too.
- **At Sound Transit's 2046 scale** (riders times 1.74, the gap left at the Ballard stations), no plan has room: south of SODO
  is 137% full in Sound Transit's plan and 185% without Ballard, and the new tunnel 141%.
- **With 2046 homes and jobs** (`capacity_2046.py --land-use=2046`; PSRC's LUV-it growth; [capacity_2046_lu46_summary.csv](capacity_2046_lu46_summary.csv)):

  | Corridor | No Ballard | Sound Transit's plan | Same, every 9 min | Seattle Center only | Stub |
  | --- | --- | --- | --- | --- | --- |
  | South of SODO (Beacon Hill to SODO) | 122% | 90% | 125% | 90% | 124% |
  | Existing downtown tunnel | 64% | 42% | 62% | 41% | 66% |
  | Westlake to Northgate (Capitol Hill to Westlake) | 61% | 63% | 91% | 63% | 63% |
  | New tunnel, SODO to Westlake | | 92% | 123% | 91% | |
  | Westlake to Ballard | | 70% | 95% | 67% | 55% |

  Without Ballard the south is nearly at the crowded-car limit (5% short of 250 a car). Splitting the 20 trains north of
  Westlake by demand instead (the 1 Line every 6, the 2 and 3 Lines every 12: `base_split`) brings it to 88%, about what Sound
  Transit's plan gives (90%), with the 2 and 3 Line branches fuller (east of downtown 73%, north of Northgate 70%). The stub with
  the same split (`ballard_stub_split`) is 89% south of SODO and 55% from Westlake to Ballard. With Sound Transit's plan the south and
  the new tunnel are about 90% full, and still 18% more riders (the gap left to Sound Transit's forecast) would fill them.

## Where this stands (2026-12-18)

**Status:** a stretch-by-stretch capacity count for nine service plans, with riders from the full-day model (jurisdiction terms adopted). Not reviewed by a member.

**Run:** `python library/analysis/link-capacity-scenarios/capacity.py`, which takes seconds. It needs:
- the full-day model's base routing: `raw/ride_loads_fd_base_peak.csv` and `_pm.csv` in the transit map, quickest-path routing
- the morning commute run: `ride_loads_alld.csv`
- the Ballard Link preferred run: `ride_loads_ble_preferred.csv`, from `run_cases.py`
- Sound Transit's timetable (GTFS) and the ACS departure-time table

Plans are edited in `scenarios.csv`.

**Choices:**
- **Limits:** 20 trains an hour (30 with upgrades) in the existing tunnel and the two ventilation zones, from Sound Transit's December 2025 study (the second-tunnel dataset). 10 an hour in Rainier Valley.
- **Trains:** four cars of 194 passengers; 250 for a crowded car.
- **Busiest hour:** the morning window times 1.074.
- **Short-turn line:** 5 minutes to reverse at each end.
- **Sound Transit's 2046 scale:** 3.3.

**Known weaknesses:**
- Today's homes and jobs only. The 2046 count (`capacity_2046.py`) adds the extensions; `capacity.py` still scales today's loads.
- Interlining and stub plans don't move riders who would change trains.
- Platform and egress limits and reliability are not counted.

**Open TODOs:**
- Primary sources for passengers a car, the Rainier Valley limit and turnback times.

## Limitations

- **Today's homes and jobs, and today's network.** There is no West Seattle, Everett, Tacoma Dome or Redmond–Mariner demand, so loads north of SODO and north of Lynnwood leave out riders from those extensions. "Growth to full" is the room left for growth and new extensions together.
- **The second-tunnel plans move riders as our Ballard Link run does,** with today's transit commuters only. They leave out the few new riders the line draws, and they are commute-based, scaled to all trips.
- **Interlining and stub plans use today's loads on today's stations.** Riders who would change trains at Westlake or Symphony are not moved.
- **Passengers a car, the crowded-car figure, the Rainier Valley limit and the 5-minute turnback are not from primary sources** (`capacity_inputs.csv`, all marked TODO).
- **Capacity is per stretch.** Platform crowding, station exits and dwell times, which Sound Transit names as limits in the existing stations (p. 30), are not counted. Neither are reliability and recovery from incidents, which are Sound Transit's main argument for a second tunnel.
- **Equal headways and full four-car trains are assumed;** Sound Transit's 25% allowance is in its limits, not added again.

## Disclosure

Written with an AI agent (Claude). A named member must review it before it is published.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Tunnel and ventilation limits; 9 minutes a line without upgrades; 30 trains an hour needed; ventilation shafts not practical; Northgate pocket track; 25% allowance; stub fleet, maintenance site and costs | [Second-tunnel dataset](../../datasets/sound-transit-second-downtown-tunnel-assessment/README.md) (Sound Transit, Second Downtown Tunnel Feasibility Assessment, December 2025) | headway_limits.csv; service_plans.csv; alternative_costs.csv; parameters.csv; report pp. v, 15, 29, 30, 36 to 38, Appendix C | 2026-12-18 | TODO |
| 2026 service: 1 and 2 Lines every 8 minutes with 4-car trains; ST3 lines every 6 minutes | Same dataset (December 2025 deck slide 6; August 2025 deck slide 12) | service_plans.csv | 2026-12-18 | TODO |
| Riders on each Link stretch, today | [Full-day model](../puget-sound-full-day-model/README.md), route check on the base run; transit_assign.py | raw/ride_loads_fd_base_peak.csv, raw/ride_loads_fd_base_pm.csv | 2026-12-18 | TODO |
| Riders with the second tunnel and on the Ballard line | [Ballard Link alternatives](../ballard-link-alternatives/README.md), preferred alternative morning run | raw/ride_loads_ble_preferred.csv | 2026-12-17 | TODO |
| Busiest hour of departures to work | [Tract departure times](../../datasets/puget-sound-tract-departure-times/README.md) (ACS B08302, 2020-2024) | departure_times_region.csv | 2026-12-18 | TODO |
| Scheduled minutes between Stadium and Northgate | Sound Transit GTFS ([tract travel-time dataset](../../datasets/puget-sound-tract-travel-times/README.md)) | gtfs_sound_transit.zip, route 100479, stop_times.txt | 2026-12-08 | TODO |
| 194 passengers a car | Wikipedia, "Link light rail", https://en.wikipedia.org/wiki/Link_light_rail (search summary only); Sound Transit, https://www.soundtransit.org/service-modes/light-rail (600 to 800 a train, search summary only) | TODO: find in a Sound Transit document | 2026-12-18 | TODO |
| A crowded car about 250 | PSRC presentation, https://www.psrc.org/media/8629 (search summary only: 233 to 254 for newer cars) | TODO | 2026-12-18 | TODO |
| Rainier Valley limited to a train every 6 minutes | Secondary only: Seattle Transit Blog, "Automate Ballard Link", 25 February 2025 (search summary only) | TODO: Sound Transit or SDOT document | 2026-12-18 | TODO |
| Sound Transit's 2046 boardings about 3.3 times ours at the Ballard Link stations | [Ballard Link alternatives](../ballard-link-alternatives/README.md) | fullday_stations_vs_sound_transit.csv; roi.py | 2026-12-18 | TODO |
| Line capacity method | Transit Capacity and Quality of Service Manual, 3rd edition, TCRP Report 165, Transportation Research Board, 2013 | TODO page (not opened by our agent) | 2026-12-18 | TODO |
