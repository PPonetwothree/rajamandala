# Reproducibility

Everything in `analysis/results/` and `web/data/` can be rebuilt from raw sources by script:

```bash
bash tools/reproduce.sh /tmp/rebuild                       # fresh clone, fresh venv, fresh downloads
python tools/compare_outputs.py . /tmp/rebuild/rajamandala  # file-by-file comparison
```

`reproduce.sh` clones the current commit, creates a new virtual environment, installs the package
from `pyproject.toml`, downloads every source again (`python -m rajamandala.build`), runs every
script in `analysis/`, exports the dashboard data and runs the tests. Randomized steps (Monte Carlo
weights, Louvain communities, gradient boosting, permutation tests) use fixed seeds.

## Run of 29 November 2026 (commit 783791b)

- Fresh environment: Python 3.13, packages resolved from `pyproject.toml`.
- Downloads: about 6 minutes; all analyses: about 11 minutes (the synthetic-control placebos take 10).
- Tests in the rebuilt copy: 61 passed.

| Outputs compared | Result |
| --- | --- |
| 24 files in `analysis/results/` and `web/data/` | 23 byte-identical |
| `analysis/results/ranking_2021.csv` | different: the **committed** copy was stale |

The rebuilt `ranking_2021.csv` has one more column (`relative_trend`) than the committed file; every
shared column is identical. The committed file had been written before that column was added to the
index and not regenerated. The rebuild caught it, and the file was refreshed in the Phase 6 commit.

## What a later rebuild may change

Sources revise their data: the World Bank, IMF and UN Comtrade update past years, SIPRI revises its
estimates, and the UN voting data are extended each year. A rebuild on a later date can therefore
differ for reasons outside this project; `compare_outputs.py` shows where, and `data/raw/` keeps the
exact files used (not committed; regenerate them with the build). `web/data/meta.json` records the
export date, so it changes on any day the export runs.

Not covered by the script: the two manual or opt-in sources (NDU joint exercises, GDELT media tone),
which are empty in the published results.
