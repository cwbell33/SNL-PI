---
title: Home sales with building details and locations, King County, 1999 to 2026 (King County Assessor and GIS)
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: housing
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: housing
# level (optional): city | county | regional | state | federal
level: county
license: "Public records. The Assessor's download requires agreeing not to use lists of individuals for commercial purposes (RCW 42.56.070(9)); the sales file names buyers and sellers, so nothing from it is committed. King County GIS address points: copying and redistribution allowed, not sale (King County GIS terms). Only cleaning counts are committed."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-20
data_dictionary: dictionary.md
cleaning_script: fetch.py
---

## Summary

Ordinary sales of houses and townhouses in King County from 1999 to 2026: 572,513 sales, each with the house's size, age,
bedrooms, bathrooms, grade and condition from the Assessor's records, and the parcel's location from King County's address
points. Built for the [study of home prices near Link stations](../../analysis/link-station-home-prices/README.md).

To get it, first read the Assessor's disclaimer on its [data download page](https://info.kingcounty.gov/assessor/DataDownload/default.aspx).
If you agree not to use lists of individuals from these records for commercial purposes, run
`python library/datasets/king-county-assessor-home-sales/fetch.py --accept-rcw-disclaimer` from the repository folder. It
downloads about 770 MB into `raw/` (not committed) and writes `raw/home_sales.csv`, dropping buyer and seller names as it reads.
The counts left after each filter are in [cleaning_steps.csv](cleaning_steps.csv).

**Limits:**
- Houses and townhouses only. Condominiums need the Assessor's condominium files, which are not downloaded.
- Building details are the Assessor's current record, not at the time of sale.
- "Ordinary" is decided by the Assessor's codes: a warranty deed, no special sale reason, and no sale warning. Some unusual
  sales will remain and some ordinary ones will be dropped.
- King County only. Snohomish and Pierce counties have their own assessors.

The same download also holds the Assessor's yearly appraised land and building values for every parcel (Value History:
the main file reaches back to the 1970s and forward to tax year 2028, and separate yearly files cover 1997 to 2012), lot size, present use and zoning (Parcel), and condominium and apartment complexes with their units
and year built. These are read directly from the zip files by the analysis; none of them names people.

Used by: [link-station-home-prices](../../analysis/link-station-home-prices/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Sales: date, price, property type, principal use, deed type, sale reason, property class and warnings | King County Department of Assessments, Real Property Sales extract (EXTR_RPSale.csv, extracted 2026-12-18), https://aqua.kingcounty.gov/extranet/assessor/Real%20Property%20Sales.zip | DocumentDate, SalePrice, PrincipalUse, PropertyClass, SaleReason, SaleInstrument, SaleWarning | 2026-12-20 | TODO |
| House size, age, bedrooms, bathrooms, grade and condition | King County Department of Assessments, Residential Building extract (EXTR_ResBldg.csv, extracted 2026-12-18), https://aqua.kingcounty.gov/extranet/assessor/Residential%20Building.zip | SqFtTotLiving, YrBuilt, YrRenovated, Bedrooms, Bath*Count, BldgGrade, Condition | 2026-12-20 | TODO |
| Appraised land and building value by parcel and tax year | King County Department of Assessments, Value History extract (EXTR_ValueHistory_V.csv and yearly files 1997 to 2012), https://aqua.kingcounty.gov/extranet/assessor/Value%20History.zip | ApprLandVal, ApprImpsVal, TaxYr, ChangeDate | 2026-12-20 | TODO |
| Present use and lot size | King County Department of Assessments, Parcel extract (EXTR_Parcel.csv), https://aqua.kingcounty.gov/extranet/assessor/Parcel.zip | PresentUse, SqFtLot | 2026-12-20 | TODO |
| Condominium and apartment complexes: units and year built | King County Department of Assessments, Condo Complex and Units, Apartment Complex extracts, https://aqua.kingcounty.gov/extranet/assessor/Condo%20Complex%20and%20Units.zip, https://aqua.kingcounty.gov/extranet/assessor/Apartment%20Complex.zip | NbrUnits, YrBuilt | 2026-12-20 | TODO |
| Meaning of the codes | King County Department of Assessments, Lookup extract (EXTR_LookUp.csv), https://aqua.kingcounty.gov/extranet/assessor/Lookup.zip | LUType 2, 4, 5, 6, 7, 82, 83 | 2026-12-20 | TODO |
| Disclaimer: lists of individuals not to be used for commercial purposes | King County Department of Assessments, Assessments Data Download, https://info.kingcounty.gov/assessor/DataDownload/default.aspx | page text | 2026-12-20 | TODO |
| Parcel locations | King County GIS, Addresses in King County (ADDRESS_POINT_642, updated 2026-12-14), https://services.arcgis.com/Ej0PsM5Aw677QF1W/arcgis/rest/services/ADDRESS_POINT_642/FeatureServer/0 | PIN, LAT, LON where PRIM_ADDR = 1 | 2026-12-20 | TODO |
| King County GIS data may be copied and redistributed but not sold | King County GIS Center, Terms of use and copyright, https://kingcounty.gov/en/dept/kcit/data-information-services/gis-center/about/terms-conditions-copyrights | Copyright | 2026-12-20 | TODO |
