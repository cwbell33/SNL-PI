# Data dictionary

## facts.csv

83 rows, one per fact.

| Column | Meaning |
| --- | --- |
| key | Short name that scripts use |
| what | What the number is |
| value | The number, or a few words for a rule or date. Shares are 0 to 1 |
| unit | Unit of the value |
| place | Where it applies |
| year | Year it applies to; for forecasts, the year forecast; for the chauffeur experiment, the year published |
| note | What to know before using it |
| source_kind | government, peer-reviewed, preprint, motoring club, company, press, reference (Wikipedia), or analyst or consultant |
| source_url | The page it came from |
| page_says | Words copied from that page, for checking |
