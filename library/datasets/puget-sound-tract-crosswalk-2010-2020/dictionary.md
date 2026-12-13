# Data dictionary: 2010 and 2020 tract overlaps

From the US Census Bureau's 2020 Census Tract to 2010 Census Tract Relationship File. Each row of the national file is a piece of land that lies in one 2020 tract and one 2010 tract.

## tract_relationships.csv

One row per overlap where either tract is in King, Pierce or Snohomish counties (1,403 rows).

| Column | Meaning | Units |
| --- | --- | --- |
| tract_2020 | 11-digit GEOID of the 2020 tract | GEOID |
| tract_2010 | 11-digit GEOID of the 2010 tract | GEOID |
| land_area_2020_sqm | Land area of the 2020 tract | square metres |
| land_area_2010_sqm | Land area of the 2010 tract | square metres |
| land_overlap_sqm | Land area in both tracts | square metres |

Water is left out (the file has water areas too). Land area is not population: a tract that was split can have most of its people in one part.

## tract_groups.csv

One row per tract and vintage (738 groups in all). A group is a connected set of tracts: a 2010 tract and a 2020 tract are in the same group if their overlap is at least 5% of the land area of either of them, and groups chain through shared tracts.

| Column | Meaning |
| --- | --- |
| vintage | 2010 or 2020: which boundaries the tract ID belongs to (the same ID can be a different area in each) |
| tract | 11-digit GEOID |
| group | Group id (G0001 and up), the same for every tract in the group |
| tracts_in_group | Number of tracts (of both vintages) in the group |

**The 5% threshold is our choice.** At 0.1% the three counties would form 486 groups with one of 35 tracts; at 5%, 703 groups with the largest holding 10 tracts; at 25%, 718 groups with the largest at 4. A higher threshold keeps finer tracts but leaves slivers where a boundary moved, and some of a tract's workers then belong to a neighbouring group.

## Quirks

- Releases that use 2010 tracts (CTPP 2006-2010 and 2012-2016) have 718 tracts; the 2017-2021 release uses 2020 tracts (860 with flows). All of them map to a group, and 703 groups are present in both, so flows between groups can be compared across the two.
- A boundary change that moves a block between tracts is below the 5% threshold in most cases and is ignored, so a group's flows can differ slightly between vintages from the boundary alone.
