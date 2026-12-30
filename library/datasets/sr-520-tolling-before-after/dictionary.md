# Data dictionary

## quarter_hour_volumes.csv

384 rows: four charts, 96 quarter hours each. Read from the charts' line drawings, so good to a few vehicles an hour, not exact counts.

| Column | Meaning |
| --- | --- |
| road | SR 520 (the bridge) or I-90 (the west end of the floating bridge) |
| direction | Direction of travel |
| after_period | Weekdays averaged for the "after" line: March 2012, or March to November 2012 |
| time | Start of the quarter hour. We take the 96 points as 0:00 to 23:45; the slides don't say so |
| before_vehicles_per_hour | Average weekday, October 29 to November 18 and November 26 to December 16, 2011, as an hourly rate |
| after_vehicles_per_hour | The same for the after period |

To get vehicles in a period, add the quarter hours and divide by 4. I-90 westbound appears twice, once for each after period; its before line is the same in both.

## five_minute_travel_times.csv

1,152 rows: four charts, 288 five-minute points each, read from the line drawings. Good to about half a minute.

| Column | Meaning |
| --- | --- |
| trip | As titled on the slide |
| after_period | March 2012, or March to November 2012 |
| time | Start of the five minutes, taking the points as 0:00 to 23:55 |
| before_minutes | Average weekday, same 2011 dates as above |
| after_minutes | Average weekday in the after period |

The charts also shade the 10th to 90th percentile range, which we did not read.

## daily_change.csv

| Column | Meaning |
| --- | --- |
| year | Year after tolling |
| road, location | As named on the slide; location is blank where the slide gives none |
| change_pct | Percent change from before tolling |
| change_vehicles_per_day | The same in vehicles a day |

No values are missing.
