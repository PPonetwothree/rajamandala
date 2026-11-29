# Appendix

Every table below is copied by script (`paper/make_appendix.py`) from the files in `analysis/results/`, which the analysis scripts write. Country codes are ISO 3166-1 alpha-3.

## A. Sensitivity of the 2021 ranking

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

: Table A1. Rank correlation with the published ranking under alternative choices.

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

: Table A2. Leaving out one indicator at a time.

## B. Instrumental-variable estimates

| Outcome / estimator | Effect of +1 log-point loans | 95% CI | p-value | Obs |
| --- | --- | --- | --- | --- |
| UN vote agreement with China: fixed effects (OLS) | +0.0014 | [-0.0021, +0.0049] | 0.427 | 2660 |
| UN vote agreement with China: instrumented (2SLS) | -0.0454 | [-0.0997, +0.0090] | 0.102 | 2660 |
| UN vote agreement with the US: fixed effects (OLS) | -0.0020 | [-0.0054, +0.0014] | 0.245 | 2660 |
| UN vote agreement with the US: instrumented (2SLS) | -0.0360 | [-0.0931, +0.0210] | 0.216 | 2660 |
| China minus US agreement: fixed effects (OLS) | +0.0034 | [-0.0022, +0.0090] | 0.230 | 2660 |
| China minus US agreement: instrumented (2SLS) | -0.0093 | [-0.1061, +0.0875] | 0.850 | 2660 |
| Share of imports from China (check: should respond): fixed effects (OLS) | +0.0062 | [-0.0012, +0.0136] | 0.102 | 2675 |
| Share of imports from China (check: should respond): instrumented (2SLS) | +0.1254 | [+0.0347, +0.2162] | 0.007 | 2675 |

: Table B1. Effect of +1 log-point Chinese lending (previous year), main specification.

| Outcome / estimator | Effect of +1 log-point loans | 95% CI | p-value | Obs |
| --- | --- | --- | --- | --- |
| UN vote agreement with China: fixed effects (OLS) | +0.0022 | [-0.0014, +0.0058] | 0.240 | 2660 |
| UN vote agreement with China: instrumented (2SLS) | +0.0059 | [-0.0861, +0.0978] | 0.901 | 2660 |
| UN vote agreement with the US: fixed effects (OLS) | -0.0017 | [-0.0050, +0.0016] | 0.303 | 2660 |
| UN vote agreement with the US: instrumented (2SLS) | -0.0553 | [-0.1349, +0.0243] | 0.173 | 2660 |
| China minus US agreement: fixed effects (OLS) | +0.0039 | [-0.0017, +0.0095] | 0.174 | 2660 |
| China minus US agreement: instrumented (2SLS) | +0.0612 | [-0.0935, +0.2158] | 0.438 | 2660 |
| Share of imports from China (check: should respond): fixed effects (OLS) | +0.0044 | [-0.0028, +0.0117] | 0.227 | 2675 |
| Share of imports from China (check: should respond): instrumented (2SLS) | +0.0179 | [-0.0812, +0.1170] | 0.723 | 2675 |

: Table B2. With a separate linear trend for frequent and rare borrowers.

## C. Synthetic controls by switcher

| Switcher | Year | Pre-switch fit (RMSPE) | Average post gap | Placebo p | Main donors |
| --- | --- | --- | --- | --- | --- |
| TCD | 2006 | 0.000 | +15.2 projects | 0.13 | ARG 0.17, GUM 0.17, CUW 0.17 |
| CRI | 2007 | 0.000 | +7.3 projects | 0.02 | GUM 0.17, CUW 0.17, ARG 0.17 |
| MWI | 2008 | 0.000 | +22.7 projects | 0.09 | ARG 0.33, OMN 0.13, PYF 0.13 |
| GMB | 2013 | 0.000 | +5.7 projects | 0.01 | SXM 0.33, PYF 0.33, CUW 0.33 |
| STP | 2016 | 0.000 | +26.7 projects | 0.01 | SXM 0.50, PYF 0.50 |
| BFA | 2018 | 0.000 | +26.5 projects | 0.13 | GUM 1.00 |
| DOM | 2018 | 0.244 | +10.2 projects | 0.38 | GUM 0.53, SXM 0.34, OMN 0.09 |
| SLV | 2018 | 0.181 | +25.9 projects | 0.33 | GUM 0.96, SOM 0.02, BWA 0.02 |
| KIR | 2019 | 0.000 | +28.2 projects | 0.01 | GUM 1.00 |
| SLB | 2019 | 0.000 | +22.8 projects | 0.01 | GUM 1.00 |
| NIC | 2021 | 0.294 | +1.2 projects | 0.65 | GUM 0.92, TTO 0.08 |

