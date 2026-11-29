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
rajamandala/   core library: dimensions, index scoring, network analytics, source registry
pipeline/      loaders that download raw data (Phase 1)
data/raw/      untouched downloads (not committed)
analysis/      notebooks, one per research question (Phase 4-5)
api/           FastAPI service (Phase 7)
web/           React dashboard (Phase 7)
paper/         the write-up (Phase 8)
tests/         pytest suite
```

## Quick start

```bash
pip install -e ".[dev]"
pytest
```

```python
from rajamandala.index import build_index, monte_carlo_ranks
scores = build_index(panel, scheme="pca")   # panel: iso3, year, one column per indicator
```

## Status

Phase 0. The index and network modules work and are tested on synthetic data; real data loaders come next.
