#!/usr/bin/env bash
# Build the paper: figures, HTML (pandoc) and PDF (Chromium print), and copy the web version.
#
#   bash paper/build.sh
#
# Needs: the built data (python -m rajamandala.build), pandoc, Node with Playwright.
set -euo pipefail
cd "$(dirname "$0")/.."

python paper/make_figures.py
python tools/serve.py 8791 > /dev/null 2>&1 &
server=$!
trap 'kill $server' EXIT
sleep 1
node paper/capture_maps.cjs http://localhost:8791/

python paper/make_appendix.py
pandoc paper/rajamandala.md paper/appendix.md -o paper/rajamandala.html --standalone --embed-resources \
  --resource-path=paper --css=paper/paper.css --metadata pagetitle="Rajamandala paper"
node paper/print_pdf.cjs paper/rajamandala.html paper/rajamandala.pdf

# web copy (served at /paper/)
mkdir -p web/paper
cp paper/paper.css web/paper/paper.css
cp paper/rajamandala.html web/paper/index.html
cp paper/rajamandala.pdf web/paper/rajamandala.pdf
[ -f paper/rajamandala_demo.mp4 ] && cp paper/rajamandala_demo.mp4 web/paper/ || true  # recorded by paper/demo_video.cjs
# the public write-up, served at /story/
mkdir -p web/story
pandoc docs/BLOG.md -o web/story/index.html --standalone --css=../paper/paper.css --metadata pagetitle="Does China buy friends?"
echo "words: body $(pandoc paper/rajamandala.md -t plain | wc -w), with appendix $(pandoc paper/rajamandala.md paper/appendix.md -t plain | wc -w)"
