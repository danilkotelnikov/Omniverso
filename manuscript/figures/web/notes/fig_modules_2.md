# fig_modules_2, design E (web kit)

Files: `web/figs/fig_modules_2.html`, `web/plots/fig_modules_2.py` (+ `.svg`), output `web/out/fig_modules_2.{html,pdf,png}`. 178 x 152.3 mm, 3 panels (d, e, f; the letters continue from fig_modules_1). Build check: `overflowingCards` empty, `errors` empty. PDF: one page, Arial only, no images, text 5.6 to 8 pt.

## Dropped panel titles (for the caption)

- d: Maturation restarts from a corrupted parent
- e: Pose judging and the specificity panel
- f: Portfolio selection and typed refusals

## Words

Alt figure 156 words in the PDF (its note counts 247 in the SVG, 22 of them the stub labels "pose k"), this figure 117. Removed: the three titles, the stub labels "pose k". Added: nothing new. The legend words "Base model" and "Full system" stay (capitalised).

## What is built

- Panel d has both statuses in two rows, so it keeps one legend (top right) instead of bands; the legend swatch of the full system is dashed. Panels e and f have only full-system and grey boxes, so no band and no second legend.
- Panel e: pose strips from `omni_art.pose` (real art, no stub boxes), five stages as in the alt figure (candidate and antigen, ensemble 0/3/4, clusters 0/1/2 outlined strongly and 3/4 hairline, reranker 0/1, selected pose 0); "schematic poses" beside the last frame. Frames are drawn in the plot layer. The losses are a BindCraft-style group (no corner label, the alt text has none).
- Tiles with Tabler pictograms in d and f (dna-2, blur, route, binary, checks, adjustments-horizontal, wave-sine, world, shield-half, filter, list-numbers); lane 2 of e uses plus-minus, scale, adjustments-horizontal.
- The funnel glyph of the alt panel f is now the `filter` pictogram of the "Per-candidate gates" tile.
- Master clock bar: grey "noise" segment, dashed full-system segment with "u*" and "data"; the arrow from Partial corruption marks u*.

## Not solved, requests

- Chevron bands are absent in this figure (d mixes statuses in two rows). If the author wants bands, panel d needs the generator moved into the main row.
- The panel f title still promises "typed refusals" over a pipeline that draws none; unchanged text, as in the alt figure. The caption can point to the table of the four outcomes (see `alt/notes/fig_modules_2.md`).
- Local helpers in the page: `tag` (small fixed-size labelled box: the checks tag and the clock segments). Request `f.tag` in the kit.
- Kit bugs worked around: `.fam-full` solid instead of dashed (page passes `dashed:true`), and `.sw.dashed` solid (one line sets the border style after `f.legend`).
- Pose thumbnails are 9.2 mm wide and the antigen and VHH in the candidate frame are 9.5 and 7.6 mm; legible, but the VHH inside the poses is a silhouette with CDR tubes (art behaviour below 0.25 mm per angstrom).
- PDF page 178.14 x 152.4 mm (Chrome page rounding, as for the kit examples).
