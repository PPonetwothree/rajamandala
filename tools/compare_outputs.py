"""Compare the outputs of two runs (e.g. the committed repo and a fresh rebuild).

    python tools/compare_outputs.py <original-repo> <rebuilt-repo> [--report FILE]

Compares every file under analysis/results/ and web/data/: identical bytes, or for CSV/JSON
numerically equal within a tolerance, or different (with the largest numeric difference).
Exit code 0 if nothing differs beyond tolerance.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import pandas as pd

DIRS = ["analysis/results", "web/data"]
TOL = 1e-6


def numbers(obj, out):
    if isinstance(obj, bool) or obj is None:
        return
    if isinstance(obj, (int, float)):
        out.append(float(obj))
    elif isinstance(obj, dict):
        for k in sorted(obj):
            numbers(obj[k], out)
    elif isinstance(obj, list):
        for v in obj:
            numbers(v, out)


def compare(a: Path, b: Path) -> tuple[str, str]:
    if a.read_bytes() == b.read_bytes():
        return "identical", ""
    if a.suffix == ".json":
        x, y = [], []
        numbers(json.loads(a.read_text()), x)
        numbers(json.loads(b.read_text()), y)
        if len(x) != len(y):
            return "different", f"{len(x)} vs {len(y)} numbers"
        diff = max((abs(p - q) for p, q in zip(x, y) if not (math.isnan(p) and math.isnan(q))), default=0.0)
        return ("equal within tolerance" if diff <= TOL else "different"), f"max |diff| {diff:.4g}"
    if a.suffix == ".csv":
        x, y = pd.read_csv(a), pd.read_csv(b)
        if x.shape != y.shape or list(x.columns) != list(y.columns):
            return "different", f"shape {x.shape} vs {y.shape}"
        num = x.select_dtypes("number").columns
        diff = float((x[num] - y[num]).abs().max().max()) if len(num) else 0.0
        same_text = x.drop(columns=num).equals(y.drop(columns=num))
        ok = same_text and (diff <= TOL or math.isnan(diff))
        return ("equal within tolerance" if ok else "different"), f"max |diff| {diff:.4g}" + ("" if same_text else "; text differs")
    return "different", "text differs"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("original", type=Path)
    ap.add_argument("rebuilt", type=Path)
    ap.add_argument("--report", type=Path)
    args = ap.parse_args()
    rows = []
    for d in DIRS:
        for a in sorted((args.original / d).glob("*")):
            b = args.rebuilt / d / a.name
            status, detail = compare(a, b) if b.exists() else ("missing in rebuild", "")
            rows.append((f"{d}/{a.name}", status, detail))
    width = max(len(r[0]) for r in rows)
    lines = [f"{p.ljust(width)}  {s}{('  (' + det + ')') if det else ''}" for p, s, det in rows]
    counts = pd.Series([s for _, s, _ in rows]).value_counts().to_dict()
    lines.append(f"\n{counts}")
    text = "\n".join(lines)
    print(text)
    if args.report:
        args.report.write_text(text + "\n")
    sys.exit(0 if all(s in ("identical", "equal within tolerance") for _, s, _ in rows) else 1)


if __name__ == "__main__":
    main()
