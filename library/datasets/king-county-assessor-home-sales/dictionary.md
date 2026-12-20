# Data dictionary: King County home sales

Everything is written by fetch.py into `raw/` and not committed, except cleaning_steps.csv.

## raw/home_sales.csv

One row per ordinary sale of a house or townhouse in King County, 1999 onward. Buyer and seller names are never read into it.

| Column | Meaning | Units |
| --- | --- | --- |
| pin | Parcel number: the Assessor's Major (6 digits) and Minor (4 digits) | text, 10 digits |
| sale_date | Document date of the sale | YYYY-MM-DD |
| price | Sale price | dollars, nominal |
| sqft_living | Total living area (SqFtTotLiving) | square feet |
| year_built, year_renovated | Year built; year renovated (0 if never) | year |
| bedrooms | Bedrooms | count |
| baths | Full baths + 0.75 x three-quarter baths + 0.5 x half baths | count |
| grade | Assessor's building grade, 1 (cabin) to 13 (mansion); see EXTR_LookUp.csv, type 82 | code |
| condition | Assessor's condition, 1 (poor) to 5 (very good); type 83 | code |
| stories | Stories | count |
| living_units | Living units in the building | count |
| lat, lon | Mean of the parcel's primary address points (King County GIS) | WGS84 degrees |

**Which sales are kept** (codes from EXTR_LookUp.csv; counts at each step in cleaning_steps.csv):
- documented in 1999 or later;
- principal use residential (type 2, code 6) and property class "Res-Improved property" (type 4, code 8): houses and
  townhouses with a building. Condominiums (code 2) are left out, as these files hold no condominium unit details;
- sale reason "None" (type 5, code 1), a warranty or statutory warranty deed (type 6, codes 2 and 3), and no sale warning
  (such as a related-party, forced, partial-interest or tear-down sale);
- a price of at least $50,000;
- one parcel in the sale (excise tax number), one residential building on the parcel, and a location for the parcel.

**Quirks:**
- Building details are the Assessor's current record, not as at the sale. A house enlarged since it sold shows its new size.
- A parcel with several primary address points is placed at their mean.
- Prices are nominal; any adjustment for inflation is left to the analysis.

## raw/parcel_points.csv

One row per parcel with a primary address point: pin, lat, lon, and how many address points were averaged.

## raw/*.zip and *.doc

The Assessor's Real Property Sales (EXTR_RPSale.csv), Residential Building (EXTR_ResBldg.csv) and Lookup (EXTR_LookUp.csv)
files as downloaded, with the Assessor's own descriptions (.doc). The sales file includes buyer and seller names: it must not
be committed or shared.

## cleaning_steps.csv

Sales left after each filter.
