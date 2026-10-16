# figS_math_3, design E (web kit), 2026-10-12

Files: `figs/figS_math_3.html`, `plots/figS_math_3.py` (+ `plots/figS_math_3.svg`), build output `out/figS_math_3.{html,pdf,png}`. Canvas 178 x 113 mm. Build: `node build.mjs figS_math_3 178 design_tokens_E.json` (overflowingCards empty, errors empty).

## Dropped panel titles (for the caption)
- a: "ODE state and density transport"
- b: "Conditional training paths"
- c: "Block-normalised residual loss"
- d: "Coordinate profiles and dimension count"

The bold labels "paired linear path", "Gaussian conditional path", "Unanchored" and "Anchored" stay as object labels.

## What changed against the alt (design D)
- Panels a, b, c: one matplotlib plot layer (same numbers, asserted again: q1 = 2/e, qu at u = 0.25, slope 3, 30/60 + 80/160 = 1; same Okabe-Ito data colours). The density profiles of panel a use the design E indigo tint. Axis titles, annotations, captions over the bars, tick letters and equations are page text.
- Panel d: the two boxes and the strip are `group` containers with a dashed outline and no fill (the full-system style, so the Figure Note "Dashed outline, full system" still holds). Lines, arrows and atom points are drawn by the page; atoms keep the Okabe-Ito blue. The lines "n_e = 130: 1,427" and the like are now all KaTeX.
- Layout: panels a and b share the top row, c and d the bottom row, 6.5 mm between rows, same column edges as the alt. The panel b labels sit below the panel letter instead of beside it.
- Families: indigo and grey, plus Okabe-Ito blue and vermillion. No legend (status occurs only in d, as a dashed outline).
- Every string and number is from the alt script. Nothing added.

## Words
By the audit method: alt 480, now about 393 (119 plain words, 244 math glyphs in 47 expressions, 30 plot labels). PyMuPDF counts 274 words in the PDF. This is still above the working limit of about 350. The content is the same four toy derivations and the dimension count, and the figure is not crowded to the eye (DOM check: no overlaps). If the author wants it lighter, the clean cut is panel d (the numbers are in the fig_state caption).

## Checks
PDF: one page, 178.14 x 113.28 mm, no images, fonts Arial (regular, bold) and KaTeX (Main, Math). Equations 7.5 pt, scripts 6.56 pt, labels 6.2 pt, ticks 6.0 pt. DOM check: no overlaps, nothing within 0.8 mm of the edge.

## Open
- Kit requests: see `figS_math_1.md`.
- The unicode minus and the angstrom sign in panel d are Arial glyphs, as in the alt.
