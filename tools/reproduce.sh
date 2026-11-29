#!/usr/bin/env bash
# Rebuild everything from raw data in a fresh checkout and a fresh virtual environment.
#
#   bash tools/reproduce.sh <empty-dir>      # clones this repo's HEAD into <empty-dir>
#   python tools/compare_outputs.py . <empty-dir>/rajamandala
#
# Downloads every source again (about 350 MB, 15-25 minutes with the analyses), so the result
# also shows whether the sources themselves have been revised since the committed run.
set -euo pipefail

target="${1:?usage: reproduce.sh <empty-dir>}"
repo="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$target"
git clone --quiet "$repo" "$target/rajamandala"
cd "$target/rajamandala"
python3 -m venv .venv
. .venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -e ".[dev,analysis,tools]"

step() { echo "[$(date +%H:%M:%S)] $*"; }
step "build (downloads every source)"
python -m rajamandala.build
for script in analysis/[0-9][0-9]_*.py; do
  step "$script"
  python "$script" > /dev/null
done
step "dashboard export and data dictionary"
python tools/export_web.py > /dev/null
python tools/data_dictionary.py > /dev/null
step "tests"
python -m pytest -q
step "done: compare with  python tools/compare_outputs.py <original> $PWD"
