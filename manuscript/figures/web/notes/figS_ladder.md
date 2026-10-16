# figS_ladder, design E (web kit)

Files: `web/figs/figS_ladder.html`, `web/plots/figS_ladder.py` (plot layer `web/plots/figS_ladder.svg`), build output `web/out/figS_ladder.{html,pdf,png}`.
Build: `py -3 -B manuscript/figures/web/plots/figS_ladder.py`, then from `manuscript/figures/web`: `node build.mjs figS_ladder 178 design_tokens_E.json`. Size 178 x 55 mm (alt 178 x 60 mm). `overflowingCards` empty, `errors` empty. PDF: one page, Arial plus KaTeX Main, Math Italic and Caligraphic, no images.

## Dropped panel titles (for the caption)

| Panel | Title that was in the alt figure |
|---|---|
| a | A point estimate below the ceiling can still miss it |
| b | A sequential trace conditioned on the recorded past |

## What changed against the alt figure

- Plots in the plot layer, same code and same data as the alt: the Clopper-Pearson upper endpoint (n = 200, alpha = 0.05; asserts 0.131 at k = 18 and 12 failures as the clearing count) and the capital path 1, 1.2, 0.96, 1.056. Okabe-Ito vermillion and blue, as before.
- Mathematics goes through KaTeX: the contract `E_P[e_t | F_{t-1}] <= 1`, `F_{t-1}`, `E_3 = 1.2 x 0.8 x 1.1 = 1.056`, the axis labels "failing domains k of n = 200" and "capital E_t", "estimate k/n", and the tick labels `t = 0 ... 3` with `e_t = 1.2, 0.8, 1.1`. Plain numbers and words stay in the plot layer. "F" is the calligraphic F of the contract, as `\mathcal{F}` in the alt.
- "ceiling missed" is a `rose` module (alias fail) with text. "Terminal e-values" and "e-BH" are grey modules joined by an orthogonal arrow.
- Equations are 7.5 pt (indices 6.56 pt), labels with indices 6.5 pt (indices 5.7 pt).
- The two table and sentence candidates of the alt notes (original panels a and d) stay in the notes of the alt figure; nothing was added.

## Words

PyMuPDF word count of the PDF: alt 112, now 104 (the alt note counts 173 in SVG text elements, a different method). The difference is the two titles (18 words) minus the extra tokens KaTeX makes from formulas.

## Not solved

Nothing in the figure. Kit issues found on the way are in the report (KaTeX size 1.21 em and the `.sizing` selector); the page carries a local style that sets the KaTeX main size to the label size and the indices to 87.5 percent. The PDF page is 178.14 x 55.03 mm (Chrome rounds to whole points).
