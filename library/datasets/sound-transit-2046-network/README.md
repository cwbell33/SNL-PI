---
title: Sound Transit network in 2046 under the updated ST3 System Plan: lines, stations, opening years and service (Sound Transit, 2025-2026)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: Public law or public record (cited source)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-18
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

What Sound Transit plans to have running by 2046, under the updated ST3 System Plan adopted on 28 May 2026 (Resolution R2026-11), for building a 2046 transit network.

Files:
- [projects.csv](projects.csv): each light rail, Stride and Sounder project, with:
  - its endpoints and length
  - its status in the updated plan: fully funded, funded only through design, not currently affordable, or discontinued
  - its opening year, and whether it is open by 2046
  - any stated headways and travel times
- [stations.csv](stations.csv): each project's stations in order, with any stated location and notes (provisional, removed, phase 2).
- [stations_located.csv](stations_located.csv): the same, with latitude and longitude from [locate_stations.py](locate_stations.py). Each station is placed from its `place` in stations.csv, in one of three ways:
  - a street intersection, or two of them for a station "between" two cross streets, in OpenStreetMap
  - a named OpenStreetMap feature
  - an existing station or transit centre, from the agency's GTFS stops

  Placement is good to about a block. 40 of 42 stations are placed. Not placed:
  - Stride S3's 104th Ave NE and Beardslee Blvd, whose exact spots the folio doesn't give
  - Avalon, which was removed

What it shows:
- **Open by 2046:**
  - West Seattle Link to Alaska Junction (2035), without the Avalon station
  - Tacoma Dome Link (2035)
  - Everett Link, phase 1 (2037, to SW Everett Industrial Center) and phase 2 (2041, to Everett Station)
  - Stride S1 and S3 (2028) and S2 (2029)
  - the T Line to Tacoma Community College (2043)
- **Not open by 2046:** South Kirkland to Issaquah (now 2050).
- **Ballard Link:** only the initial segment to Seattle Center is funded through construction. The segment from Seattle Center to Market Street is "not currently affordable", and its opening year isn't stated in these documents.
- **Sounder N Line:** the plan assumes its service ends in 2033.

Limits:
- **Station locations:**
  - **Tacoma Dome:** the Board's preferred stations in Motion M2025-30 (June 2025): SF 99-352nd, Fife north of 15th St E, Portland Avenue along E 26th St, and Close-to-Sounder at Freighthouse Square.
  - **West Seattle:** the October 2024 fact sheet map shows Delridge near Delridge Way SW and SW Andover St, and Alaska Junction near 41st Ave SW and SW Alaska St. The new SODO station is placed at today's SODO station.
  - **Everett:** read off the segment maps in the Draft EIS executive summary (September 2026). The Board has named preferred stations in only three of the seven station segments: West Alderwood (ALD-2D), SW Everett Industrial Center (SWI-1A) and Everett Station (EVT-2C or EVT-3D). For Everett Station we use EVT-2C, on McDougall Ave near 32nd St. In the four segments without a preferred alternative we take the first-numbered one: Ash Way ASH-1A (at the Ash Way Park-and-Ride), Mariner MAR-1B (on 128th St SW), SR 99/Airport Road AIR-1A and SR 526/Evergreen EGN-1A (north side of SR 526). Each segment's options lie within about half a mile of each other, so the choice matters little at tract level.
  - **Portland Avenue:** placed at E 26th St and E Portland Ave, because OpenStreetMap has no E Bay St there to take the midpoint.
  - **Fife:** 59th Ave E appears as "59th Avenue Court East" in OpenStreetMap.
- **Line structure and headways:** neither is in the plan documents. The line structure after the split (1, 2 and 3 Lines) and the 6-minute peak headways are in the [second-tunnel dataset](../sound-transit-second-downtown-tunnel-assessment/README.md). Everett's 4 to 6 minutes at peak is from its project page.
- **Opening years:**
  - The Tacoma Dome year (2035) is from its project page. The Enterprise Initiative added two to three years to some schedules, and Tacoma Dome's page may not reflect that.
  - Graham Street's year isn't stated.
- **Order of stations:**
  - The provisional SR 99/Airport Road station is placed between Mariner and SW Everett Industrial Center by its location. Sound Transit's page lists it last.
  - The Stride S3 stations are in the order the folio lists them by city.

