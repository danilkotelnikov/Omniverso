# figS_risk_2, design E (web kit)

Files: `web/figs/figS_risk_2.html`, `web/plots/figS_risk_2.py` (+ `.svg`), output `web/out/figS_risk_2.{html,pdf,png}`. Size 178 x 97.5 mm. Build: `py -3 -B manuscript/figures/web/plots/figS_risk_2.py`, then from `manuscript/figures/web`: `node build.mjs figS_risk_2 178 design_tokens_E.json`. Build report: no overflowing cards, no errors.

## Dropped panel titles (for the caption)

- d: Marginal gain falls as coverage grows
- e: Exact-size selection under hard filters
- f: Pair-specific signed losses for one candidate

Letters d, e, f are unchanged. Panel g stays cut (table in `alt/notes/figS_risk_2.md`).

## Colour

Panel f: rose = Candidate X (the designed construct), peri = Signed panel Pi (the condition), indigo = Pair oracle (learned), grey = Generic PSR and Signed losses. The three route arrows take the colour of the box they leave (rose, peri, indigo), so no legend is needed. The alt version used cyan for Candidate X and blue for Pair oracle. Panel e: grey modules, orthogonal black arrows. Panel d keeps the alt data colours (Okabe-Ito blue and vermilion).

## What moved

- Panel d: the line with the p_j values, the two notes on the marks, the x-axis label and the line of pair scores are page text; axes, curves, marks and the two curve names are in the plot layer.
- Panel e: three grey modules at the full column width (82 mm) with the formula above them in KaTeX.
- Panel f: same arrangement as the alt (panel Pi above the oracle, Generic PSR separate); the worked example stays to the right of the row.

## Words

PyMuPDF word count of the PDF: alt 154, this version 147. No string added or changed.

## Checks

PDF: one page; fonts Arial and KaTeX (Main, Math, Size1, Caligraphic) only; no images; smallest text 5.67 pt.

## Unsolved or for the kit

- Same kit-level points as in `figS_risk_1.md` (PDF page 178.14 mm wide; `.sizing` selector in `kit.css` does not match KaTeX 0.19).
- Module cards need at least 10 mm height for a title plus one sub-line (and 11 mm when the title carries KaTeX); the build check flags a card that is smaller.
