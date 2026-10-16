# fig_state, design E (web kit), 2026-10-12

Page `web/figs/fig_state.html`; build `out/fig_state.{html,pdf,png}`. Canvas 178 x 133.4 mm (alt 178 x 102). No data plots, so no plot layer. Strings and numbers are those of `alt/src/fig_state.py`; the script keeps its asserts in the page (130 residues, 20 and 12 masked, d within e within m).

## Dropped panel titles (for the caption)

- a: "Three nested masks (schematic)"
- b: "Data pipeline: source bytes to shards"

## Words

Alt 100 words (PDF text). Now 94. Gone: the two titles (10 words). New: the chevron bands "Full system" (twice) and "Base model", which are the status names of the legend. The legend stays in panel a, which has both statuses and no band.

## What is drawn

- a: VHH strip as blocks, framework grey, CDR1 to CDR3 rose with their names, "framework" once. Three mask rows of 130 residues on the same scale: m is an indigo bar (base model), e and d are dashed white bars (full system) with dark runs for the masked residues. The dark runs are marks and carry the data; the row labels say which mask each row is. Positions are the illustrative ones of the alt (and the original). The relation d ⪯ e ⪯ m is KaTeX (set in the KaTeX font, as the brief asks); symbols in the row labels are Arial italic.
- b: two rows of four. Chevron bands name the status: "Full system" over six steps, "Base model" over Shard reader. Black Tabler pictograms with bold labels in each step (icons: list-numbers, circles-relation, layers-intersect, calendar-event, snowflake, package, file-check, database-import for Source bytes). Dashed connectors inside the full system, solid arrow from Source bytes (no status, plain stub as in the original). The step "Leakage groups" keeps its four lines A1 to A4. The return from Leakage groups to Temporal holdout runs around the left margin.
- Families: grey, rose, indigo, full (dashed). Four.

## Caption hints

Solid indigo: base model; dashed white: full system (legend in a, bands in b). Lead and Note of `alt/notes/fig_state.md` still apply with the titles above.

## Checks

`overflowingCards` empty, `errors` empty. PDF: one page, 178.14 x 133.7 mm (Chrome page-size rounding), fonts Arial, Arial Bold, Arial Italic and KaTeX Math and Main, no images.

## Not solved, kit requests

- `f.label` takes plain text only; local helper `lab` in the page for italic symbols.
- Bands have no sub-name here: the alt text has none and none was invented.
- The tile layout centres its content, so title heights differ a little between tiles of one row. A top-aligned option would fix that; I tried a local override and it left large empty areas, so I kept the centred layout.
- The Source bytes stub is a tile with fill and border switched off by inline style.
- Panel a leaves the left of the strip row empty (row labels sit under it), as in the alt.
