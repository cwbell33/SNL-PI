---
title: What it costs to own a car, how fast cars are replaced, and what self-driving cars for sale cost
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: technology
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
license: "TODO: a maintainer should confirm. Numbers typed in from public pages, with a few quoted words per row; each page keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

What it costs to own a car, how many cars there are, how fast they are replaced, what the first self-driving car for sale costs, what a published study assumes about owning one, and forecasts of how many people will own one. An assistant typed these in from public pages on December 28, 2026.

[facts.csv](facts.csv) has 87 rows. Each has a source page and a few words copied from it. Column meanings are in [dictionary.md](dictionary.md).

**Check:** `python library/datasets/car-ownership-facts/check.py` downloads each page and looks for the copied words. On December 28, 2026 it found all 87. It can't tell whether a row reads its page correctly; a person has to.

**Limits:**

- **AAA counts new cars only,** kept five years. Most cars on the road are older and cheaper to own.
- **The Bureau of Labor Statistics counts spending per household,** including homes with no car, and averages new and used purchases.
- **The Cybercab rows are days old.** Tesla had delivered two to private buyers by December 24, 2026, by invitation. The area limit comes from a company that plans to sell parking and charging to owners of these cars.
- **Some rows come secondhand.** AAA's electric car costs are from news sites that read its study. The Cybercab's power use is from Wikipedia. Its fast-charging price is a news site's assumption.
- **Wadud's study is from 2017 and the UK.** Amounts are in 2015-16 prices.
- **Forecasts are not facts.** Those from Goldman Sachs, Milliman and the World Economic Forum show little method on the pages we read. The university forecast is from a 2015 survey.
- The Waymo fleet size for California is a preprint's estimate, not a count.
- **The chauffeur experiment's empty miles differ by source.** This page says over half of the added miles were empty. The full report, cited in our [policy question](../../questions/autonomous-vehicle-policy/README.md), was read as 48%.
- TODO: nobody but Tesla was found selling a car that needs no driver. Prices for others, such as the Tensor Robocar, were not found on a page we could cite.

Used by: [riding in robotaxis or buying self-driving cars](../../analysis/driverless-fleet-vs-ownership/README.md) and [what a private self-driving car costs](../../analysis/private-self-driving-car-cost/README.md) and [what Seattle households might do](../../analysis/seattle-household-car-choices/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Every row | Its own source_url in [facts.csv](facts.csv) | page_says | 2026-12-28 | TODO |
