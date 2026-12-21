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
| Deck layout | `deck/build_deck.js` |
| Course → deck extraction, figure screenshots | `deck/extract.js` |

References: a reading list is a `<!--REFS ... -->` block with one `key | citation | why` line per paper; a table citation is `<!--CITE key | text-->` with the full citation in `CITEFULL` in `build/build.py`. The bibliography is built from both.

## Deck conventions

- A `<p class="note">` that directly follows a table in a day stays with that table: under it if it fits, otherwise on a "(continued)" slide in larger type.
- Text of under about 430 characters before a table becomes the table's lead on its first slide; longer text gets its own slide.
- Each application day (16–20) has a "Models in use and why" table. Its evidence labels (Strong, Moderate, Emerging, Thin) are defined in the note under each table; the research behind them is in `research/apps_models_*.md`.
