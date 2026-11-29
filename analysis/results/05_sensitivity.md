# Sensitivity of the 2021 ranking

Published ranking: equal weights across the 8 dimensions, percentile ranks, at least 4 dimensions with data (213 countries).

**Summary.** Every alternative keeps a rank correlation of at least 0.92 with the published ranking (lowest: min-max scaling instead of percentile ranks). Under 1,000 random weightings, 100% of the top 10 stay inside the top 20 in at least 90% of draws when weights stay near equal; letting any weighting happen widens the intervals a lot (median width 63 places vs 31).

## Alternative choices

| Change | Rank correlation with published | Top 20 kept | Median rank shift | Largest shift |
| --- | --- | --- | --- | --- |
| PCA weights instead of equal | 0.987 | 19/20 | 4 | 29 (PRT) |
| Min-max scaling instead of percentile ranks | 0.919 | 13/20 | 15 | 72 (SVK) |
| Without the economic dimension | 0.988 | 18/20 | 6 | 44 (YEM) |
| Without the financial dimension | 0.989 | 19/20 | 5 | 44 (KIR) |
| Without the infrastructure dimension | 0.992 | 17/20 | 4 | 38 (COL) |
| Without the technology dimension | 0.981 | 12/20 | 4 | 40 (SYR) |
| Without the security dimension | 0.979 | 12/20 | 5 | 52 (SVK) |
| Without the diplomatic dimension | 0.988 | 19/20 | 4 | 30 (PLW) |
| Without the institutional dimension | 0.988 | 17/20 | 7 | 35 (LBY) |
| Without the soft power dimension | 0.982 | 19/20 | 6 | 41 (PRT) |

PCA weights used: financial 0.16, infrastructure 0.16, technology 0.14, institutional 0.14, economic 0.13, security 0.13, diplomatic 0.12, soft_power 0.02.

## Leaving out one indicator at a time

| Change | Rank correlation with published | Top 20 kept | Median rank shift | Largest shift |
| --- | --- | --- | --- | --- |
| Without `arms_imports_china_share` | 0.979 | 12/20 | 5 | 52 (SVK) |
| Without `telecom_projects` | 0.981 | 12/20 | 4 | 40 (SYR) |
| Without `recognizes_prc` | 0.986 | 19/20 | 4 | 37 (BLZ) |
| Without `confucius_per_million` | 0.987 | 18/20 | 7 | 31 (CYM) |
| Without `shared_memberships` | 0.988 | 17/20 | 7 | 35 (LBY) |
| Without `media_partnerships` | 0.990 | 18/20 | 6 | 30 (JPN) |
| Without `imports_from_china_share` | 0.990 | 17/20 | 4 | 54 (PRK) |
| Without `chinese_loans_gdp` | 0.991 | 19/20 | 4 | 26 (BIH) |
| Without `exports_to_china_gdp` | 0.992 | 19/20 | 4 | 29 (GRL) |
| Without `chinese_fdi_gdp` | 0.993 | 19/20 | 3 | 30 (CYM) |
| Without `bri_projects` | 0.994 | 19/20 | 4 | 20 (ECU) |
| Without `unga_vote_similarity` | 0.994 | 19/20 | 4 | 24 (LIE) |
| Without `port_projects` | 0.996 | 19/20 | 3 | 19 (CUB) |
| Without `chinese_debt_share` | 0.999 | 20/20 | 1 | 11 (GRD) |

## Rank intervals from 1,000 random weightings (top 15)

Each draw gives the 8 dimensions random weights that sum to 1. **Near-equal** weights come from Dirichlet(5): each weight mostly between 0.05 and 0.25. **Any weights** come from Dirichlet(1): one dimension can take most of the weight, a stress test. Intervals are the 5th to 95th percentile of the rank across draws. Full table: `ranking_2021_intervals.csv`.

| Rank | Country | Median rank (near-equal) | 90% interval, near-equal weights | 90% interval, any weights |
| --- | --- | --- | --- | --- |
| 1 | PAK | 1 | 1-4 | 1-10 |
| 2 | KHM | 3 | 1-10 | 1-24 |
| 3 | GIN | 3 | 1-8 | 1-18 |
| 4 | TJK | 4 | 3-8 | 2-18 |
| 5 | CIV | 5 | 1-11 | 1-32 |
| 6 | LAO | 5 | 3-11 | 1-24 |
| 7 | UZB | 7 | 4-13 | 3-28 |
| 8 | MOZ | 8 | 3-15 | 2-30 |
| 9 | SEN | 9 | 6-13 | 5-24 |
| 10 | KEN | 12 | 8-18 | 7-31 |
| 11 | GNQ | 12 | 7-20 | 5-35 |
| 12 | LKA | 13 | 6-22 | 3-42 |
| 13 | NGA | 15 | 7-28 | 3-53 |
| 14 | ZAF | 15 | 4-34 | 1-51 |
| 15 | MMR | 16 | 10-31 | 5-59 |

Median interval width across all countries: 31 places with near-equal weights, 63 with any weights. Widest (near-equal): SVK (69 places), a country whose dimension scores are very uneven, so its rank depends on which dimensions are weighted most.

## Stability over time

Rank correlation of each year's index with the previous year's: 2004 0.95, 2007 0.96, 2010 0.97, 2013 0.98, 2016 0.97, 2019 0.98, 2021 0.98. Range 0.95-0.99.

