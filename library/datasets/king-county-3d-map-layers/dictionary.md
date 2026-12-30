# Data dictionary

All positions are longitude and latitude. The area is longitude -122.46 to -121.94 and latitude 47.27 to 47.80.

## terrain.csv

A grid of ground heights. 452 rows from north to south, 300 columns from west to east.

| Column | Meaning | Units |
| --- | --- | --- |
| row | Row number, 0 at the north edge | number |
| c0 to c299 | Average ground height in that cell. Below sea level is set to 0 | meters |

## water.csv

One row per outline. A shape with islands has more than one. 171 rows.

| Column | Meaning | Units |
| --- | --- | --- |
| shape | Which body of water | number |
| ring | 0 and up; extra rings are islands or separate parts | number |
| name | Name, if the source gives one | text |
| points | Outline, as "longitude,latitude" pairs separated by spaces | degrees |

## raw/buildings.csv

Made by the script and not committed. One row per building. 2,323 rows.

| Column | Meaning | Units |
| --- | --- | --- |
| id | The City's record number | number |
| height_m | Roof height above our ground height | meters |
| points | Outline, simplified, as "longitude,latitude" pairs | degrees |
