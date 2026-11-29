# Link prediction: new close voting partners

Tie = edge of the top-5 voting backbone. Candidates: pairs not tied in the start year; outcome: tied 5 years later. Trained on 2011 -> 2016 (17,736 pairs), tested on 2019 -> 2024 (17,333 pairs, 550 formed, base rate 3.17%).

| Score | AUC | Average precision | Precision in top 100 |
| --- | --- | --- | --- |
| agree | 0.786 | 0.096 | 17% |
| adamic_adar | 0.748 | 0.108 | 28% |
| common_neighbours | 0.740 | 0.087 | 23% |
| agree_chg3 | 0.562 | 0.037 | 6% |
| model (all signals) | 0.811 | 0.130 | 24% |

Best by AUC: model (all signals). A random guess has AUC 0.5 and average precision 0.032.

Model weights (standardized): `agree` +1.61, `adamic_adar` +0.52, `same_region` +0.30, `common_neighbours` -0.22, `agree_chg3` -0.82.

## Likely new close partners after 2024

Probability that the pair joins the top-5 backbone within 5 years, from the model refit on both periods.

| China with | Probability | | US with | Probability |
| --- | --- | --- | --- | --- |
| SOM | 76% | | HUN | 58% |
| SYR | 69% | | DEU | 50% |
| BLR | 65% | | CAN | 48% |
| NIC | 63% | | FRA | 27% |
| BDI | 52% | | DNK | 24% |
| BOL | 48% | | MCO | 24% |
| RUS | 43% | | ALB | 23% |
| COM | 41% | | HRV | 22% |

Probabilities come from a balanced-class model, so read them as a ranking, not as calibrated odds.

