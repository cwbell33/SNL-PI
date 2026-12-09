# Data dictionary: raw/wsdot_traffic_counts.csv

Written by fetch.py into `raw/` (not committed). One row per WSDOT traffic count location inside King, Pierce or Snohomish county (2,360 rows for reporting year 2025), sorted by route and milepost. Field names are WSDOT's.

| Column | Meaning | Units |
| --- | --- | --- |
| county | King, Pierce or Snohomish, from the Census county boundary the point falls in | name |
| RouteIdentifier | WSDOT route identifier: three-digit state route number, followed by a code for related roadways (ramps and others) | text |
| StateRouteNumber | State route number, for example 005 for I-5 or 520 for SR 520 | text |
| RelatedRouteType | Blank for the highway main line; otherwise a code for a related roadway, such as ramps (P1, Q1, R1, S1 ...) or collector-distributor roads (CD, CI) (`TODO` WSDOT's code list) | code |
| RelatedRouteQualifier | Further qualifier for related roadways | code |
| Location | WSDOT's description of the count location | text |
| DirectionOfTravel | `Bothways`, or the one direction counted | text |
| AccumulatedRouteMile | Position along the route | miles |
| AADT | Annual average daily traffic | vehicles per day |
| SingleUnitTruckPct, DoubleUnitTruckPct, TripleUnitTruckPct | Truck shares of the traffic | percent |
| ReportingYear | Year of the AADT figures | year |
| lat, lon | Location, WGS 84 | degrees |

**Notes**

- 1,070 rows are main-line locations; 1,058 of those are counted in both directions. These are the ones compared with the commute map.
- The layer description says the figures represent all directions of travel at each location, but some rows name a single direction; read `DirectionOfTravel`.
