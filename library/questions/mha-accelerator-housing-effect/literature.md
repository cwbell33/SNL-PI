# Annotated bibliography: inclusionary zoning, development fees and housing supply

For the question [Net housing effect of Seattle's MHA Accelerator fee cut](README.md).

**Status, 2026-12-04; section F2 and entry 23 added 2026-12-07.** Compiled by an AI agent (Claude Code) for cwbell33. Each entry was checked to exist on the linked page, and its summary comes only from that page's abstract or listing. **No one has read the full papers yet.** Numbers are as stated in abstracts. Before any entry supports a claim, a member reads it, corrects the summary, and adds a row with their handle to the Sources table in README.md.

**Evidence type**, per AGENTS.md:

- **Peer-reviewed:** can be the basis for a model.
- **Journal (review status not confirmed):** check before relying on it.
- **Working paper:** not yet peer-reviewed.
- **Theory:** argument, not data.
- **Government or consultant report:** context only; cannot be the basis for a transferred model.

## A. Seattle's MHA directly

### 1. Krimmel and Wang (2023), "Upzoning With Strings Attached: Evidence From Seattle's Affordable Housing Mandate"

- **Citation:** Jacob Krimmel (Federal Reserve Board) and Betty Wang (University of Hong Kong). *Cityscape* 25(2), "Recent Reforms in Zoning" issue. Abstract: https://www.huduser.gov/Portal/node/10431. Full text as read: NYU Furman Center copy in its "Learning from Land Use Reforms" series, https://furmancenter.org/files/publications/Upzoning_with_Strings_Attached_508.pdf. Page numbers below are that copy's; the Cityscape version may differ.
- **Type:** Journal (Cityscape, HUD); review status not confirmed.
- **Data and method:**
  - Data: Seattle GeoData permits (issued and final since 1990) and the City's MHA zone map, as a census-block panel from five years before MHA through April 2022. A block counts as MHA if at least half its area is in an MHA zone; about 11 percent of blocks qualify.
  - Method: difference-in-differences. The preferred estimates compare blocks inside and outside MHA within tracts that straddle an MHA boundary, with April 2019 as the start date.
  - Outcomes: whether a block gets a permit, the number of permits, and net units (pp. 11-14).
- **Findings (full text, read by the agent; member to confirm):**
  - **No overall decline in production** (pp. 5, 13): "We find that there was no overall decline in housing production, but strong strategic substitution of new construction away from MHA zones."
  - **Effect size** (p. 14): after MHA, a block is "differentially 4.8 percent less likely to receive a permit in a given year," against an average annual likelihood of about 2.4 percent. The authors call this "large and economically meaningful."
  - **Low-rise multifamily hit hardest** (pp. 5, 18): fewer units were added in MHA low-rise zones, mostly "3- and 4-story townhouses and duplexes." The event-study plots show "significantly fewer multifamily units permitted" in MHA zones.
  - **Interpretation** (pp. 5, 20): MHA's requirements "act as a tax on some additional development," and their cost "outweighed the benefit of additional units via upzoning, especially in low-rise zones."
  - **Fee versus units** (p. 10): City estimates assumed half of developers would build affordable units on site, but "in the first year that MHA was in full swing, an overwhelming majority of developers (98%) chose the payment option." The paper reports MHA raised about $68 million, and roughly 850 affordable units, in its first full year (2020).
  - **Small density bonus** (p. 10): for the most common rezone (LR3), the height limit rose from 40 to 50 feet, one more floor.
  - **Authors' caveats** (pp. 20-21):
    - Only the first three years are covered, two of them affected by COVID-19.
    - The border design may bias estimates downward, and "we cannot speak to how MHA affected the interior" of MHA neighborhoods.
    - There may be political or institutional benefits outside the analysis.
    - Results depend on Seattle's demand and on room to build outside MHA areas.
  - **Recommendation** (p. 21): "stronger upzonings (larger density bonuses) and lighter, more flexible affordability mandates."
- **For our question:** This is the most important study here, and it cuts both ways.
  - It supports treating MHA as a cost that changes where and what developers build, especially low-rise multifamily.
  - It does **not** find that MHA reduced total housing production in Seattle in 2019-2022. That claim would need other evidence, or would rest on the authors' caveats about COVID and the short window.
  - The 98% payment share suggests fee levels sit below the cost of building units on site. That bears on how a fee cut changes developer choices.
- **Note on numbers:** this PDF encodes digits in a custom font. Each number above was decoded and checked against the paper's own arithmetic (for example, −0.004 × 12 months = 4.8 percent). Confirm them when you read it.
- **Opened by:** TODO

## B. Inclusionary zoning elsewhere

### 2. Schuetz, Meltzer and Been (2011), "Silver Bullet or Trojan Horse? The Effects of Inclusionary Zoning on Local Housing Markets in the United States"

- **Citation:** Jenny Schuetz, Rachel Meltzer, Vicki Been. *Urban Studies* 48(2): 297-329. https://ideas.repec.org/a/sae/urbstu/v48y2011i2p297-329.html
- **Type:** Peer-reviewed.
- **Setting:** Panel data on San Francisco metro and suburban Boston.
- **Findings (abstract):**
  - The affordable housing IZ produced was "modest" and depends mainly on how long the program has existed.
  - In suburban Boston, IZ contributed to higher prices and lower production during periods of regional price growth.
  - In the Bay Area, IZ appears to raise prices in hot markets and lower them in cool ones, with no statistically significant effect on new development.
- **Numbers from the June 2008 working paper** (read by the agent; https://www.minneapolisfed.org/-/media/files/community/2019-housing-event-series/200903_schuetz_meltzer_been_paper.pdf). The published version's numbers may differ.
  - Suburban Boston: IZ in place at least two years "is associated with roughly 10 percent fewer single-family permits per year, significant at the five percent level."
  - Suburban Boston: programs 5-9 years old show about a 2 percent price increase, "roughly $4860" on the 2000 median single-family price of about $243,000.
  - Bay Area output: the median jurisdiction built 85 affordable units over its program's life, "roughly seven units per year." IZ units were about 2-3 percent of total housing production in San Francisco over 25 years.
  - Suburban Boston output: 43 percent of communities with IZ reported no affordable units built as of December 2004.
- **For our question:** The effect depends on the market cycle; Seattle's current slowdown matters when transferring results. The Boston permit result (about 10 percent fewer single-family permits) is one of the few direct production estimates in this list, though for single-family suburbs rather than city multifamily.
- **Opened by:** TODO

### 3. Bento, Lowe, Knaap and Chakraborty (2009), "Housing Market Effects of Inclusionary Zoning"

- **Citation:** Antonio Bento, Scott E. Lowe, Gerrit-Jan Knaap, Arnab Chakraborty. *Cityscape* 11(2), 2009. Abstract: https://experts.boisestate.edu/en/publications/housing-market-effects-of-inclusionary-zoning/
- **Type:** Peer-reviewed (listed as "Article › peer-review" by Boise State).
- **Setting:** California cities with and without IZ, 1988 to 2005.
- **Findings (abstract):**
  - In adopting cities, single-family prices rose and house sizes fell.
  - Single-family starts did not drop significantly, but multifamily starts rose (marginally significant), more so where requirements were stricter.
  - The authors conclude IZ policies "do not come without costs."
- **For our question:** Evidence on how much the strictness of the requirement matters, which is close to the fee-size question.
- **Opened by:** TODO

### 4. Hamilton (2021), "Inclusionary Zoning and Housing Market Outcomes"

- **Citation:** Emily Hamilton (Mercatus Center at George Mason University). *Cityscape* 23(1), "Regulatory Reform and Affordable Housing" issue. https://www.huduser.gov/PORTAL/node/9103
- **Type:** Journal (Cityscape, HUD); review status not confirmed. The author works at a policy think tank.
- **Setting and method:** New dataset on IZ in the Baltimore-Washington region; difference-in-differences on prices and building permits.
- **Findings (abstract):**
  - "Some evidence" that IZ raises market-rate prices, but none that it reduces new supply.
  - Most optional programs, which offer density in exchange for affordable units, produced few affordable units. Alexandria and Falls Church, Virginia, are exceptions, because there the density bonus is valuable.
- **Working-paper version (Mercatus, September 23, 2019):** https://www.mercatus.org/publications/urban-economics/inclusionary-zoning-and-housing-market-outcomes. The Mercatus page says mandatory IZ in the region "has increased prices by about 1 percent for each year that the program has been in place," and finds "no evidence that inclusionary zoning has reduced the number of new building permits." That's the think tank's own summary; the full-text PDF couldn't be read.
- **For our question:** Mandatory and optional programs behave differently. MHA's upzoning was meant to offset its cost, so whether the offset is large enough is central.
- **Opened by:** TODO

### 5. Mukhija and others (2010), "Can Inclusionary Zoning Be an Effective and Efficient Housing Policy? Evidence From Los Angeles and Orange Counties"

- **Citation:** Vinit Mukhija, Lara Regus, Sara Slovin and possibly others; author order to confirm. *Journal of Urban Affairs* 32(2): 229-252, April 2010. https://planning.org/knowledgebase/resource/9162767/
- **Type:** Journal article; review status not confirmed.
- **Findings (listing abstract):**
  - Programs vary but are "not heavily demanding" and include cost offsets.
  - Many mandatory programs produce affordable housing effectively compared with other programs.
  - No statistically significant evidence of reduced housing supply.
- **For our question:** The strongest counterpoint in this list. Its programs were described as light; compare their requirements with MHA's.
- **Opened by:** TODO

### 6. Means and Stringham (2012), "Unintended or Intended Consequences? The Effect of Below-Market Housing Mandates on Housing Markets in California"

- **Citation:** Tom Means (San Jose State University) and Edward P. Stringham. *Journal of Public Finance and Public Choice*, 2012, according to the Mercatus Center listing: https://www.mercatus.org/students/research/journal-articles/unintended-or-intended-consequences
- **Type:** Journal article; review status and volume not confirmed.
- **Method:** Panel of California cities, first-difference model, 1980 to 2000.
- **Findings (listing):** Cities with mandates ended up with "9 percent higher prices and 8 percent fewer homes" (1980-1990) and "20 percent higher prices and 7 percent fewer homes" (1990-2000).
- **For our question:** Large effects. Check the method and controls before using them; they're bigger than most other estimates here.
- **Opened by:** TODO

### 7. Soltas (2024), "The Price of Inclusion: Evidence from Housing Developer Behavior"

- **Citation:** Evan J. Soltas (MIT). *Review of Economics and Statistics* 106(6): 1588-1606. DOI 10.1162/rest_a_01231. https://ideas.repec.org/a/tpr/restat/v106y2024i6p1588-1606.html
- **Type:** Peer-reviewed.
- **Setting:** New York City's tax incentive for including low-income units in market-rate buildings; development microdata 2003-2015; model of developers' trade-off between tax savings and pretax income.
- **Findings (abstract):** A citywide marginal fiscal cost of about $1.6 million per low-income unit. Neighborhood differences, not developer windfalls, explain why that's higher than other programs. Middle-class neighborhoods offer "opportunity bargains."
- **For our question:** A method for putting a cost per affordable unit on an inclusionary program, which is the comparison in part 3 of the scope.
- **Opened by:** TODO

## C. Development fees and construction

### 8. Mayer and Somerville (2000), "Land use regulation and new construction"

- **Citation:** Christopher J. Mayer and C. Tsuriel Somerville. *Regional Science and Urban Economics* 30(6): 639-662. https://ideas.repec.org/a/eee/regeco/v30y2000i6p639-662.html (earlier version: Wharton Zell/Lurie Center Working Paper 331).
- **Type:** Peer-reviewed.
- **Full text read by the agent:** working paper version, March 2000, https://realestate.wharton.upenn.edu/wp-content/uploads/2017/03/331.pdf. Funded in part by the National Association of Home Builders, per the acknowledgments.
- **Data:** quarterly panel of 44 metro areas, 1985-96.
- **Findings (working-paper abstract):**
  - "Metro areas with more extensive regulation have up to 45 percent fewer starts and price elasticities that are more than 20 percent lower than those in less-regulated markets."
  - "Development or impact fees have relatively little impact on new construction, but regulations that lengthen the development process or otherwise constrain new development have larger and more significant effects."
  - In the text: "purely financial regulations, such as development fees, have a much smaller effect on new construction activity than regulations that induce additional delays."
- **Context in the paper:** an NAHB survey found fees and charges in highly regulated places averaged $21,012 in the mid-1990s.
- **For our question:** The strongest evidence that fees matter less than delays, and the opposing side may cite it. Two responses to weigh:
  - Its fees are mostly infrastructure-type charges from the 1980s-90s, not inclusionary fees.
  - It finds regulation overall does cut starts a lot, so permitting speed may matter more than the fee level. That would be a finding to report, not hide.
- **Opened by:** TODO

### 9. Burge and Ihlanfeldt (2006), two papers on impact fees in Florida

- **Citations:**
  - Gregory Burge and Keith Ihlanfeldt, "Impact fees and single-family home construction," *Journal of Urban Economics* 60(2): 284-306. https://ideas.repec.org/a/eee/juecon/v60y2006i2p284-306.html
  - Same authors, "The Effects of Impact Fees on Multifamily Housing Construction," *Journal of Regional Science* 46(1): 5-23. DOI 10.1111/j.0022-4146.2006.00431.x. https://ideas.repec.org/a/bla/jregsc/v46y2006i1p5-23.html
- **Type:** Peer-reviewed.
- **Findings (multifamily abstract):** Fees for services other than water and sewer "expand the stock of multifamily housing construction within inner suburban areas." Water and sewer fees "reduce construction throughout the entire metropolitan area." The single-family paper is confirmed by OpenAlex (DOI 10.1016/j.jue.2006.03.002), but no index carries its abstract, and the author-hosted copy (sites.create.ou.edu) refused connections on 2026-12-04 and 2026-12-05. TODO: read it through a library copy.
- **For our question:** What the fee pays for, and whether developers see a benefit in return, changes the effect. MHA payments fund affordable housing elsewhere, not services to the project, so they may act more like the water and sewer fees here. That's a hypothesis to test, not a finding.
- **Opened by:** TODO

## D. How much construction responds to cost (supply elasticity)

### 10. Saiz (2010), "The Geographic Determinants of Housing Supply"

- **Citation:** Albert Saiz. *Quarterly Journal of Economics* 125(3): 1253-1296. https://ideas.repec.org/a/oup/qjecon/v125y2010i3p1253-1296..html
- **Type:** Peer-reviewed.
- **Findings (abstract):** Uses satellite data on terrain and water to measure developable land. Supply elasticities depend on both physical and regulatory constraints, and land-constrained metros are inelastic.
- **Seattle (full text read by the agent):**
  - Table VI, "Supply elasticities (metro areas with population > 500,000)," lists **Seattle-Bellevue-Everett, WA at 0.88**, ranked 16th least elastic. Tacoma, WA is 1.21.
  - The population-weighted average across metros is 1.75 (2.5 unweighted).
  - In another table, 43.63 percent of land in the Seattle area is unavailable for development because of water and steep slopes.
  - Page numbers: Table VI is on QJE p. 1283; the text on p. 1282 groups Seattle among the most inelastic cities.
- **For our question:** A Seattle-specific metro elasticity of about 0.88, about half the national average. It measures how housing supply responded to prices over decades at the metro level. Baum-Snow and Han's neighborhood figure (0.3 for units) measures something narrower, so cite which one you use and why.
- **Opened by:** TODO

### 11. Baum-Snow and Han (2024), "The Microgeography of Housing Supply"

- **Citation:** Nathaniel Baum-Snow and Lu Han. *Journal of Political Economy* 132(6): 1897-1946. DOI 10.1086/728110. https://ideas.repec.org/a/ucp/jpolec/doi10.1086-728110.html. The published version is paywalled. Method details below come from the free NBER conference draft dated July 2, 2020: https://conference.nber.org/conf_papers/f138769.pdf
- **Type:** Peer-reviewed (published version). The 2020 draft is a working paper.
- **Findings (published abstract):**
  - Neighborhood supply elasticities average about 0.5 for floor space and 0.3 for housing units across U.S. urban neighborhoods.
  - New construction is about half of the unit response.
  - Responses are larger farther from downtown, mostly because more land is undeveloped, flatter and less regulated.
- **Use the published numbers only.** The 2020 draft reports much larger averages (3.0 for floor space, 0.5 for units). The estimates changed between the draft and the journal version.
- **Data and method (2020 draft, read by the agent):**
  - Data: Zillow's assessor and transaction data (ZTRAX), Census and ACS data for 1990, 2000 and 2008-12, commuting data, and satellite land cover for 2001-2011.
  - Scope: census tracts in 306 metro areas.
  - Measure: housing supply responses over roughly 2000-2010 to price changes, identified from labor demand shocks at commuting destinations within an urban economic model.
  - The draft finds more variation in elasticities within metro areas than between them. Initial development density, flat land and zoning all matter.
- **Seattle:** the paper does not report a Seattle figure. The replication package (Harvard Dataverse, doi:10.7910/DVN/LFGAAW, CC0) has no ready-made file of tract elasticities. Rebuilding them would need Zillow data that isn't included.
- **For our question (agent's draft reasoning, owner to review):**
  - This is a *price* elasticity: how much supply responds when the price a builder can get changes. A fee can be treated as a cut in the builder's net price, so the rough effect on units ≈ elasticity × (fee ÷ price per unit).
  - With the published average unit elasticity of 0.3, a fee equal to 5% of a unit's price would cut units by about 1.5% over roughly a decade, other things equal. The 5% is only an illustration, not Seattle's actual fee share.
  - Seattle's real-world central and lowrise areas may differ from the national average in either direction: denser places near downtown are less elastic, while the draft also finds zoning reduces elasticity.
- **Opened by:** TODO

## E. How new supply affects rents

### 12. Asquith, Mast and Reed (2023), "Local Effects of Large New Apartment Buildings in Low-Income Areas"

- **Citation:** Brian J. Asquith, Evan Mast, Davin Reed. *Review of Economics and Statistics* 105(2): 359-375. DOI 10.1162/rest_a_01055. https://ideas.repec.org/a/tpr/restat/v105y2023i2p359-375.html
- **Earlier version:** Upjohn Institute Working Paper 19-316 (December 2019), "Supply Shock Versus Demand Shock: The Local Effects of New Housing in Low-Income Areas." https://research.upjohn.org/up_workingpapers/316/ (PDF is 18.3 MB; not read).
- **Plain-language summary:** Upjohn Institute research highlight, https://www.upjohn.org/research-highlights/new-apartment-buildings-low-income-areas-decrease-nearby-rents
- **Type:** Peer-reviewed.
- **Data and method (working-paper abstract and Upjohn highlight):**
  - New market-rate buildings with 50 or more units in low-income areas, completed in 2015 or 2016.
  - Rents are Zillow listings, plus address histories of the buildings' residents.
  - Comparison 1: rents within about a two-block radius versus a ring just beyond, out to a little over a third of a mile.
  - Comparison 2: areas around buildings that would be completed later (2019).
  - The cities are not named in these sources; TODO confirm in the paper.
- **Findings:**
  - New buildings "decrease rents in nearby units by about 6%" (published abstract), or "5 to 7 percent" across approaches (working-paper abstract).
  - They increase in-migration from low-income areas (below two-thirds of the metro median income, per the highlight).
  - "Results are driven by a large supply effect—we show that new buildings absorb many high-income households—that overwhelms any offsetting endogenous amenity effect."
  - "Contrary to common concerns, new buildings slow local rent increases rather than initiate or accelerate them."
- **For our question:**
  - **What it shows:** strong evidence for the direction of the rent effect. New supply lowers nearby rents, even in low-income areas, which answers the worry that new buildings drive rents up.
  - **What it doesn't give:** a citywide figure. It compares rents a couple of blocks away with rents a few blocks farther out, so it measures the local spillover, not how Seattle-wide rents respond to total housing supply. The citywide rent step in the working model still needs another estimate (TODO).
  - **Relevance to MHA:** Krimmel and Wang find construction moved only "just across MHA lines," so this local rent benefit probably shifted a few blocks rather than disappearing. The rent effect matters most for any homes that are not built at all.
- **Opened by:** TODO

### 13. Mast (2023), "The effect of new market-rate housing construction on the low-income housing market"

- **Citation:** Evan Mast. *Journal of Urban Economics* 133: 103383. DOI 10.1016/j.jue.2021.103383. Working paper: Upjohn Institute WP 19-307. https://research.upjohn.org/up_workingpapers/307/
- **Type:** Peer-reviewed (journal version).
- **Findings (working paper abstract):** Using address histories of about 52,000 residents of new buildings and a simulation, "building 100 new market-rate units leads 45-70 and 17-39 people to move out of below-median and bottom-quintile income tracts, respectively," almost all within five years.
- **For our question:** Shows how lost market-rate construction affects lower-income renters through chains of moves, which speaks to the "who is hurt" argument at the hearing.
- **Opened by:** TODO

## E2. How citywide rents respond to total supply

Added 2026-12-04 to fill the gap noted under Asquith, Mast and Reed. These estimate the citywide step: how much rents across a market move when the amount of housing changes. They disagree a lot, which is itself a finding.

### 15. Mense (2025), "The Impact of New Housing Supply on the Distribution of Rents"

- **Citation:** Andreas Mense (Institute for Employment Research, Nuremberg, and London School of Economics). *Journal of Political Economy Macroeconomics* 3(1), March 2025. DOI 10.1086/733977. Open access, published version: https://researchonline.lse.ac.uk/id/eprint/127192 (CC BY-NC 4.0). Page numbers below are the PDF pages of the LSE copy, which adds a cover page.
- **Type:** Peer-reviewed.
- **Full text read by the agent on 2026-12-07; member to confirm.**
- **Setting and method:**
  - 94 German planning regions, 2011-2018, a period of strong rent growth.
  - Weather shocks delay housing completions, which makes the amount of new supply arriving in a given year close to random (PDF p. 3).
- **Findings:**
  - "A 1% increase in new supply (i) lowers average rents by 0.19%, (ii) effectively reduces rents of lower-quality units, and (iii) disproportionately increases the number of second-hand units available for rent" (abstract).
  - **It's a flow measure.** The main text calls it a "rent price elasticity with respect to the flow of new supply" (PDF p. 17): 1% more homes completed in a year, not 1% more homes in total.
  - **Germany builds slowly.** "The average annual new supply at PR level is 0.48% of the stock" (PDF p. 19). On that basis the paper converts the estimate into a short-run demand price elasticity of −0.025, with a 95% confidence interval of −0.074 to −0.015.
  - **The paper's own model gives larger effects:** −0.44 when the new supply is owner-occupied, and −0.79 when it is rental (PDF p. 3, footnote 2).
  - **The effect reaches the whole market.** It ranges from about −0.13 at the cheap end to −0.28 at the top. Each new home brings about four second-hand rentals onto the market through moving chains, and the effect is "equally strong in high-demand markets" (abstract; PDF p. 3).
- **For our question:** The closest thing found to a citywide, causal, marginal estimate, which is what a temporary fee change is. It is from Germany, so transferring it to Seattle needs care:
  - The estimate is used as a flow elasticity, which matches the paper.
  - Seattle builds 1.2% to 2.0% of its stock a year, 2.5 to 4 times Germany's 0.48%. If rents respond to homes added relative to all homes, rather than to the percentage change in the yearly flow, the same 1% rise in Seattle's flow adds more homes, and the rent effect would be larger.
  - Together with the larger model-based figures, that suggests the estimate's rent range is more likely too low than too high. It's still a short-run estimate.
- **Opened by:** TODO

### 16. Anenberg and Kung (2020), "Can More Housing Supply Solve the Affordability Crisis? Evidence from a Neighborhood Choice Model"

- **Citation:** Elliot Anenberg and Edward Kung. *Regional Science and Urban Economics* 80 (2020). Working paper: Federal Reserve FEDS 2018-035, DOI 10.17016/FEDS.2018.035. https://www.federalreserve.gov/econres/feds/can-more-housing-supply-solve-the-affordability-crisis-evidence-from-a-neighborhood-choice-model.htm
- **Type:** Peer-reviewed (journal version).
- **Method:** A neighborhood choice model estimated on 2014 American Community Survey data; simulates adding housing units to a neighborhood.
- **Findings (abstract):** "The rent elasticity is low, and thus marginal reductions in supply constraints alone are unlikely to meaningfully reduce rent burdens." Rents track neighborhood amenities more than housing supply. TODO: read the full paper for the model's numbers.
- **For our question:** The main counterweight. If it's right, a modest change in construction from a fee cut barely moves rents. The opposing side may cite it.
- **Opened by:** TODO

### 17. Greenaway-McGrevy and So (2024), "Can Zoning Reform Reduce Housing Costs? Evidence from Rents in Auckland"

- **Citation:** Ryan Greenaway-McGrevy and Yun So. University of Auckland Economic Policy Centre Working Paper 016. https://ideas.repec.org/p/cyc/wpaper/016.html. Overview article by Greenaway-McGrevy: "Causes and Consequences of Zoning Reform in Auckland," *Cityscape* 26(2), https://www.huduser.gov/PORTAL/node/11061
- **Type:** Working paper.
- **Setting and method:** Auckland upzoned about three-quarters of its residential land in 2016, followed by a construction boom. A synthetic control builds a "no reform" Auckland, comparing quality-adjusted rents.
- **Findings (abstract):** "Six years on from the reform... rents would be approximately 28% higher under the counterfactual," statistically significant at 5%. Earlier versions report different figures; cite this one.
- **For our question:** Citywide evidence that a large, sustained supply increase lowers rents substantially. It's a much bigger policy than a temporary fee cut, in another country, and not yet peer-reviewed.
- **Opened by:** TODO

## F. Theory

### 14. Ellickson (1981), "The Irony of 'Inclusionary' Zoning"

- **Citation:** Robert C. Ellickson. *Southern California Law Review* 54: 1167 (1981). One catalog lists 1982; confirm.
- **Record:** Yale Law School repository, http://hdl.handle.net/20.500.13051/4193 (record page https://openyls.law.yale.edu/entities/publication/201901c5-a5c4-4999-8850-1f1d7bdc3732).
- **How it was read:** the full text, a scanned copy with a text layer, was read by the agent on 2026-12-05 in the browser from that page. Page numbers come from the law review's running headers in the scan.
- **Type:** Theory (law and economics), with descriptive case studies of California programs (Palo Alto, Irvine, Orange County, the Coastal Commission).
- **Context:** a version also appeared as a chapter in a 1981 book compiled by the Pacific Institute for Public Policy Research, a free-market think tank (acknowledgments note, p. 1167).
- **Argument:**
  - **The opening (p. 1167):** Los Angeles-area single-family prices rose 183% from 1973 to 1980, which the article attributes largely to 1970s state laws and court decisions that let local governments tax new development more heavily and tighten housing controls.
  - **Three policies (Section II, about p. 1183):** an inclusionary program amounts to (a) a tax on new housing construction to fund local social programs, (b) deep subsidies for a small share of eligible, mostly middle-income families, and (c) spending outside the usual budget oversight. The author finds (b) and (c) unwise in all situations. The tax in (a) is "conceivably defensible" in some situations but likely undesirable in the markets where these programs exist.
  - **Filtering (p. 1184):** low- and moderate-income families benefit from new housing at every price level, because new homes set off chains of moves that loosen the market for cheaper, older housing. The author argues officials who design inclusionary programs often ignore this.
  - **Conclusion (Summary, pp. 1214-15):** inclusionary zoning as usually practiced is "likely to aggravate the housing crisis it has ostensibly been designed to help solve." Almost all inclusionary units in the programs studied went to middle-income families.
- **For our question:** the original statement of the "it's a tax on new housing" view that underlies the owner's testimony.
  - Its filtering argument was later measured empirically by Mast (2023, entry 13) and Mense (2025, entry 15).
  - It's theory and 1970s California case studies, not evidence about Seattle's MHA, which is a fee-based program whose money is spent through the Office of Housing's competitive awards rather than outside budget oversight. Cite it for the framework, not for magnitudes.
- **Opened by:** TODO

## F2. Temporary incentives and deadlines

Added 2026-12-07 for caveat 1 in [estimate.md](estimate.md): the Accelerator is temporary, and most of the studies above are about permanent changes. Same rules as above: summaries come from what the agent opened, and no member has read these yet.

### 19. House and Shapiro (2008), "Temporary Investment Tax Incentives: Theory with Evidence from Bonus Depreciation"

- **Citation:** Christopher L. House and Matthew D. Shapiro. *American Economic Review* 98(3): 737-768. DOI 10.1257/aer.98.3.737. Full text as read: the authors' copy of the published version, https://public.websites.umich.edu/~shapiro/papers/aer2008.pdf
- **Type:** Peer-reviewed.
- **The framework (full text, read by the agent; member to confirm):**
  - For long-lived capital and a short-lived subsidy, timing is extremely sensitive to price: the abstract says the intertemporal elasticity "is nearly infinite." Firms that would have invested later invest during the subsidy instead.
  - When the subsidy expires, investment "will simply return to its steady-state value"; the reduction in later investment "is spread out over a long period of time" (p. 742). So no sharp collapse is predicted after the window, just fewer projects for years.
  - It needs few assumptions: a stable supply curve, long-lived investment and a "sufficiently temporary" policy (p. 742).
- **Evidence:** bonus depreciation in 2002-2004. Investment in qualifying long-lived equipment rose sharply. The estimated supply elasticity is "between 6 and 14" (abstract).
- **Authors' caveat that matters here:** the expiration didn't show up clearly in their data. They suggest projects with long time-to-build and lead times, such as buildings and other structures, can't respond quickly (p. 757).
- **For our question:** Buildings last for decades, so the theory predicts the Accelerator mostly moves projects *into* the window rather than adding them. But housing has long lead times, which slows the response, and the authors flag exactly that. It is about business equipment, not housing, so use it for the direction and the mechanism, not the size.
- **Opened by:** TODO

### 20. Mian and Sufi (2012), "The Effects of Fiscal Stimulus: Evidence from the 2009 Cash for Clunkers Program"

- **Citation:** Atif Mian and Amir Sufi. *Quarterly Journal of Economics* 127(3): 1107-1142. https://ideas.repec.org/a/oup/qjecon/v127y2012i3p1107-1142.html
- **Type:** Peer-reviewed.
- **Findings (abstract):** The program brought forward about 370,000 extra car purchases in July and August 2009. There was "strong evidence of reversal": high-exposure areas bought fewer cars in the 10 months after it ended, "which offset most of the initial purchases."
- **For our question:** The clearest evidence that a short, temporary incentive can mostly move purchases in time rather than add them. Cars aren't buildings, so this shows the risk, not its size for housing.
- **Opened by:** TODO

### 21. Berger, Turner and Zwick (2020), "Stimulating Housing Markets"

- **Citation:** David Berger, Nicholas Turner and Eric Zwick. *Journal of Finance* 75(1): 277-321. DOI 10.1111/jofi.12847. https://ideas.repec.org/a/bla/jfinan/v75y2020i1p277-321.html
- **Type:** Peer-reviewed.
- **Findings (abstract):** The temporary First-Time Homebuyer Credit raised home sales by 490,000 (9.8%). The response "did not reverse immediately": demand came "from several years in the future."
- **For our question:** A housing case where a temporary incentive pulled activity forward by years, without a sharp drop right after. It is about buyers, not builders, so it bears on timing patterns only.
- **Opened by:** TODO

### 22. Cunningham (2007), "Growth Controls, Real Options, and Land Development"

- **Citation:** Christopher R. Cunningham. *Review of Economics and Statistics* 89(2): 343-358. https://ideas.repec.org/a/tpr/restat/v89y2007i2p343-358.html
- **Type:** Peer-reviewed. Seattle-area data.
- **Findings (abstract):** Land may be left undeveloped "to preserve its real-option value." After the urban growth boundary around Seattle, development outside it fell 28% to 39%, and price volatility was "no longer a deterrent to development."
- **For our question:** The real-options view of timing, tested on Seattle-area land. Owners delay building while waiting has value. A discount that expires adds a cost to waiting, so it should speed up projects being held back, which fits the Accelerator's foundation deadlines. It doesn't measure fee effects.
- **Opened by:** TODO

## G. Government reports (Seattle and Portland; context only)

### 18. BERK Consulting and Heartland (2025), "Seattle Mandatory Housing Affordability Five Year Evaluation"

- **Citation:** BERK Consulting and Heartland, LLC, for the City of Seattle, March 2025. https://seattle.gov/documents/Departments/OPCD/SeattlePlan/MHA5YearEvaluationBERK2025.pdf
- **Type:** Government or consultant report. Context only; it cannot be the basis for a transferred model. Read in full by the agent from a copy cwbell33 downloaded on 2026-12-04. Page numbers are the report's own.
- **Method:** Developer financial modeling (internal rate of return by housing type and fee area, 2019 versus 2024), permit trends, a comparison with 13 peer cities, and developer interviews. It covers 2017-2024.
- **Findings on market housing:**
  - **Returns fell everywhere** (p. 1): developer returns "declined significantly between 2019 and 2024 for all housing types evaluated and in all MHA fee areas." The causes were the pandemic, construction costs, new building codes, and interest and cap rates. MHA "play[s] a relatively small but important role."
  - **Removing MHA wouldn't fix 2024** (p. 1): "even if MHA requirements were removed entirely, development would still typically be infeasible for all project types as of 2024."
  - **Fees bite when the market recovers** (p. 1): "if market conditions improved somewhat... MHA fees would likely have an impact," and near the go/no-go threshold "the impact of MHA fees can be significant enough to prevent a developer from proceeding."
  - **Peer comparison** (p. 2): multifamily production declined "but not disproportionately more than neighboring or peer jurisdictions." Seattle's rate is "on par with, or higher than, nearly all the 13 peer cities," including cities with and without inclusionary zoning. Many peers' permits also fell in 2022-2023 (p. 49).
  - **Low-rise shift** (pp. 2-3): the LR upzone "offered limited value to townhome developers." Combined with the 2019 ADU reforms, many townhome builders moved to Neighborhood Residential zones, where MHA does not apply.
  - **Land prices** (p. 2): landowners hold out for peak prices, and the upzone itself signals higher land value, so land prices haven't adjusted to support feasible projects.
  - **On raising fees** (p. 5): "strategies focused on increasing the costs associated with the in-lieu fee would result in a decrease in housing development overall."
- **Findings on affordable housing:**
  - **Revenue** (p. 3): over $300 million in payments through 2023. MHA was 21-57% of Office of Housing revenue in 2018-2021, but is budgeted at 7% from 2024 as other sources grow. Projected MHA revenue is about $22 million a year, "about a third of its peak revenue in 2021."
  - **Units** (pp. 3-4): MHA payments contributed to projects with 4,702 income-restricted units through 2023, combined with other funding. On-site "performance" units: 404.
  - **Payment versus on-site** (p. 4): "95% of all commercial, residential, and mixed-use development projects subject to MHA" paid the fee. Nearly all low-rise and high-rise projects paid, while close to a quarter of mid-rise projects built on site.
  - **Location** (p. 4): 52% of MHA-funded affordable units are in High Opportunity Areas, versus 31% of on-site units.
- **Policy options it lists** (pp. 4-6):
  - Recalibrate fees regularly to market conditions.
  - Move the payment deadline later, for example to after building permit, certificate of occupancy, or sale. Early payment "can sometimes double the total predevelopment costs" in High fee areas.
  - Keep compliance options.
  - Pursue other cost and time cuts, such as design review.
- **For our question:**
  - **Agrees with Krimmel and Wang:** MHA acts as a cost, and the low-rise shift happened.
  - **Same conclusion on production:** Seattle's slowdown was not worse than its peers'.
  - **Main point for the debate:** in today's market, fees are not the binding constraint, but they matter "at the margins" as conditions improve. That frames a temporary fee cut as a bet on recovery.
  - **For the analysis:** the City's own consultant warns that higher fees reduce overall development, and suggests alternatives to a fee cut (payment timing) that the analysis could compare.
  - **Fee share differs from Krimmel and Wang:** 95% here covers all project types through 2023, while Krimmel and Wang's 98% covers the first full year.
- **Opened by:** TODO

### 23. Portland Housing Bureau (2018), "18-Month Review of Inclusionary Housing Program"

- **Citation:** Memo to the Housing Director, September 26, 2018. https://efiles.portlandoregon.gov/Record/12325043/File/Document. A one-year memo from the Bureau of Planning and Sustainability, February 9, 2018 (draft), says the same: https://efiles.portlandoregon.gov/record/11663585/file/document
- **Type:** Government report; context only.
- **What it reports (read by the agent; member to confirm):**
  - Before Portland's inclusionary rules took effect on February 1, 2017, "an estimated 19,000 residential total units were vested" between March 5, 2016 and February 1, 2017. The memo calls that "4-5 years' worth" of the multifamily housing the city needs.
  - Eighteen months later, 8,294 units in buildings of 20 or more from that pre-deadline pipeline were still in permitting.
  - The one-year memo found new applications "significantly slower" after the deadline, and also points to higher construction costs, tighter lending and flattening rents.
- **For our question:** A nearby city where a deadline moved a very large volume of filings forward. Vesting didn't mean building: much of the rush was still unbuilt 18 months later. That's the mirror image of the Accelerator, a cost added rather than removed, and the reports can't separate the deadline from the market.
- **Opened by:** TODO

### Still to read

- Seattle Office of Housing, 2025 MHA Annual Report (payments and affordable units by year): https://seattle.gov/documents/Departments/Housing/Reports/MHAReports/2025_MHA_Annual_Report.pdf
- University of Washington evaluation of Seattle's Multifamily Tax Exemption (2024), a related incentive program: https://seattle.gov/documents/Departments/Housing/ProgramsInitiatives/MFTEReauthorization/UW_MFTE_FinalReport_112224.pdf
- Cunningham (2006), "House price uncertainty, timing of development, and vacant land prices: Evidence for real options in Seattle," *Journal of Urban Economics* 59(1): 1-31, DOI 10.1016/j.jue.2005.08.003. Seattle parcel data. The publisher's page asked for a human check (captcha) on 2026-12-07, and no index carried the abstract, so it hasn't been opened. TODO: read it through a library copy.
- New York City's 421-a tax exemption expired in June 2022, after a reported surge in permits. The City Planning department's brief on the first half of 2022 didn't download on 2026-12-07: https://www.nyc.gov/assets/planning/download/pdf/planning-level/housing-economy/permitting-first-half-of-2022-info-brief.pdf
- City of Seattle, Summary of MHA Production Modeling: https://seattle.gov/Documents/Departments/HALA/Policy/Summary%20of%20MHA%20Production%20Modeling.pdf

## H. Weighing who gains

### 24. Hendren and Sprung-Keyser (2020), "A Unified Welfare Analysis of Government Policies"

- **Citation:** Nathaniel Hendren and Ben Sprung-Keyser. *Quarterly Journal of Economics* 135(3): 1209-1318. Working paper: https://www.nber.org/papers/w26144
- **Type:** Peer-reviewed.
- **Read so far:** only a web search's summary of the abstract, on 2026-12-08. The paper's page didn't load. TODO: read it.
- **Findings (from that summary):** a policy's "marginal value of public funds" is what its beneficiaries would pay for it divided by its net cost to government, which puts unlike policies on one scale.
- **For our question:** a recognized way to compare lower rents with affordable homes. Not yet applied.
- **Opened by:** TODO

### 25. HM Treasury (2026), "The Green Book", distributional weighting

- **Citation:** UK government appraisal guidance, updated 28 October 2026: https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026
- **Type:** Government guidance (a convention for appraisal, not a research finding).
- **Read so far:** chapter 7 through an agent's page summary on 2026-12-08, not the full text. TODO: confirm.
- **Content:** the weight for a group is (national median equivalised income / group's median equivalised income) to the power 1.25. Weighted results are shown beside unweighted ones.
- **For our question:** a stated convention for how much more a lower-income household's dollar counts. Choosing to use it is a values choice.
- **Opened by:** TODO

## Toward a working model

Draft by the agent, for the owner to review. No study above gives "the drop in construction for a 1% rise in MHA fees" directly. A defensible estimate would chain established pieces:

1. **Fee as a share of cost.** Express MHA payments as a percent of total development cost for typical Seattle projects. A 1% change in fees is a much smaller percent change in total cost. Inputs: MHA payment schedule (TODO verify in SMC 23.58B/C) and local construction cost data.
2. **Cost to construction.** Apply a supply elasticity (Baum-Snow and Han, 2024; Saiz, 2010) to translate the cost change into a change in units. Cross-check against the Seattle-specific behavior in Krimmel and Wang (2023) and the city's own evaluation.
3. **Construction to rents.** Use a citywide estimate, with the local one as a cross-check.
   - **Central case:** Mense (2025). 1% less new supply in a year raises average rents about 0.19% in the short run.
   - **Low case:** Anenberg and Kung (2020) find rents respond little to supply.
   - **High case:** Auckland (Greenaway-McGrevy and So, 2024) shows a large, sustained supply increase can lower citywide rents a lot.
   - **Local cross-check:** Asquith, Mast and Reed (2023), about 6% lower rents within a couple of blocks of a new building.
   - **Unit caution:** step 2 gives a change in the housing *stock* over about a decade (Baum-Snow and Han), while Mense measures changes in the yearly *flow* of new homes. Convert one to the other explicitly before multiplying. Report a range across these sources, not a single number.
4. **Rents to total rent paid.** Multiply the rent change by the number of renter households (Census American Community Survey) to get the aggregate rent effect.
5. **Compare with MHA revenue.** Set those against the MHA payments and affordable units given up (Office of Housing annual reports), and the cost per affordable unit (Soltas, 2024 method).

**Counterarguments the analysis must address:**

- Mayer and Somerville (2000): fees matter less than delays.
- Mukhija and others (2010) and Hamilton (2021): no measurable supply effect.
- Burge and Ihlanfeldt (2006): some fees can even raise construction.
