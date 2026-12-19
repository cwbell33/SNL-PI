# Data dictionary: Ballard Link Extension Draft EIS tables

All figures are transcribed from the Draft EIS (December 2026). Missing values are empty cells.

## alternatives.csv

| Column | Meaning |
| --- | --- |
| segment | CID/SODO (Chinatown-International District/SODO), DT (Downtown), SIB (South Interbay), IBB (Interbay/Ballard) |
| alternative | The EIS code, for example CID-3 |
| name | The EIS name |
| preferred | yes for the Board's preferred alternative in the segment |
| cost_low_billion_2024, cost_high_billion_2024 | Capital cost range, billions of 2024 dollars (Table 2-4). Includes the 4th Avenue South Viaduct rebuild for CID-1a, CID-1b and CID-1c |
| st_segment_boardings_2046 | Sound Transit's 2046 average weekday boardings at all stations of the segment, existing ones included (Tables 3-12 to 3-15) |
| connects_to | Alternatives in the neighbouring segments it can join, separated by semicolons (Table 1-1 of Appendix N.1; section 2.1.2) |
| eis_page | Page of the main body describing it |

## stations.csv and stations_located.csv

| Column | Meaning |
| --- | --- |
| segment, alternative | As above |
| order | Position along the line from SODO (1 Chinatown-ID ... 9 Ballard) |
| station | Station name |
| profile | tunnel, elevated or retained cut |
| platform_depth_ft | Platform depth in feet where the EIS gives one (Chinatown-ID stations only); empty otherwise |
| entrances | Entrance intersections as the EIS describes them, "Street & Street", separated by semicolons. Where the EIS describes a location between streets, the bounding corners are listed |
| extra_access_min | Extra minutes from street to platform that we add, from the EIS's 1 to 2 minutes for the deep stations (midpoint); 0 otherwise |
| eis_page, notes | Source page and anything the EIS says that the columns do not hold |
| lat, lon | (stations_located.csv) Mean of the entrance intersections, WGS84 |
| entrance_spread_km | (stations_located.csv) Largest distance between two entrance intersections |
| located_by | (stations_located.csv) For each intersection: a node shared by the two streets in OpenStreetMap, or the closest pair of their nodes (with the distance) where one passes over the other |

## st_station_boardings_2046.csv

| Column | Meaning |
| --- | --- |
| table | Appendix N.1 table number |
| station | Station, "(existing)" or "(proposed)" where both exist, or a segment total row |
| access_mode | Walk, bike, pick-up/drop-off; bus transfers; light rail transfers; commuter rail transfers; or Total |
| case | The alternative or alternatives the column covers, as in the table (for example "DT-1 and DT-3b"), No Build, or a phased case |
| daily_boardings_2046 | Average weekday boardings in 2046, Sound Transit's base forecast |
| note | "not applicable" or "negligible" where the table says so (the value is then empty) |

Quirks: the tables round to the nearest 100 (50 in one cell), so parts may not add exactly to totals (check.py allows 300). Table 3-14 has no station total row for Smith Cove; its segment total is the station total.
