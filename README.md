# Machine-learned interatomic potentials: a four-week course

A twenty-day course on machine-learned interatomic potentials (MLIPs), from the potential-energy surface to production simulations, with applications to batteries, electrolytes, catalysis and electrocatalysis, pharmaceuticals and materials. Each day has explanations with figures, a verified reading list, a lab, worked problems and a self-check. Two field guides and two optional bonus units go further into fine-tuning, working catalysts, constant-potential DFT and electronic structure. The same content is built as a website and as a PowerPoint deck.

- **Website:** https://solusegu.github.io/mlip-course/ — a dashboard homepage that tracks your progress (kept in your browser), a page per week and per day, references, appendices and materials (built into `docs/`, served by GitHub Pages)
- **One-page version:** `docs/all.html` — the whole course on a single page, for printing or searching
- **Slides:** `docs/MLIP-course.pptx` (436 slides)

## Layout

| Folder | What is in it |
|---|---|
| `build/` | Course sources: page frame (`shell.html`), days by week (`w1.html` … `w4.html`), two field guides (`schemes.html`, `reaction_conditions.html`), two bonus units (`bonus.html`), appendices, figures (`figs.js`), assembly (`build.py`), website pages and navigation (`pages.py`), render checks, reference checker |
| `modules/` | The four worked modules (MLIP pipeline, atoms to graph, message passing, architectures) and the parameter-count section |
| `compute/` | Scripts and results behind the computed figures and tables |
| `labs/` | Code students reuse: `physics_checks.py`, nine physics checks for any MLIP that need no DFT, and the laptop labs of the bonus units |
| `deck/` | Course-to-slides extraction (`extract.js`), slide layout (`build_deck.js`), theme and checks |
| `research/` | Research notes behind the deployment section and the "Models in use and why" tables, with their evidence grading and caveats |
| `docs/` | The built website, one-page version and deck, as published |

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

This rebuilds the website, the one-page version and the deck from the same sources, renders the one-page version on desktop, phone and dark mode and every website page on desktop and phone, checks that no link between pages is broken, checks that every problem and reference in the course is also in the deck, and refreshes `docs/`. **Every change goes into both the web course and the slides**; edit the sources, never `out/` or `docs/`.

To re-check every reference against Crossref and arXiv (needs network):

```bash
python3 build/checkrefs.py
```

## Publish with GitHub Pages

In the repository on GitHub: **Settings → Pages → Build and deployment → Deploy from a branch**, branch `main`, folder `/docs`. The course then appears at https://solusegu.github.io/mlip-course/.
