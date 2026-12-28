# Data dictionary

## parking_prices.csv

80 rows, one per sampled building.

| Column | Meaning |
| --- | --- |
| parcel | King County parcel number; links to sample.csv |
| building | Name the building rents under, or its address |
| kind_of_housing | market (ordinary apartments) or restricted (hotel, senior living, public or income-limited housing). Only market buildings count in the price figures |
| outcome | price; parking, no price; no parking; or nothing found |
| price_low, price_high | Posted price of a regular space, dollars a month. The two match when the page gives one price. Blank without a price |
| space | What the price buys: garage, surface lot, assigned and so on |
| evidence | building or manager page read; listing page read; or search excerpt only |
| source_url | Page the row comes from. For excerpts, the page the search result pointed to |
| source_says | A few words copied from the page or excerpt. For Greystar buildings, the name and amount in the page's fee calculator data |
| note | Other prices seen, and doubts |
| looked_up | Date |

## summary.csv

One row per neighborhood, then all of Seattle.

| Column | Meaning |
| --- | --- |
| area | Neighborhood group, by ZIP code (listed in sample.py) |
| buildings_drawn | Buildings in the sample |
| ordinary_apartments | Those that are ordinary apartments |
| price_posted, parking_but_no_price, no_parking, nothing_found | Ordinary apartments by outcome |
| lowest, middle, highest | Posted price, dollars a month. A building with a range counts at its middle. The middle is a median, weighted by the homes each building stands for |

## sample.csv and buildings.csv

| Column | Meaning |
| --- | --- |
| parcel | King County parcel number |
| assessor_name | Name in the assessor's file |
| address, zip | Street address and ZIP code |
| area | Neighborhood group |
| homes | Number of apartments |
| year_built | Year built |
| batch | sample.csv only: 1 for the first draw, 2 for the second |
