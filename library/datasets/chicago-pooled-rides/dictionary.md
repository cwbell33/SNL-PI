# Data dictionary

## by_year.csv

| Column | Meaning |
| --- | --- |
| year | Year. Four days each, Monday to Thursday in the second week of October |
| ride | "alone": didn't ask to share. "asked, not matched": agreed to share, got no match. "matched": shared part of the ride with another party |
| rides_in_4_days | Rides that started on those days |
| share_of_rides | Share of all rides that year |
| average_miles, average_minutes | Per ride, as the companies report them |
| average_fare | Dollars, before fees, taxes and tip. The city rounds fares to $2.50 |

## same_trips.csv

Matched rides against rides alone between the same two of Chicago's 77 community areas, on the same days. Pairs with fewer than 20 rides alone are left out.

| Column | Meaning |
| --- | --- |
| matched_rides_compared, area_pairs | How many rides and pairs of areas the comparison covers |
| matched_miles, matched_minutes, matched_fare | Averages for matched rides |
| alone_miles, alone_minutes, alone_fare | What rides alone averaged between the same areas, weighted to match |
| extra_minutes | The difference in minutes |
| fare_discount | How much less the matched fare was |

## by_hour.csv

Every ride that started from Monday, October 6 to Sunday, October 12, 2025, by day of the week and hour.

| Column | Meaning |
| --- | --- |
| day, hour | When the ride started. Hour 0 is midnight to 1 a.m. |
| rides | Rides, shared or not |
| miles_with_a_rider | Total trip miles. Driving to pickups isn't in the record |
