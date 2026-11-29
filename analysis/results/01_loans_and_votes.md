# Do Chinese loans precede closer UN voting with China?

| Outcome | Effect of +1 log-point loans/GDP (t-1) | 95% CI | p-value | Obs | Countries |
| --- | --- | --- | --- | --- | --- |
| Agreement with China | -0.0003 | [-0.0051, +0.0046] | 0.919 | 2784 | 135 |
| Agreement with the US | -0.0008 | [-0.0059, +0.0044] | 0.770 | 2784 | 135 |
| China minus US agreement | +0.0005 | [-0.0086, +0.0096] | 0.912 | 2784 | 135 |
| Agreement with China, between countries (no country FE) | +0.0211 | [+0.0105, +0.0317] | 0.000 | 2784 | — |

Reading: moving from no Chinese loans to the 75th percentile among borrowers (5.5% of GDP over 5 years) is associated with a change of -0.000 in the next year's vote agreement with China (agreement runs 0-1).

Interpretation: countries that borrow more from China vote more like China (between-country row), but when a given country's borrowing rises, its voting does not follow (fixed-effects rows). That pattern fits China lending to already-aligned countries (selection) rather than loans buying votes. Phase 5's instrument and event studies test this properly.

Model: OLS with country and year fixed effects, log GDP control, SEs clustered by country. Association only; see Phase 5 for the causal design.
