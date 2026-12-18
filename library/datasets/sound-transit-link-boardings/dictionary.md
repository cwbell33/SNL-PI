# Data dictionary

## link_boardings_monthly.csv

| Column | Meaning |
| --- | --- |
| year, month | Calendar month |
| weekday_boardings, saturday_boardings, sunday_boardings | Link boardings (1 and 2 Lines) in the month on that kind of day, as in Sound Transit's spreadsheet |
| total_boardings | The spreadsheet's total for the month |
| monday_to_friday_days | Monday-to-Friday days in the month, holidays included (computed) |
| average_weekday_boardings | weekday_boardings / monday_to_friday_days, rounded (computed) |

Quirks: the spreadsheet does not say how holidays are counted. Saturday is identical in September and October 2025.

## two_line_only_stations_monthly.csv

| Column | Meaning |
| --- | --- |
| year, month | Calendar month |
| boardings | Boardings at Downtown Redmond, Marymoor Village, Redmond Technology, Overlake Village, BelRed, Spring District, Wilburton, Bellevue Downtown, East Main, South Bellevue, Mercer Island and Judkins Park, all days |
| days_in_month | Days in the month (computed) |
| average_daily_boardings | boardings / days_in_month, rounded (computed); a daily average over all days, not weekdays |

## station_boardings_monthly.csv

| Column | Meaning |
| --- | --- |
| year, month | Calendar month |
| station | Station name as the dashboard gives it (for example Westlake/Seattle, Sodo) |
| average_weekday_boardings, average_saturday_boardings, average_sunday_boardings | The dashboard's average boardings per day of that type, rounded |

## dashboard_monthly_totals.csv

| Column | Meaning |
| --- | --- |
| year, month | Calendar month |
| weekday_boardings | The dashboard's Link boardings on weekdays in the month |
| average_weekday_boardings | The dashboard's Link average weekday |
