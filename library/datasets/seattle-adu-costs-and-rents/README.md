---
title: "What a Seattle backyard or garage home (ADU) costs and rents for, and the parking around it"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: city
license: "TODO: a maintainer should confirm. Figures typed in from public pages with a few quoted words per row; each source keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

Twelve figures for asking what a garage is worth as a small home. ADU means accessory dwelling unit: a second home on a house's lot.

| Figure | Amount | Source |
| --- | --- | --- |
| Rent, middle | $1,650 a month | City survey, 2022 |
| Rent, most owners | $1,250 to $2,000 | City survey, 2022 |
| Cost of an attached ADU, middle | $100,000 | City survey, 2022 |
| Cost of a detached ADU, middle | $230,000 | City survey, 2022 |
| Cost of turning a garage into an ADU | $100,000 to $325,000 | Three builders, 2025 and 2026 |
| Street spaces in use on weekdays, four study areas | 56%; 78% in the southeast | City study, 2018 |
| Parking the city requires for an ADU | None | City summary, January 2026 |

All rows are in [facts.csv](facts.csv), with columns explained in [dictionary.md](dictionary.md).

**Check:** `python library/datasets/seattle-adu-costs-and-rents/check.py` looks for each copied phrase on its page. On December 28, 2026 it found 12 of 12.

## Limits

- **The three garage prices come from companies that sell the work.** They differ by more than three times.
- **The city's rents are from 2022,** and 132 owners answered. Some rent to family for less. The middle ADU in the survey is 750 square feet, far bigger than a one-car garage.
- **The city's costs are what owners remember paying,** in years up to 2022.
- **Street parking was counted before 2018** in four areas. It varies by block and by hour.
- **TODO:** open the parking law itself, not only the city's summary, and look for measured rents of garage-sized homes.

Used by: [what Seattle households might do](../../analysis/seattle-household-car-choices/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Every row of facts.csv | Its own source_url in [facts.csv](facts.csv) | page_says | 2026-12-28 | TODO |
| Rents, building costs and where residents park | City of Seattle, 2022 ADU Annual Report: https://seattle.gov/documents/Departments/OPCD/OngoingInitiatives/EncouragingBackyardCottages/OPCD-ADUAnnualReport2022.pdf | Pages 33 to 38, Exhibits 26 to 35 | 2026-12-28 | TODO |
| Street spaces in use | City of Seattle, ADU Final Environmental Impact Statement, October 2018: https://seattle.gov/documents/Departments/Council/4-4_Transportation_Parking_ADU_FEIS_2018.pdf | Exhibit 4.4-3 | 2026-12-28 | TODO |
| Parking rules | City of Seattle, updated Neighborhood Residential rules, January 2026: https://www.seattle.gov/documents/departments/opcd/seattleplan/oneseattleplanupdatednrzonestandardsjanuary2026.pdf | Page 4, Parking | 2026-12-28 | TODO |
