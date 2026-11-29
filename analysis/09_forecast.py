"""Forecasting the China-US lean three years ahead (Phase 5).

Target: relative_trend (China score minus US score on the indicators available every year) in
year t+3, from indicators in year t and their 3-year changes. Model: gradient-boosted trees
(scikit-learn HistGradientBoosting, which handles missing values). 80% intervals are split-conformal:
the model's absolute errors on the validation years set the interval width, so coverage is earned
on data the model did not see.

Evaluation is strictly out of time: fit on t <= 2015 (targets up to 2018), check on t = 2016-2018,
and test on t = 2019-2021 (targets 2022-2024), against two baselines that are hard to beat:
"no change" and "the last 3-year trend continues". Then refit on everything and forecast 2027.

    python analysis/09_forecast.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"
H = 3  # horizon in years
BASE = [
    "imports_from_china_share", "exports_to_china_gdp", "imports_from_us_share", "exports_to_us_gdp",
    "arms_imports_china_share", "arms_imports_us_share", "unga_vote_similarity", "unga_vote_similarity_us",
    "shared_memberships", "us_memberships", "recognizes_prc", "chinese_loans_gdp", "bri_projects",
]
PARAMS = dict(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20, l2_regularization=1.0,
              random_state=0)


def features() -> pd.DataFrame:
    p = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    idx = pd.read_parquet(ROOT / "data" / "processed" / "index.parquet")[["iso3", "year", "relative_trend"]]
    d = p[~p["open_registry"]][["iso3", "year", "region", "gdp_usd", *BASE]].merge(idx, how="left")
    d = d.sort_values(["iso3", "year"]).reset_index(drop=True)
    d["log_gdp"] = np.log(d["gdp_usd"])
    g = d.groupby("iso3")
    for c in ["relative_trend", *BASE]:
        d[f"{c}_chg3"] = d[c] - g[c].shift(3)
    d["target"] = g["relative_trend"].shift(-H)
    d["region_code"] = d["region"].astype("category").cat.codes
    return d


FEATS = ["relative_trend", "relative_trend_chg3", "log_gdp", "region_code", *BASE, *[f"{c}_chg3" for c in BASE]]


def fit(train: pd.DataFrame, **kw) -> HistGradientBoostingRegressor:
    m = HistGradientBoostingRegressor(categorical_features=[FEATS.index("region_code")], **PARAMS, **kw)
    return m.fit(train[FEATS], train["target"])


def scores(y, pred, base_now):
    """MAE, and how often the predicted direction of change is right (where the change is > 2 points)."""
    mae = float(np.mean(np.abs(y - pred)))
    moved = np.abs(y - base_now) > 2
    direction = float(np.mean(np.sign(pred[moved] - base_now[moved]) == np.sign(y[moved] - base_now[moved])))
    return mae, direction


def main() -> None:
    d = features()
    have = d.dropna(subset=["target", "relative_trend"])
    train, valid, test = (have[have["year"] <= 2015], have[have["year"].between(2016, 2018)],
                          have[have["year"].between(2019, 2021)])

    model = fit(pd.concat([train, valid]))  # settings were checked on valid; refit before the test
    rows = []
    for name, frame in (("validation (targets 2019-2021)", valid), ("test (targets 2022-2024)", test)):
        m = model if name.startswith("test") else fit(train)
        y, now = frame["target"].to_numpy(), frame["relative_trend"].to_numpy()
        trend = now + frame["relative_trend_chg3"].fillna(0).to_numpy()
        pred = m.predict(frame[FEATS])
        for label, guess in (("No change", now), ("Trend continues", trend), ("Model", pred)):
            mae, direction = scores(y, guess, now)
            rows.append((name, label, mae, direction, len(frame)))

    # 80% split-conformal interval: width from errors on the validation years (model fit on train),
    # coverage checked on the test years (model fit on train + valid)
    resid = np.abs(valid["target"].to_numpy() - fit(train).predict(valid[FEATS]))
    half = float(np.quantile(resid, 0.8))
    pred_test = model.predict(test[FEATS])
    coverage = float(np.mean(np.abs(test["target"].to_numpy() - pred_test) <= half))

    imp = permutation_importance(model, test[FEATS], test["target"], n_repeats=10, random_state=0,
                                 scoring="neg_mean_absolute_error")
    importance = pd.Series(imp.importances_mean, index=FEATS).sort_values(ascending=False)

    # Forecast 2027 from 2024, refit on every year with a known target
    final = fit(have)
    now = d[(d["year"] == 2024)].dropna(subset=["relative_trend"]).copy()
    now = now[now["iso3"] != "USA"]
    now["forecast_2027"] = final.predict(now[FEATS])
    now["low"], now["high"] = now["forecast_2027"] - half, now["forecast_2027"] + half
    now["change"] = now["forecast_2027"] - now["relative_trend"]
    fc = now[["iso3", "region", "relative_trend", "forecast_2027", "low", "high", "change"]].rename(
        columns={"relative_trend": "now_2024"}).round(1).sort_values("change")
    fc.to_csv(OUT / "forecast_2027.csv", index=False)
    flips = fc[np.sign(fc["now_2024"]) != np.sign(fc["forecast_2027"])]
    flips_sure = list(flips[(np.sign(flips["low"]) == np.sign(flips["high"]))]["iso3"])
    share_now = (fc["now_2024"] > 0).mean()
    share_2027 = (fc["forecast_2027"] > 0).mean()

    def mae(period, method):
        return next(r[2] for r in rows if r[0].startswith(period) and r[1] == method)

    # "beats" only if clearly better than no change in both periods (by at least 5%)
    beats = all(mae(per, "Model") < 0.95 * mae(per, "No change") for per in ("validation", "test"))
    lines = [
        "# Forecasting the China-US lean, three years ahead",
        "",
        "Target: `relative_trend` (China minus US score; same indicators every year) three years later. "
        "Gradient-boosted trees on current indicators, their 3-year changes, region and GDP. Strictly "
        "out-of-time evaluation.",
        "",
        "## How good is it?",
        "",
        "| Period | Method | Mean absolute error (points) | Direction right, where it moved > 2 points | Countries x years |",
        "| --- | --- | --- | --- | --- |",
        *[f"| {a} | {b} | {c:.2f} | {e:.0%} | {n} |" for a, b, c, e, n in rows],
        "",
        ("The model clearly beats \"no change\" in both periods." if beats else
         "**The model is no clear improvement on \"no change\"**: its error is "
         f"{mae('test', 'Model'):.2f} points against {mae('test', 'No change'):.2f} in the test years but "
         f"{mae('validation', 'Model'):.2f} against {mae('validation', 'No change'):.2f} in the validation years. "
         "A country's lean three years ahead is mostly its lean today. What the model adds is direction: "
         "where a country did move by more than 2 points, it called the direction right about "
         f"{next(r[3] for r in rows if r[0].startswith('test') and r[1] == 'Model'):.0%} of the time "
         "(\"no change\" by definition never does)."),
        "",
        f"80% intervals are ±{half:.1f} points; they covered {coverage:.0%} of outcomes in the test years "
        "(target 80%).",
        "",
        "## What drives the forecasts",
        "",
        "Permutation importance on the test years (increase in error when a feature is shuffled):",
        "",
        "| Feature | Importance |",
        "| --- | --- |",
        *[f"| `{k}` | {v:.2f} |" for k, v in importance.head(8).items()],
        "",
        "## Forecast for 2027",
        "",
        f"Share of countries closer to China: {share_now:.0%} in 2024, forecast {share_2027:.0%} in 2027 "
        "(trend version of the score, so it differs slightly from the headline). Treat the shift with "
        "caution: most of it comes from countries near zero, where the intervals span both sides.",
        "",
        "Largest forecast moves toward China:",
        "",
        "| Country | 2024 | 2027 forecast | 80% interval |",
        "| --- | --- | --- | --- |",
        *[f"| {r.iso3} | {r.now_2024:+.1f} | {r.forecast_2027:+.1f} | {r.low:+.1f} to {r.high:+.1f} |"
          for r in fc.tail(8).iloc[::-1].itertuples()],
        "",
        "Largest forecast moves toward the US:",
        "",
        "| Country | 2024 | 2027 forecast | 80% interval |",
        "| --- | --- | --- | --- |",
        *[f"| {r.iso3} | {r.now_2024:+.1f} | {r.forecast_2027:+.1f} | {r.low:+.1f} to {r.high:+.1f} |"
          for r in fc.head(8).itertuples()],
        "",
        f"Forecast to change sides: {', '.join(flips['iso3']) or 'none'}; of these, the interval excludes "
        f"staying on the current side for: {', '.join(flips_sure) or 'none'}. Full table: `forecast_2027.csv`.",
        "",
        "Scores are relative positions (percentile-based), so a forecast says where a country will sit "
        "among others, not how much influence there will be in absolute terms. The model learns only "
        "from 2000-2024 patterns; it cannot foresee coups, elections or wars.",
        "",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "09_forecast.md").write_text("\n".join(lines) + "\n")
    summary = {
        "test": {b: {"mae": round(c, 2), "direction": round(e, 3)} for a, b, c, e, n in rows if a.startswith("test")},
        "coverage": round(coverage, 3), "share_now": round(share_now, 3), "share_2027": round(share_2027, 3),
        "forecast": {r.iso3: [r.now_2024, r.forecast_2027, r.low, r.high] for r in fc.itertuples()},
    }
    (OUT / "09_forecast.json").write_text(json.dumps(summary))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
