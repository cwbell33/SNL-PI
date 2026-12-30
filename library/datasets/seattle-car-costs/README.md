---
title: What Seattle drivers pay for insurance, parking, gas and car taxes
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: mobility
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: city
license: "TODO: a maintainer should confirm. Prices typed in from public pages with a few quoted words per row; small summaries of public PSRC, Census Bureau and Energy Information Administration data. Each source keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

What car insurance, parking, gas and car taxes cost in Seattle, and who already has a place to park. An assistant collected it on December 28, 2026.

| Cost | Best figure | How good is it? |
| --- | --- | --- |
| Insurance, what drivers spend | $1,416 a car per year, Washington, 2024 (US: $1,432) | Strong for the state. No city figure exists |
| Insurance, our Seattle estimate | About $1,700 a car per year, likely $1,600 to $1,850 | Fair. State spending times how much more Seattle is quoted |
| Insurance, full coverage quotes | $1,620 to $3,514 a year, Seattle, 2026 | Weak. Six shopping sites with different drivers and insurers |
| Parking at an apartment | $220 a month, middle of 26 buildings ([other dataset](../seattle-apartment-parking-prices/README.md)) | Fair. A random sample, but small |
| Parking in a central Seattle garage | $271 a month on average, 2022 | Good. 186 lots with posted prices |
| Parking in a University District garage | $177 a month on average, 2022 | Good. 65 lots |
| Parking on the street with a zone permit | $95 for two years | Exact, but only some areas need one |
| Gas | $5.10 a gallon on average in 2026, 33% above the US | Strong. Weekly federal survey, read through a republisher |
| Sales tax on a car | 11.05%, rising to 11.16% on January 1, 2027 | Exact |
| Car tabs, yearly | $162 in flat fees for a typical car, plus 1.1% of its scheduled value | Exact |
| Extra tabs for an electric car | $225 a year ([other dataset](../car-ownership-facts/README.md)) | Exact |

- **Insurance jumped.** Washington drivers spent 37% more per car in 2024 than in 2020.
- **Seattle costs more than the state.** Four sites that quote both put it 15% to 30% higher; the middle is 19%.
- **The car tab tax falls with age.** The state applies 1.1% to the full list price in year one and to 10% of it from year 13. Seattle's cars average about 11 years old. Allowing for the mix of ages, the average share taxed is 40%.
- **Gas has cost 20% to 40% more here than nationally** every year from 2021 to 2025.
- **Many people park free at work.** Among Seattle residents who usually drive to work, 48% could park free there in 2023, and 41% in 2025. The 2025 group is small, 225 people.
- **Most apartment renters don't get a garage with their home.** In the metro area, 34% of renters in buildings with five or more apartments do, against 91% of owners. A garage may still cost extra.

## Files

- [costs.csv](costs.csv): 46 prices and rates, each with its page and a few words copied from it.
- [garage_prices.csv](garage_prices.csv): average posted monthly prices, 2002 to 2022, for central Seattle, the University District, Bellevue, Tacoma and Everett.
- [parking_at_work.csv](parking_at_work.csv): who is offered free or cheaper parking at work.
- [home_garages.csv](home_garages.csv): homes that come with a garage or carport, Seattle metro area, 2023.
- [gas_prices.csv](gas_prices.csv): average price of regular by year, 2015 to 2026, for Seattle, Washington and the US.
- [car_tab_schedule.csv](car_tab_schedule.csv): the share of list price that the car tab tax applies to, by age.
- [car_ages.csv](car_ages.csv): average age of household cars and share of list price taxed, Seattle and the rest of the region.

Column meanings are in [dictionary.md](dictionary.md). To rebuild all but costs.csv and the tab schedule, run `python library/datasets/seattle-car-costs/fetch.py`.

**Check:** `python library/datasets/seattle-car-costs/check.py` looks for each copied phrase on its page. On December 28, 2026 it found 35 of 46. The other 11 are on two sites that refuse the script: the insurance regulators' report and InsuranceQuotes. An assistant matched those against copies of the pages downloaded the same day. A person should open both.

## Limits

- **Gas prices come through a republisher.** The Energy Information Administration refuses scripts, so we read its weekly survey from Kadoa's public download. A person should compare a few weeks with the agency's own page. AAA's Seattle price on December 28, 2026, $4.32, is close to its $4.37 for the week before.
- **Tab fees assume a car of 4,001 to 6,000 pounds.** Lighter cars pay $30 less.
- **Regulators' figures lag and cover the whole state.** They mix full coverage with liability only, so they run below full coverage quotes.
- **Our Seattle estimate mixes sources.** It assumes the gap in quotes matches the gap in what people pay.
- **Insurance shopping sites earn money from insurers.** We use them only for the gap between Seattle and the state.
- **The five apartment parking prices here aren't a sample.** Three of the buildings have one owner. Use [our survey](../seattle-apartment-parking-prices/README.md) instead; its middle, $220, is close to theirs, $230. A Seattle Times story reports $250 to $350 at four buildings.
- **Garage prices are from 2022** and are mostly for commuters. Central Seattle prices barely moved from 2018 to 2022.
- **Parking tax:** we don't know which posted prices include Seattle's parking tax.
- **Garage figures cover the metro area,** not the city, where garages are probably rarer.

**Left out on purpose:** Neighbor.com's apartment parking averages ($103.50 open, $138.94 covered) are undated, come from 20 properties and contradict themselves. TODO: King County's Right Size Parking study surveyed apartment parking prices around 2012; we did not find its final report.

Used by: [what Seattle households might do](../../analysis/seattle-household-car-choices/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Every row of costs.csv | Its own source_url in [costs.csv](costs.csv) | page_says | 2026-12-28 | TODO |
| What Washington and US drivers spend | National Association of Insurance Commissioners, 2024 Auto Insurance Database Average Premium Supplement: https://content.naic.org/sites/default/files/2024-adb-average-premium-supplement.pdf | Tables 4 and 5 | 2026-12-28 | TODO |
| Gas prices | Energy Information Administration weekly retail prices, republished by Kadoa: https://www.kadoa.com/energy-prices/fuel/gasoline/seattle | Download of all areas; series EMM_EPMR_PTE_Y48SE_DPG, SWA and NUS | 2026-12-28 | TODO |
| AAA's Seattle price, $4.32 (changes daily) | AAA: https://gasprices.aaa.com/?state=WA | Seattle-Bellevue-Everett, regular | 2026-12-28 | TODO |
| Share of list price taxed, by age | Washington Department of Licensing: https://dol.wa.gov/vehicles-and-boats/taxes-fuel-tax-and-other-fees/regional-transit-authority-rta-tax | Depreciation schedule | 2026-12-28 | TODO |
| Age of household cars | Puget Sound Regional Council, household travel survey: https://household-travel-survey-psregcncl.hub.arcgis.com/ | Vehicles table, year | 2026-12-28 | TODO |
| Garage prices | Puget Sound Regional Council, parking inventory: https://www.psrc.org/our-work/parking-inventory | Public map service Regional_Parking_Inventory | 2026-12-28 | TODO |
| Parking at work | Puget Sound Regional Council, household travel survey: https://household-travel-survey-psregcncl.hub.arcgis.com/ | Persons table, commute_subsidy_parking | 2026-12-28 | TODO |
| Homes with a garage or carport | Census Bureau, 2023 American Housing Survey: https://www.census.gov/programs-surveys/ahs/data/2023/ahs-2023-public-use-file--puf-/ahs-2023-national-public-use-file--puf-.html | household.csv, GARAGE | 2026-12-28 | TODO |
