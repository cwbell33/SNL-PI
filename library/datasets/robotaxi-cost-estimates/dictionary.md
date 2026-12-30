# Data dictionary

Three tables, transcribed on 2026-12-28. A blank cell means the source page does not say. Dollars are as published, not adjusted for inflation.

**In all four**

| Column | Meaning | Units |
| --- | --- | --- |
| source_kind | `peer-reviewed`, `working paper, via press`, `analyst or consultant` (read on their own site), `analyst or consultant, via another page` (secondhand), `company`, `government`, `press`, `motoring club` | text |
| source_url | Page the row came from | web address |
| page_says | A few words copied from that page. `check.py` looks for them | text |

**estimates.csv**: 20 rows, one per estimate

| Column | Meaning | Units |
| --- | --- | --- |
| estimate_id | Short name | text |
| who | Who made the estimate | text |
| published | When it was published, or when the page repeating it was | year or year-month |
| about | Which company or kind of service | text |
| year_low, year_high | The year it describes. The same in both for a single year. For the academic studies, year_low is the year of the prices or of publication and year_high is blank: they describe a mature service, not a date | year |
| dollars_per_mile_low, dollars_per_mile_high | The estimate. The same in both for a single number | dollars per mile |
| limit | `less than`, `about` and similar words from the source | text |
| miles_counted | Every mile driven, only miles with a rider, or one person riding one mile | text |
| what_it_covers | Costs included, where stated | text |
| place | Where it applies | text |

**assumptions.csv**: 22 rows, one per input

| Column | Meaning | Units |
| --- | --- | --- |
| assumption, who | The input and who assumed it | text |
| value_now, year_now | Value today, or at the study's date | as given in `unit`; year |
| value_later, year_later | Value the forecast assumes later, or for a mature service | as given in `unit`; year or years |
| unit, note | Unit, and limits | text |

**comparisons.csv**: 10 rows

| Column | Meaning | Units |
| --- | --- | --- |
| what, value, unit | The price or cost | as given in `unit` |
| place, as_of | Where and when it applies | text; year or date |
| note | Limits | text |

**improvement.csv**: 25 rows, one per fact about how costs change with scale and experience

| Column | Meaning | Units |
| --- | --- | --- |
| topic | `learning rate`, `insurance claims`, `Waymo growth`, `simulation`, `fleet forecast` or `car parts` | text |
| item, value, unit | What was measured or forecast | as given in `unit` |
| as_of | Date, period or forecast year | text |
| note | Limits | text |