: Table C. Synthetic controls for Chinese-financed projects: fit before the switch, average gap after, placebo p-value and main donors.

| Switcher | Year | Pre-switch fit (RMSPE) | Average post gap | Placebo p | Main donors |
| --- | --- | --- | --- | --- | --- |
| TCD | 2006 | 0.000 | +0.5 pp of GDP | 0.20 | IRQ 0.07, LBY 0.07, CUW 0.07 |
| CRI | 2007 | 0.000 | +0.0 pp of GDP | 0.51 | OMN 0.08, ISR 0.08, PYF 0.08 |
| MWI | 2008 | 0.006 | -0.5 pp of GDP | 0.63 | MRT 0.55, TUR 0.45 |
| GMB | 2013 | 0.000 | +1.2 pp of GDP | 0.35 | BRN 0.20, CUW 0.20, GUM 0.20 |
| STP | 2016 | 0.000 | +5.2 pp of GDP | 0.01 | SXM 0.25, GUM 0.25, CUW 0.25 |
| BFA | 2018 | 0.000 | +0.5 pp of GDP | 0.42 | CUW 0.21, PYF 0.21, GUM 0.21 |
| DOM | 2018 | 0.001 | +0.0 pp of GDP | 0.69 | PYF 0.22, CUW 0.22, GUM 0.22 |
| SLV | 2018 | 0.000 | +0.1 pp of GDP | 0.45 | CUW 0.20, PYF 0.20, GUM 0.20 |
| KIR | 2019 | 0.000 | +15.4 pp of GDP | 0.39 | PYF 0.22, CUW 0.22, GUM 0.22 |
| SLB | 2019 | 0.000 | +2.5 pp of GDP | 0.41 | PYF 0.22, CUW 0.22, GUM 0.22 |
| NIC | 2021 | 0.002 | +0.1 pp of GDP | 0.42 | TKM 0.24, CUW 0.19, GUM 0.19 |

: Table C. Synthetic controls for Chinese official finance: fit before the switch, average gap after, placebo p-value and main donors.

| Switcher | Year | Pre-switch fit (RMSPE) | Average post gap | Placebo p | Main donors |
| --- | --- | --- | --- | --- | --- |
| TCD | 2006 | 0.101 | +0.3 pp | 0.72 | BIH 0.85, TJK 0.11, BLR 0.04 |
| CRI | 2007 | 0.000 | -1.0 pp | 0.43 | BIH 0.04, BLR 0.04, SYC 0.04 |
| MWI | 2008 | 0.001 | +1.8 pp | 0.38 | FSM 0.17, BIH 0.10, BLR 0.09 |
| GMB | 2013 | 5.180 | +11.7 pp | 0.97 | KGZ 0.44, VUT 0.26, DJI 0.17 |
| STP | 2016 | 0.180 | +3.4 pp | 0.68 | BIH 0.47, PYF 0.34, MDA 0.06 |
| BFA | 2018 | 0.013 | +2.0 pp | 0.63 | BIH 0.30, BLR 0.15, PYF 0.15 |
| DOM | 2018 | 0.000 | +2.5 pp | 0.50 | BIH 0.06, SRB 0.05, MDA 0.05 |
| SLV | 2018 | 0.001 | +0.6 pp | 0.62 | BIH 0.08, MDA 0.06, SRB 0.06 |
| KIR | 2019 | 0.425 | -1.0 pp | 0.76 | BHS 0.51, PNG 0.13, ATG 0.11 |
| SLB | 2019 | 0.000 | +8.0 pp | 0.05 | TLS 0.24, SOM 0.21, BHS 0.11 |
| NIC | 2021 | 0.000 | -0.2 pp | 0.50 | CUB 0.17, BIH 0.12, UGA 0.10 |

: Table C. Synthetic controls for imports from China: fit before the switch, average gap after, placebo p-value and main donors.

