# Does Chinese lending cause closer UN voting? (instrumental variables)

Instrument: log of China's foreign-exchange reserves two years earlier x the share of years a country borrows from China (Dreher et al. 2021). Country and year fixed effects, log GDP control, standard errors clustered by country. Treatment: log(1 + Chinese loan commitments as % of GDP), previous year. AidData-covered countries, 2002-2021.

## Main specification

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

First stage (vote sample): partial F = 26.7, partial R² = 0.018. An F above 10 means the instrument predicts lending well enough to be used.

## With a separate trend by borrowing frequency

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

First stage (vote sample): partial F = 14.7, partial R² = 0.008. An F above 10 means the instrument predicts lending well enough to be used.

## Reading

Instrumented effect on agreement with China: -0.0454 per log-point of lending (95% CI -0.0997 to +0.0090). Moving a country from no Chinese loans to the 75th percentile among borrowers (1.9% of GDP in a year) would shift next year's agreement by -0.048 on a 0-1 scale. The upper end of the interval rules out an increase of more than 0.009 (for scale: one country's agreement with China moves by about 0.025 in a typical year).

The instrument is strong (first-stage F above 10).

The imports row checks that the design can detect an effect where one is expected: lending for Chinese-built projects should pull in imports from China. It does in the main specification (+0.125, p = 0.007) but not once the borrowing-frequency trend is added, so part of the main-specification variation reflects frequent borrowers trending differently. Read the vote results with that in mind: neither specification finds that lending raises agreement with China.

Assumption: China's reserves affect a country's UN voting only through Chinese lending, and frequent and rare borrowers would otherwise have moved in parallel (the trend specification relaxes this). Neither can be proven; both are standard in this literature.

