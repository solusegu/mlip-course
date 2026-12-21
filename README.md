# Machine-learned interatomic potentials: a four-week course

A twenty-day course on machine-learned interatomic potentials (MLIPs), from the potential-energy surface to production simulations, with applications to batteries, electrolytes, catalysis and electrocatalysis, pharmaceuticals and materials. Each day has explanations with figures, a verified reading list, a lab, worked problems and a self-check. The same content is built as a web page and as a PowerPoint deck.

- **Web course:** `docs/index.html` (served by GitHub Pages; see below)
- **Slides:** `docs/MLIP-course.pptx` (370 slides)

## Layout

| Folder | What is in it |
|---|---|
| `build/` | Course sources: page frame (`shell.html`), days by week (`w1.html` … `w4.html`), learning-schemes guide, appendices, figures (`figs.js`), assembly (`build.py`), render check, reference checker |
| `modules/` | The four worked modules (MLIP pipeline, atoms to graph, message passing, architectures) and the parameter-count section |
| `compute/` | Scripts and results behind the computed figures and tables |
| `deck/` | Course-to-slides extraction (`extract.js`), slide layout (`build_deck.js`), theme and checks |
| `research/` | Research notes behind the deployment section and the "Models in use and why" tables, with their evidence grading and caveats |
| `docs/` | The built web page and deck, as published |

## Build

Needs Python 3.9+, Node 18+, and once:

```bash
npm install
npx playwright install chromium
pip install python-pptx
```

Then, after editing any source:

```bash
./make_all.sh
```

This rebuilds the web course and the deck from the same sources, renders the page on desktop, phone and dark mode, checks that every problem and reference in the course is also in the deck, and refreshes `docs/`. **Every change goes into both the web course and the slides**; edit the sources, never `out/` or `docs/`.

To re-check every reference against Crossref and arXiv (needs network):

```bash
python3 build/checkrefs.py
```

## Publish with GitHub Pages

In the repository on GitHub: **Settings → Pages → Build and deployment → Deploy from a branch**, branch `main`, folder `/docs`. The course then appears at https://solusegu.github.io/mlip-course/.
