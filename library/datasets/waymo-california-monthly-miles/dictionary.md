# Data dictionary

## monthly.csv

15 rows, one per month. Waymo's driverless service in California, as filed with the state. The original field name is in brackets.

| Column | Meaning |
| --- | --- |
| month | Year and month |
| trips | Completed passenger trips [TotalTrips] |
| passengers | People carried [TotalPassengersCarried]. The count seems to change in April 2026 |
| miles_no_trip | Miles driven with no trip accepted [TotalVMTPeriod1] |
| miles_to_pickup | Miles driven to a pickup [TotalVMTPeriod2] |
| miles_with_passenger | Miles driven with a passenger [TotalVMTPeriod3] |
| miles_total | The three added up |
| empty_share | 1 minus miles_with_passenger divided by miles_total |
| passenger_miles | Miles times the people aboard [TotalPMT] |
| wheelchair_vehicles_requested | Wheelchair-accessible vehicles requested [TotalWAVsRequested] |
| wheelchair_vehicles_provided | Requests met [TotalWAVsFulfilled] |
| waiting_hours | Hours all the cars together spent between dropping off one rider and accepting the next trip, parked or moving [TotalWaiting] |

Miles are rounded to the nearest whole mile.
