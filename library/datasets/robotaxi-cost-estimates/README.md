---
title: "Published estimates of what a driverless taxi costs per mile, today and later, with their assumptions"
type: dataset
status: internal
owner: cwbell33
human_cleaned_by: TODO
priority: technology
# topic (optional, for browsing): housing | transportation | public-safety | technology | economy | government | other
topic: transportation
# level (optional): city | county | regional | state | federal
level: federal
license: "TODO: a maintainer should confirm. Numbers typed in from public pages, with a few quoted words per row; each page keeps its own terms."
# retrieved: YYYY-MM-DD
retrieved: 2026-12-28
data_dictionary: dictionary.md
cleaning_script: check.py
---

## Summary

What banks, consultants and researchers say a driverless taxi costs per mile, now and in future, and the assumptions behind those numbers. An assistant typed these in from public pages on December 28, 2026.

- [estimates.csv](estimates.csv): 20 estimates per mile, with who made each one, for what year, and what it covers.
- [assumptions.csv](assumptions.csv): 22 inputs behind them, such as rides per day and car price, now and later.
- [improvement.csv](improvement.csv): 25 facts about how costs change as fleets grow: learning rates for other cars, Waymo's insurance claims, and its rides and vehicles over time.
- [comparisons.csv](comparisons.csv): 10 prices and costs to compare against, including Waymo's one published rate and the least a rideshare driver can be paid in Seattle.

Column meanings are in [dictionary.md](dictionary.md). What riders were actually charged is in a [separate dataset](../robotaxi-companies-and-city-rollouts/README.md).

**Limits:**
- **The estimates do not measure the same thing.** Some are costs and some are prices. Some count every mile and some only miles with a rider. Most don't say which. Don't average them.
- **None comes from a robotaxi company's accounts.** We found no published cost per mile from any operator.
- **Morgan Stanley, McKinsey and Boston Consulting Group are secondhand.** We read them on other pages. The detailed Morgan Stanley figures come from a summary on a cryptocurrency exchange's site.
- **The academic studies are from 2018 to 2021,** before most driverless service existed.
- **Not adjusted for inflation.**
- **Left out:** PwC's estimate, because its site refused our download, and figures we found only in search results or on blogs.

**Check:** `check.py` looks for each row's quoted words on its source page. On 2026-12-28 it found 74 of 77. The other three are on two pages that turned the script away (TechCrunch and PubMed Central); an assistant saw the words there the same day. This shows the words are there, not that we read them correctly.

Used by: [what driverless taxi rides cost now and could cost later](../../analysis/driverless-taxi-cost-outlook/README.md), the [cost calculator](../../visualizations/driverless-taxi-cost-calculator/README.md), the [cost forecast](../../analysis/driverless-taxi-cost-forecast/README.md), and [riding in robotaxis or buying self-driving cars](../../analysis/driverless-fleet-vs-ownership/README.md).

## Sources

<!-- One row per factual claim. Retrieved is YYYY-MM-DD. 'Opened by' is the handle of the person who actually read it. -->

