# Sensitivity of the 2021 ranking

Published ranking: equal weights across the 8 dimensions, percentile ranks, at least 4 dimensions with data (213 countries).

**Summary.** Every alternative keeps a rank correlation of at least 0.92 with the published ranking (lowest: min-max scaling instead of percentile ranks). Under 1,000 random weightings, 100% of the top 10 stay inside the top 20 in at least 90% of draws when weights stay near equal; letting any weighting happen widens the intervals a lot (median width 64 places vs 30).

## Alternative choices

| Change | Rank correlation with published | Top 20 kept | Median rank shift | Largest shift |
| --- | --- | --- | --- | --- |
| PCA weights instead of equal | 0.987 | 18/20 | 5 | 29 (PRT) |
| Min-max scaling instead of percentile ranks | 0.922 | 13/20 | 15 | 72 (SVK) |
| Without the economic dimension | 0.989 | 18/20 | 6 | 44 (YEM) |
| Without the financial dimension | 0.989 | 18/20 | 5 | 44 (KIR) |
| Without the infrastructure dimension | 0.992 | 18/20 | 4 | 38 (COL) |
| Without the technology dimension | 0.980 | 12/20 | 3 | 40 (SYR) |
| Without the security dimension | 0.980 | 12/20 | 5 | 52 (SVK) |
| Without the diplomatic dimension | 0.988 | 20/20 | 5 | 30 (PLW) |
| Without the institutional dimension | 0.987 | 17/20 | 7 | 35 (LBY) |
| Without the soft power dimension | 0.982 | 17/20 | 6 | 41 (PRT) |

PCA weights used: financial 0.17, infrastructure 0.16, technology 0.15, institutional 0.14, economic 0.13, security 0.12, diplomatic 0.12, soft_power 0.02.

## Leaving out one indicator at a time

| Change | Rank correlation with published | Top 20 kept | Median rank shift | Largest shift |
| --- | --- | --- | --- | --- |
| Without `telecom_projects` | 0.980 | 12/20 | 3 | 40 (SYR) |
| Without `arms_imports_china_share` | 0.980 | 12/20 | 5 | 52 (SVK) |
| Without `recognizes_prc` | 0.985 | 18/20 | 4 | 37 (BLZ) |
| Without `confucius_per_million` | 0.987 | 20/20 | 6 | 31 (CYM) |
| Without `shared_memberships` | 0.987 | 17/20 | 7 | 35 (LBY) |
| Without `media_partnerships` | 0.990 | 16/20 | 6 | 30 (JPN) |
| Without `imports_from_china_share` | 0.990 | 18/20 | 4 | 54 (PRK) |
| Without `chinese_loans_gdp` | 0.991 | 18/20 | 4 | 26 (BIH) |
| Without `exports_to_china_gdp` | 0.992 | 18/20 | 4 | 29 (GRL) |
| Without `chinese_fdi_gdp` | 0.993 | 18/20 | 3 | 30 (CYM) |
| Without `bri_projects` | 0.994 | 18/20 | 4 | 21 (ECU) |
| Without `unga_vote_similarity` | 0.994 | 20/20 | 4 | 24 (LIE) |
| Without `port_projects` | 0.996 | 20/20 | 3 | 21 (CUB) |
| Without `chinese_debt_share` | 0.999 | 19/20 | 1 | 11 (GRD) |

## Rank intervals from 1,000 random weightings (top 15)

Each draw gives the 8 dimensions random weights that sum to 1. **Near-equal** weights come from Dirichlet(5): each weight mostly between 0.05 and 0.25. **Any weights** come from Dirichlet(1): one dimension can take most of the weight, a stress test. Intervals are the 5th to 95th percentile of the rank across draws. Full table: `ranking_2021_intervals.csv`.

| Rank | Country | Median rank (near-equal) | 90% interval, near-equal weights | 90% interval, any weights |
| --- | --- | --- | --- | --- |
| 1 | PAK | 1 | 1-4 | 1-10 |
| 2 | KHM | 3 | 1-9 | 1-24 |
| 3 | GIN | 3 | 1-8 | 1-17 |
| 4 | TJK | 4 | 3-8 | 2-17 |
| 5 | CIV | 5 | 1-11 | 1-31 |
| 6 | LAO | 5 | 3-10 | 1-24 |
| 7 | UZB | 7 | 4-13 | 3-27 |
| 8 | MOZ | 8 | 3-13 | 2-30 |
| 9 | SEN | 9 | 6-13 | 5-24 |
| 10 | GNQ | 11 | 7-19 | 5-34 |
| 11 | LKA | 12 | 6-21 | 3-42 |
| 12 | NGA | 14 | 7-27 | 3-52 |
| 13 | ZAF | 14 | 4-32 | 1-46 |
| 14 | MMR | 15 | 10-30 | 5-58 |
| 15 | BGD | 16 | 10-27 | 7-43 |

Median interval width across all countries: 30 places with near-equal weights, 64 with any weights. Widest (near-equal): SVK (71 places), a country whose dimension scores are very uneven, so its rank depends on which dimensions are weighted most.

## Stability over time

Rank correlation of each year's index with the previous year's: 2004 0.95, 2007 0.96, 2010 0.97, 2013 0.98, 2016 0.97, 2019 0.98, 2021 0.98. Range 0.95-0.99.

