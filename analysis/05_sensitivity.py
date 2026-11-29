"""How much does the ranking depend on the choices behind it? (Phase 3)

For the latest full year (2021), compare the published ranking (equal weights, percentile ranks)
with rankings built under alternative choices, and give every country a rank interval from
1,000 random weightings.

    python analysis/05_sensitivity.py

Outputs: analysis/results/05_sensitivity.md, analysis/results/ranking_2021_intervals.csv
"""

from pathlib import Path

import pandas as pd

from rajamandala.dimensions import DIMENSIONS
from rajamandala.index import build_index, dimension_scores, monte_carlo_ranks, normalize, pca_weights

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"
YEAR = 2021
MIN_DIMS = 4
TOP = 20


def ranks(scores: pd.DataFrame) -> pd.Series:
    s = scores[scores["year"] == YEAR].dropna(subset=["score"]).set_index("iso3")["score"]
    return s.rank(ascending=False, method="min")


def compare(base: pd.Series, alt: pd.Series) -> dict:
    both = pd.concat([base, alt], axis=1, keys=["a", "b"]).dropna()
    top_a = set(both.nsmallest(TOP, "a").index)
    top_b = set(both.nsmallest(TOP, "b").index)
    shift = (both["a"] - both["b"]).abs()
    return {
        "spearman": both["a"].corr(both["b"], method="spearman"),
        "top20_kept": len(top_a & top_b),
        "median_shift": shift.median(),
        "max_shift": shift.max(),
        "max_shift_country": shift.idxmax(),
        "n": len(both),
    }