| Claim | Source (URL or citation) | Page, table or field | Retrieved | Opened by |
| --- | --- | --- | --- | --- |
| Goldman Sachs, 2024: driving costs and all-in costs for 2024, 2030 and 2040 | Goldman Sachs, August 19, 2024: https://www.goldmansachs.com/insights/articles/partially-autonomous-cars-forecast-to-comprise-10-percent-of-new-vehicle-sales-by-2030 | Paragraph on ridesharing companies | 2026-12-28 | TODO |
| Goldman Sachs, 2026: cost by 2035, wear per mile, cars per remote worker, margins | Goldman Sachs, April 30, 2026: https://www.goldmansachs.com/insights/articles/robotaxis-to-become-a-400-billion-dollar-market-in-2035 | Paragraphs on margins and costs | 2026-12-28 | TODO |
| Morgan Stanley: $1.36 for Waymo and $0.74 for Tesla, and what they include | Sherwood News, April 20, 2026 (secondary): https://sherwood.news/tech/robotaxis-are-the-new-millennial-lifestyle-subsidy/ | Article text | 2026-12-28 | TODO |
| Morgan Stanley: Waymo from $1.43 to $0.99 by 2028 | Sherwood News, December 9, 2025 (secondary): https://sherwood.news/tech/where-morgan-stanley-thinks-autonomous-taxis-will-be-in-2032/ | Article text | 2026-12-28 | TODO |
| Morgan Stanley: rides, fares and costs per car, 2025 and 2035 | KuCoin, December 24, 2026 (secondary): https://www.kucoin.com/news/flash/morgan-stanley-2027-robotics-yearbook-vol-3-autonomous-driving-profitability-bci-clinical-trials-and-big-tech-s-physical-ai-push | Section on profit margins | 2026-12-28 | TODO |
| McKinsey: $8.20 to $1.30 | Autonomous Vehicle Industry Association, Robotaxi Report (secondary; an industry lobby): https://cdn.prod.website-files.com/67ee365c25e6530594bd40c2/6930ab29af2f0cc7461e061b_Robotaxi%20Report.pdf | Page 16 | 2026-12-28 | TODO |
| Boston Consulting Group: $8 to $16, then $1.29 | Vugo (secondary; sells in-car advertising): https://www.govugo.com/research/free-transportation/ | Table of costs per mile | 2026-12-28 | TODO |
| ARK Invest: $0.25 and $2.80 | ARK Invest, April 15, 2026 (may hold shares in the companies): https://arkinvestmentmanagement.substack.com/p/robotaxis-are-coming-for-your-commute | Article text | 2026-12-28 | TODO |
| Nunes and Hernandez: $1.58 to $6.01, oversight cost | The Drive, May 6, 2019 (secondary): https://www.thedrive.com/tech/27854/mit-paper-tackles-the-challenging-economics-of-autonomous-taxis | Article text | 2026-12-28 | TODO |
| Nunes and others: $1.42 to $2.24, capacity, profit | Environmental Research Letters 16 (2021) 094036: https://clje.law.harvard.edu/app/uploads/2021/08/Nunes_2021_Environ._Res._Lett._16_094036.pdf | Sections 1 and 3.1, table 1 | 2026-12-28 | TODO |
| Becker and others: San Francisco taxi cost, idle time, cleaning, charging, repairs, battery, parking, overhead | Transportation Research Part A 138 (2020), authors' copy: https://www.caee.utexas.edu/prof/kockelman/public_html/TRB20SAVcostcomparisonsHenrikBeckeretal.pdf | Table B.11, San Francisco, automated electric individual taxi; Appendix A, tables A.4 to A.6, A.8 and A.10 | 2026-12-28 | TODO |
| Bauer and others: $0.29 to $0.61 | Lawrence Berkeley National Laboratory: https://eta-publications.lbl.gov/publications/cost-energy-and-environmental-impact | Abstract | 2026-12-28 | TODO |
| Compostella and others: cars last 400,000 miles | UC Davis, Transport Policy 85 (2020): https://itspubs.ucdavis.edu/publication_detail.php?id=3327 | Abstract only | 2026-12-28 | TODO |
| Waymo's Las Vegas rate | Waymo Help: https://support.google.com/waymo/answer/9059184?hl=en | "Trip pricing" | 2026-12-28 | TODO |
| Cost of owning a new car, 2026 | AAA: https://mwg.aaa.com/news/press-release/september-15-2026 | First paragraph. The page we read gives the yearly cost only | 2026-12-28 | TODO |
| AAA assumes 15,000 miles a year | Vugo (secondary): https://www.govugo.com/research/free-transportation/ | First table | 2026-12-28 | TODO |
| Least a rideshare driver can be paid, 2027 | Washington State Department of Labor and Industries: https://lni.wa.gov/workers-rights/industry-specific-requirements/transportation-network-company-drivers-rights/getting-paid | "2027 Rates" | 2026-12-28 | TODO |
| Electric cars got 23% cheaper per doubling of output | Weiss and others, Journal of Cleaner Production 212 (2019): https://pmc.ncbi.nlm.nih.gov/articles/PMC6358050/ | Abstract and figure 2 | 2026-12-28 | TODO |
| Hybrids got 7% cheaper per doubling | Weiss and others, Energy Policy 48 (2012): https://ideas.repec.org/a/eee/enepol/v48y2012icp374-393.html | Abstract only | 2026-12-28 | TODO |
| Waymo's insurance claims in two periods | Swiss Re, How safe is the Waymo Driver today? (2026; done with Waymo): https://www.swissre.com/dam/jcr:4383f392-74c4-4aea-930e-2b452fb5ccfd/Waymo%20Driver_Brochure.pdf | Pages 25 and 26, figure 6 | 2026-12-28 | TODO |
| Simulated empty share and trips per car when trips double | Fagnant and Kockelman, Transportation Research Part C 40 (2014), authors' copy: https://caee.utexas.edu/prof/kockelman/public_html/trb14savenergy_emissions.pdf | Table 4, scenarios S0 and ST1 | 2026-12-28 | TODO |
| Waymo's vehicles, rides and miles, May 2025, February 2026 and December 2026 | Waymo: https://waymo.com/blog/2025/05/scaling-our-fleet-through-us-manufacturing/ ; https://waymo.com/blog/2026/02/waymo-raises-usd16-billion-investment-round/ ; https://waymo.com/blog/2026/12/2026-year-in-review/ | Article text | 2026-12-28 | TODO |
| 3,067 Waymo vehicles in December 2025; 500,000 rides a week in March 2026 | TechCrunch, March 27, 2026: https://techcrunch.com/2026/03/27/waymo-skyrocketing-ridership-in-one-chart/ | Article text | 2026-12-28 | TODO |
| 3,791 Waymo vehicles recalled | Electrek, May 12, 2026: https://electrek.co/2026/05/12/waymo-recalls-3791-robotaxis-flooded-road-ota-software-fix/ | "Fleet size revealed" | 2026-12-28 | TODO |
| Boston Consulting Group: 350,000 US robotaxis in 2035 | American Planning Association, Planning, July 2026 (secondary): https://www.planning.org/planning/2026/jul/as-robotaxis-arrive-cities-face-a-new-transportation-challenge/ | Article text | 2026-12-28 | TODO |
| Boston Consulting Group: 700,000 to 3 million worldwide | Messe Frankfurt (secondary): https://automotive.messefrankfurt.com/global/en/facts-figures/the-evolution-of-the-robotaxi.html | Article text | 2026-12-28 | TODO |
| Waymo's Ojai costs about $38,000 before driving hardware | The Next Web (secondary): https://thenextweb.com/news/waymo-ojai-robotaxi-geely-sixth-generation-fleet-cost | Paragraph on cost | 2026-12-28 | TODO |
