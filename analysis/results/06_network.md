# Network analysis

Voting blocs: each year, every country keeps its 5 closest UN voting partners; Louvain communities on that backbone. Louvain is randomized, so it is run 20 times per year and a country counts as in China's (or the US's) bloc when it lands there in at least half the runs. Bloc counts and modularity come from a single run (seed 1); bloc sizes use the consensus.

## Blocs over time

| Year | Countries | Blocs | Modularity | China's bloc | US bloc |
| --- | --- | --- | --- | --- | --- |
| 2000 | 182 | 6 | 0.52 | 34 | 8 |
| 2008 | 192 | 7 | 0.43 | 25 | 56 |
| 2016 | 193 | 6 | 0.57 | 46 | 7 |
| 2024 | 191 | 7 | 0.60 | 22 | 41 |

Year-to-year bloc stability (adjusted Rand index): median 0.37, lowest 0.21 in 2006.

## China's voting bloc

- **2000** (34): ARE, BHR, BTN, CHN, COD, COM, CUB, DZA, EGY, GMB, IDN, IND, IRN, JOR, KIR, KWT, LAO, LBN, LBY, MAR, MMR, MRT, OMN, PAK, PRK, QAT, SAU, SDN, SYR, TCD, TGO, TUN, TZA, VNM
- **2008** (25): ARM, AZE, BLR, CAF, CHN, CUB, ECU, GAB, GIN, IDN, IND, KAZ, KGZ, LKA, MYS, NIC, PAK, RUS, SOM, TJK, TKM, UZB, VEN, ZAF, ZWE
- **2016** (46): AGO, ARM, AZE, BDI, BEN, BGD, BRN, CHN, COG, DZA, ERI, FJI, GIN, GMB, GNB, IDN, IRQ, KAZ, KEN, KGZ, KHM, LAO, LBN, LSO, MLI, MMR, MNG, MOZ, MUS, NAM, NGA, NPL, PAK, PHL, RWA, SDN, SLV, SUR, SYC, TJK, TKM, TZA, UGA, UZB, VNM, ZAF
- **2024** (22): AZE, BDI, BFA, BLR, BOL, CHN, CUB, ERI, IRN, KGZ, LKA, MLI, NER, NIC, PRK, RUS, SDN, SYR, TJK, TUN, UZB, ZWE

Most consistently with China (average share of runs over all years ≥ 0.6): CUB, IRN, PRK, SYR, ZWE.

Joined China's bloc (average share ≥ 0.5 in 2017-2024, ≤ 0.2 in 2000-2008): BOL, ERI, MLI, NIC.

Left China's bloc (the reverse): BHR, COM, KWT, MAR, MYS, QAT.

## The US voting bloc

- **2000** (8): FSM, ISR, MHL, NRU, PLW, TON, TUV, USA
- **2008** (56): ALB, AND, AUS, AUT, BEL, BGR, BIH, CAN, CHE, CYP, CZE, DEU, DNK, ESP, EST, FIN, FRA, FSM, GBR, GEO, GRC, HRV, HUN, IRL, ISL, ISR, ITA, JPN, KIR, KOR, LIE, LTU, LUX, LVA, MCO, MDA, MHL, MKD, MLT, MNE, NLD, NOR, NRU, NZL, PLW, POL, PRT, ROU, SMR, SRB, SVK, SVN, SWE, TUR, UKR, USA
- **2016** (7): AUS, CAN, FSM, ISR, MHL, PLW, USA
- **2024** (41): ALB, ARG, AUS, BEL, BGR, BIH, CAN, CZE, DEU, DNK, ESP, EST, FIN, FRA, FSM, GBR, GEO, GRC, HRV, HUN, ISL, ISR, ITA, JPN, KOR, LTU, LUX, LVA, MCO, MKD, MNE, NLD, NOR, POL, PRT, ROU, SVK, SVN, SWE, UKR, USA

How often Germany, France, the UK, Italy and Japan land in the US bloc (share of runs): 2000 0%, 2004 30%, 2008 75%, 2012 0%, 2016 28%, 2020 99%, 2024 100%. Through the 2010s Europe and Japan often formed a bloc of their own; since 2020 they vote with the US in every run.

## Polarization

Average UN vote agreement within each bloc and between them.

| Year | Within China's bloc | Within US bloc | Between the two blocs | China-US directly |
| --- | --- | --- | --- | --- |
| 2000 | 0.94 | 0.80 | 0.54 | 0.34 |
| 2008 | 0.93 | 0.90 | 0.67 | 0.22 |
| 2016 | 0.92 | 0.85 | 0.55 | 0.39 |
| 2024 | 0.89 | 0.90 | 0.50 | 0.29 |

## Brokers, 2024

Highest betweenness on the voting backbone: countries on the shortest paths between others, linking blocs.

| Country | Betweenness | Bloc |
| --- | --- | --- |
| CAF | 0.479 | other bloc |
| DMA | 0.413 | other bloc |
| SSD | 0.375 | other bloc |
| TKM | 0.356 | other bloc |
| SRB | 0.342 | other bloc |
| BIH | 0.253 | US bloc |
| SOM | 0.224 | other bloc |
| TUR | 0.198 | other bloc |
| STP | 0.170 | other bloc |
| AZE | 0.150 | China's bloc |

k-core: China sits in the 5-core of the 2024 backbone (deepest core: 5); the US in the 5-core.

## Do the layers overlap?

Rank correlation across countries between China dimension scores, 2021. High values mean the same countries are tied to China in both ways.

|                |   economic |   financial |   infrastructure |   technology |   security |   diplomatic |   institutional |   soft_power |
|:---------------|-----------:|------------:|-----------------:|-------------:|-----------:|-------------:|----------------:|-------------:|
| economic       |       1    |        0.45 |             0.42 |         0.27 |       0.31 |         0.18 |            0.44 |         0.06 |
| financial      |       0.45 |        1    |             0.75 |         0.52 |       0.45 |         0.21 |            0.49 |         0.13 |
| infrastructure |       0.42 |        0.75 |             1    |         0.65 |       0.41 |         0.27 |            0.48 |         0.12 |
| technology     |       0.27 |        0.52 |             0.65 |         1    |       0.3  |         0.23 |            0.42 |         0.08 |
| security       |       0.31 |        0.45 |             0.41 |         0.3  |       1    |         0.25 |            0.41 |         0.04 |
| diplomatic     |       0.18 |        0.21 |             0.27 |         0.23 |       0.25 |         1    |            0.07 |        -0.23 |
| institutional  |       0.44 |        0.49 |             0.48 |         0.42 |       0.41 |         0.07 |            1    |         0.25 |
| soft_power     |       0.06 |        0.13 |             0.12 |         0.08 |       0.04 |        -0.23 |            0.25 |         1    |

Strongest pairs: financial-infrastructure 0.75; infrastructure-technology 0.65; financial-technology 0.52. Weakest: economic-soft_power 0.06; security-soft_power 0.04; diplomatic-soft_power -0.23.

## China's inner circle, 2021

Countries in the top quarter (score ≥ 0.75) on at least 5 of 8 dimensions: GIN, LAO, MMR, MOZ, PAK, TJK, UZB (7 countries).

