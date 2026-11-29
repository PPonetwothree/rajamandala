# Data and paper licence

**Code** (everything in `rajamandala/`, `analysis/*.py`, `tools/`, `web/*.js`, `tests/`, `paper/*.py|*.cjs|*.sh`):
MIT licence, see `LICENSE`.

**Scores, derived indicators, results and the paper** (`analysis/results/`, `web/data/`, `web/api/`,
`web/downloads/`, `paper/`, `docs/`, and the curated tables in `rajamandala/reference/`):
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
You may share and adapt them for any purpose, including commercially, if you give credit:

> PPonetwothree (2026). *Rajamandala: a China Influence Index, 2000-2024.* https://github.com/PPonetwothree/rajamandala

## Underlying sources keep their own terms

The published files contain scores and indicators *derived* from the sources below (ratios,
shares, counts, percentile ranks); the repository does not redistribute their raw files, which
`python -m rajamandala.build` downloads from each source. Reuse of the raw data is governed by
each source's terms, and the sources should be cited alongside this work:

| Source | Terms (as published by the source) |
| --- | --- |
| UN General Assembly voting data (Bailey, Strezhnev & Voeten; Harvard Dataverse) | Dataverse terms; cite the dataset |
| AidData Global Chinese Development Finance 3.0; Global Public Diplomacy 3.0 | AidData's terms of use; cite the datasets |
| World Bank WDI and International Debt Statistics | CC BY 4.0 |
| IMF Direct Investment Positions | IMF terms of use; cite the IMF |
| UN Comtrade | UN Comtrade terms of use; cite UN Comtrade |
| SIPRI Arms Transfers Database | SIPRI terms; cite SIPRI |
| Pardee Center FBIC (validation only) | CC0 |
| Wikipedia (membership and recognition tables) | CC BY-SA 4.0; each row links to its page |

The membership and Taiwan-recognition tables are built from Wikipedia facts (dates and
memberships, which are not themselves copyrightable); each row records its source page.

Third-party code and map data bundled with the dashboard are listed in `web/vendor/LICENSES.txt`
(D3, topojson-client, world-atlas: ISC; Natural Earth: public domain).
