"""Write the latest full-coverage ranking (2021: last year of AidData) to analysis/results/."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YEAR = 2021

idx = pd.read_parquet(ROOT / "data" / "processed" / "index.parquet")
y = idx[idx["year"] == YEAR].dropna(subset=["score"]).sort_values("score", ascending=False)
y.insert(0, "rank", range(1, len(y) + 1))
out = ROOT / "analysis" / "results" / f"ranking_{YEAR}.csv"
out.parent.mkdir(parents=True, exist_ok=True)
y.round(3).to_csv(out, index=False)
print(y.head(25).round(2).to_string(index=False))
