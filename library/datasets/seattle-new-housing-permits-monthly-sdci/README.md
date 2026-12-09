---
title: Seattle new-housing building permits by month, applied and issued, 2012 onward (SDCI)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: city
license: Public domain (City of Seattle open data, marked Public Domain on data.seattle.gov)
# retrieved: YYYY-MM-DD
retrieved: 2026-12-07
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

How many building permits for new housing Seattle accepts and issues each month, and how many homes they add, from January 2012 on, in three project sizes. A second file is a snapshot of applications still waiting for a permit, by status. Both are totals from the City's open permit data; no individual permit or address is stored.

**Why it exists:** a baseline for measuring the MHA Accelerator's timing effect. The research in the [MHA question](../../questions/mha-accelerator-housing-effect/estimate.md) (Step 6) predicts a rush of complete applications before January 1, 2028, then fewer. This series is where that would show up.

**What the baseline looks like (applications by the month accepted as complete):**
- Applications for new housing added about 8,800 to 19,600 homes a year in 2012-2022. That fell to 7,944 in 2023, 6,538 in 2024 and 4,205 in 2025, and 2,330 in the first 11 months of 2026.
- **Large projects (20 or more homes on one permit)** fell the most: 24 permits with 2,325 homes in 2025, and 8 permits with 903 homes in January-November 2026.
- **Two years stand out:** 2016 (15,850 homes) and 2020 (19,636). The reasons aren't established here; this is an open question, not a finding.
- **Still waiting on 2026-12-07:** applications filed since 2015 for 20,853 homes had no permit yet and weren't withdrawn or canceled. That includes 1,583 homes in applications "Ready for Issuance." This is all new housing, not only projects that owe MHA, so it isn't the same as the fiscal note's vested cohort.

**How often waiting applications got a permit** (`pipeline_outcomes.csv`, from `outcomes.py`): of homes in applications waiting on December 1, the share with a permit 24 months later was 75% to 82% for 2016-2018, and 20% to 27% for 2022-2024 (16% to 24% for permits with 20 or more homes). It covers all new housing, not only projects that owe MHA, and includes some applications already abandoned.

**Past rates applied to today** (`pipeline_current.csv`, from `project.py`): on 2026-12-08, open applications held 20,747 homes, 13,504 of them waiting three years or more. Applying the rates of the December 2022, 2023 and 2024 groups by size and age gives about 3,100 to 7,400 homes (15% to 36%) with a permit within two years. This is a projection from past rates, not a count, and it covers all new housing, not only projects that owe MHA.

**To refresh it,** run `python library/datasets/seattle-new-housing-permits-monthly-sdci/fetch.py` from the repository folder. It needs no key. Rerun it monthly to extend the series, and save each run so the pipeline snapshots build up over time.

**Limits** (details in dictionary.md):
- It can't tell which permits owe MHA.
- A project can have several permits.
- Its yearly totals run higher than the Census series (`seattle-housing-permits-bps`). Use this one for timing.

Used by: [Net housing effect of Seattle's MHA Accelerator fee cut](../../questions/mha-accelerator-housing-effect/README.md) (estimate.md, Step 6).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Monthly new-housing permits and homes added, by application and issue month, and the pipeline of unissued applications by status | City of Seattle open data, "Building Permits," Seattle Department of Construction and Inspections: https://data.seattle.gov/d/76t5-zqzr (API: https://data.seattle.gov/resource/76t5-zqzr.json) | Fields permittypemapped, permittypedesc, housingunitsadded, applieddate, issueddate, statuscurrent | 2026-12-07 | TODO |
| The dataset is public domain, and applieddate is "the date SDCI accepted the application as a complete submittal" | Same dataset's metadata: https://data.seattle.gov/api/views/76t5-zqzr.json | License; column description for applieddate | 2026-12-07 | TODO |
| Share of waiting new-housing applications issued within 24 months, by year, stage, size and age | Same dataset | Fields applieddate, readytoissuedate, issueddate, expiresdate, housingunitsadded | 2026-12-08 | TODO |
| New-housing applications waiting on 2026-12-08, by stage, size, age and status | Same dataset | Fields applieddate, readytoissuedate, expiresdate, statuscurrent, housingunitsadded; issueddate empty | 2026-12-08 | TODO |
