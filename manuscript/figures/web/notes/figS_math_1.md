# figS_math_1, design E (web kit), 2026-10-12

Files: `figs/figS_math_1.html`, `plots/figS_math_1.py` (+ `plots/figS_math_1.svg`), build output `out/figS_math_1.{html,pdf,png}`. Canvas 178 x 111 mm. Build: `node build.mjs figS_math_1 178 design_tokens_E.json` (overflowingCards empty, errors empty).

## Dropped panel titles (for the caption)
- a: "Anatomy of a counting formula"
- b: "Shape tells how values are organised"
- c: "Probability mass and density"

The bold labels Scalar, Vector, Matrix, Tensor, Discrete and Continuous stay as object labels.

## What changed against the alt (design D)
- Panel a: the specimen formula is KaTeX at 10 pt, each part is its own box so the leader lines follow the part. The 25-cell strip is the kit tensor (indigo cells, grey padding cells, white hairlines).
- Panel b: pictograms are exact vector rectangles in indigo (scalar 1 cell, vector 3 cells, matrix 20 x 10 with the same 21 marked cells as the alt, seed 3; tensor 3 sheets). Equations in KaTeX.
- Panel c: matplotlib plot layer (same data and Okabe-Ito colours: bars 0.7, 0.2, 0.1; density with the shaded area from a to b). Axis titles, tick letters a and b, "area" and the two equations are page text, each equation centred under its plot.
- Families: indigo and grey for the drawings, Okabe-Ito blue and sky in the two plots. No status coding, no legend.
- Every string is from the alt script. Nothing added.

## Words
By the audit method: alt 210, now about 154 (66 plain words, 82 math glyphs in 17 expressions, 6 plot labels). PyMuPDF counts 109 words in the PDF.

## Checks
PDF: one page, 178.14 x 111.17 mm, no images, fonts Arial (regular, bold) and KaTeX (Main, Math, AMS, Size1, Size2). Equations 7.5 pt, specimen 10 pt, math scripts 6.56 pt, scripts of scripts 5.62 pt, ticks 6.0 pt, labels 6.2 pt. DOM check: no overlaps, nothing within 0.8 mm of the edge.

## Kit requests (found while building the four plates; each page carries a local workaround)
1. The `kit.css` rule `.katex .sizing.reset-size6.size3` never matches: KaTeX 0.19 writes the class `katex-sizing`. Without a fix, indices are 70 percent of the base size, not the 87.5 percent the brief assumes (7.5 pt equations then have 5.25 pt indices, below the 5.5 pt floor). Each page overrides `.fig .katex .katex-sizing.reset-size6.size3{font-size:.875em}` (and the two scriptscript cases).
2. `katex.min.css` scales `.katex` by 1.21. Each page sets `.fig .katex{font-size:1em}`, so `f.tex(..., {fs: 7.5})` is really 7.5 pt.
3. KaTeX zero-width spacers (`.vlist-s`, font-size 1px) show up in the PDF text layer as 0.75 pt text. Each page sets `.fig .katex .vlist-s{font-size:0}`.
4. The generated `.dashed{background:#fff !important}` also hits `group`, so a dashed group hides every connector under it; and `.group{border:solid}` comes after `.dashed{border-style:dashed}` in `kit.css`, so a dashed group is drawn solid. figS_math_3 builds its dashed boxes with `f.group` plus inline border style.
5. Missing general components, written as page helpers: `rich(x, t, 'text $math$ text')` (text with inline KaTeX), `rect` and `grid` (exact vector cells; CSS grid and `f.tensor` stripes snap to device pixels and give uneven hairlines), `formula(...)` (a row of KaTeX parts with callouts that follow each part), `seg` (hairline or dashed segment with a chosen colour and width).
6. `build.mjs` reports `textPt` from the computed CSS px of SVG text, so plot-layer text shows as 4.5 and 4.65 pt although the PDF has 6.0 and 6.2 pt.
