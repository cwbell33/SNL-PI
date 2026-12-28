# Data dictionary

## corners.csv

| Column | Meaning |
| --- | --- |
| corner | The city's number for the intersection or dead end |
| lon, lat | Location, in degrees |
| tract | 2020 census tract, King County tracts 1 to 121. Blank outside them |
| on_a_street | 1 if a local or major street touches it, 0 if only a highway does |

## streets.csv

| Column | Meaning |
| --- | --- |
| from_corner, to_corner | The corners at each end. Direction means nothing |
| miles | Length |
| kind | local, major, state highway or interstate. Ramps carry their highway's kind |
