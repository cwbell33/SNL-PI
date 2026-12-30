---
title: Bus and train fares and monthly passes in the Puget Sound region, from September 2025
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: regional
license: "TODO: a maintainer should confirm. Numbers typed in from public pages, with a few quoted words per row; each page keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

What a rider pays on King County Metro and Sound Transit: single fares, reduced fares, transfers and passes. An assistant typed these in from the two agencies' public pages on December 28, 2026.

**What it shows:** an adult pays $3.00 on Metro buses, ST Express and Link's 1 and 2 Lines. A transfer within two hours is credited. A monthly pass covering $3.00 fares costs $108, the price of 36 rides.

[facts.csv](facts.csv) has 10 rows. Each has a source page and a few words copied from it. Column meanings are in [dictionary.md](dictionary.md).

**Check:** `python library/datasets/puget-sound-transit-fares-2025/check.py` downloads each page and looks for the copied words. On December 28, 2026 it found all 10. It can't tell whether a row reads its page correctly; a person has to.

**Limits:**

- Community Transit, Pierce Transit, Everett Transit and ferry fares are not here.
- These are list prices. Riders paid $1.05 a boarding on average in 2025, because of transfers, passes and reduced and free fares ([federal data](../ntd-puget-sound-transit-fares-and-costs/README.md)).
- Metro dates its fares from September 1, 2025. Sound Transit's page gives no start date.

Used by: [riding in robotaxis or buying self-driving cars](../../analysis/driverless-fleet-vs-ownership/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Metro's fares and day pass | King County Metro, Prices: https://kingcounty.gov/en/dept/metro/fares-and-payment/prices | Adult fares; Regional Day Pass | 2026-12-28 | TODO |
| Sound Transit's fares, transfer rule and monthly pass prices | Sound Transit, Fares: https://www.soundtransit.org/ride-with-us/how-to-pay/fares | Each service's section; Regional monthly pass; Transferring | 2026-12-28 | TODO |
