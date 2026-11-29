"""Case studies (Phase 6): does the index register well-known events?

Five countries with widely reported turning points in their relations with China. For each event,
the relevant indicators are compared in the two years before and the two years after (event year
included in "after"). The events are general context from the public record, not project data; the
numbers are from the panel and index.

    python analysis/12_case_studies.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results"

# iso3, year, event, [(indicator, label, scale, unit)]
EVENTS = [
    ("PAK", 2015, "China-Pakistan Economic Corridor launched (April 2015)",
     [("chinese_loans_gdp", "Chinese loans, % of GDP (5-yr)", 100, "%"), ("bri_projects", "Infrastructure projects (5-yr)", 1, "")]),
    ("PAK", 2017, "Full member of the SCO",
     [("shared_memberships", "China-led memberships", 1, ""), ("arms_imports_china_share", "Arms imports from China", 100, "%")]),
    ("KHM", 2012, "As ASEAN chair, Cambodia's meeting ends without a joint communique over the South China Sea",
     [("unga_vote_similarity", "UN vote agreement with China", 1, ""), ("chinese_loans_gdp", "Chinese loans, % of GDP (5-yr)", 100, "%")]),
    ("KEN", 2014, "China Exim Bank finances the Mombasa-Nairobi standard-gauge railway",
     [("chinese_loans_gdp", "Chinese loans, % of GDP (5-yr)", 100, "%"), ("chinese_debt_share", "China's share of public external debt", 100, "%")]),
    ("KEN", 2024, "Designated a US major non-NATO ally",
     [("us_memberships", "US alliance ties", 1, ""), ("relative_trend", "China-minus-US (trend)", 1, "")]),
    ("LKA", 2007, "China Exim Bank finances Hambantota port",
     [("port_projects", "Chinese port projects (5-yr)", 1, ""), ("chinese_debt_share", "China's share of public external debt", 100, "%")]),
    ("LKA", 2017, "Hambantota port leased to China Merchants Port for 99 years",
     [("chinese_debt_share", "China's share of public external debt", 100, "%"), ("score", "China Influence Index", 1, "")]),
    ("AUS", 2020, "China restricts Australian imports (barley, wine, coal) after Australia's call for a COVID-19 inquiry",
     [("exports_to_china_gdp", "Exports to China, % of GDP", 100, "%"), ("relative_trend", "China-minus-US (trend)", 1, "")]),
    ("AUS", 2021, "AUKUS pact with the UK and US",
     [("us_memberships", "US alliance ties (NATO, major non-NATO ally)", 1, ""), ("relative_trend", "China-minus-US (trend)", 1, "")]),
]


def main() -> None:
    panel = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    idx = pd.read_parquet(ROOT / "data" / "processed" / "index.parquet")
    d = panel.merge(idx[["iso3", "year", "score", "relative_trend"]], how="left")
    rank = idx.dropna(subset=["score"]).assign(rank=lambda x: x.groupby("year")["score"].rank(ascending=False))

    lines = [
        "# Case studies",
        "",
        "Does the index register widely reported turning points? Each row compares the two years before an "
        "event with the event year and the year after. Events are context from the public record; the "
        "numbers are the project's own data.",
        "",
    ]
    for iso3 in dict.fromkeys(e[0] for e in EVENTS):
        r = rank[rank["iso3"] == iso3].set_index("year")
        path = ", ".join(f"{y} {r.at[y, 'score']:.0f} (#{r.at[y, 'rank']:.0f})" for y in (2005, 2010, 2015, 2021) if y in r.index)
        rel = d[(d["iso3"] == iso3)].set_index("year")["relative_trend"]
        lines += [f"## {iso3}", "", f"China Influence Index (rank): {path}. China-minus-US (trend): "
                  + ", ".join(f"{y} {rel.get(y):+.0f}" for y in (2005, 2015, 2024) if pd.notna(rel.get(y))) + ".", "",
                  "| Event | Indicator | Before (2 yrs) | Event year and after | Change |", "| --- | --- | --- | --- | --- |"]
        for c, year, event, inds in EVENTS:
            if c != iso3:
                continue
            x = d[d["iso3"] == iso3].set_index("year")
            for col, label, scale, unit in inds:
                before = x.loc[[year - 2, year - 1], col].mean() * scale
                after_years = [y for y in (year, year + 1) if y in x.index]
                after = x.loc[after_years, col].mean() * scale
                if pd.isna(before) or pd.isna(after):
                    lines.append(f"| {year}: {event} | {label} | – | – | no data |")
                    continue
                f = "{:.1f}" if abs(before) < 100 else "{:.0f}"
                lines.append(f"| {year}: {event} | {label} | {f.format(before)}{unit} | {f.format(after)}{unit} | "
                             f"{after - before:+.1f}{unit} |")
        lines.append("")
    lines += [
        "## What the case studies show",
        "",
        "- **Two index fixes came out of this check.** A first pass showed Australia swinging toward China by "
        "27 points around 2021, the year of AUKUS. The causes were artifacts: (1) a token Chinese arms delivery "
        "(0.03% of Australia's arms imports) ranked above every country with none, so arms shares under 1% now "
        "count as zero, for China and the US alike; (2) RCEP was counted as China-led, but it is an "
        "ASEAN-centred agreement that also includes Japan, Australia and New Zealand, so it no longer counts. "
        "After the fixes Australia stays firmly on the US side (shown above).",
        "- Lending and debt events register clearly where AidData and World Bank debt data cover them "
        "(Pakistan, Kenya, Sri Lanka).",
        "- Membership events register (Pakistan joining the SCO; Kenya's US designation).",
        "- **Gaps found:** AUKUS does not register, because the US alliance indicator counts only NATO and "
        "major non-NATO ally status, and Australia already had the latter. Diplomatic episodes such as "
        "Cambodia's 2012 ASEAN chairmanship barely move UN vote agreement, which is already high and "
        "slow-moving. China's 2020 trade restrictions on Australia do not lower Australia's exports to China "
        "as a share of GDP, because iron ore prices rose at the same time. These are limits of the indicators, "
        "listed for a later version: AUKUS and the Quad as US-side memberships; event data (GDELT) for "
        "diplomatic episodes.",
        "",
    ]
    (OUT / "12_case_studies.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
