# Rajamandala — project plan

The full, living plan is kept as a doc: https://claude.ai/artifact/CSQqaKkpctvjw221FNaznz

## Research questions

1. Where is China's influence highest, and how has it changed since 2000?
2. Does Chinese money buy political alignment, such as UN votes or switching recognition from Taiwan?
3. Which countries act as bridges between the China-led and US-led networks?

## How the score is built

1. Normalize every indicator per year (log first for skewed money values).
2. Combine indicators inside each dimension (mean baseline, then factor analysis).
3. Combine the 8 dimensions three ways: equal, PCA-derived, expert-survey weights.
4. Add a network score: multilayer PageRank on the combined graph.
5. Build the US index the same way and report China minus US.
6. Report every rank as an interval from 1,000 random weightings.

## Advanced work (Phase 5)

- Panel regressions with fixed effects; an instrumental variable for Chinese lending.
- Event studies and synthetic control around Taiwan recognition switches
  (Panama 2017, Dominican Republic 2018, Solomon Islands 2019, Nicaragua 2021, Honduras 2023).
- Temporal graph neural network for link prediction; LightGBM + SHAP forecasts to 2030.
- NLP on China MFA transcripts and GDELT: cooperation/conflict tone, BERTopic topics.
- A what-if simulator in the dashboard.

## Validation (Phase 6)

Correlate with the Pardee FBIC index and the Lowy Asia Power Index; case studies of
Pakistan, Cambodia, Kenya, Sri Lanka and Australia; predictive checks; expert review;
a byte-identical rebuild from raw data.
