# Data dictionary

## homes_and_cars.csv

| Column | Meaning |
| --- | --- |
| home | Type of building (ACS field BLD). House means a detached house; Other means boats, RVs and mobile homes |
| cars | Vehicles kept at home (ACS field VEH) |
| homes_in_survey | Households in the sample |
| homes | Estimated Seattle households, weighted |
| homes_plus_or_minus | 95% margin, from the survey's 80 replicate weights |
| share_of_homes_with_these_cars | Share of all Seattle households owning that many cars |
| share_plus_or_minus | 95% margin on that share, as a share |

## cars_per_home.csv

Cars and cars per household by type of building, weighted, with a 95% margin (`plus_or_minus`). The survey stops counting at 6 vehicles.

## garages.csv

| Column | Meaning |
| --- | --- |
| home | House (present use 2, single family) or Townhouse (present use 29), by the parcel. Homes with one living unit only |
| garage | Garage on record, each home counted once |
| buildings | Homes |
| share | Share of that type of home |
| middle_square_feet | Middle size of detached garages; blank for others |
