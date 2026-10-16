# figS_math_2, design E (web kit), 2026-10-12

Files: `figs/figS_math_2.html`, `plots/figS_math_2.py` (+ `plots/figS_math_2.svg`), build output `out/figS_math_2.{html,pdf,png}`. Canvas 178 x 114 mm. Build: `node build.mjs figS_math_2 178 design_tokens_E.json` (overflowingCards empty, errors empty).

## Dropped panel titles (for the caption)
- a: "Derivative and chain rule"
- b: "Decoder Jacobian as a sensitivity table"
- c: "Decoder metric and local step cost"

## What changed against the alt (design D)
- Panel a: matplotlib plot layer (f(q) = q^2, tangent at q = 3, point). The three-box chain uses grey kit modules; forward values are solid dark arrows, gradients are dashed indigo arrows. The key line "solid: values forward; dashed: gradients back" is unchanged, so dashes here still mean gradients, as in the alt. The alt note asked for a decision on this; it is still open.
- Panel b: the tables are exact vector cells with the numbers printed in them. J_h is indigo shaded by magnitude (2 darker, 0 lightest), Delta q an indigo tint, the product grey. Labels below each table, so no distinction rests on colour.
- Panel c: matplotlib plot layer (dashed circle, solid ellipse, arrow, grey axes). The label Delta q moved to the left of the arrow because the KaTeX symbol is wider than the mathtext one and touched the ellipse. Key swatches are drawn by the page in the plot colours.
- Equations in KaTeX at 7.5 pt. Families: indigo and grey, plus Okabe-Ito blue and vermillion in the two plots. No legend.
- Every string and number is from the alt script. Nothing added.

## Words
By the audit method: alt 379, now about 280 (55 plain words, 224 math glyphs in 32 expressions, 1 plot label). PyMuPDF counts 173 words in the PDF. Almost all of it is equation glyphs.

## Checks
PDF: one page, 178.14 x 114.3 mm, no images, fonts Arial (regular, bold) and KaTeX (Main, Math, SansSerif for the transpose T). Equations 7.5 pt, scripts 6.56 pt, labels 6.2 pt. DOM check: no overlaps, nothing within 0.8 mm of the edge.

## Open
- The lower right of the plate is empty (panel b is shorter than panel a, and the two long equations of panel c sit far from the plot). Left as white space.
- Kit requests: see `figS_math_1.md`.
