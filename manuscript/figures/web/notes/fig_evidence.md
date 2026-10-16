# fig_evidence, design E (web kit)

Files: `web/figs/fig_evidence.html`, `web/plots/fig_evidence.py` (+ `.svg`), output `web/out/fig_evidence.{html,pdf,png}`. 178 x 143.8 mm, 4 panels. Build check: `overflowingCards` empty, `errors` empty. PDF: one page, Arial regular and bold only, no images, text 6 to 8 pt.

## Dropped panel titles (for the caption)

- a: Four axes join records into components
- b: Published panels sit on different dates
- c: A claim needs its matching level
- d: The record is fixed before any outcome

## Words

Alt figure 208 words in the PDF (same count in its note), this figure 183. Removed: the four titles. Added: nothing. The legend words "base model" and "full system" stay (capitalised). All checks of the alt script are kept: ten records in a; dates of b parsed as ISO dates and the Origin-1 cut-off compared with `landscape.json`; 18/200 = 0.09 and the upper bound 0.1305 (0.131) in d.

## What is built

- Plot layer (matplotlib): record components with the four line styles A1 to A4 (a), the date axis with the temporal-holdout band (b), the number line (d). Data colours are Okabe-Ito as in the alt script. The holdout band is apricot (design E has no yellow).
- Panel c is a flow in the kit: two BindCraft-style groups with their corner labels "experimental release" and "computational nomination" replace the brackets; each level is a module with a pictogram (flask-2, world, server, plug-connected, puzzle, math-function). Base-model levels are indigo, full-system levels white and dashed, Experimental grey with a solid outline and the words "not in this work". The legend stays here because both statuses appear without bands.
- Families per figure: grey, indigo, full, apricot (four), plus the Okabe-Ito data colours.
- Markers: computer on a and d (computed in this work). No flask: the figure contains no published laboratory data (b plots dates of published computational benchmarks; the only laboratory item is the level "Experimental", not in this work). The author may drop or move the two markers.

## Not solved, requests

- The title of panel d ("The record is fixed before any outcome") belonged to the eight symbol boxes that moved to the supplementary candidate; over the number line alone it is weak (same open point as in the alt note).
- Panel d has free area above and below the number line so that the verdict box lines up with the base of panel c.
- Table 1 and the supplementary candidate are unchanged from `alt/notes/fig_evidence.md`.
- Kit: `.sw.dashed` is solid (one line in the page sets the border style); `fam:'full'` needs `dashed:true`.
- PDF page 178.14 x 143.93 mm (Chrome page rounding).
