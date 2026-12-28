---
title: "What Uber and Lyft rides cost in Seattle: fares, driver pay floor, company share and fees, 2024-2027"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "TODO: a maintainer should confirm. Numbers typed in from public pages, with a few quoted words per row; each page keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

What an Uber or Lyft ride costs in Seattle, what the driver must be paid, what the company keeps and which fees apply. An assistant typed these in from public pages on December 28, 2026.

**No official fare data was found.** The city and state publish driver pay rules and trip counts, not fares. A 2020 study for the city says the companies declined to share fare data. So the fares here come from a drivers' union, from Uber, from a lender and from websites.

[facts.csv](facts.csv) has 52 rows. Each has a source page and a few words copied from it. Column meanings are in [dictionary.md](dictionary.md).

| Source | What it says about fares | Watch out for |
| --- | --- | --- |
| Drivers Union, 2025 | $37.07 average Uber trip in 2024; Uber kept 35% | It campaigns for higher driver pay. 347 drivers chose to share records |
| Uber's campaign site | $33.20 for a sample trip, fees included | It campaigns against the pay rules. No trip length given |
| NetCredit, 2025 | $60 for 30 minutes | A lender's marketing study, built from Uber's own price estimates |
| fareestimate.com | UberX $30 to $43 and Lyft $27 to $34 for 5 miles | Modelled, midday on a weekday. It doesn't explain its method |
| RideWise | About $15 for 5 miles | **Don't use.** In 2027 the driver alone must get $19.25 |

**Check:** `python library/datasets/seattle-rideshare-fares/check.py` downloads each page and looks for the copied words. On December 28, 2026 it found all 52. It can't tell whether a row reads its page correctly; a person has to.

**Limits:**

- **Lyft is thin.** Only one website gives Lyft fares. The union and Uber figures are for Uber.
- **Tips are left out** of the union's average and the website's prices. The other pages don't say.
- **The company's share isn't profit.** It may include insurance, taxes and government fees.
- **2026 pay rates are missing.** The state page now lists 2024, 2025 and 2027. TODO: a citable page for 2026.
- **Trip length differs by source:** about 8 miles in the union's Washington records, about 5 in Uber's typical trip.

Used by: [riding in robotaxis or buying self-driving cars](../../analysis/driverless-fleet-vs-ownership/README.md), the [cost calculator](../../visualizations/driverless-taxi-cost-calculator/README.md) and [what driverless taxi rides cost](../../analysis/driverless-taxi-cost-outlook/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Every row | Its own source_url in [facts.csv](facts.csv) | page_says | 2026-12-28 | TODO |
| The companies declined to share fare data | Parrott and Reich, A Minimum Compensation Standard for Seattle TNC Drivers (2020): https://www.seattle.gov/documents/departments/laborstandards/parrott-reich-seattle-report_july-2020.pdf | Notes 50 and 82 | 2026-12-28 | TODO |
