---
title: Seattle MHA payment rates by zone and fee area, codified 2023 and 2026 (SDCI)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: city
license: Public law or public record (MHA payment amounts set under Seattle Municipal Code chapters 23.58B and 23.58C, adjusted annually under SMC 23.58B.040 and 23.58C.040, as published by SDCI; cited facts)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-05
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Every Mandatory Housing Affordability payment rate the City publishes, for residential (MHA-R) and commercial (MHA-C) development, by zone or by fee area and suffix tier. Each rate appears both as codified in 2023 and as adjusted for 2026. For example, in 2026 a residential project in a Medium fee area with an (M) suffix pays $20.41 per square foot.

To refresh it, run `python library/datasets/seattle-mha-residential-fee-rates/fetch.py` from the repository folder, ideally after each March 1 inflation adjustment. It reads the City's web page directly, so it will stop with a message if the page layout changes.

Despite the folder name, the file covers both residential and commercial rates.

**Checked against the code itself.** `smc_payment_amounts.csv` holds the residential amounts as written in the Seattle Municipal Code (SMC 23.58C.040, Tables A and B), copied on 2026-12-07 from Municode's version dated Nov 30, 2026. Run `python library/datasets/seattle-mha-residential-fee-rates/check_smc.py` to re-check the copy and compare it with SDCI's page. On 2026-12-07:
- **Most amounts match,** including 8 of the 9 fee-area rates the MHA estimate uses.
- **Medium area, (M) suffix:** the code says $17.25 a square foot, while SDCI's page says $17.51 and its 2026 rate ($20.41) is built from $17.51. The City's 2025 evaluation also uses $17.51. TODO: ask SDCI which amount governs.
- **Six downtown and South Lake Union zones differ too:** DMC 145, DMR/C 145/75, DMR/C 280/125, DMR/R 145/65, DMR/R 280/65 and SM-NG 145. For SM-NG 145, SDCI's 2026 rate follows the code, so its "Codified in 2023" figure ($16.24) looks mistyped. For the other five, SDCI's 2026 rates follow its own figures. The code was last amended by ordinances in 2025, which may explain the gap; not yet checked.

Used by: [Net housing effect of Seattle's MHA Accelerator fee cut](../../questions/mha-accelerator-housing-effect/README.md) (2026 rates in estimate.md, Step 1).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| MHA-R payment amounts as written in the code (Tables A and B), in smc_payment_amounts.csv | Seattle Municipal Code 23.58C.040, as published by Municode (version dated Nov 30, 2026; codified through Ordinance 127500): https://library.municode.com/wa/seattle/codes/municipal_code?nodeId=TIT23LAUSCO_SUBTITLE_IIILAUSRE_CH23.58CMAHOAFREDE | Section 23.58C.040, Table A and Table B | 2026-12-07 | TODO |
| MHA-R and MHA-C payment rates, codified 2023 and in effect from 2026-03-01 | Seattle Department of Construction and Inspections, "Mandatory Housing Affordability (MHA) Program": https://www.seattle.gov/sdci/codes/codes-we-enforce-(a-z)/mandatory-housing-affordability-(mha)-program | The four rate tables on the page | 2026-12-05 | TODO |
