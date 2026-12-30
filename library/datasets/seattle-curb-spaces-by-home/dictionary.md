# Data dictionary

A site is one lot, or a group of townhouse lots that touch. Kinds of home come from the county's land use code and number of homes: 2 and 6 with one home are houses, and with more are houses with a second home; 29 is townhouses; 3, 4, 5 and condo lots with 2 to 4 homes are duplexes, triplexes and fourplexes; 11, 16 and 20 with 5 or more homes are larger buildings.

## by_home.csv

| Column | Meaning |
| --- | --- |
| home | Kind of home |
| sites, homes, homes_per_site | How many, citywide |
| curb_feet_per_home | Feet of block front the lots cover, before anything is taken off |
| spaces_per_site, spaces_per_home | Legal curb spaces by Tip 135 |
| middle_site_spaces_per_home | The middle site's spaces per home |
| spaces_per_home_if_people_park_closer | The same, taking off only driveways, alleys and 20 feet from each corner curb |
| share_of_sites_with_a_street_driveway | Share with a mapped driveway onto a street |

## by_lot.csv

Share of sites whose spaces per home round to 0, 1, 2, or 3 or more.

## driveways.csv

Sites and spaces per home by position: `lot` is whether the site faces one street, with or without a street driveway, faces two or more fronts, or faces none.

## by_area.csv

Spaces per home by Seattle council district (1 to 7).

## photo_check.csv

| Column | Meaning |
| --- | --- |
| front | Number in the draw |
| drawn_from | The group it was drawn from: 14 from any home with fewer than five on a lot, 7 with townhouses, 7 with multiplexes |
| street, side, feet | Block front and its length. All allow parking |
| map_openings, map_spaces | Driveways plus alleys, and spaces, from measure.py |
| photo_openings, photo_spaces | The same from the photo, using the script's corner clearances. Blank if unclear |
| photo_opening_feet | Where each opening starts and ends, in feet from the start of the front |
