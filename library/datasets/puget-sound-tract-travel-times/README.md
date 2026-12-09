---
title: Car and transit travel times between census tracts in King, Pierce and Snohomish counties, weekday morning (OpenStreetMap and agency GTFS, r5py)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: "TODO: a maintainer should confirm. Car times derive from OpenStreetMap (ODbL 1.0: credit '© OpenStreetMap contributors'; derived data shared under the same license). Transit times also use the agencies' GTFS feeds: King County Metro's terms allow derived works with the credit line below; Sound Transit's terms (also covering the Community Transit and Pierce Transit files) allow use of the data but don't mention republishing derived data; Everett Transit, Washington State Ferries and Seattle Monorail terms not yet read. Until confirmed, only the county summary is committed."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-08
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Driving and transit times between every pair of the 863 census tracts in King, Pierce and Snohomish counties, for a weekday morning: driving at 7:00, and transit as the median over departures from 7:00 to 9:00 on Wednesday 13 January 2027 (a normal weekday inside every feed's service dates). They were computed with r5py, a Python interface to Conveyal's R5 routing engine, on OpenStreetMap roads and paths and the published timetables of King County Metro, Sound Transit, Community Transit, Pierce Transit, Everett Transit, Washington State Ferries and the Seattle Center Monorail.

Typical times between tract pairs, not weighted by commuters ([county_travel_times.csv](county_travel_times.csv)):

| From | To | Median by car | Median by transit | Not reachable by transit in 3 hours |
| --- | --- | --- | --- | --- |
| King | King | 28 min | 100 min | 17% of pairs |
| Snohomish | King | 44 min | 127 min | 42% |
| Pierce | King | 52 min | 148 min | 58% |
| Pierce | Snohomish | 78 min | 169 min | 94% |

How these times look for the trips people actually make, weighted by LODES commuters, is in the gravity model's [commute_times.csv](../../analysis/puget-sound-commute-gravity-model/commute_times.csv): in 2024 the average free-flow drive was 25.6 minutes, and only 23% of commuters could make their trip by transit within an hour.

**How to rebuild it** (from the repository folder):
1. `python library/datasets/puget-sound-tract-travel-times/fetch.py` downloads OpenStreetMap for Washington (about 370 MB) and the transit feeds into `raw/`, and writes `feeds.csv` with each file's checksum and service dates. **Downloading the feeds means accepting each agency's terms of use** (see Sources).
2. `python library/datasets/puget-sound-tract-travel-times/compute.py` needs `python -m pip install r5py` and Java 21 (set `JAVA_HOME` if Java isn't installed system-wide). It builds the network and routes every pair; that took about 45 minutes in all on a 16-thread computer with 32 GB of memory (Java given 22 GB with `--max-memory 22G`). It writes `raw/travel_times.csv` and `county_travel_times.csv`.
3. Tested on 2026-12-08 with r5py 1.1.7, Java 21.0.13 (Eclipse Temurin) and Python 3.14 on Windows. King County's own server sends an incomplete certificate chain, which Python can't verify; fetch.py then downloads that file with the system's curl, which still checks the certificate.

**What is committed and what isn't.** The full table (740,460 pairs, about 23 MB) stays in `raw/` on your computer: it is too big to commit comfortably, and the agencies' terms don't clearly allow republishing data derived from their feeds. A maintainer should decide; one option is archiving the table and the exact feeds on Zenodo. Timetables change several times a year, so a rebuild with newer feeds gives slightly different times; compare checksums in `feeds.csv`.

**Limits:**
- **No traffic.** Car times assume free-flowing roads at speeds taken from OpenStreetMap, so they understate peak-hour driving, most on the busiest corridors. No open source of congested times was used.
- **Walking only** to and from transit, at r5py's default 3.6 km/h, which is slow; no park-and-ride.
- **Timetables, not real service:** no delays or missed connections.
- **Tract points, not homes.** Each tract is one point; long walks to a stop from a large tract's point can make transit look worse than it is for people who live near a stop.
- **Missing car times:** R5 doesn't drive onto ferries, so Vashon Island's two tracts have no car times; nor does tract 53053070100 (around Wilkeson and Carbonado), whose point R5 couldn't link to a drivable road (see dictionary.md).
- R5 tolerated two empty fare tables in Everett Transit's feed (fares aren't used).

Used by: [Commuter gravity model for the Seattle metro area, by census tract](../../analysis/puget-sound-commute-gravity-model/README.md); its OpenStreetMap file also feeds [Commute car trips on each road](../../maps/puget-sound-commute-road-volumes/README.md).

Credits: © OpenStreetMap contributors (ODbL). Transit scheduling, geographic, and real-time data provided by permission of King County. Schedule data from Sound Transit, Community Transit, Pierce Transit, Everett Transit, Washington State Ferries and Seattle Center Monorail, provided "as is".

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Road and path network for Washington | OpenStreetMap contributors, extract by Geofabrik: https://download.geofabrik.de/north-america/us/washington-latest.osm.pbf ; license https://www.openstreetmap.org/copyright | Whole file; checksum in feeds.csv | 2026-12-08 | TODO |
| Transit timetables and their service dates | Agency GTFS feeds at the addresses in feeds.csv, as listed on Sound Transit's open transit data downloads page: https://www.soundtransit.org/help-contacts/business-information/open-transit-data-otd/otd-downloads and King County Metro's developer page: https://kingcounty.gov/en/dept/metro/rider-tools/mobile-and-web-apps | feeds.csv: url, sha256, service_start, service_end | 2026-12-08 | TODO |
| Sound Transit's terms: downloading means agreeing to them; use of the data is allowed; terms must be passed on to anyone the data is shared with | Sound Transit, Transit Data Terms of Use: https://www.soundtransit.org/help-contacts/business-information/open-transit-data-otd/transit-data-terms-use | Sections 1, 3, 4, 6, 7 | 2026-12-08 | TODO |
| King County Metro's terms: use means acceptance; use, redistribution and derived works allowed with the credit line "Transit scheduling, geographic, and real-time data provided by permission of King County" | King County Metro, terms of use on https://kingcounty.gov/en/dept/metro/rider-tools/mobile-and-web-apps | Sections 1, 7, 8 | 2026-12-08 | TODO |
| Routing software | r5py: Fink, C., Klumpenhouwer, W., Saraiva, M., Pereira, R. and Tenkanen, H. (2022), "r5py: Rapid Realistic Routing with R5 in Python", https://doi.org/10.5281/zenodo.7060437 ; code https://github.com/r5py/r5py (version 1.1.7 used). R5 routing engine by Conveyal: https://github.com/conveyal/r5 | Software | 2026-12-08 | TODO |
| Travel times and county medians | This dataset: compute.py | raw/travel_times.csv; county_travel_times.csv | 2026-12-08 | TODO |
