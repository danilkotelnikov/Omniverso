# figS_uot_1, design E (web kit)

Files: `web/figs/figS_uot_1.html`, `web/plots/figS_uot_1.py` (+ `.svg`), output `web/out/figS_uot_1.{html,pdf,png}`. Size 178 x 100.5 mm. Build: `py -3 -B manuscript/figures/web/plots/figS_uot_1.py`, then from `manuscript/figures/web`: `node build.mjs figS_uot_1 178 design_tokens_E.json`. Build report: no overflowing cards, no errors.

## Dropped panel titles (for the caption)

- a: Three contact objects keep separate identifiers
- b: Candidate plan and its marginals
- c: Objective terms of the candidate

Letters a, b, c are unchanged. In b the line "outline: reference mu = (0.5, 0.5); fill: plan marginal" now sits on the letter row; in c the line "rho = 1, epsilon = 0.1" does.

## Status and colour

Every component of panel a belongs to the full system, so every box has the dashed outline of the kit (white fill, dashed edge); the edge colour carries the role: mint = antigen, epitope, fixed context; indigo = learned contact; violet = accepted plan; grey = initialisation, solver, attention bias, consumers. The route arrows carry the data: mint (A, E, F), indigo dashed (the optional link to the initialisation, as in the alt), black (initialisation), violet (the plan). The sentence "Dashed outlines mark components of the full system" stays in the Figure Note. The alt used cyan, blue, green and grey families; the Figure Note does not name them.

## What moved

- The factorisation, which was a plain row in the alt, is now a hairline group with the corner label "Contact-first factorisation"; the sentence on separate identifiers sits inside the group, to the right of the formula.
- "Antigen A, epitope E, fixed context F" is bold, as every box title (the alt set it in regular weight).
- Panel b and c: matrix, marginal bars, value labels and the waterfall are in the plot layer with the same data and Okabe-Ito colours as the alt; E_j, R_i, rho, epsilon and the objective formula are KaTeX in the page.

## Words

PyMuPDF word count of the PDF: alt 164, this version 179. No string added or changed; the rise comes from KaTeX splitting formulas into several PDF words.

## Checks

PDF: one page; fonts Arial and KaTeX (Main, Math, Size1) only; no images; smallest text 5.67 pt.

## Unsolved or for the kit

- Same kit-level points as in `figS_risk_1.md`.
- Dashed role boxes are white with a coloured edge, so the role colour is thin. If the author wants tinted dashed boxes, the kit rule `.dashed{background:#fff !important}` has to change; I did not touch it.
