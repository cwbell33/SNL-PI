# Data dictionary: seattle_arterial_traffic_volumes_2024.csv

One row per arterial flow segment in Seattle (1,967 rows), as delivered by SDOT's "2024 Arterial Traffic Volumes" layer. Text values are trimmed; blanks mean the City left the field blank. The City's service doesn't define its fields; meanings marked *inferred* come from the field names and values, not from SDOT.

| Column | Meaning | Units |
| --- | --- | --- |
| FLOWSEGID | Flow segment identifier | id |
| STNAME_ORD | Street name(s) of the segment; several names separated by commas | text |
| DOWNTOWN | `Y`, `N` or `B`: whether the segment is downtown (*inferred*; meaning of `B` unknown, `TODO`) | code |
| START_DATE | Date the count started, from the City's time stamp (UTC); blank for estimates | date |
| AWDT | Average weekday daily traffic: average Monday-to-Friday, 24-hour vehicle volume, all directions unless DIR_FLOW says otherwise | vehicles per weekday |
| ADT | Average daily traffic, all days (*inferred*) | vehicles per day |
| AWDT_ROUND | AWDT rounded (to the nearest hundred in earlier years' documentation; here the values don't always match AWDT rounded, `TODO`) | vehicles per weekday |
| AMPK, PMPK | Morning and evening peak-hour volume; 0 where not measured (*inferred*) | vehicles per hour |
| DATAQUALIT | How the value was obtained: `Study` (a count), `Study - 13-15` (counts from 2013-2015), `Study(NormalizedYY)` (a count in 20YY, adjusted), `Estimate` (no count) | code |
| FLAGS | Notes: `COVID` (counted during the pandemic), `WSDOTSR99` and similar (taken from WSDOT's count on that state route), `Sensys`, `Combined`, `WSB` (*inferred*: West Seattle Bridge) | code |
| SegStatus | `Act`, `Not` or blank (*inferred*: active or not; `TODO`) | code |
| DIR_FLOW | `TOTAL` for both directions, a compass direction for one direction, or blank | code |
| wkt | The segment's line, MULTILINESTRING in longitude latitude (WGS 84), 6 decimals | WKT |

**Notes**

- Count years: 578 segments counted in 2024, 427 in 2023, 68 in 2022, 69 in 2021, 38 in 2020, 137 in 2019, 99 in 2018 (`Study(Normalized18)`), 43 more in 2017-2018 (`Study`), 304 in 2013-2015; 204 rows are estimates (191 of them without a date). `Study(Normalized21)` includes one count dated 2014.
- Two segments have an AWDT of 0.
- The West Seattle Bridge eastbound appears in more than one segment.
