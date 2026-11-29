"""China vs US: where is each power's influence stronger, and how has that shifted since 2000?

Both indices are built from the same 4 dimensions (economic, security, diplomatic, institutional)
with the same method, so `relative` = China score - US score is like for like.
Positive = closer to China, negative = closer to the US.

    python analysis/03_china_vs_us.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"
FIRST, LAST = 2000, 2024


def main() -> None:
    idx = pd.read_parquet(ROOT / "data" / "processed" / "index.parquet")
    panel = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet", columns=["iso3", "year", "region"])
    d = idx.merge(panel, how="left").dropna(subset=["relative"])
    d = d[d["iso3"] != "USA"]

    last = d[d["year"] == LAST].sort_values("relative", ascending=False)
    last[["iso3", "region", "china_common", "us_common", "relative"]].round(1).to_csv(
        OUT / f"china_vs_us_{LAST}.csv", index=False
    )
    tilt = (last["relative"] > 0).mean()

    change = (
        d[d["year"].isin([FIRST, LAST])]
        .pivot_table(index="iso3", columns="year", values="relative")
        .dropna()
    )
    change["shift"] = change[LAST] - change[FIRST]
    change = change.sort_values("shift", ascending=False)

    by_region = (
        d[d["year"].isin([FIRST, 2012, LAST])]
        .groupby(["region", "year"])["relative"].mean().unstack().round(1)
        .sort_values(LAST, ascending=False)
    )

    lines = [
        "# China vs US influence",
        "",
        f"Same 4 dimensions for both (economic, security, diplomatic, institutional). "
        f"`relative` = China score - US score; > 0 means closer to China.",
        "",
        f"In {LAST}, **{tilt:.0%}** of {len(last)} countries sit closer to China than to the US.",
        "",
        f"## Closest to China, {LAST}",
        "",
        last.head(10)[["iso3", "region", "china_common", "us_common", "relative"]].round(1).to_markdown(index=False),
        "",
        f"## Closest to the US, {LAST}",
        "",
        last.tail(10).iloc[::-1][["iso3", "region", "china_common", "us_common", "relative"]].round(1).to_markdown(index=False),
        "",
        "## Average relative score by region",
        "",
        by_region.to_markdown(),
        "",
        f"## Biggest shifts toward China, {FIRST}-{LAST}",
        "",
        change.head(10).round(1).reset_index().to_markdown(index=False),
        "",
        f"## Biggest shifts toward the US, {FIRST}-{LAST}",
        "",
        change.tail(10).iloc[::-1].round(1).reset_index().to_markdown(index=False),
        "",
        "Scores are percentile-based within each year, so they compare countries with each other, "
        "not absolute amounts of influence over time.",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "03_china_vs_us.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
