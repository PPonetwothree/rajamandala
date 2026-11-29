# Validation

## 1. Agreement with an independent measure (Pardee FBIC)

FBIC (Formal Bilateral Influence Capacity, Pardee Center, University of Denver; Harvard Dataverse doi:10.7910/DVN/SLLEIR, CC0) scores China's influence capacity over every country, combining bandwidth (the volume of economic, political and security interaction) with the target's dependence on China. `fbic_plus` is an extended version, available from 2010. Rank correlations across countries:

| Year | Our index vs FBIC | vs FBIC-plus | Countries | Our China-minus-US vs FBIC China-minus-US | Countries |
| --- | --- | --- | --- | --- | --- |
| 2000 | 0.58 | – | 181 | 0.64 | 181 |
| 2005 | 0.60 | – | 182 | 0.76 | 182 |
| 2010 | 0.71 | 0.80 | 184 | 0.76 | 184 |
| 2015 | 0.76 | 0.86 | 190 | 0.77 | 190 |
| 2020 | 0.75 | 0.84 | 190 | 0.81 | 190 |
| 2024 | 0.76 | 0.79 | 190 | 0.84 | 190 |

Changes over time, rank correlation of each country's change: index 2010-2021 0.28 (184 countries); China-minus-US 2010-2024 0.57 (184 countries).

Top 20 in 2021: 11 countries in both (BGD, IDN, KHM, LAO, LKA, MMR, MYS, NGA, PAK, UZB, ZMB). Only in ours: CIV, GIN, GNQ, MDG, MOZ, RWA, SEN, TJK, ZAF. Only in FBIC's: AGO, CMR, DJI, GAB, MRT, RUS, THA, TKM, TZA.

Largest disagreements, 2021 (rank in ours vs rank in FBIC):

- Ranked much higher by us: BFA (70 vs 172), COM (51 vs 147), MWI (66 vs 161), CPV (72 vs 165), LSO (87 vs 175), SUR (61 vs 144)
- Ranked much higher by FBIC: TKM (105 vs 7), DEU (143 vs 55), VEN (108 vs 24), GBR (145 vs 62), CHE (147 vs 65), YEM (153 vs 75)

Why they differ: FBIC counts the volume of interaction, so large economies with big absolute trade with China (Germany, the UK, Switzerland) and big commodity suppliers (Turkmenistan's gas, Venezuela's oil) rank higher there. Our index uses shares and percentile ranks and adds Chinese loans, infrastructure, telecoms, debt and soft power, which lifts smaller borrowers (Burkina Faso, Comoros, Malawi). Agreement on changes over time is weaker than on levels: the two indices mostly agree on who is close to China, less on who moved.

## 2. Does a high score predict later moves toward China?

**a. Switching recognition from Taipei to Beijing within 3 years.** Among country-years recognizing Taipei (2000-2021; 429 country-years, 45 followed by a switch within 3 years), using the index rebuilt without recognition and UN votes: AUC 0.62 (permutation p = 0.004). Each switch counts in up to three country-years, so this p-value is somewhat optimistic.

**b. Joining SCO or BRICS in 2016-2025.** Among 205 countries outside both in 2015, using the 2015 index without memberships: AUC 0.80 (permutation p = 0.002). The 7 joiners ranked: IDN 6, PAK 10, ETH 14, IRN 33, BLR 37, EGY 71, ARE 129 (of 205).

AUC 0.5 = no better than chance, 1 = perfect. Both tests have few positive cases, so the p-values carry most of the weight.

## 3. Case studies

See `12_case_studies.md`.

