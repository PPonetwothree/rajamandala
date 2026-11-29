"""Does Chinese lending *cause* closer UN voting? An instrumental-variable test (Phase 5).

Result 2 found that countries borrowing more from China vote more like China, but that a
country's voting does not follow its own borrowing. Fixed effects alone cannot rule out reverse
causality (China lends more to countries that are moving its way) or shocks hitting both.

Instrument, adapted from Dreher, Fuchs, Parks, Strange and Tierney (2021, "Aid, China, and
Growth", AEJ: Economic Policy, whose main specification uses China's steel production as the
capacity shifter): China's lending capacity shifts with its foreign-exchange reserves, for
reasons unrelated to any one borrower. Countries that borrow from China in most
years are more exposed to those shifts. So

    z[i,t] = log(China's reserves[t-2]) x p[i]
    p[i]   = share of years 2000-2021 in which country i received any Chinese loan

predicts lending to i in year t-1. With country and year fixed effects, only the interaction
identifies the effect. Robustness: add a separate linear trend for frequent vs rare borrowers
(p[i] x year), which absorbs any slow drift that differs with exposure.

    python analysis/07_iv_loans_votes.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from linearmodels.iv import IV2SLS

from rajamandala.loaders import worldbank

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"


def prepare() -> pd.DataFrame:
    p = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    p = p[p["aiddata_covered"] & ~p["open_registry"] & p["year"].between(2000, 2021)].copy()
    p = p.sort_values(["iso3", "year"])

    reserves = worldbank.load().query("iso3 == 'CHN'").set_index("year")["reserves_usd"]
    p["log_res_lag2"] = np.log(p["year"].sub(2).map(reserves))

    p["loans_pct_gdp"] = 100 * p["loans_usd"] / p["gdp_usd"]
    p["log_loans"] = np.log1p(p["loans_pct_gdp"])
    p["log_loans_lag"] = p.groupby("iso3")["log_loans"].shift(1)
    p["p_borrow"] = p.groupby("iso3")["loans_usd"].transform(lambda s: (s > 0).mean())
    p["z"] = p["log_res_lag2"] * p["p_borrow"]
    p["p_trend"] = p["p_borrow"] * (p["year"] - 2000)
    p["log_gdp"] = np.log(p["gdp_usd"])
    p["china_minus_us"] = p["china_vote_agree"] - p["us_vote_agree"]
    return p


def fit(p: pd.DataFrame, outcome: str, trend: bool):
    extra = " + p_trend" if trend else ""
    cols = [outcome, "log_loans_lag", "z", "log_gdp", "iso3", "year"] + (["p_trend"] if trend else [])
    d = p.dropna(subset=cols).copy()
    d["year_c"] = d["year"].astype(str)
    clusters = d["iso3"].astype("category").cat.codes
    exog = f"1 + log_gdp{extra} + C(iso3) + C(year_c)"
    ols = IV2SLS.from_formula(f"{outcome} ~ {exog} + log_loans_lag", d).fit(cov_type="clustered", clusters=clusters)
    iv = IV2SLS.from_formula(f"{outcome} ~ {exog} + [log_loans_lag ~ z]", d).fit(cov_type="clustered", clusters=clusters)
    return ols, iv, d


def row(label, res, name="log_loans_lag"):
    b, lo, hi = res.params[name], *res.conf_int().loc[name]
    return f"| {label} | {b:+.4f} | [{lo:+.4f}, {hi:+.4f}] | {res.pvalues[name]:.3f} | {int(res.nobs)} |"


def main() -> None:
    p = prepare()
    outcomes = {
        "china_vote_agree": "UN vote agreement with China",
        "us_vote_agree": "UN vote agreement with the US",
        "china_minus_us": "China minus US agreement",
        "imports_from_china_share": "Share of imports from China (check: should respond)",
    }
    lines = [
        "# Does Chinese lending cause closer UN voting? (instrumental variables)",
        "",
        "Instrument: log of China's foreign-exchange reserves two years earlier x the share of years a "
        "country borrows from China (Dreher et al. 2021). Country and year fixed effects, log GDP control, "
        "standard errors clustered by country. Treatment: log(1 + Chinese loan commitments as % of GDP), "
        "previous year. AidData-covered countries, 2002-2021.",
        "",
    ]
    summary = {}
    for trend in (False, True):
        title = "With a separate trend by borrowing frequency" if trend else "Main specification"
        lines += [f"## {title}", "", "| Outcome / estimator | Effect of +1 log-point loans | 95% CI | p-value | Obs |",
                  "| --- | --- | --- | --- | --- |"]
        for o, label in outcomes.items():
            ols, iv, d = fit(p, o, trend)
            fs = iv.first_stage.diagnostics.loc["log_loans_lag"]
            lines += [row(f"{label}: fixed effects (OLS)", ols), row(f"{label}: instrumented (2SLS)", iv)]
            summary[(o, trend)] = (iv, fs)
        fs = summary[("china_vote_agree", trend)][1]
        lines += ["", f"First stage (vote sample): partial F = {fs['f.stat']:.1f}, partial R² = {fs['partial.rsquared']:.3f}. "
                  "An F above 10 means the instrument predicts lending well enough to be used.", ""]

    iv_main, fs_main = summary[("china_vote_agree", False)]
    b = iv_main.params["log_loans_lag"]
    lo, hi = iv_main.conf_int().loc["log_loans_lag"]
    q75 = p.loc[p["loans_pct_gdp"] > 0, "loans_pct_gdp"].quantile(0.75)
    weak = fs_main["f.stat"] < 10
    lines += [
        "## Reading",
        "",
        f"Instrumented effect on agreement with China: {b:+.4f} per log-point of lending "
        f"(95% CI {lo:+.4f} to {hi:+.4f}). Moving a country from no Chinese loans to the 75th "
        f"percentile among borrowers ({q75:.1f}% of GDP in a year) would shift next year's agreement "
        f"by {b * np.log1p(q75):+.3f} on a 0-1 scale. The upper end of the interval rules out an "
        f"increase of more than {max(hi, 0) * np.log1p(q75):.3f} (for scale: one country's agreement "
        f"with China moves by about {p.groupby('iso3')['china_vote_agree'].diff().abs().median():.3f} "
        "in a typical year).",
        "",
        ("**Caution: the instrument is weak here** (first-stage F below 10), so the 2SLS estimates are "
         "imprecise and should not be read as precise nulls." if weak else
         "The instrument is strong (first-stage F above 10)."),
        "",
        "The imports row checks that the design can detect an effect where one is expected: lending for "
        "Chinese-built projects should pull in imports from China. It does in the main specification "
        f"({summary[('imports_from_china_share', False)][0].params['log_loans_lag']:+.3f}, p = "
        f"{summary[('imports_from_china_share', False)][0].pvalues['log_loans_lag']:.3f}) but not once the "
        "borrowing-frequency trend is added, so part of the main-specification variation reflects frequent "
        "borrowers trending differently. Read the vote results with that in mind: neither specification "
        "finds that lending raises agreement with China.",
        "",
        "Assumption: China's reserves affect a country's UN voting only through Chinese lending, and "
        "frequent and rare borrowers would otherwise have moved in parallel (the trend specification "
        "relaxes this). Neither can be proven; both are standard in this literature.",
        "",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "07_iv_loans_votes.md").write_text("\n".join(lines) + "\n")

    def est(o, trend):
        r = summary[(o, trend)][0]
        lo_, hi_ = r.conf_int().loc["log_loans_lag"]
        return {"b": round(float(r.params["log_loans_lag"]), 4), "lo": round(float(lo_), 4),
                "hi": round(float(hi_), 4), "p": round(float(r.pvalues["log_loans_lag"]), 3)}

    (OUT / "07_iv_loans_votes.json").write_text(json.dumps({
        "first_stage_f": round(float(fs_main["f.stat"]), 1),
        "votes_china": est("china_vote_agree", False), "votes_china_trend": est("china_vote_agree", True),
        "imports": est("imports_from_china_share", False), "imports_trend": est("imports_from_china_share", True),
        "max_increase_at_p75": round(float(max(hi, 0) * np.log1p(q75)), 3),
    }, indent=1))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