| Switcher | Year | Pre-switch fit (RMSPE) | Average post gap | Placebo p | Main donors |
| --- | --- | --- | --- | --- | --- |
| TCD | 2006 | 0.030 | +0.012 | 0.92 | JOR 0.47, BEN 0.28, VNM 0.20 |
| CRI | 2007 | 0.004 | +0.039 | 0.60 | COD 0.48, SLE 0.23, PER 0.10 |
| MWI | 2008 | 0.014 | +0.025 | 0.90 | JOR 0.42, PNG 0.18, TUR 0.16 |
| GMB | 2013 | 0.009 | +0.006 | 0.78 | SLE 0.60, ZWE 0.16, SYC 0.10 |
| STP | 2016 | 0.044 | -0.076 | 0.96 | SLE 0.49, TZA 0.32, BDI 0.18 |
| BFA | 2018 | 0.000 | +0.026 | 0.15 | GNB 0.10, SYC 0.07, BGD 0.07 |
| DOM | 2018 | 0.000 | -0.057 | 0.16 | RWA 0.09, MMR 0.09, SOM 0.07 |
| SLV | 2018 | 0.005 | +0.007 | 0.78 | BRA 0.32, MEX 0.23, SYC 0.19 |
| KIR | 2019 | 0.043 | -0.014 | 0.98 | MEX 0.51, VUT 0.44, FJI 0.04 |
| SLB | 2019 | 0.027 | +0.086 | 0.81 | FJI 0.66, GNB 0.23, MEX 0.10 |
| NIC | 2021 | 0.000 | +0.017 | 0.48 | OMN 0.30, PRK 0.17, UZB 0.12 |

: Table C. Synthetic controls for UN agreement with China: fit before the switch, average gap after, placebo p-value and main donors.

## D. Agreement with FBIC by year

| Year | Our index vs FBIC | vs FBIC-plus | Countries | Our China-minus-US vs FBIC China-minus-US | Countries |
| --- | --- | --- | --- | --- | --- |
| 2000 | 0.58 | – | 181 | 0.64 | 181 |
| 2005 | 0.60 | – | 182 | 0.76 | 182 |
| 2010 | 0.71 | 0.80 | 184 | 0.76 | 184 |
| 2015 | 0.76 | 0.86 | 190 | 0.77 | 190 |
| 2020 | 0.75 | 0.84 | 190 | 0.81 | 190 |
| 2024 | 0.76 | 0.79 | 190 | 0.84 | 190 |

: Table D1. Rank correlation across countries between Rajamandala and FBIC.

## E. Voting-bloc polarization

| Year | Within China's bloc | Within US bloc | Between the two blocs | China-US directly |
| --- | --- | --- | --- | --- |
| 2000 | 0.94 | 0.80 | 0.54 | 0.34 |
| 2008 | 0.93 | 0.90 | 0.67 | 0.22 |
| 2016 | 0.92 | 0.85 | 0.55 | 0.39 |
| 2024 | 0.89 | 0.90 | 0.50 | 0.29 |

: Table E1. Average UN vote agreement within and between China's bloc and the US bloc.

## F. Case studies

