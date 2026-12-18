---
title: Ballard Link Extension alternatives: stations, costs, ridership and travel times (Sound Transit Draft EIS, December 2026)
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
retrieved: 2026-12-17
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

The 20 Build Alternatives in Sound Transit's and the FTA's Draft Environmental Impact Statement for the Ballard Link Extension (published 2 December 2026; dated 11 December; comments due 9 February 2027). The line would run 7.7 miles from SODO to Ballard, with up to nine new stations, opening in 2042. Each of four segments has a preferred alternative and others:
- Chinatown-International District/SODO: 7 alternatives
- Downtown: 5
- South Interbay: 3
- Interbay/Ballard: 5

Only some combinations connect.

Files:
- [alternatives.csv](alternatives.csv): each alternative's name, whether preferred, capital cost range (2024 dollars, Table 2-4), Sound Transit's 2046 daily boardings for its segment, and which alternatives it connects to.
- [stations.csv](stations.csv): each alternative's stations, profile (tunnel, elevated, retained cut), platform depth where given, entrance intersections as the EIS describes them, and the extra access minutes the EIS quantifies.
- [stations_located.csv](stations_located.csv): the same, placed on the map by [locate_stations.py](locate_stations.py) as the mean of the entrance intersections in OpenStreetMap.
- [st_station_boardings_2046.csv](st_station_boardings_2046.csv): Sound Transit's 2046 daily boardings by station, mode of access and alternative (Appendix N.1, Tables 3-12 to 3-15).

The figures are copied from the EIS as facts with a citation; the PDFs are not committed. [check.py](check.py) checks the tables against each other and, with `--download`, downloads the four PDFs (about 130 MB) to `raw/` and looks for every transcribed number in their text.

**Limits:**
- Sound Transit's segment ridership is **station boardings, transfers included**. Its report says the differences between alternatives mostly reflect where transfers happen, and that transit trips system-wide are within 0.3% across alternatives (Appendix N.1, pp. 2-4, 3-21).
- Costs are capital only, in ranges that depend on the alternatives in the next segment, and are not meant to be added across segments (Table 2-4 note). End-to-end figures are in Table 2-5: preferred $19.1 to 21.5 billion, lowest $17.4 to 19.7 billion, highest $23.9 to 27.0 billion. Operating costs: $120 to 130 million a year (p. 2-53).
- Station locations are good to about a block. Where two alternatives share an entrance description, they share a location here (CID-1a, CID-1b and CID-1c; CID-2a, CID-2b and CID-2c), although the EIS says CID-1c is shifted slightly south and CID-2c's platform lies between 5th and 6th Avenue South. The Appendix J drawings would place them more exactly.
- Only these access penalties are quantified in the EIS: 1 to 2 extra minutes to the platform at CID-1b and CID-2b, and 0.5 to 1 minute longer Westlake transfers with DT-3a (Appendix N.1, pp. 3-18 to 3-19). We use the midpoints.

Used by: [Ballard Link alternatives](../../analysis/ballard-link-alternatives/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Capital cost range of each Build Alternative, 2024 dollars; end-to-end costs | Sound Transit and FTA (2026), Ballard Link Extension Draft EIS, main body, https://www.soundtransit.org/sites/default/files/documents/01-BLE-draft-EIS-main-body.pdf | Table 2-4 and Table 2-5, p. 2-52 | 2026-12-17 | TODO |
| Station locations, entrances, profiles and platform depths; which alternatives connect | Same, main body | Section 2.1.2, pp. 2-14 to 2-44; Table 1-1 in Appendix N.1 | 2026-12-17 | TODO |
| Operating and maintenance cost $120 to 130 million a year | Same, main body | Section 2.7.2.2, p. 2-53 | 2026-12-17 | TODO |
| 2046 daily boardings by station, mode of access and alternative | Sound Transit and FTA (2026), Ballard Link Extension Draft EIS, Appendix N.1 Transportation Technical Report, https://www.soundtransit.org/sites/default/files/documents/07a-BLE-draft-EIS-appendix-N1-transportation-part-1.pdf | Tables 3-12 to 3-15, pp. 3-23 to 3-26 | 2026-12-17 | TODO |
| Westlake to Northwest Market Street 14 minutes outbound, 13 inbound, all Build Alternatives | Same, Appendix N.1 | Table 3-11, p. 3-18 | 2026-12-17 | TODO |
| Deep Chinatown-ID stations 1 to 2 minutes extra to the platform; DT-3a Westlake transfers 0.5 to 1 minute longer | Same, Appendix N.1 | pp. 3-18 to 3-19 | 2026-12-17 | TODO |
| System transit trips within 0.3% across alternatives; segment differences mostly from where transfers happen; 137,000 project riders and 15,000 more system trips in 2046 (base forecast) | Same, Appendix N.1 | pp. 2-4, 3-1, 3-20 to 3-21 | 2026-12-17 | TODO |
| Publication 2 December 2026, comments due 9 February 2027, opening 2042 | Sound Transit, Ballard Link Extension Draft EIS documents page, https://www.soundtransit.org/get-to-know-us/documents-reports/ballard-link-extension-draft-environmental-impact-statement; Draft EIS fact sheet | Fact sheet pp. i to iii | 2026-12-17 | TODO |
| Street intersections for station entrances | OpenStreetMap contributors, Washington extract ([tract travel-time dataset](../puget-sound-tract-travel-times/README.md)) | washington-latest.osm.pbf, named highway ways | 2026-12-08 | TODO |
