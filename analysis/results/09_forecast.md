# Forecasting the China-US lean, three years ahead

Target: `relative_trend` (China minus US score; same indicators every year) three years later. Gradient-boosted trees on current indicators, their 3-year changes, region and GDP. Strictly out-of-time evaluation.

## How good is it?

| Period | Method | Mean absolute error (points) | Direction right, where it moved > 2 points | Countries x years |
| --- | --- | --- | --- | --- |
| validation (targets 2019-2021) | No change | 8.68 | 0% | 600 |
| validation (targets 2019-2021) | Trend continues | 15.91 | 42% | 600 |
| validation (targets 2019-2021) | Model | 9.29 | 63% | 600 |
| test (targets 2022-2024) | No change | 9.48 | 0% | 600 |
| test (targets 2022-2024) | Trend continues | 14.91 | 43% | 600 |
| test (targets 2022-2024) | Model | 9.29 | 64% | 600 |

**The model is no clear improvement on "no change"**: its error is 9.29 points against 9.48 in the test years but 9.29 against 8.68 in the validation years. A country's lean three years ahead is mostly its lean today. What the model adds is direction: where a country did move by more than 2 points, it called the direction right about 64% of the time ("no change" by definition never does).

80% intervals are ±14.8 points; they covered 79% of outcomes in the test years (target 80%).

## What drives the forecasts

Permutation importance on the test years (increase in error when a feature is shuffled):

| Feature | Importance |
| --- | --- |
| `relative_trend` | 24.80 |
| `us_memberships` | 0.49 |
| `region_code` | 0.45 |
| `imports_from_us_share` | 0.33 |
| `exports_to_us_gdp` | 0.31 |
| `unga_vote_similarity` | 0.31 |
| `exports_to_china_gdp` | 0.24 |
| `log_gdp` | 0.13 |

## Forecast for 2027

Share of countries closer to China: 47% in 2024, forecast 54% in 2027 (trend version of the score, so it differs slightly from the headline). Treat the shift with caution: most of it comes from countries near zero, where the intervals span both sides.

Largest forecast moves toward China:

| Country | 2024 | 2027 forecast | 80% interval |
| --- | --- | --- | --- |
| CMR | -0.1 | +18.1 | +3.3 to +33.0 |
| KEN | -5.5 | +12.6 | -2.2 to +27.5 |
| TGO | +4.3 | +22.1 | +7.2 to +36.9 |
| SSD | -3.8 | +13.9 | -1.0 to +28.7 |
| KWT | -24.6 | -10.6 | -25.5 to +4.2 |
| MUS | +9.0 | +22.9 | +8.0 to +37.7 |
| CPV | +3.7 | +17.2 | +2.4 to +32.1 |
| SWZ | -2.8 | +10.4 | -4.5 to +25.2 |

Largest forecast moves toward the US:

| Country | 2024 | 2027 forecast | 80% interval |
| --- | --- | --- | --- |
| DJI | +50.3 | +39.7 | +24.9 to +54.6 |
| CRI | -15.7 | -25.9 | -40.8 to -11.1 |
| COD | +45.7 | +35.9 | +21.1 to +50.8 |
| ETH | +66.2 | +57.7 | +42.8 to +72.5 |
| UZB | +77.4 | +70.1 | +55.3 to +85.0 |
| MYS | +40.2 | +33.4 | +18.6 to +48.3 |
| BEN | +57.0 | +50.7 | +35.9 to +65.6 |
| RUS | +59.4 | +53.1 | +38.3 to +68.0 |

Forecast to change sides: MLT, PSE, CYP, JOR, FRO, TON, SGP, AFG, TUV, IND, LBN, BWA, SWZ, SSD, KEN, CMR; of these, the interval excludes staying on the current side for: CMR. Full table: `forecast_2027.csv`.

Scores are relative positions (percentile-based), so a forecast says where a country will sit among others, not how much influence there will be in absolute terms. The model learns only from 2000-2024 patterns; it cannot foresee coups, elections or wars.

