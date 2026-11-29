# Rajamandala

**राजमण्डल — "the circle of states."** In Kautilya's *Arthashastra*, the rajamandala is the ring of states around a central power: neighbours, allies, rivals and the states beyond them. This project builds that circle around China with data.

Rajamandala is a **China Influence Index**. It scores about 190 countries from 0 to 100 for each year from 2000 to 2025, across 8 dimensions of influence. Each dimension is also a layer of a multilayer network, so the project produces both a ranking and a graph. A US index built the same way gives the headline measure: China's influence relative to America's.

## The 8 dimensions

| Dimension | Example indicators |
| --- | --- |
| Economic | Imports from China as % of total; exports to China as % of GDP |
| Financial | Chinese loans as % of GDP; Chinese share of external debt; FDI |
| Infrastructure | BRI projects; ports built or run by Chinese firms |
| Technology | Huawei/ZTE 5G contracts; safe-city deals; undersea cables |
| Security | Arms imports from China; joint exercises |
| Diplomatic | UN General Assembly vote similarity; high-level visits; partnership tier |
| Institutional | Shared SCO, BRICS+, AIIB, RCEP, FOCAC memberships |
| Soft power | Confucius Institutes; students in China; media tone |

## Roadmap

| Phase | Weeks | Gate |
| --- | --- | --- |
| 0 · Scoping and setup | 1–2 | Research design, indicator list, repo builds in CI |
| 1 · Data acquisition | 3–5 | Every source downloads with one command |
| 2 · Cleaning and knowledge graph | 6–8 | Data tests pass, data dictionary written |
| 3 · Building the index | 9–11 | 2025 ranking with intervals, reproducible methods note |
| 4 · Multilayer network analytics | 12–14 | One finding and chart per research question |
| 5 · Causal inference, ML, NLP | 15–18 | Each causal claim has an estimate, interval and robustness check |
| 6 · Validation and robustness | 19–20 | Validation report |
| 7 · Interactive dashboard | 21–23 | Loads in under 3 seconds, works on phones |
| 8 · Paper and launch | 24 | Paper, dataset with a DOI, open code, demo video |

Phases 0–4 are the minimum version. The full plan is in [docs/PLAN.md](docs/PLAN.md).

## Repository layout

```
rajamandala/            core library: dimensions, index scoring, network analytics
rajamandala/loaders/    one module per source: download() raw files, load() tidy table
rajamandala/build.py    raw files -> data/processed/{panel,edges,index}.parquet
data/raw/               untouched downloads (not committed)
analysis/               one script per research question; results in analysis/results/
api/  web/  paper/      Phases 7-8
tests/                  pytest suite
```

## Quick start

```bash
pip install -e ".[dev,analysis]"
python -m rajamandala.build              # downloads ~200 MB, then builds (about 10 minutes)
python analysis/01_loans_and_votes.py
python analysis/02_ranking.py
python analysis/03_china_vs_us.py
python analysis/04_taiwan_switches.py
pytest
```

## Data loaded so far (Phase 1)

| Source | Gives | Years |
| --- | --- | --- |
| UN General Assembly voting (Voeten et al., Harvard Dataverse) | Vote agreement for every pair of countries | 2000-2024 |
| AidData Global Chinese Development Finance 3.0 | 20,985 Chinese loans and grants | 2000-2021 |
| UN Comtrade (public API) | China's and the US's trade with every partner | 2000-2024 |
| SIPRI Arms Transfers Database | Major arms deliveries from China, the US and all suppliers | 2000-2024 |
| World Bank WDI | GDP, merchandise trade, population, region | 2000-2024 |
| Memberships (`rajamandala/reference/memberships.csv`) | SCO, BRICS, AIIB, RCEP, FOCAC; NATO, major non-NATO allies | 2000-2025 |
| Taiwan recognition (`rajamandala/reference/taiwan_recognition.csv`) | Every spell of recognizing Taipei | 2000-2025 |

The two reference tables are built by `tools/make_reference.py` (needs the `tools` extra) from their source pages; every
row carries its source URL. AIIB joining years are not on the source, so members are counted
from the bank's founding (2016).

China index: 6 of 8 dimensions live (economic, financial, infrastructure, security, diplomatic,
institutional). US index: the 4 with comparable data (economic, security, diplomatic,
institutional). The network has 5 layers and 463,993 edges.

## Results so far

All result files are in `analysis/results/`.

**1. 2021 ranking** (6 dimensions; `ranking_2021.csv`). Pakistan, Tajikistan, Guinea, Cambodia
and Senegal score highest. Russia is 9th, Iran 57th, India 70th, Australia 101st, the UK
166th and the US 193rd of 213.

**2. Do Chinese loans buy UN votes?** (`01_loans_and_votes.md`) Countries that borrow more from
China vote more like China, but when a given country's borrowing rises its voting does not
follow (country fixed effects, 135 countries, 2001-2021). This fits China lending to countries
that are already aligned, rather than loans buying votes.

**3. China vs US** (`03_china_vs_us.md`, same 4 dimensions for both). In 2024, 58% of 201
countries sit closer to China than to the US. Sub-Saharan Africa tilts most to China; East
Asia and the Pacific moved furthest toward China since 2012. Uzbekistan, Russia and Tajikistan
shifted most toward China since 2000; new NATO members (Lithuania, Slovakia, Slovenia, Croatia)
and newly designated US allies (Kuwait, Kenya, Qatar, Tunisia) shifted most toward the US.

**4. Switching recognition from Taipei to Beijing** (`04_taiwan_switches.md`, 17 switches
2003-2021). Switchers already voted slightly more like China before switching, and that did not
change. What changed was money and trade: Chinese loans went from about 0.9% of GDP a year below
comparable countries to about average, and the share of imports from China roughly doubled
relative to other countries, peaking three years after the switch.

All four are descriptive or associational; Phase 5 adds the causal designs.

## Data decisions

- **Rank normalization.** Each indicator is a percentile rank within its year, so one
  extreme value cannot squash every other country. Yes/no indicators (recognizing Beijing)
  are used as 0/1.
- **Open ship registries** (Marshall Islands, Liberia, Panama) are kept in the data but left
  out of rankings: Chinese "exports" and "loans" there are mostly ships registered under their flag.
- **Countries outside AidData** (high-income) get 0 Chinese development finance, flagged
  in `aiddata_covered`.
- **Countries not in SIPRI** imported no major arms: their arms shares are 0.
- **New states** (Timor-Leste, Montenegro, Kosovo, South Sudan) have no rows before independence.
- **Minimum data.** A China index score needs at least 4 dimensions with data; the
  like-for-like China and US scores need 3 of 4.
- **Trade is mirror data**: China (and the US) report both directions, so every country is
  measured the same way.

## Status

Phase 1: 7 sources loaded. Still to add: Chinese debt and FDI, ports, technology
(Huawei/5G), joint exercises, high-level visits, soft power (Confucius Institutes, students,
media tone). Next after that: Phase 2's data tests, then Phase 3's sensitivity analysis.
