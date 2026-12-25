# Build notes

**Rule: every update goes into both the web course and the PowerPoint.** `./make_all.sh` enforces it: it fails if the deck is missing any problem or reference the course has.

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

This rebuilds the website, the one-page version and the deck from the same sources, and refreshes `docs/`. It also checks the pages on desktop and phone, the links between pages, and that every problem and reference in the course is in the deck. Edit the sources, never `out/` or `docs/`.

To re-check every reference against Crossref and arXiv (needs network):

```bash
python3 build/checkrefs.py
```

The logo is `build/icons/favicon.svg`. After changing it, run `node build/icons.js` to remake the two PNG icons.

Redrawing the pictures (`build/cover.py`, `build/pictures.py`) or the cover's water (`compute/cover_motion.py`) also needs numpy, scipy, ase, rdkit and contourpy.

## Publish

GitHub Pages serves `docs/` from the `main` branch, so pushing to `main` updates the website within a few minutes. In a copy of this repository, turn it on under **Settings → Pages → Deploy from a branch**, branch `main`, folder `/docs`.

## Where to edit

| What | File |
|---|---|
| Page frame, header, styles | `build/shell.html` |
| Week 1–4 days | `build/w1.html` … `build/w4.html` |
| Learning schemes field guide (end of week 2) | `build/schemes.html` |
| Reaction conditions field guide (after Day 18) | `build/reaction_conditions.html` |
| Bonus units B1 and B2 (after Day 20) | `build/bonus.html`; figures from `labs/potentiostat.py` and `labs/silicon_two_models.py`, which write to `compute/` |
| Site icon | `build/icons/`; linked from every page by `ICON_LINKS` in `build/pages.py` |
| Cover picture (homepage, link previews, title slide) | `build/cover.py` draws `build/cover/` from the water snapshot in `compute/cover_water.json`; run it only when the picture changes |
| Moving homepage cover | `build/cover-motion.js` draws it in the browser over the still cover, with a pause button; its water comes from `compute/cover_motion.py` (`compute/cover_motion.json`). The still picture shows for visitors who ask for less motion, and on the title slide and link previews |
| Header pictures (weeks, days, guides, bonus; website and slides) | `build/pictures.py` draws `build/pictures/`, one per page, named by course id (`d4`, `w2`, `ls`, `b1`); descriptions for screen readers are in `ALT` there; run it only when a picture changes |
| Colab notebooks for the labs | `build/nb/`, one plain-text file per notebook; `build/notebooks.py` turns them into `notebooks/`. Shared helpers are in `labs/lab_tools.py`. The links open the copies on `main`, so new notebooks work only after they are merged. `PIN` holds PyTorch below 2.16, because mace-torch 0.3.17 does not load with it; remove it when a newer mace-torch is out |
| Physics checks used in Day 9 and the guide | `labs/physics_checks.py`; Table 9.1 comes from `compute/broken_models.py` |
| Coverage figure RC.2 | `compute/gcmc.py` writes `compute/gcmc.json`, read by `build/build.py` |
| Appendices A–G | `build/appx.html` |
| Figures (drawn in the browser) | `build/figs.js` |
| Worked modules | `modules/*.html` |
| Data, modules, references, assembly | `build/build.py` |
| Website pages, navigation bar, homepage cards, materials page | `build/pages.py` |
| Deck layout | `deck/build_deck.js` |
| Course → deck extraction, figure screenshots | `deck/extract.js` |

References: a reading list is a `<!--REFS ... -->` block with one `key | citation | why` line per paper; a table citation is `<!--CITE key | text-->` with the full citation in `CITEFULL` in `build/build.py`. The bibliography is built from both.

## Website

`build/build.py` assembles the one-page course (`out/mlip-course.html`), which the deck is extracted from, and then calls `build/pages.py`, which splits the same pieces into the website in `out/site/`:

- `index.html`: the dashboard (design K): the next day to study, a progress ring, a card per week with progress bars, resources, and how to use the course
- `week-1.html` … `week-4.html`: each week's introduction and a card per day
- `day-01.html` … `day-20.html`, `learning-schemes.html` and `reaction-conditions.html`: one page per day or field guide (add another guide in `GUIDES` in `build/pages.py` and `deck/build_deck.js`), with jump links to readings, lab, problems and self-check, and previous/next links
- `bonus.html`, `bonus-constant-potential.html` and `bonus-electrons.html`: the optional units. In the sources they are `<section id="week5">`; their progress is counted apart from the 20 days
- `appendices.html` (A–F), `references.html` (G, the bibliography) and `materials.html` (slides, labs, worked modules, source code)

New tabs: links in the lessons (papers, code, other days) open in a new tab; menus, breadcrumbs, cards, section jumps and Previous/Next stay in the same one. `new_tab` and `lesson_links` in `build/pages.py` add this when the pages are written, so sources need no `target`.

Progress: every day page has a "Mark day as done" button. What is done is kept in the visitor's browser (localStorage, key `mlip-course-progress`) by `assets/progress.js`, which also fills the dashboard and the "Done" badges on week pages. Nothing is sent anywhere.

The website's look (colours, Plus Jakarta Sans, cards on a grey page, hover states) lives in `SITE_CSS` in `build/pages.py`. It overrides the one-page course's colour tokens for the website only, so the one-page version and the deck keep their original look.

Links between days (`href="#d7"`, `href="#ls"`, `href="#appx-c"`) are written as in-page links in the sources; `pages.py` turns them into links between pages and fails the build if any link is broken. `make_all.sh` copies the site to `docs/` and writes the one-page version to `docs/all.html`.

## Deck conventions

- A `<p class="note">` that directly follows a table in a day stays with that table: under it if it fits, otherwise on a "(continued)" slide in larger type.
- Text of under about 430 characters before a table becomes the table's lead on its first slide; longer text gets its own slide.
- Each application day (16–20) has a "Models in use and why" table. Its evidence labels (Strong, Moderate, Emerging, Thin) are defined in the note under each table; the research behind them is in `research/apps_models_*.md`.