def main() -> None:
    panel = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    panel = panel[~panel["open_registry"]]
    base = ranks(build_index(panel, min_dims=MIN_DIMS))

    rows = []

    # 1. Weights: data-driven (first principal component) instead of equal
    dims = dimension_scores(normalize(panel))
    w = pca_weights(dims[dims["year"] == YEAR])
    pca = build_index(panel, scheme="pca", min_dims=MIN_DIMS)
    rows.append(("PCA weights instead of equal", compare(base, ranks(pca))))

    # 2. Normalization: min-max (after logs) instead of percentile ranks
    mm = build_index(panel, normalization="minmax", min_dims=MIN_DIMS)
    rows.append(("Min-max scaling instead of percentile ranks", compare(base, ranks(mm))))

    # 3. Leave one dimension out
    for d in DIMENSIONS:
        spec = {k: v for k, v in DIMENSIONS.items() if k != d}
        alt = build_index(panel, spec=spec, min_dims=MIN_DIMS - 1)
        rows.append((f"Without the {d.replace('_', ' ')} dimension", compare(base, ranks(alt))))

    # 4. Leave one indicator out (indicators with data in the year)
    have = [i.name for inds in DIMENSIONS.values() for i in inds
            if i.name in panel and panel.loc[panel["year"] == YEAR, i.name].notna().any()]
    loio = []
    for name in have:
        spec = {k: [i for i in v if i.name != name] for k, v in DIMENSIONS.items()}
        spec = {k: v for k, v in spec.items() if v}
        loio.append((name, compare(base, ranks(build_index(panel, spec=spec, min_dims=MIN_DIMS - 1)))))

    # 5. Rank intervals from 1,000 random weightings (Dirichlet, all weights equally likely)
    # alpha=5: weights stay near equal (each mostly 0.05-0.25) -- the published intervals.
    # alpha=1: any weighting is possible -- a stress test.
    mc = monte_carlo_ranks(dims, YEAR, n=1000, seed=7, min_dims=MIN_DIMS, alpha=5.0)
    wide = monte_carlo_ranks(dims, YEAR, n=1000, seed=7, min_dims=MIN_DIMS, alpha=1.0)
    mc = mc.merge(base.rename("rank").reset_index(), on="iso3", how="left")
    mc = mc.merge(wide.rename(columns={"rank_median": "any_median", "rank_p05": "any_p05", "rank_p95": "any_p95"}),
                  on="iso3", how="left")
    mc["width"] = mc["rank_p95"] - mc["rank_p05"]
    mc["any_width"] = mc["any_p95"] - mc["any_p05"]
    mc = mc.sort_values("rank")
    mc[["iso3", "rank", "rank_median", "rank_p05", "rank_p95", "width", "any_p05", "any_p95", "any_width"]].to_csv(
        OUT / f"ranking_{YEAR}_intervals.csv", index=False)

    # 6. Stability over time: rank correlation with the previous year
    full = build_index(panel, min_dims=MIN_DIMS)
    yearly = {y: full[full["year"] == y].dropna(subset=["score"]).set_index("iso3")["score"] for y in range(2001, 2022)}
    stab = {y: yearly[y].corr(yearly[y - 1], method="spearman") for y in range(2002, 2022) if y - 1 in yearly}

    # ---------- report ----------
    def line(label, c):
        return (f"| {label} | {c['spearman']:.3f} | {c['top20_kept']}/20 | {c['median_shift']:.0f} | "
                f"{c['max_shift']:.0f} ({c['max_shift_country']}) |")

    head = "| Change | Rank correlation with published | Top 20 kept | Median rank shift | Largest shift |\n| --- | --- | --- | --- | --- |"
    top_mc = mc.head(15)
    worst = min(rows, key=lambda r: r[1]["spearman"])
    narrow_top = (mc.head(10)["rank_p95"] <= 20).mean()
    lines = [
        f"# Sensitivity of the {YEAR} ranking",
        "",
        f"Published ranking: equal weights across the 8 dimensions, percentile ranks, at least "
        f"{MIN_DIMS} dimensions with data ({len(base)} countries).",
        "",
        f"**Summary.** Every alternative keeps a rank correlation of at least {worst[1]['spearman']:.2f} "
        f"with the published ranking (lowest: {worst[0].lower()}). Under 1,000 random weightings, "
        f"{narrow_top:.0%} of the top 10 stay inside the top 20 in at least 90% of draws when weights "
        f"stay near equal; letting any weighting happen widens the intervals a lot (median width "
        f"{mc['any_width'].median():.0f} places vs {mc['width'].median():.0f}).",
        "",
        "## Alternative choices",
        "",
        head,
        *[line(label, c) for label, c in rows],
        "",
        "PCA weights used: " + ", ".join(f"{k} {v:.2f}" for k, v in w.sort_values(ascending=False).items()) + ".",
        "",
        "## Leaving out one indicator at a time",
        "",
        head,
        *[line(f"Without `{n}`", c) for n, c in sorted(loio, key=lambda x: x[1]["spearman"])],
        "",
        "## Rank intervals from 1,000 random weightings (top 15)",
        "",
        "Each draw gives the 8 dimensions random weights that sum to 1. **Near-equal** weights come "
        "from Dirichlet(5): each weight mostly between 0.05 and 0.25. **Any weights** come from "
        "Dirichlet(1): one dimension can take most of the weight, a stress test. Intervals are the 5th "
        f"to 95th percentile of the rank across draws. Full table: `ranking_{YEAR}_intervals.csv`.",
        "",
        "| Rank | Country | Median rank (near-equal) | 90% interval, near-equal weights | 90% interval, any weights |",
        "| --- | --- | --- | --- | --- |",
        *[f"| {int(r['rank'])} | {r['iso3']} | {r['rank_median']:.0f} | {r['rank_p05']:.0f}-{r['rank_p95']:.0f} | "
          f"{r['any_p05']:.0f}-{r['any_p95']:.0f} |" for _, r in top_mc.iterrows()],
        "",
        f"Median interval width across all countries: {mc['width'].median():.0f} places with near-equal "
        f"weights, {mc['any_width'].median():.0f} with any weights. Widest (near-equal): "
        f"{mc.loc[mc['width'].idxmax(), 'iso3']} ({mc['width'].max():.0f} places), a country whose "
        "dimension scores are very uneven, so its rank depends on which dimensions are weighted most.",
        "",
        "## Stability over time",
        "",
        "Rank correlation of each year's index with the previous year's: "
        + ", ".join(f"{y} {v:.2f}" for y, v in stab.items() if y % 3 == 0 or y == 2021) + ". "
        f"Range {min(stab.values()):.2f}-{max(stab.values()):.2f}.",
        "",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "05_sensitivity.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
