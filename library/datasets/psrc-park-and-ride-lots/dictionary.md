# Data dictionary: raw/park_and_ride_lots.csv

Written by fetch.py into `raw/` (not committed). One row per lot and year (4,418 rows, 2002-2025; 163 lots in 2025), for King, Pierce and Snohomish counties, sorted by year, county and lot name. Field names are PSRC's, except lat and lon.

| Column | Meaning | Units |
| --- | --- | --- |
| prasset_id | PSRC's identifier for the lot, the same across years | number |
| data_year | Year of the count | year |
| lot_name | Lot name | text |
| lot_address | Street address | text |
| city, county | Where the lot is | name |
| subarea | PSRC subarea: North, East or South King County, Snohomish County, Pierce County | name |
| ownership_status | `Permanent` or `Leased` | text |
| capacity | Parking spaces | spaces |
| occupancy | Cars counted parked | cars |
| utilization_rate | occupancy / capacity | ratio |
| notes | PSRC's notes, such as opening dates and renames | text |
| lat, lon | Location, WGS 84, converted from PSRC's x_coord and y_coord (Washington State Plane North, US feet, EPSG:2285, inferred) | degrees |
