# Data dictionary

## bus_costs_2025.csv

One row per agency, mode and operator, report year 2025. 561 rows from 432 agencies. Buses nationwide, plus rail for the five Puget Sound agencies.

| Column | Meaning | Units |
| --- | --- | --- |
| ntd_id | National Transit Database agency number | code |
| agency | Agency name as the database gives it | text |
| mode | MB bus, CB express (commuter) bus, RB bus rapid transit, TB trolleybus, LR light rail, SR streetcar | code |
| run_by | `agency`: its own staff, or another agency's. `contractor`: bought from a contractor | text |
| operating_cost | Operating cost, less money another agency reports for the same service | dollars a year |
| vehicle_operations_cost, vehicle_maintenance_cost | The parts spent running and fixing vehicles, on the same basis | dollars a year |
| driver_pay | Drivers' wages and paid time off. Zero for contractors, who don't report it | dollars a year |
| driver_benefits_est | **Our estimate.** Vehicle-operations benefits, split by drivers' share of pay | dollars a year |
| vehicle_hours | Hours vehicles are out, including trips to and from the garage | hours a year |
| revenue_hours | Hours in service for riders. For rail, hours for each car | hours a year |
| rides | Boardings | rides a year |
| passenger_miles | Miles ridden, added over all riders | miles a year |
| vehicles_in_peak_service, vehicles_owned | Vehicles used on the busiest day, and vehicles available | vehicles |

## driver_jobs_2025.csv

One row per agency and mode run by an agency's own staff, for the five Puget Sound agencies.

| Column | Meaning | Units |
| --- | --- | --- |
| full_time_drivers, part_time_drivers | Drivers, as the agency counts them (`TODO` confirm whether part-year staff are counted as fractions) | positions |
| all_full_time_employees | Full-time employees of every kind, capital staff included | positions |

## seats_2025.csv

One row per agency, mode and operator, for every mode of the five Puget Sound agencies that reported seats and miles. 21 rows. Modes also include DR on-demand vans, VP vanpool, CR commuter rail and FB ferry.

| Column | Meaning | Units |
| --- | --- | --- |
| operating_cost, passenger_miles, rides, run_by | As in bus_costs_2025.csv | |
| vehicle_miles | All miles driven. For rail, miles for each car | miles a year |
| revenue_miles | Miles in service for riders, without trips to and from the garage | miles a year |
| seats_per_vehicle | Seats, averaged by miles driven. Rail: per car, locomotives left out | seats |
| standing_room_per_vehicle | Standing room as the agency reports it, averaged the same way | people |