**PAK.** China Influence Index (rank): 2005 59 (#10), 2010 66 (#10), 2015 61 (#25), 2021 78 (#1). China-minus-US (trend): 2005 -4, 2015 +1, 2024 +39.

| Event | Indicator | Before (2 yrs) | Event year and after | Change |
| --- | --- | --- | --- | --- |
| 2015: China-Pakistan Economic Corridor launched (April 2015) | Chinese loans, % of GDP (5-yr) | 3.3% | 7.7% | +4.4% |
| 2015: China-Pakistan Economic Corridor launched (April 2015) | Infrastructure projects (5-yr) | 19.0 | 45.0 | +26.0 |
| 2017: Full member of the SCO | China-led memberships | 0.5 | 2.0 | +1.5 |
| 2017: Full member of the SCO | Arms imports from China | 63.4% | 70.0% | +6.6% |

**KHM.** China Influence Index (rank): 2005 36 (#60), 2010 73 (#2), 2015 73 (#2), 2021 75 (#2). China-minus-US (trend): 2005 +19, 2015 +45, 2024 +52.

| Event | Indicator | Before (2 yrs) | Event year and after | Change |
| --- | --- | --- | --- | --- |
| 2012: As ASEAN chair, Cambodia's meeting ends without a joint communique over the South China Sea | UN vote agreement with China | 0.9 | 0.9 | -0.0 |
| 2012: As ASEAN chair, Cambodia's meeting ends without a joint communique over the South China Sea | Chinese loans, % of GDP (5-yr) | 22.0% | 25.1% | +3.1% |

**KEN.** China Influence Index (rank): 2005 56 (#16), 2010 62 (#21), 2015 65 (#18), 2021 58 (#28). China-minus-US (trend): 2005 +28, 2015 +53, 2024 -4.

| Event | Indicator | Before (2 yrs) | Event year and after | Change |
| --- | --- | --- | --- | --- |
| 2014: China Exim Bank finances the Mombasa-Nairobi standard-gauge railway | Chinese loans, % of GDP (5-yr) | 2.6% | 8.4% | +5.8% |
| 2014: China Exim Bank finances the Mombasa-Nairobi standard-gauge railway | China's share of public external debt | 8.7% | 18.7% | +10.0% |
| 2024: Designated a US major non-NATO ally | US alliance ties | 0.0 | 1.0 | +1.0 |
| 2024: Designated a US major non-NATO ally | China-minus-US (trend) | 16.6 | -4.1 | -20.7 |

**LKA.** China Influence Index (rank): 2005 44 (#40), 2010 65 (#12), 2015 53 (#37), 2021 67 (#11). China-minus-US (trend): 2005 +10, 2015 -16, 2024 +22.

| Event | Indicator | Before (2 yrs) | Event year and after | Change |
| --- | --- | --- | --- | --- |
| 2007: China Exim Bank finances Hambantota port | Chinese port projects (5-yr) | 0.0 | 1.0 | +1.0 |
| 2007: China Exim Bank finances Hambantota port | China's share of public external debt | 1.0% | 2.4% | +1.4% |
| 2017: Hambantota port leased to China Merchants Port for 99 years | China's share of public external debt | 16.0% | 16.6% | +0.6% |
| 2017: Hambantota port leased to China Merchants Port for 99 years | China Influence Index | 54.9 | 45.5 | -9.4 |

**AUS.** China Influence Index (rank): 2005 29 (#84), 2010 27 (#111), 2015 35 (#87), 2021 37 (#92). China-minus-US (trend): 2005 -57, 2015 -61, 2024 -48.

| Event | Indicator | Before (2 yrs) | Event year and after | Change |
| --- | --- | --- | --- | --- |
| 2020: China restricts Australian imports (barley, wine, coal) after Australia's call for a COVID-19 inquiry | Exports to China, % of GDP | 8.0% | 9.6% | +1.6% |
| 2020: China restricts Australian imports (barley, wine, coal) after Australia's call for a COVID-19 inquiry | China-minus-US (trend) | -51.0 | -51.9 | -0.8 |
| 2021: AUKUS pact with the UK and US | US alliance ties (NATO, major non-NATO ally) | 1.0 | 1.0 | +0.0 |
| 2021: AUKUS pact with the UK and US | China-minus-US (trend) | -52.3 | -50.2 | +2.1 |

## G. Forecasting and link prediction

| Period | Method | Mean absolute error (points) | Direction right, where it moved > 2 points | Countries x years |
| --- | --- | --- | --- | --- |
| validation (targets 2019-2021) | No change | 8.61 | 0% | 600 |
| validation (targets 2019-2021) | Trend continues | 16.01 | 43% | 600 |
| validation (targets 2019-2021) | Model | 9.35 | 61% | 600 |
| test (targets 2022-2024) | No change | 9.03 | 0% | 600 |
| test (targets 2022-2024) | Trend continues | 14.65 | 43% | 600 |
| test (targets 2022-2024) | Model | 8.89 | 65% | 600 |

: Table G1. Out-of-time forecast accuracy of the China-minus-US lean, three years ahead.

| Score | AUC | Average precision | Precision in top 100 |
| --- | --- | --- | --- |
| agree | 0.786 | 0.096 | 17% |
| adamic_adar | 0.748 | 0.108 | 28% |
| common_neighbours | 0.740 | 0.087 | 23% |
| agree_chg3 | 0.562 | 0.037 | 6% |
| model (all signals) | 0.811 | 0.130 | 24% |

: Table G2. Out-of-time link prediction on the UN voting backbone (2019 to 2024).

