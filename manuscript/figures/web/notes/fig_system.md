# fig_system, design E (web kit)

Files: `web/figs/fig_system.html`, `web/plots/fig_system.py` (art, plot layer `web/plots/fig_system.svg`), build output `web/out/fig_system.{html,pdf,png}`.
Build: `py -3 -B manuscript/figures/web/plots/fig_system.py`, then from `manuscript/figures/web`: `node build.mjs fig_system 178 design_tokens_E.json`. Size 178 x 132.5 mm (alt 178 x 120 mm). `overflowingCards` empty, `errors` empty. PDF: one page, Arial regular, bold and italic only, no images.

## Dropped panel titles (for the caption)

| Panel | Title that was in the alt figure |
|---|---|
| a | Design problem: one epitope |
| b | Six design inputs, typed outputs |
| c | Base-model implementation and full-system design |

Object labels stay in the figure where they say what a drawing is: "Antigen", "VHH, one domain", "Fv, VH and VL domains" (as in the alt figure).

## What changed against the alt figure

- Panel a: real art from `omni_art` palette E (mint antigen, apricot epitope, rose VHH and VH, periwinkle VL, indigo and violet CDR loops). The anchors returned by the art functions place the CDR labels, the leaders (hairline) and the leader of "epitope patch". The three double arrows run from the patch to the label column of each binder, as in the alt.
- Panel b: same six boxes, same text. Generator is `indigo` (base model), the other five are `full` (white, dashed). Dashed routes are links of the full system. One legend (base model, full system), because both statuses occur without a band.
- Panel c: Chai-style pipeline as in `pipeline_E.html`: chevron bands "Base model" (italic sub-name: Training from random initialisation; unconditional task) and "Full system" (modules specified in this work), Tabler pictograms (database, arrows-minimize, wave-sine, target, route, dna-2, scale, shield-check, list-check), bold labels, dashed connectors in the full system. All strings are those of the alt script, including the longer sub-lines the pipeline demo had shortened ("edits within a mutation budget", "co-folding ensemble and off-target panel", "fixed-size set of N binders").

## Words

PyMuPDF word count of the PDF: alt 133, now 116. The difference is the three panel titles (14 words) and the three stub labels inside the placeholder art of the alt figure ("antigen", "VHH", "Fv").

## Found and not solved

1. The alt script labelled the CDR-L leaders by vertical order (L1, L2, L3 from the top). With the real art that is wrong: from the top the VL loops are L2, L3, L1 (anchors `cdr_l2`, `cdr_l3`, `cdr_l1`). The page labels each leader with the identity of the loop it ends on, stacked in the vertical order of the anchors so that the leaders do not cross. The VL labels therefore read CDR-L2, CDR-L3, CDR-L1 from the top. The VH and VHH labels come out in numeric order. If the numeric order is wanted, the view matrix `_R_FV` in `omni_art.py` has to change (not allowed here).
2. The art alone uses six colour families (mint, apricot, rose, periwinkle, indigo, violet), as the palette E of `omni_art` defines. With the indigo base-model parts and the white dashed full-system parts the figure shows more than the four families the brief allows. Every box and every loop still carries text or a label, and no distinction rests on fill alone.
3. Leaders and the "epitope patch" line are 0.4 pt (the token `hairline`), below the 0.5 pt of the brief. All other strokes are 0.5 to 0.75 pt.
4. The PDF page is 178.14 x 132.67 mm: Chrome rounds the page to whole points (about 0.15 mm), `build.mjs` asks for 178 x 132.5 mm.
5. The anchors in the page (`RAW`) were pasted from the output of the plot script (x, then distance from the top edge). If the art position constants in `plots/fig_system.py` change, paste the new JSON.
