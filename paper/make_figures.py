"""Figures for the paper, from the built data and analysis results.

    python paper/make_figures.py        # writes paper/figures/*.png

Map figures are captured from the dashboard (paper/capture_maps.cjs), so they match the site.
Colours follow the dashboard: China red, US blue, neutral grey.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "analysis" / "results"
OUT = ROOT / "paper" / "figures"
CHINA, US, GREY, INK, INK2, GRID = "#ec4647", "#257de0", "#9c9c9c", "#191919", "#666666", "#e7e7e7"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left", "figure.dpi": 200,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.08, "lines.linewidth": 2, "lines.solid_capstyle": "round",
})


def names() -> dict:
    return {k: v["name"] for k, v in json.loads((ROOT / "web" / "data" / "countries.json").read_text()).items()}


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print("wrote", name)


def fig_ranking():
    iv = pd.read_csv(RES / "ranking_2021_intervals.csv").head(25)
    n = names()
    fig, ax = plt.subplots(figsize=(6.2, 5.6))
    y = np.arange(len(iv))[::-1]
    ax.hlines(y, iv["rank_p05"], iv["rank_p95"], color=CHINA, alpha=0.35, linewidth=5)
    ax.scatter(iv["rank"], y, color=CHINA, s=28, zorder=3, edgecolor="white", linewidth=1.2)
    ax.set_yticks(y, [n.get(c, c) for c in iv["iso3"]])
    ax.set_xlabel("Rank (dot: published; band: 90% of 1,000 near-equal random weightings)")
    ax.set_xlim(0, 52)
    ax.set_title("The 25 countries most tied to China, 2021")
    ax.grid(axis="y", visible=False)
    save(fig, "fig2_ranking_2021")


def fig_regions():
    idx = pd.read_parquet(ROOT / "data" / "processed" / "index.parquet")
    reg = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet", columns=["iso3", "region"]).drop_duplicates("iso3")
    d = idx.merge(reg).query("iso3 != 'USA'").dropna(subset=["relative_trend"])
    m = d.groupby(["region", "year"])["relative_trend"].mean().unstack(0)
    order = m.loc[2024].sort_values(ascending=False).index
    short = {"Middle East, North Africa, Afghanistan & Pakistan": "Mid. East & N. Africa*",
             "Latin America & Caribbean": "Latin America", "Europe & Central Asia": "Europe & C. Asia",
             "East Asia & Pacific": "East Asia & Pacific", "Sub-Saharan Africa": "Sub-Saharan Africa"}
    fig, axes = plt.subplots(2, 4, figsize=(7.6, 3.8), sharex=True, sharey=True)
    for ax, r in zip(axes.flat, order):
        ax.axhline(0, color="#c2c2c2", linewidth=1)
        ax.plot(m.index, m[r], color=INK)
        ax.fill_between(m.index, 0, m[r], where=m[r] > 0, color=CHINA, alpha=0.15, linewidth=0)
        ax.fill_between(m.index, 0, m[r], where=m[r] < 0, color=US, alpha=0.15, linewidth=0)
        ax.set_title(short.get(r, r), fontsize=8)
        ax.set_xticks([2000, 2012, 2024])
    axes.flat[-1].axis("off")
    axes.flat[-1].text(0, 0.5, "Above 0: closer to China\nBelow 0: closer to the US\n\nTrend score: same\nindicators every year\n\n* incl. Afghanistan, Pakistan",
                       fontsize=8, color=INK2, va="center", transform=axes.flat[-1].transAxes)
    fig.suptitle("China minus US score, average by region, 2000-2024", x=0.01, ha="left", fontweight="bold", fontsize=10)
    save(fig, "fig3_regions")


def fig_synth():
    sc = json.loads((RES / "08_synthetic_control.json").read_text())
    order = ["projects_3y", "finance_pct_gdp_3y", "imports_from_china_share", "china_vote_agree"]
    titles = {"projects_3y": "Chinese projects (3-yr sum)", "finance_pct_gdp_3y": "Chinese finance (pp of GDP)",
              "imports_from_china_share": "Imports from China (pp)", "china_vote_agree": "UN agreement with China"}
    fig, axes = plt.subplots(1, 4, figsize=(8.4, 2.4))
    for ax, k in zip(axes, order):
        s = sc[k]
        ax.axhline(0, color="#c2c2c2", linewidth=1)
        ax.axvline(-0.5, color="#c2c2c2", linewidth=1, linestyle=(0, (3, 3)))
        ax.plot(s["k"], s["gap"], color=CHINA, marker="o", markersize=3.5, markeredgecolor="white", markeredgewidth=0.8)
        ax.set_title(titles[k], fontsize=8.5)
        ax.set_xlabel("Years from switch")
        ptxt = "p < 0.001" if s["p"] < 0.001 else f"p = {s['p']:.3f}"
        ax.text(0.02, 0.95, f"effect {s['effect']:+.{1 if k != 'china_vote_agree' else 3}f}\n{ptxt}\nmedian {s['median']:+.{1 if k != 'china_vote_agree' else 3}f}",
                transform=ax.transAxes, va="top", fontsize=7.5, color=INK2)
    fig.suptitle("Switching from Taipei to Beijing: switchers minus synthetic look-alikes", x=0.01, ha="left",
                 fontweight="bold", fontsize=10)
    fig.tight_layout()
    save(fig, "fig5_synthetic_control")


def fig_iv():
    iv = json.loads((RES / "07_iv_loans_votes.json").read_text())
    rows = [("UN agreement with China", iv["votes_china"], iv["votes_china_trend"]),
            ("Imports from China (share)", iv["imports"], iv["imports_trend"])]
    fig, ax = plt.subplots(figsize=(6.2, 1.9))
    for i, (label, main, trend) in enumerate(rows):
        for j, (est, col, name) in enumerate(((main, INK, "main"), (trend, GREY, "with borrower trend"))):
            y = len(rows) - i - 0.18 * j
            ax.hlines(y, est["lo"], est["hi"], color=col, linewidth=2)
            ax.scatter(est["b"], y, color=col, s=26, zorder=3, edgecolor="white", linewidth=1, label=name if i == 0 else None)
    ax.axvline(0, color="#c2c2c2", linewidth=1)
    ax.set_yticks([2 - 0.09, 1 - 0.09], [r[0] for r in rows])
    ax.set_xlabel("2SLS effect of +1 log-point Chinese lending (previous year), 95% CI")
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    ax.grid(axis="y", visible=False)
    ax.set_title(f"Instrumented effect of Chinese lending (first-stage F = {iv['first_stage_f']})")
    save(fig, "fig4_iv")


def fig_fbic():
    from rajamandala.loaders import fbic

    idx = pd.read_parquet(ROOT / "data" / "processed" / "index.parquet")
    f = fbic.load()
    d = idx[idx["year"] == 2024].merge(f[f["year"] == 2024], on=["iso3", "year"]).dropna(subset=["score", "fbic_chn"])
    d = d[d["iso3"] != "USA"]
    r1, r2 = d["score"].rank(pct=True), d["fbic_chn"].rank(pct=True)
    rho = d["score"].corr(d["fbic_chn"], method="spearman")
    fig, ax = plt.subplots(figsize=(3.6, 3.4))
    ax.scatter(r2 * 100, r1 * 100, s=12, color=INK, alpha=0.55, edgecolor="white", linewidth=0.5)
    ax.plot([0, 100], [0, 100], color="#c2c2c2", linewidth=1)
    ax.set_xlabel("FBIC, China's influence capacity (percentile)")
    ax.set_ylabel("China Influence Index (percentile)")
    ax.set_title(f"Agreement with FBIC, 2024 (ρ = {rho:.2f})")
    save(fig, "fig6_fbic")


def fig_blocs():
    vb = pd.read_csv(RES / "voting_blocs.csv")
    cn = vb[vb["with_china"] >= 0.5].groupby("year").size() - 1  # exclude China itself
    us = vb[vb["with_us"] >= 0.5].groupby("year").size() - 1
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    ax.plot(cn.index, cn.values, color=CHINA)
    ax.plot(us.index, us.values, color=US)
    ax.text(cn.index[-1] + 0.4, cn.values[-1], "China's bloc", color=INK, va="center", fontsize=8)
    ax.text(us.index[-1] + 0.4, us.values[-1], "US bloc", color=INK, va="center", fontsize=8)
    ax.set_xlim(1999.5, 2027.5)
    ax.set_ylabel("Countries (excl. China, US)")
    ax.set_title("Size of each power's UN voting bloc (consensus of 20 community runs)")
    save(fig, "fig7_blocs")


if __name__ == "__main__":
    fig_ranking()
    fig_regions()
    fig_iv()
    fig_synth()
    fig_fbic()
    fig_blocs()
