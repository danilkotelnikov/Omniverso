# figS_guidance, design E (web kit)

Files: `web/figs/figS_guidance.html`, `web/plots/figS_guidance.py` (+ `.svg`), output `web/out/figS_guidance.{html,pdf,png}`. 178 x 101.5 mm, 3 panels. Build check: `overflowingCards` empty, `errors` empty. PDF: one page, Arial plus KaTeX (Main, Math-Italic, SansSerif, Size1), no images.

## Dropped panel titles (for the caption)

- a: Metric + MGDA for two objectives
- b: Support needed for an importance ratio
- c: Concentrated weights shrink the effective sample size

## Words

Alt figure 188 words in the PDF (its note counts 301 SVG text tokens), this figure 187. Removed: the three titles. Added: nothing. Every number is recomputed in the plot script and asserted as in the alt script (lambda* = (0.8, 0.2), w = (0.8, 0.4), 0.8 = g1.w = g2.w = |w|^2, ESS 4.00 and 1.37, 1/0.73).

## What is built

- Plot layer (matplotlib, same data and Okabe-Ito colours as the alt script): the vector plot of a (axes at 11.5 mm, 31 x 36 mm), the hatched part of the support bars in b, the two bar charts of c. Equations at 7.5 pt are KaTeX in the page (so they are serif; the g1, g2, w labels inside the vector plot are Arial mathtext at 7.5 pt).
- Panel b: bars are kit modules (proposal R grey, base K indigo, hatched part rose with hatch), status boxes "admitted" (mint) and "rejected" (rose) carry their words. Families used: grey, indigo, rose, mint.
- "particle k" under the bar charts is an HTML label: mathtext in an SVG axis label is written glyph by glyph, which breaks the word in the PDF text layer.

## Not solved, requests

- The Arial mathtext symbols in plot a are still written glyph by glyph in the PDF (live text, but chopped). If a text search matters, move g1, g2, w and -w to KaTeX labels placed from the axis transform; this needs the data-to-millimetre mapping exported from the plot script.
- Original panel a (the guided step) stays dropped, as in the alt figure (see `alt/notes/figS_guidance.md`).
- Equal-aspect plot in a is 29.6 x 36 mm, as in the alt figure.
- Kit: `\mathsf{T}` as a superscript renders too large in KaTeX with the kit CSS; the page uses `\mathrm{T}`.
- PDF page 178.14 x 101.6 mm (Chrome page rounding).
