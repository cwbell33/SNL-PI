---
title: What Seattle drivers pay for car insurance and parking
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "TODO: a maintainer should confirm. Prices typed in from public pages with a few quoted words per row; small summaries of public PSRC and Census Bureau data. Each source keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

What car insurance and parking cost in Seattle, and who already has a place to park. An assistant collected it on December 28, 2026.

| Cost | Best figure | How good is it? |
| --- | --- | --- |
| Insurance, what drivers spend | $1,416 a car per year, Washington, 2024 (US: $1,432) | Strong for the state. No city figure exists |
| Insurance, our Seattle estimate | About $1,700 a car per year, likely $1,600 to $1,850 | Fair. State spending times how much more Seattle is quoted |
| Insurance, full coverage quotes | $1,620 to $3,514 a year, Seattle, 2026 | Weak. Six shopping sites with different drivers and insurers |
| Parking at an apartment | $200 to $275 a month at five buildings; middle $230 | Weak. Five buildings, not a sample |
| Parking in a central Seattle garage | $271 a month on average, 2022 | Good. 186 lots with posted prices |
| Parking in a University District garage | $177 a month on average, 2022 | Good. 65 lots |
| Parking on the street with a zone permit | $95 for two years | Exact, but only some areas need one |

- **Insurance jumped.** Washington drivers spent 37% more per car in 2024 than in 2020.
- **Seattle costs more than the state.** Four sites that quote both put it 15% to 30% higher; the middle is 19%.
- **Many people park free at work.** Among Seattle residents who usually drive to work, 48% could park free there in 2023, and 41% in 2025. The 2025 group is small, 225 people.
- **Most apartment renters don't get a garage with their home.** In the metro area, 34% of renters in buildings with five or more apartments do, against 91% of owners. A garage may still cost extra.

## Files

- [costs.csv](costs.csv): 32 prices, each with its page and a few words copied from it.
- [garage_prices.csv](garage_prices.csv): average posted monthly prices, 2002 to 2022, for central Seattle, the University District, Bellevue, Tacoma and Everett.
- [parking_at_work.csv](parking_at_work.csv): who is offered free or cheaper parking at work.
- [home_garages.csv](home_garages.csv): homes that come with a garage or carport, Seattle metro area, 2023.

Column meanings are in [dictionary.md](dictionary.md). To rebuild the last three, run `python library/datasets/seattle-car-insurance-and-parking-costs/fetch.py`.

**Check:** `python library/datasets/seattle-car-insurance-and-parking-costs/check.py` looks for each copied phrase on its page. On December 28, 2026 it found 21 of 32. The other 11 are on two sites that refuse the script: the insurance regulators' report and InsuranceQuotes. An assistant matched those against copies of the pages downloaded the same day. A person should open both.

## Limits

- **Regulators' figures lag and cover the whole state.** They mix full coverage with liability only, so they run below full coverage quotes.
- **Our Seattle estimate mixes sources.** It assumes the gap in quotes matches the gap in what people pay.
- **Insurance shopping sites earn money from insurers.** We use them only for the gap between Seattle and the state.
- **No one surveys what Seattle apartments charge for parking.** Three of our five buildings have one owner, and newer, larger buildings are more likely to post prices. A Seattle Times story reports $250 to $350 at four buildings.
- **Garage prices are from 2022** and are mostly for commuters. Central Seattle prices barely moved from 2018 to 2022.
- **Taxes:** we don't know which posted prices include Seattle's parking tax.
- **Garage figures cover the metro area,** not the city, where garages are probably rarer.

**Left out on purpose:** Neighbor.com's apartment parking averages ($103.50 open, $138.94 covered) are undated, come from 20 properties and contradict themselves. TODO: King County's Right Size Parking study surveyed apartment parking prices around 2012; we did not find its final report.

Used by: [what Seattle households might do](../../analysis/seattle-household-car-choices/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Every row of costs.csv | Its own source_url in [costs.csv](costs.csv) | page_says | 2026-12-28 | TODO |
| What Washington and US drivers spend | National Association of Insurance Commissioners, 2024 Auto Insurance Database Average Premium Supplement: https://content.naic.org/sites/default/files/2024-adb-average-premium-supplement.pdf | Tables 4 and 5 | 2026-12-28 | TODO |
| Garage prices | Puget Sound Regional Council, parking inventory: https://www.psrc.org/our-work/parking-inventory | Public map service Regional_Parking_Inventory | 2026-12-28 | TODO |
| Parking at work | Puget Sound Regional Council, household travel survey: https://household-travel-survey-psregcncl.hub.arcgis.com/ | Persons table, commute_subsidy_parking | 2026-12-28 | TODO |
| Homes with a garage or carport | Census Bureau, 2023 American Housing Survey: https://www.census.gov/programs-surveys/ahs/data/2023/ahs-2023-public-use-file--puf-/ahs-2023-national-public-use-file--puf-.html | household.csv, GARAGE | 2026-12-28 | TODO |
