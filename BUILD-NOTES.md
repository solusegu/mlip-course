# Build notes

**Rule: every update goes into both the web course and the PowerPoint.** `./make_all.sh` enforces it: it fails if the deck is missing any problem or reference the course has.

## Where to edit

| What | File |
|---|---|
| Page frame, header, styles | `build/shell.html` |
| Week 1–4 days | `build/w1.html` … `build/w4.html` |
| Learning schemes field guide | `build/schemes.html` |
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

- `index.html`: the overview (title, course map, how to use, links to everything else)
- `week-1.html` … `week-4.html`: each week's introduction and a card per day
- `day-01.html` … `day-20.html` and `learning-schemes.html`: one page per day, with jump links to readings, lab, problems and self-check, and previous/next links
- `appendices.html` (A–F), `references.html` (G, the bibliography) and `materials.html` (slides, labs, worked modules, source code)

Links between days (`href="#d7"`, `href="#ls"`, `href="#appx-c"`) are written as in-page links in the sources; `pages.py` turns them into links between pages and fails the build if any link is broken. `make_all.sh` copies the site to `docs/` and writes the one-page version to `docs/all.html`.

## Deck conventions

- A `<p class="note">` that directly follows a table in a day stays with that table: under it if it fits, otherwise on a "(continued)" slide in larger type.
- Text of under about 430 characters before a table becomes the table's lead on its first slide; longer text gets its own slide.
- Each application day (16–20) has a "Models in use and why" table. Its evidence labels (Strong, Moderate, Emerging, Thin) are defined in the note under each table; the research behind them is in `research/apps_models_*.md`.
