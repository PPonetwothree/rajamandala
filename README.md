# Rajamandala

**राजमण्डल — "the circle of states."** In Kautilya's *Arthashastra*, the rajamandala is the ring of states around a central power: neighbours, allies, rivals and the states beyond them. This project builds that circle around China with data.

Rajamandala is a **China Influence Index**. It scores about 190 countries from 0 to 100 for each year from 2000 to 2025, across 8 dimensions of influence. Each dimension is also a layer of a multilayer network, so the project produces both a ranking and a graph. A US index built the same way gives the headline measure: China's influence relative to America's.

## Paper, citation and licence

- **Paper:** [paper/rajamandala.pdf](paper/rajamandala.pdf) (also on the site at `/paper/`); rebuild with `bash paper/build.sh`.
- **Cite:** PPonetwothree (2026). *Rajamandala: a China Influence Index, 2000-2024.* https://github.com/PPonetwothree/rajamandala
  (GitHub's "Cite this repository" button reads `CITATION.cff`; a Zenodo DOI is added at release).
- **Licence:** code under MIT (`LICENSE`); scores, data, results and paper under CC BY 4.0
  (`LICENSE-DATA.md`). The underlying sources keep their own terms.

## Dashboard

**Live site: https://pponetwothree.github.io/rajamandala/**

| View | What it shows |
| --- | --- |
| Map | China Influence Index or China-versus-US lean for any year, 2000-2024 |
| Ranking | Every country with its 8 dimension scores and likely-rank range; filter by region and lean |
| Country profile | Dimension scores, China and US scores over time, 2027 forecast, a what-if tool |
| Voting network | Each country tied to its three closest UN voting partners, coloured by lean |
| Flows globe | China's or the US's loans, trade, investment or arms as arcs from the source, by year |
| Bloc tracker | Movement between China's voting bloc, the US bloc and neither, 2000-2024 |
| Findings | The causal tests, the Taiwan switches, voting blocs, regional change |

Links keep the view (e.g. `#country=KEN&year=2015&metric=relative`), so a copied address shares
exactly what is on screen. Light and dark themes; works on phones.

**Data for reuse**, served with the site:

- `downloads/rajamandala_scores_2000_2024.csv` and `downloads/rajamandala_indicators_2000_2024.csv`
- A static JSON API: `api/v1/countries.json` lists every country; `api/v1/countries/<ISO3>.json` has
  its scores and indicators by year, likely-rank range, 2027 forecast and voting-bloc membership.
  No server is needed: every number is precomputed, so plain files do the job an API service would.

**Quality gates** (Phase 7), measured on the local build served with compression like GitHub Pages:

| Check | Result |
| --- | --- |
| Lighthouse, desktop (performance / accessibility / best practices / SEO) | 100 / 100 / 100 / 100 |
| Lighthouse, mobile | 98 / 100 / 100 / 100 |
| Map on screen, 4G (9 Mbps) / slow 4G (1.6 Mbps) | 0.65 s / 2.07 s (target: under 3 s) |
| Layout shift (CLS), desktop and phone | 0 |
| Browser checks (`tests/e2e/dashboard.cjs`, 24 checks; CI on every push) | all pass |

How: the network layout is computed during export rather than in the browser, network and flow
data load after the map, chart space is reserved before drawing, D3 and the map are bundled
with the site (no CDN), and text and link colours meet WCAG AA contrast in both themes.

It is a static site in `web/` (plain HTML + D3) reading JSON exported from the pipeline:

```bash
pip install -e ".[tools]"
python tools/export_web.py          # writes web/data, web/api and web/downloads
python tools/serve.py 8000          # preview at http://localhost:8000 (gzip, like GitHub Pages)
node tests/e2e/dashboard.cjs http://localhost:8000/   # needs Playwright (npm install playwright)
```

Pushing changes under `web/` redeploys it (`.github/workflows/pages.yml`) and reruns the browser
checks (`.github/workflows/e2e.yml`).

## The 8 dimensions

| Dimension | Example indicators |
| --- | --- |
| Economic | Imports from China as % of total; exports to China as % of GDP |
| Financial | Chinese loans as % of GDP; Chinese share of external debt; FDI |
| Infrastructure | BRI projects; ports built or run by Chinese firms |
| Technology | Huawei/ZTE 5G contracts; safe-city deals; undersea cables |
| Security | Arms imports from China; joint exercises |
| Diplomatic | UN General Assembly vote similarity; high-level visits; partnership tier |
| Institutional | Shared SCO, BRICS+, AIIB, FOCAC memberships (RCEP recorded but not counted: ASEAN-centred) |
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
web/                    static dashboard (GitHub Pages); data in web/data/
tools/                  reference-table builder and dashboard export
api/  paper/            later phases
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
python analysis/05_sensitivity.py
python analysis/06_network.py
python analysis/07_iv_loans_votes.py
python analysis/08_synthetic_control.py   # about 10 minutes (placebo runs)
python analysis/09_forecast.py
python analysis/10_link_prediction.py
python analysis/11_validation.py
python analysis/12_case_studies.py
pytest
```

## Data sources (Phase 1)

| Source | Gives | Years |
| --- | --- | --- |
| UN General Assembly voting (Voeten et al., Harvard Dataverse) | Vote agreement for every pair of countries | 2000-2024 |
| AidData Global Chinese Development Finance 3.0 | 20,985 Chinese loans and grants; port and telecom projects | 2000-2021 |
| AidData China's Global Public Diplomacy 3.0 | Political visits, media deals, students in China, Confucius Institutes | 2000-2024 (varies) |
| UN Comtrade (public API) | China's and the US's trade with every partner | 2000-2024 |
| SIPRI Arms Transfers Database | Major arms deliveries from China, the US and all suppliers | 2000-2024 |
| World Bank WDI and International Debt Statistics | GDP, trade, population; public debt owed to China | 2000-2024 |
| IMF Direct Investment Positions | FDI stock from China and from the US in every economy | 2009-2024 |
| Memberships (`rajamandala/reference/memberships.csv`) | SCO, BRICS, AIIB, FOCAC (and RCEP, not counted); NATO, major non-NATO allies | 2000-2025 |
| Taiwan recognition (`rajamandala/reference/taiwan_recognition.csv`) | Every spell of recognizing Taipei | 2000-2025 |
| NDU Chinese Military Diplomacy Database | Joint exercises with the PLA | **manual download** |
| GDELT DOC API | Tone of each country's media coverage of China | **opt-in** |

The two reference tables are built by `tools/make_reference.py` (needs the `tools` extra) from
their source pages; every row carries its source URL. AIIB joining years are not on the source,
so members are counted from the bank's founding (2016).

**All 8 China dimensions are now live.** US index: the 5 with comparable data (economic,
financial, security, diplomatic, institutional). The network has 5 layers and 463,993 edges.

### Two sources need a step by hand

- **Joint exercises (NDU).** The file sits behind a browser check that blocks scripts.
  Download the Excel workbook from the supplementary files at
  https://digitalcommons.ndu.edu/china-strategic-perspectives/19/ and save it as
  `data/raw/ndu/ndu_military_diplomacy.xlsx`; the next build picks it up. NDU's terms: cite the
  database, don't redistribute the raw file (it is git-ignored). The parser has not yet been run
  on the real file, so check its output the first time.
- **Media tone (GDELT).** GDELT rate-limits busy shared IPs (including the cloud environment
  used to build this), so it is not part of the default download. From a machine with its own
  IP: `python -c "from rajamandala.loaders import gdelt; gdelt.download()"` (about 70 minutes
  per year of data).

Until then those two indicators are empty and the security and soft-power dimensions rest on
their other indicators.

**Not available:** China's partnership tiers (no global country-year dataset exists; it would
have to be built from Chinese foreign ministry announcements) and the AEI China Global
Investment Tracker (now released only on request; IMF FDI data is used instead).

## Results so far

All result files are in `analysis/results/`.

**1. 2021 ranking** (all 8 dimensions; `ranking_2021.csv`). Pakistan, Cambodia, Guinea,
Tajikistan and Côte d'Ivoire score highest. Russia is 24th, Brazil 50th, India 76th, Iran 90th,
Australia 92nd, the UK 145th and the US 147th of 213.

**2. Do Chinese loans buy UN votes?** (`01_loans_and_votes.md`) Countries that borrow more from
China vote more like China, but when a given country's borrowing rises its voting does not
follow (country fixed effects, 135 countries, 2001-2021). This fits China lending to countries
that are already aligned, rather than loans buying votes.

**3. China vs US** (`03_china_vs_us.md`, the same 6 indicators for both: trade both ways, FDI,
arms share, UN votes, memberships). In 2024, 50% of 201 countries sit closer to China than to
the US. Sub-Saharan Africa tilts most to China; the Middle East and North Africa, and East Asia and
the Pacific, moved toward China since 2012. Uzbekistan, Russia and Tajikistan shifted most
toward China since 2000; new
NATO members (Lithuania, Slovakia) and newly designated US allies (Kuwait, Kenya, Qatar,
Tunisia) shifted most toward the US. Changes over time use a trend score without FDI, which
only starts in 2009.

**4. Switching recognition from Taipei to Beijing** (`04_taiwan_switches.md` descriptive;
`08_synthetic_control.md` causal). Each switcher was compared with a synthetic look-alike built
from countries that always recognized Beijing (11 switchers, 2005-2021). Chinese-financed projects
arrive at once: about 17.5 more over three years than the look-alikes (median switcher +22.7;
p < 0.001, robust to leaving out any one country). As a share of GDP, Chinese finance (loans and
grants) rises 2.3 points, but that average is driven by small states: the median switcher gains
0.5 points, and without Kiribati the average is 1.0 point (p = 0.08). (A first version counted
loans only; its significant effect came almost entirely from Kiribati, because other small states
received grants.) Imports from China (+2.5 points, p = 0.30) and UN voting (p = 0.55) show no
measurable change. Projects and money follow recognition; votes and trade do not measurably.

**5. How robust is the ranking?** (`05_sensitivity.md`, Phase 3) Every alternative choice keeps a
rank correlation of at least 0.92 with the published 2021 ranking: data-driven (PCA) weights
0.99, dropping any one dimension 0.98-0.99, min-max scaling instead of percentile ranks 0.92.
Under 1,000 random near-equal weightings, every top-10 country stays in the top 20 in at least
90% of draws; Pakistan's likely rank is 1-4. Letting any weighting happen (one dimension can take
most of the weight) widens the intervals to a median of 64 places, so the exact rank of
countries with uneven profiles depends on the weights. Ranks are stable year to year (0.95-0.99).

**6. Voting blocs** (`06_network.md`, Phase 4) On the UN voting network (each country's five
closest partners, communities found 20 times), China's bloc shrank to a hard core of 21 countries
in 2024: Russia, Belarus, Iran, North Korea, Cuba, Nicaragua, Bolivia, Syria, Sudan, Eritrea,
Zimbabwe, the Sahel military governments (Mali, Burkina Faso, Niger), Central Asia and a few
others. Cuba, Iran, North Korea, Syria and Zimbabwe are its most consistent members since 2000;
Bolivia, Eritrea, Mali and Nicaragua joined; Gulf states (Bahrain, Kuwait, Qatar), Morocco,
Comoros and Malaysia left. Agreement between China's bloc and the US bloc fell to 50% of votes in
2024 (55% in 2016). Europe and Japan have voted in the US bloc in every run since 2020; before,
they often formed their own. The layers overlap unevenly: countries tied to China by loans are
also tied by infrastructure (rank correlation 0.75) and telecoms (0.52), but much less by UN
votes (0.21). China's inner circle (top quarter on at least 5 of 8 dimensions, 2021): Guinea,
Laos, Myanmar, Mozambique, Pakistan, Tajikistan, Uzbekistan.

**7. Does Chinese lending cause closer voting?** (`07_iv_loans_votes.md`, Phase 5) An
instrumental-variable test (China's foreign-exchange reserves two years earlier x how often a
country borrows from China, after Dreher et al. 2021; first-stage F = 26.7) finds no effect of
lending on agreement with China: -0.045 per log-point (95% CI -0.100 to +0.009), and +0.006
(-0.086 to +0.098) with a separate trend for frequent borrowers. Together with result 2 and the
Taiwan result: China lends to countries already aligned with it, and recognition brings projects,
but loans do not move votes.

**8. Forecasting the China-US lean to 2027** (`09_forecast.md`) Gradient-boosted trees,
tested out of time on 2022-2024. Honest verdict: no clear improvement on "no change" in average
error (8.9 vs 9.0 points in the test years, 9.4 vs 8.6 in validation); its value is direction
(right 65% of the time where a country moved by more than 2 points). 80% intervals are ±14.8
points and covered 81% of test outcomes. Forecasts per country: `forecast_2027.csv`.

**9. Who will vote together next?** (`10_link_prediction.md`) Predicting which pairs join each
other's five closest voting partners within five years: AUC 0.81 out of time (vote agreement
alone: 0.79). Likeliest new close partners for China: Somalia, Syria, Belarus, Nicaragua,
Burundi; for the US: Hungary, Germany, Canada, France, Denmark. A graph neural network was
planned, but with about 190 countries it would mostly overfit; this transparent model is the bar
any later model must beat.

**10. Validation** (`11_validation.md`, Phase 6) Against the Pardee Center's independent FBIC
index of China's influence capacity (Harvard Dataverse, CC0), our ranking's rank correlation is
0.71-0.76 since 2010 and 0.84 for China-minus-US in 2024; the two agree much less on *changes*
(0.28 for 2010-2021), and 11 of the top 20 in 2021 are shared. They differ for clear reasons: FBIC
counts the volume of interaction (Germany, the UK, Turkmenistan rank higher there), ours adds
loans, infrastructure, telecoms, debt and soft power (small borrowers rank higher here). As a
predictor, the 2015 index without memberships picked out later SCO and BRICS joiners (AUC 0.80,
p = 0.002; Indonesia, Pakistan and Ethiopia ranked 6th, 10th and 14th of 205), and the index without
recognition or votes anticipated switches from Taipei to Beijing (AUC 0.62).

**11. Case studies** (`12_case_studies.md`) Pakistan (CPEC 2015, SCO 2017), Kenya (railway loan
2014, US ally 2024) and Sri Lanka (Hambantota 2007) register clearly in the data. Two flaws they
exposed were fixed (token arms deliveries; RCEP). Gaps that remain: AUKUS and the Quad are not yet
US-side memberships, and diplomatic episodes (Cambodia's 2012 ASEAN chairmanship) barely move UN
vote agreement.

## Data decisions

- **Rank normalization.** Each indicator is a percentile rank within its year, so one
  extreme value cannot squash every other country. Yes/no indicators (recognizing Beijing)
  are used as 0/1.
- **Open ship registries** (Marshall Islands, Liberia, Panama) are kept in the data but left
  out of rankings: Chinese "exports" and "loans" there are mostly ships registered under their flag.
- **Countries outside AidData** (high-income) get 0 Chinese development finance, ports and
  telecom projects, flagged in `aiddata_covered`.
- **Countries not in SIPRI** imported no major arms: their arms shares are 0. Shares under 1% also
  count as 0: a token delivery would otherwise outrank every country with none (found in the
  Australia case study).
- **RCEP is not counted as China-led.** It is an ASEAN-centred trade agreement that also includes
  Japan, Australia and New Zealand; counting it pulled US allies toward China (also found in the
  Australia case study).
- **New states** (Timor-Leste, Montenegro, Kosovo, South Sudan) have no rows before independence.
- **Minimum data.** A China index score needs at least 4 of 8 dimensions with data; the
  like-for-like China and US scores need 3 of 5.
- **Trade and FDI are mirror data** where possible: the investing or exporting power reports,
  so every country is measured the same way. China's FDI mirror series starts in 2018; before
  that, host-country reports are used (`fdi_from_china_source`).
- **Proxies.** Ports = transport-sector AidData projects whose title names a port (place names
  like Port Vila are excluded); only about 30 countries have any, so the infrastructure
  dimension leans on the broader infrastructure count. Technology = AidData's
  communications-sector projects (the "Digital Silk Road"), not Huawei contracts as such.
- **Soft power measures China's effort, not its success**: visits, media deals, students and
  Confucius Institutes per person. Large, open countries like the US score high on it.
- **Coverage varies by year.** Each score uses whatever indicators exist that year (loans end
  in 2021, visits cover 2010-2019, students 2010-2017). Compare countries within a year; for
  trends use the like-for-like `relative_trend`.

## Status

- **Phase 1 (data):** done, except the two manual sources above.
- **Phase 2 (quality):** `tests/test_data.py` checks the built data (structure, ranges, coverage,
  known facts, and that the dashboard matches the analysis); run after a build. Every indicator's
  source, unit and coverage: [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md)
  (regenerate with `python tools/data_dictionary.py`).
- **Phase 3 (index):** done; see result 5.
- **Phase 4 (networks):** done; see result 6.
- **Phase 5 (causal, forecasts, links):** done; see results 4 and 7-9, and the dashboard's
  what-if tool. Text analysis of diplomatic language was dropped: GDELT, its data source, is
  rate-limited from the build environment (see "Two sources need a step by hand").
- **Phase 6 (validation):** done; see results 10 and 11. Lowy's Asia Power Index measures each
  country's own power rather than China's influence over it, so FBIC is the comparison used.
  Expert review: send [docs/REVIEW_GUIDE.md](docs/REVIEW_GUIDE.md); log replies in
  `docs/REVIEW_LOG.md`. Reproducibility: `bash tools/reproduce.sh <empty-dir>` rebuilds everything
  from raw data in a fresh environment, and `python tools/compare_outputs.py . <dir>/rajamandala`
  compares the results (see `docs/REPRODUCIBILITY.md`).
- **Phase 7 (dashboard):** done; see "Dashboard" above.
- **Next, Phase 8:** the paper, a dataset DOI (Zenodo), a demo video and the launch.
