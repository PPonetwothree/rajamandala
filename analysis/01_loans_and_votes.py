"""Do Chinese loans precede closer UN voting with China?

Panel regression, 2001-2021, countries covered by AidData (low- and middle-income).

    vote_agree_with_China[i,t] = b * log(1 + loans_5y / GDP %)[i,t-1] + c * log GDP[i,t] + country FE + year FE

Country fixed effects remove everything constant about a country (region, ideology, history);
year fixed effects remove global shocks. Standard errors are clustered by country.
This is an association, not yet a causal estimate (the instrument comes in Phase 5).

    python analysis/01_loans_and_votes.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"


def prepare() -> pd.DataFrame:
    p = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    p = p[p["aiddata_covered"] & ~p["open_registry"] & p["year"].between(2000, 2021)].copy()
    p = p.sort_values(["iso3", "year"])
    p["loans_pct_gdp"] = 100 * p["chinese_loans_gdp"]
    p["log_loans"] = np.log1p(p["loans_pct_gdp"])
    p["log_loans_lag"] = p.groupby("iso3")["log_loans"].shift(1)
    p["log_gdp"] = np.log(p["gdp_usd"])
    p["china_minus_us"] = p["china_vote_agree"] - p["us_vote_agree"]
    return p


def fit(p: pd.DataFrame, outcome: str, country_fe: bool = True):
    cols = [outcome, "log_loans_lag", "log_gdp", "iso3", "year"]
    d = p.dropna(subset=cols)
    fe = " + C(iso3)" if country_fe else ""
    model = smf.ols(f"{outcome} ~ log_loans_lag + log_gdp{fe} + C(year)", data=d)
    res = model.fit(cov_type="cluster", cov_kwds={"groups": d["iso3"].astype("category").cat.codes})
    return res, d


def main() -> None:
    p = prepare()
    lines = ["# Do Chinese loans precede closer UN voting with China?", ""]
    rows = []
    for outcome, label in (
        ("china_vote_agree", "Agreement with China"),
        ("us_vote_agree", "Agreement with the US"),
        ("china_minus_us", "China minus US agreement"),
    ):
        res, d = fit(p, outcome)
        b, se, pv = res.params["log_loans_lag"], res.bse["log_loans_lag"], res.pvalues["log_loans_lag"]
        lo, hi = res.conf_int().loc["log_loans_lag"]
        rows.append((label, b, lo, hi, pv, int(res.nobs), d["iso3"].nunique()))

    lines += [
        "| Outcome | Effect of +1 log-point loans/GDP (t-1) | 95% CI | p-value | Obs | Countries |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for label, b, lo, hi, pv, n, k in rows:
        lines.append(f"| {label} | {b:+.4f} | [{lo:+.4f}, {hi:+.4f}] | {pv:.3f} | {n} | {k} |")

    pooled, _ = fit(p, "china_vote_agree", country_fe=False)
    pb, (plo, phi), ppv = (
        pooled.params["log_loans_lag"], pooled.conf_int().loc["log_loans_lag"], pooled.pvalues["log_loans_lag"]
    )
    lines += [
        f"| Agreement with China, between countries (no country FE) | {pb:+.4f} | [{plo:+.4f}, {phi:+.4f}] "
        f"| {ppv:.3f} | {int(pooled.nobs)} | — |",
    ]

    # what a typical change means: going from no loans to the 75th percentile
    q75 = p.loc[p["loans_pct_gdp"] > 0, "loans_pct_gdp"].quantile(0.75)
    b_china = rows[0][1]
    lines += [
        "",
        f"Reading: moving from no Chinese loans to the 75th percentile among borrowers "
        f"({q75:.1f}% of GDP over 5 years) is associated with a change of "
        f"{b_china * np.log1p(q75):+.3f} in the next year's vote agreement with China "
        f"(agreement runs 0-1).",
        "",
        "Interpretation: countries that borrow more from China vote more like China (between-country row), "
        "but when a given country's borrowing rises, its voting does not follow (fixed-effects rows). "
        "That pattern fits China lending to already-aligned countries (selection) rather than loans "
        "buying votes. Phase 5's instrument and event studies test this properly.",
        "",
        "Model: OLS with country and year fixed effects, log GDP control, SEs clustered by country. "
        "Association only; see Phase 5 for the causal design.",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "01_loans_and_votes.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
