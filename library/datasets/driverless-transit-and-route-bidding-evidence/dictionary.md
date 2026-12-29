# Data dictionary

## projects.csv

One row per fact about a driverless transit project or a private shuttle program. 8 rows. A project can have more than one row.

| Column | Meaning | Units |
| --- | --- | --- |
| place, service, vehicle | Where, what and in which vehicle | text |
| status | What the source says happened | text |
| status_date | Month or year of that status | YYYY-MM or YYYY |
| detail | More from the same source, in our words | text |
| source | Page we opened | URL |
| page_says | Words on that page that check.py looks for | text |

## studies.csv

One row per study. 6 rows.

| Column | Meaning | Units |
| --- | --- | --- |
| topic, authors, year, journal | What it covers and where it was published | text |
| finding | The finding, in our words | text |
| read | How much of the study we read. `abstract` for all six | text |
| source, page_says | As above | URL, text |
