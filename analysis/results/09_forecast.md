# Forecasting the China-US lean, three years ahead

Target: `relative_trend` (China minus US score; same indicators every year) three years later. Gradient-boosted trees on current indicators, their 3-year changes, region and GDP. Strictly out-of-time evaluation.

## How good is it?

| Period | Method | Mean absolute error (points) | Direction right, where it moved > 2 points | Countries x years |
| --- | --- | --- | --- | --- |
| validation (targets 2019-2021) | No change | 8.61 | 0% | 600 |
| validation (targets 2019-2021) | Trend continues | 16.01 | 43% | 600 |
| validation (targets 2019-2021) | Model | 9.35 | 61% | 600 |
| test (targets 2022-2024) | No change | 9.03 | 0% | 600 |
| test (targets 2022-2024) | Trend continues | 14.65 | 43% | 600 |
| test (targets 2022-2024) | Model | 8.89 | 65% | 600 |

**The model is no clear improvement on "no change"**: its error is 8.89 points against 9.03 in the test years but 9.35 against 8.61 in the validation years. A country's lean three years ahead is mostly its lean today. What the model adds is direction: where a country did move by more than 2 points, it called the direction right about 65% of the time ("no change" by definition never does).

80% intervals are ±14.8 points; they covered 81% of outcomes in the test years (target 80%).

## What drives the forecasts

Permutation importance on the test years (increase in error when a feature is shuffled):

| Feature | Importance |
| --- | --- |
| `relative_trend` | 25.21 |
| `us_memberships` | 0.90 |
| `region_code` | 0.48 |
| `unga_vote_similarity` | 0.39 |
| `imports_from_us_share` | 0.30 |
| `exports_to_us_gdp` | 0.20 |
| `log_gdp` | 0.17 |
| `shared_memberships` | 0.16 |

## Forecast for 2027

Share of countries closer to China: 46% in 2024, forecast 54% in 2027 (trend version of the score, so it differs slightly from the headline). Treat the shift with caution: most of it comes from countries near zero, where the intervals span both sides.

Largest forecast moves toward China:

| Country | 2024 | 2027 forecast | 80% interval |
| --- | --- | --- | --- |
| SSD | -3.7 | +15.9 | +1.1 to +30.7 |
| CMR | -0.0 | +17.1 | +2.3 to +31.9 |
| KEN | -4.1 | +12.6 | -2.1 to +27.4 |
| KWT | -24.5 | -8.3 | -23.1 to +6.5 |
| TGO | +5.7 | +20.6 | +5.8 to +35.3 |
| SWZ | -2.8 | +11.8 | -3.0 to +26.6 |
| BWA | -4.2 | +10.1 | -4.7 to +24.9 |
| LBN | -6.3 | +5.4 | -9.4 to +20.1 |

Largest forecast moves toward the US:

| Country | 2024 | 2027 forecast | 80% interval |
| --- | --- | --- | --- |
| COD | +45.8 | +31.7 | +16.9 to +46.5 |
| RUS | +73.5 | +60.8 | +46.1 to +75.6 |
| SEN | +63.7 | +54.5 | +39.7 to +69.3 |
| ISL | -39.3 | -47.2 | -62.0 to -32.4 |
| ZWE | +70.0 | +62.6 | +47.9 to +77.4 |
| CRI | -15.7 | -22.9 | -37.7 to -8.2 |
| MDA | -15.9 | -23.2 | -38.0 to -8.4 |
| BGR | -41.6 | -47.6 | -62.4 to -32.8 |

Forecast to change sides: PSE, JOR, WSM, VCT, AFG, FRO, TON, TUV, IND, LBN, BWA, SWZ, KEN, CMR, SSD; of these, the interval excludes staying on the current side for: CMR, SSD. Full table: `forecast_2027.csv`.

Scores are relative positions (percentile-based), so a forecast says where a country will sit among others, not how much influence there will be in absolute terms. The model learns only from 2000-2024 patterns; it cannot foresee coups, elections or wars.

