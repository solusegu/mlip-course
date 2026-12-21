#!/bin/bash
# Rebuild the web course AND the PowerPoint from the same sources, check both, and refresh docs/.
# Rule for this project: every update goes into both outputs. Edit the sources (build/, modules/,
# deck/build_deck.js), never the outputs in out/ or docs/.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

echo "== 1/6 build the web course"
python3 build/build.py "$ROOT"

echo "== 2/6 render check of the web course (desktop, phone, dark)"
node build/shot.js out/mlip-course.html | tail -3

echo "== 3/6 extract the course into slide blocks and figure images"
mkdir -p deck/img && rm -f deck/img/*.png && node deck/extract.js

echo "== 4/6 build the PowerPoint"
(cd deck && node build_deck.js)
python3 deck/check_pptx.py deck/MLIP-course.pptx
cp deck/MLIP-course.pptx out/MLIP-course.pptx

echo "== 5/6 consistency check: every problem and reference in the course is in the deck"
python3 deck/slide_text.py deck/MLIP-course.pptx > deck/deck_text.md
python3 - "$ROOT" <<'PY'
import json, re, sys
c = sys.argv[1]
B = json.load(open(f'{c}/deck/blocks.json')); t = open(f'{c}/deck/deck_text.md').read()
probs = [p['num'] for b in B if b['t'] == 'probs' for p in b['items']]
miss = [n for n in probs if not re.search(r'\nProblem ' + re.escape(n) + r'(\n| \()', t)]
html = open(f'{c}/out/mlip-course.html').read()
nprob = html.count('class="pb"'); nbib = len(json.load(open(f'{c}/out/dois.json')))
bib = [b for b in B if b['t'] == 'refs' and b.get('title') == 'Bibliography'][0]['items']
print(f'course: {nprob} problems, {nbib} references | deck: {len(probs) - len(miss)} problems, {len(bib)} bibliography entries, {t.count("Slide number")} slides')
assert not miss and nprob == len(probs) and nbib == len(bib), 'course and deck are out of sync'
print('in sync')
PY

echo "== 6/6 refresh the GitHub Pages site in docs/"
python3 - "$ROOT" <<'PY'
import re, sys, shutil
c = sys.argv[1]
page = open(f'{c}/out/mlip-course.html').read()
m = re.match(r'\s*(<title>.*?</title>)\s*(<meta name="claude:search" content="([^"]*)">)?', page, re.S)
title, desc = m.group(1), (m.group(3) or '')
body = page[m.end():]
head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + title + '\n'
        + (f'<meta name="description" content="{desc}">\n' if desc else '') + '</head>\n<body>\n')
open(f'{c}/docs/index.html', 'w').write(head + body + '\n</body>\n</html>\n')
shutil.copy(f'{c}/out/MLIP-course.pptx', f'{c}/docs/MLIP-course.pptx')
print('wrote docs/index.html and docs/MLIP-course.pptx')
PY
echo "Done. Review, then commit and push; GitHub Pages serves docs/."
