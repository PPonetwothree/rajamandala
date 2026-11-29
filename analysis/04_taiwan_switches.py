"""What happens around a switch of recognition from Taipei to Beijing?

Event study: for each country that switched between 2003 and 2021, line up the years from
5 before to 5 after the switch (year 0 = switch year) and compare with the same years for
countries that did not switch (difference against the yearly mean of non-switchers).

Outcomes: UN vote agreement with China, share of imports from China, Chinese loan commitments.

    python analysis/04_taiwan_switches.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"
REF = ROOT / "rajamandala" / "reference" / "taiwan_recognition.csv"
WINDOW = range(-5, 6)


def switches() -> pd.DataFrame:
    t = pd.read_csv(REF)
    s = t[t["to_year"].between(2003, 2021)][["iso3", "to_year"]].rename(columns={"to_year": "switch_year"})
    s["switch_year"] = s["switch_year"].astype(int)
    return s.drop_duplicates("iso3", keep="last")


OUTCOMES = {
    "china_vote_agree": "UN vote agreement with China (0-1)",
    "imports_from_china_share": "Share of imports from China",
    "loans_pct_gdp": "Chinese loan commitments that year (% of GDP)",
}


def event_study() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (switches, rows): one row per switcher and year relative to the switch (k)."""
    p = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    p["loans_pct_gdp"] = 100 * p["loans_usd"] / p["gdp_usd"]
    outcomes = OUTCOMES
    s = switches()
    ever_roc = set(pd.read_csv(REF)["iso3"])
    # comparison group: never recognized Taipei; for loans, only countries AidData covers
    control = p[~p["iso3"].isin(ever_roc)].copy()
    control.loc[~control["aiddata_covered"], "loans_pct_gdp"] = float("nan")
    base = control.groupby("year")[list(outcomes)].mean()

    rows = []
    for ev in s.itertuples():
        c = p[p["iso3"] == ev.iso3].set_index("year")
        for k in WINDOW:
            y = ev.switch_year + k
            if y in c.index and y in base.index:
                rows.append({"iso3": ev.iso3, "k": k, **{o: c.at[y, o] - base.at[y, o] for o in outcomes}})
    return s, pd.DataFrame(rows)


def main() -> None:
    outcomes = OUTCOMES
    s, e = event_study()

    summary = e.groupby("k")[list(outcomes)].agg(["mean", "count"])
    lines = [
        "# Switching recognition from Taipei to Beijing",
        "",
        f"Switchers 2003-2021 ({len(s)}): " + ", ".join(f"{r.iso3} {r.switch_year}" for r in s.itertuples()),
        "",
        "Values are differences from the average of countries that never recognized Taipei, by years "
        "relative to the switch (0 = switch year). Loans are compared only with countries "
        "AidData covers, and end in 2021.",
        "",
    ]
    for o, label in outcomes.items():
        col = summary[o].rename(columns={"mean": "difference", "count": "countries"})
        before = e.loc[e["k"].between(-5, -1), o].mean()
        after = e.loc[e["k"].between(0, 5), o].mean()
        lines += [
            f"## {label}",
            "",
            f"Average difference, 5 years before: {before:+.3f}; switch year and 5 after: {after:+.3f} "
            f"(change {after - before:+.3f}).",
            "",
            col.round(3).reset_index().to_markdown(index=False),
            "",
        ]
    lines.append(
        "Descriptive only: switchers differ from other countries in many ways; Phase 5 adds "
        "synthetic controls for a causal estimate."
    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "04_taiwan_switches.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
