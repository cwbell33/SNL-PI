# Data dictionary: fares_and_costs.csv

One row per agency, report year, mode and type of service, from the FTA National Transit Database table "2022 - 2025 NTD Annual Data - Metrics". 97 rows, five agencies, 2022 to 2025.

| Column | Meaning | Units |
| --- | --- | --- |
| agency | Short name we use for the agency | text |
| ntd_id | NTD agency number: 00001 King County Metro, 00003 Pierce Transit, 00005 Everett Transit, 00029 Community Transit, 00040 Sound Transit | code |
| year | NTD report year | year |
| mode | MB bus, CB commuter bus, TB trolleybus, LR light rail, SR streetcar, CR commuter rail, FB ferryboat, DR demand response, VP vanpool | code |
| mode_name | Name of the mode | text |
| type_of_service | DO run by the agency; PT bought from a contractor; TX taxi | code |
| fare_revenues_earned | Fares earned from riders in the year, including passes | dollars, not adjusted for inflation |
| unlinked_passenger_trips | Boardings: a rider who transfers counts once per vehicle | rides a year |
| total_operating_expenses | Operating expenses | dollars, not adjusted for inflation |
| vehicle_revenue_hours | Hours vehicles are in service for riders, without trips to and from the garage | hours a year |
| fare_revenues_per_unlinked | Fares divided by boardings, as the NTD reports it | dollars a ride |
| cost_per_hour | Operating expenses divided by revenue hours, as the NTD reports it | dollars an hour |
| passenger_miles | Miles ridden, added up over all riders | miles a year |

- **Blank cells:** the source gave no value. We leave them blank.
- **Zero or one-dollar fares** in some rows (Community Transit's contracted service in 2024, Sound Transit's streetcar in 2022) are as reported. The fares were likely booked under another row (`TODO` confirm), so use agency totals.
- **2025 rows carry more decimals** than earlier years, which suggests a newer, less settled release.
- **Average fares are low** because a transfer counts as a second ride.
