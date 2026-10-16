# figS_uot_2, design E (web kit)

Files: `web/figs/figS_uot_2.html`, `web/plots/figS_uot_2.py` (+ `.svg`), output `web/out/figS_uot_2.{html,pdf,png}`. Size 178 x 105 mm. Build: `py -3 -B manuscript/figures/web/plots/figS_uot_2.py`, then from `manuscript/figures/web`: `node build.mjs figS_uot_2 178 design_tokens_E.json`. Build report: no overflowing cards, no errors.

## Dropped panel titles (for the caption)

- d: A contact lane and a comparison lane
- e: The mass term is quadratic in the mass gap
- f: Placement metrics use a literal contact set

Letters d, e, f are unchanged.

## Status and colour

Panel d is full system, so its boxes have the dashed outline. Edge colour = role: peri = inputs (RE cost, common space), violet = outputs (contact plan, debiased report; the contact plan is the same object as the accepted plan of plate 1 and has the same colour), grey = consumers and cross plus self OT. Arrows leaving a box take its colour. The two lanes are hairline groups with the corner labels "Contact lane: antibody to epitope" and "Comparison lane: one common space" (these were plain lines in the alt).

## Panel f

- The art is `omni_art.interface_contact` with palette E (mint antigen, apricot epitope, rose antibody, dotted contact line), drawn in the plot layer at 46 mm width; the art is much smaller than its 0.75 aspect box, so the box is not a good guide for spacing. Anchors, read from the plot script (millimetres, t = distance from the top edge): contact (37.5, 88.3), epitope patch x 26.8 to 35.0, centre t 87.7. They are copied into the page script.
- Leaders: "residue membership" arrow into the epitope patch; "atom distance < d_c" line down to the dotted contact line. The labels "antigen residues" and "antibody residues" now sit under their own surface (the art has the antigen on the left; the alt stub had them the other way round, which was only a placeholder).
- The bars keep the Okabe-Ito colours of the alt (green overlap, sky epitope only, orange contact only), as the brief requires; they do not match the art colours (apricot epitope). If the author prefers one logic, the bar colours could follow the art (mint, apricot), at the cost of the Okabe rule.
- Bar scale 6 mm per residue, as in the alt.

## Words

PyMuPDF word count of the PDF: alt 169, this version 155. No string added or changed (the label "antibody residues" is now one line instead of two).

## Checks

PDF: one page; fonts Arial and KaTeX (Main, Math, Size1, Caligraphic, Fraktur) only; no images (the art is vector); smallest text 5.59 pt.

## Unsolved or for the kit

- Same kit-level points as in `figS_risk_1.md`.
- `interface_contact` does not return the epitope anchor or the two surface centres. The plot script reads them by wrapping the private helpers `_fit` and `_antigen_items` of `omni_art.py` (no edit of the file). Request: return `epitope` and the bounds of both surfaces from `interface_contact`.
- The formula of panel d is set at 6.6 pt (indices 5.6 pt) so that it stays inside the 86 mm column; the brief asks for 7.5 pt or larger, which makes it about 95 mm wide.
