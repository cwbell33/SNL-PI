# Data dictionary

## projects.csv

| Column | Meaning |
| --- | --- |
| project | Project as the updated ST3 System Plan names it |
| mode | light rail, light rail station, streetcar (T Line), commuter rail or bus rapid transit |
| from_station, to_station | Ends of the project |
| length_miles | Length as Sound Transit states it; blank if not stated |
| plan_status | Funding status in Resolution R2026-11 |
| opening_year | Planned opening; TODO where no source gives one |
| open_by_2046 | yes, no or TODO |
| peak_headway_min, offpeak_headway_min | Minutes between trains or buses as stated (text, since several are ranges) |
| travel_times | Stated travel times between named stations |
| document, printed_page, pdf_page, check_text | For rows checked against a PDF: which one, where, and a phrase check.py looks for |
| web_source | Sound Transit web page for facts not in the PDFs (opening years, travel times, headways) |

## stations.csv

| Column | Meaning |
| --- | --- |
| project | Project (Everett Link covers both phases) |
| order | Position along the line, from the first-named end |
| station | Station name as Sound Transit gives it, or the area name where no station name is given |
| location | Location as stated (street, interchange) or "area only" |
| note | Provisional, removed or phase 2 |
| document, pdf_page | The folio it comes from, or "web" |
| source | The page it comes from |
| place | How locate_stations.py finds it: "Street A & Street B" (";" between several), "ref:I 405" for a road by its number, "osm:Name", or "gtfs:feed:pattern"; blank if not placed |

Blank means not stated.

## stations_located.csv

stations.csv's columns, plus:

| Column | Meaning |
| --- | --- |
| lat, lon | WGS84 degrees; blank if not placed |
| located_by | How each part of the place was found (shared node, closest nodes and their distance, number of stops) |
