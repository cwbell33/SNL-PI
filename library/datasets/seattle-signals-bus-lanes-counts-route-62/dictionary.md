# Data dictionary

Dates are UTC. Every table ends with `lon` and `lat` (degrees, WGS 84): the point, or the middle listed point of a line. *Inferred* meanings come from field names and values, not from the City.

## signals.csv: one row per signal

| Column | Meaning |
| --- | --- |
| UNITID, UNITDESC | Signal number and streets |
| CURRENT_STATUS | `INSVC` in service, `OUTSVC` out of service (*inferred*) |
| SIGNAL_TYPE | `PRE` fixed times; `SEMI` sensors on the side street; `FULL` sensors on all sides (*inferred*, standard terms) |
| HALFSIGNALYN | Signal for people crossing the main street only (*inferred*) |
| LTPROTECTEDYN | Has a left turn arrow (*inferred*) |
| DETDEVSTOPBARYN, DETDEVADVANCEDYN, DETDEVSYSTEMYN | Car sensors at the stop line, farther back, and for the wider system (*inferred*) |
| COMCONNTYPECD | Connection: `FIBER`, `COPPER` or blank |
| SYSCONTROLTYPECD | Control system: `TACTIS`, `TIME-BASE` or blank |
| PE_MODELTYPE | Priority equipment (*inferred*): `EMER` emergency, `STRCAR` streetcar, others unknown (`TODO`) |
| LASTSIGNALOPTDT | Date timing was last optimized (*inferred*); blank for most |

## bus_lanes.csv: one row per stretch of lane

| Column | Meaning |
| --- | --- |
| SegKey, LaneKey | City street segment and lane ids |
| BlockName, Side, TrafficDirection | Block, side of the street and direction of travel |
| Start, End_, Length | Position along the block and length, feet (*inferred*) |
| OfficialClass, ClassAndTiming | Kind of lane, alone and with its hours. `BAT` is shared with cars turning or reaching driveways (*inferred*) |
| GPRestrictedTimes | Hours other cars are kept out |
| Alignment | Which lane, such as rightmost |
| FieldDate | Date checked on the street (*inferred*) |
| InstallationDate, RemovalDate | Dates put in or taken out; future dates are plans |
| Status | `Active` or `Planned` |

## traffic_counts.csv: one row per count and direction

| Column | Meaning | Units |
| --- | --- | --- |
| STUDY_ID | Count id | id |
| O_STREET, X_STREET, DIR_FROM_CROSS_STREET | Street counted, nearest cross street, and which side of it | text |
| STUDY_DIRFLOW | Direction of traffic, or `TOTAL` for both | code |
| START_DATE | First day of the count | date |
| STUDY_AMPK, STUDY_PMPK | Busiest morning and evening hour | cars per hour |
| STUDY_AWDT | Average weekday traffic | cars per weekday |
