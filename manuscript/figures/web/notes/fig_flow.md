# fig_flow, design E (web kit), 2026-10-12

Files: `figs/fig_flow.html`, `plots/fig_flow.py` (+ `plots/fig_flow.svg`), build output `out/fig_flow.{html,pdf,png}`. Canvas 178 x 111.5 mm. Build: `node build.mjs fig_flow 178 design_tokens_E.json` (overflowingCards empty, errors empty).

## Dropped panel titles (for the caption)
- a: "Training times and sampling curve"
- b: "Training and sampling use the field differently"

## What changed against the alt (design D)
- Panel a: plot layer in matplotlib (same data, seed 20261011, Okabe-Ito). Axis titles, key and equations are page text. Key line samples are drawn by the page in the same colours and dash patterns.
- Panel b: two-lane flow. Each lane starts with a chevron band (bold name, italic sub-name): TRAIN with "base model" (indigo), SAMPLE with "full system" (grey chevron, the kit's dashed band). The old legend words "base model" and "full system" now live in the bands, so there is no separate legend. TRAIN modules are grey with a solid outline, SAMPLE modules are white with a dashed outline. Data arrows: indigo for the base-model flow and for the "frozen field" arrow (dashed, because it enters the full-system lane); dark dashed arrows inside the SAMPLE lane. Families: indigo, grey, plus the Okabe-Ito data colours in the plot.
- Every string is from the alt script. Nothing added, no icons, no status labels.

## Words
By the audit method (plain words + one word per rendered math glyph + plot-layer text): alt 144, now about 96 (44 plain words, 46 math glyphs in 10 expressions, 6 tick labels). PyMuPDF counts 71 words in the PDF.

## Checks
PDF: one page, 178.14 x 111.84 mm (Chrome rounds the page up by a fraction of a millimetre, same as pipeline_E), no images, fonts ArialMT, Arial-BoldMT, Arial-ItalicMT, KaTeX_Main, KaTeX_Math. Smallest text: tick labels 5.99 pt, labels 5.8 pt, math scripts 6.56 pt. No label overlaps and none closer than 0.8 mm to the figure edge (DOM check).

## Open
- The right half of panel a is empty beyond the key (the plot is square because the diagonal is the equal clock). Left as white space.
- The first slot of the SAMPLE lane is empty on purpose: Integrate sits under Regress so the frozen-field arrow is straight.
- Kit requests: see the section "Kit requests" in `figS_math_1.md`.
