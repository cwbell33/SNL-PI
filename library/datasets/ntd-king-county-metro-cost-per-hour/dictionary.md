# Data dictionary: cost_per_hour.csv

One row per year, mode and type of service for King County Metro (NTD ID 00001), from the FTA National Transit Database table "2022 - 2025 NTD Annual Data - Metrics". Rows: 32 (2022 to 2025).

| Column | Meaning | Units |
| --- | --- | --- |
| year | NTD report year | year |
| mode | NTD mode code: MB bus, TB trolleybus, SR streetcar rail, FB ferryboat, DR demand response, VP vanpool | code |
| mode_name | Name of the mode | text |
| type_of_service | DO directly operated by Metro; PT service bought from a contractor; TX taxi | code |
| total_operating_expenses | Operating expenses for the mode and type of service | dollars, as reported (not adjusted for inflation) |
| vehicle_revenue_hours | Hours vehicles are in revenue service (scheduled to carry riders), not counting deadhead to and from the garage | hours a year |
| cost_per_hour | total_operating_expenses divided by vehicle_revenue_hours, as NTD reports it | dollars per revenue hour |
| unlinked_passenger_trips | Boardings: a rider who transfers counts once per vehicle | trips a year |
| passengers_per_hour | Boardings per revenue hour, as NTD reports it (rounded to a whole number for 2022-2024) | trips per hour |

- **Missing values:** none in this extract.
- **Report year 2025 carries more decimals** than earlier years (for example 270.9830 against 256.20), which suggests a different release; treat it as less settled than 2024 until checked (`TODO`).
- **Left out:** capital costs, and anything for other agencies. Operating expenses are Metro's fully allocated average, including administration and facilities, so the cost of one more hour of service on the margin may differ.
- **Cross-check:** the FTA's 2024 Annual Agency Profile for King County (a PDF, read by eye) shows bus operating expense per vehicle revenue hour of $254.65. Combining the directly operated and purchased bus rows here, (764,572,298 + 19,334,279) / (2,984,239 + 94,143), gives the same $254.65. The directly operated bus row alone is $256.20.
- **Revenue hours are not Metro's platform hours.** Metro's own route table ([king-county-metro-route-ridership](../king-county-metro-route-ridership/README.md)) reports platform hours, which include layover; they are at least as large as revenue hours, so a cost per revenue hour applied to platform hours overstates the cost a little.
