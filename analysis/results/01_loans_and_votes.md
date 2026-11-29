# Do Chinese loans precede closer UN voting with China?

| Outcome | Effect of +1 log-point loans/GDP (t-1) | 95% CI | p-value | Obs | Countries |
| --- | --- | --- | --- | --- | --- |
| Agreement with China | -0.0003 | [-0.0052, +0.0045] | 0.889 | 2787 | 135 |
| Agreement with the US | -0.0007 | [-0.0059, +0.0044] | 0.778 | 2787 | 135 |
| China minus US agreement | +0.0004 | [-0.0087, +0.0095] | 0.933 | 2787 | 135 |
| Agreement with China, between countries (no country FE) | +0.0212 | [+0.0106, +0.0318] | 0.000 | 2787 | — |

Reading: moving from no Chinese loans to the 75th percentile among borrowers (5.5% of GDP over 5 years) is associated with a change of -0.001 in the next year's vote agreement with China (agreement runs 0-1).

Interpretation: countries that borrow more from China vote more like China (between-country row), but when a given country's borrowing rises, its voting does not follow (fixed-effects rows). That pattern fits China lending to already-aligned countries (selection) rather than loans buying votes. Phase 5's instrument and event studies test this properly.

Model: OLS with country and year fixed effects, log GDP control, SEs clustered by country. Association only; see Phase 5 for the causal design.
