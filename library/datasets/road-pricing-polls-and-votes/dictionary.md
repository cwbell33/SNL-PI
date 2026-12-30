# Data dictionary: polls.csv

One row per poll result, vote or experiment result.

| Column | Meaning |
| --- | --- |
| place | City, region, state or group of countries |
| kind | `poll`, `vote` or `experiment` |
| date | When it was taken, as exactly as the source says. For the experiment, when it was published |
| stage | `before`, `just before` or `after` people lived with the charge (or, in Washington's pilot, tried it) |
| who | Who was asked, or who voted |
| question | What they were asked, in our words |
| support_pct | Percent in favor. Blank if the source doesn't give it |
| oppose_pct | Percent against. Blank if the source doesn't give it |
| source_kind | `study`, `agency`, `pollster`, `official results copy`, `news` or `encyclopedia`. The last two are secondary sources |
| source_url | Page or file read |
| where_on_page | Page number in the file, or part of the page |
| page_says | A few words copied from the source, used by check.py |
