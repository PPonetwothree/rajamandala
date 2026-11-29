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
python -m rajamandala.build              # downloads ~200 MB, then builds (about 5 minutes)
python analysis/01_loans_and_votes.py
python analysis/02_ranking.py
pytest
```

## Data loaded so far (Phase 1)

| Source | Gives | Years |
| --- | --- | --- |
| UN General Assembly voting (Voeten et al., Harvard Dataverse) | Vote agreement for every pair of countries | 2000-2024 |
| AidData Global Chinese Development Finance 3.0 | 20,985 Chinese loans and grants | 2000-2021 |
| UN Comtrade (public API) | China's trade with every partner | 2000-2024 |
| World Bank WDI | GDP, merchandise trade, population | 2000-2024 |

Built so far: a panel of 216 economies x 25 years and a 4-layer network
(economic, financial, infrastructure, diplomatic) with 462,139 edges.

## First results

**2021 ranking** (4 of 8 dimensions; full table in `analysis/results/ranking_2021.csv`):
Cambodia, Laos, Tajikistan, Guinea and Pakistan score highest; Russia is 26th, Iran 31st,
India 100th, and the US and UK are near the bottom.

**Do Chinese loans buy UN votes?** Countries that borrow more from China do vote more like
China. But when a given country's borrowing rises, its voting does not follow (country
fixed effects, 135 countries, 2001-2021). This fits China lending to countries that are
already aligned, rather than loans buying votes. Details: `analysis/results/01_loans_and_votes.md`.

## Data decisions

- **Rank normalization.** Each indicator is a percentile rank within its year, so one
  extreme value cannot squash every other country.
- **Open ship registries** (Marshall Islands, Liberia, Panama) are kept in the data but left
  out of rankings: Chinese "exports" and "loans" there are mostly ships registered under their flag.
- **Countries outside AidData** (high-income) get 0 Chinese development finance, flagged
  in `aiddata_covered`.
- **Trade is mirror data**: China reports both directions, so every country is measured the same way.

## Status

Phase 1 in progress: 4 of about 16 sources loaded. Next: SIPRI arms transfers, memberships,
Taiwan recognition switches, then the US index.