Used by: [network_2046.py](../../analysis/ballard-link-alternatives/network_2046.py) in the Ballard Link work, which builds the 2046 network for the transit map.

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Projects fully funded, partially funded, not affordable or deferred; T Line 2043; South Kirkland–Issaquah 2050; Sounder N Line ends 2033 | Sound Transit, Resolution R2026-11, updating the ST3 System Plan, 28 May 2026, https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/FinalRecords/2026/Resolution%20R2026-11.pdf | Staff report, pages 3 and 4 of 7 (PDF pages 4 and 5) | 2026-12-18 | TODO |
| Plan update context (not transcribed) | Sound Transit, "Enterprise Initiative: Updating the ST3 System Plan", Executive Committee, 7 May 2026, https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/ActiveDocuments/Presentation%20-%20Enterprise%20Initiative%20and%20Proposed%20ST3%20System%20Plan%20Update%2005-07-26.pdf | whole | 2026-12-18 | TODO |
| Stride S1, S2 and S3 stations, headways and S3 travel time | Sound Transit, Stride S1, S2 and S3 folios (updated 23 October 2025), https://www.soundtransit.org/sites/default/files/documents/stride-s1-folio.pdf (and s2, s3) | Page 1 of each | 2026-12-18 | TODO |
| Stride opening years (S1 and S3 2028, S2 2029) | Sound Transit, Stride, https://www.soundtransit.org/stride | page text | 2026-12-18 | TODO |
| West Seattle stations (SODO, Delridge, Alaska Junction; Avalon removed), 3.9 miles, service from 2035 | https://www.soundtransit.org/system-expansion/west-seattle-link-extension; https://www.soundtransit.org/system-expansion/west-seattle-link-extension/timeline-milestones; https://www.soundtransit.org/blog/platform/summer-update-west-seattle-link-extension | page text | 2026-12-18 | TODO |
| Everett stations, 16 miles, 4 to 6 minutes at peak, 33 and 60 minutes, phases 2037 and 2041 | https://www.soundtransit.org/system-expansion/everett-link-extension; https://www.soundtransit.org/system-expansion/everett-link-extension/timeline-milestones | page text | 2026-12-18 | TODO |
| Tacoma Dome station areas, 8.5 miles, travel times, service from 2035 | https://www.soundtransit.org/system-expansion/tacoma-dome-link-extension; https://www.soundtransit.org/system-expansion/tacoma-dome-link-extension/timeline-milestones | page text | 2026-12-18 | TODO |
| T Line extension 3.5 miles | https://www.soundtransit.org/system-expansion/tacoma-community-college-link-extension | page text | 2026-12-18 | TODO |
| Graham Street station location, 8-minute peak, 18-minute travel times | https://www.soundtransit.org/system-expansion/graham-street-station | page text | 2026-12-18 | TODO |
| West Seattle station locations (Delridge near SW Andover St, Alaska Junction near 41st Ave SW), route selected by the Board | Sound Transit, West Seattle Link Extension fact sheet, November 2024 (map dated October 2024), https://soundtransit.org/sites/default/files/documents/west-seattle-link-extension-fact-sheet-en.pdf | Page 1, map | 2026-12-18 | TODO |
| West Seattle SODO station alternatives | Sound Transit, West Seattle Link Extension Final EIS briefing book, https://soundtransit.org/sites/default/files/documents/WSLE-FEIS-briefing-book-english.pdf | SODO segment alternatives map | 2026-12-18 | TODO |
| Everett station alternatives, the Board's preferred alternatives (ALD-2D, SWI-1A, EVT-2C or EVT-3D) and the segments without one | Sound Transit, Everett Link Extension Draft EIS, Executive Summary, September 2026, https://www.soundtransit.org/sites/default/files/documents/01-EVLE-DEIS-ExecSummary.pdf | Page ES-5; Figures ES-2 to ES-7 and ES-9 (PDF pages 20, 23, 26, 29, 32, 35, 42) | 2026-12-18 | TODO |
| Tacoma Dome preferred stations (SF 99-352nd, Fife, Portland Avenue, Close-to-Sounder) | Sound Transit, Motion M2025-30, June 2025, https://www.soundtransit.org/st_sharepoint/download/sites/PRDA/FinalRecords/2025/Motion%20M2025-30.pdf | Staff report pages 2 to 4 of 7 | 2026-12-18 | TODO |
| SF 99-352nd station between S 352nd and S 356th St; Fife station on 59th Ave E between 12th and 15th St E | Sound Transit, Tacoma Dome Link Extension Draft EIS, Executive Summary, December 2024, https://www.soundtransit.org/sites/default/files/documents/00-TDLE-DEIS-execusummary.pdf | Station table (text extract lines 1045 to 1066) | 2026-12-18 | TODO |
| Street intersections and named places | OpenStreetMap contributors, Washington extract (Geofabrik), via the tract travel-time dataset | ways and nodes; ODbL | 2026-12-08 | TODO |
| Existing stations and transit centres | King County Metro, Sound Transit and Community Transit GTFS, via the tract travel-time dataset | stops.txt | 2026-12-08 | TODO |
