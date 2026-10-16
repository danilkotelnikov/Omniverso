# figS_guid_g, grammar plate (2026-10-16, type ladder of the evening update)

Files: `web/figs/figS_guid_g.html`, `web/plots/figS_guid_g.py` (+ `.svg`), output `web/out/figS_guid_g.{html,pdf,png}`. Build: `py -3 -B manuscript/figures/web/plots/figS_guid_g.py` from the repo root, then `node build.mjs figS_guid_g 178 design_tokens_E.json` from `figures/web`. Size 178 x 87.5 mm, 3 panels, no raster, no structure.

## Message (one sentence, 18 words, for the caption lead)

Worked examples: a minimum-norm direction for two losses, the support an importance ratio needs, and concentrated particle weights.

## What each panel shows, and from what data

All three are worked examples with chosen numbers (nothing measured, no Omniverso output). Every number is the one of `alt/src/figS_guidance.py` and is re-asserted in the plot script (lambda* = (0.8, 0.2), w = (0.8, 0.4), g1.w = g2.w = |w|^2 = 0.8, w perpendicular to the segment g1 g2, ESS 4.00 and 1.37 = 1/0.73, disc area ratio 0.85 : 0.05 = 17).

- **a, geometry (Chung et al. Fig 3 type).** Whitened plane with G = I. Arrows from the origin: g1 = (1, 0) blue, g2 = (0, 2) vermilion (Okabe-Ito, as in the alt), the minimum-norm combination w = (0.8, 0.4) green (solid, thick), and -w green with an open head (a derived direction, not a stored object). Dotted line = convex combinations of g1 and g2; the small square marks the right angle between w and that line. The legend with arrow swatches sits directly under the picture inside the card (gradients, min-norm, convex combinations, descent). Two equations under the card (rows shared with panel b).
- **b, support bars.** Grey bar = proposal R, indigo bar = base K (indigo because K is the base model's transition; grammar rule 10 keeps indigo for the base model), rose hatched part = base mass outside the proposal support (hatch so the state is not colour only). Upper case admitted (K inside R), lower case rejected (K sticks out to the right). Chips admitted (mint) and rejected (rose) carry the words. Arrow under the bars = the next-state axis. Two equations under the card. Case 2 uses the numbers of the E page (R 0.10 to 0.62, K 0.30 to 0.90; K drawn 0.30 to 0.62 indigo plus 0.62 to 0.90 hatched); case 1 R 0.10 to 0.90, K 0.30 to 0.70.
- **c, particle set as discs (Naesseth et al. Figs 2.1 to 2.3 type).** Row = particle k (1 to 4), column = weight set (equal; concentrated), disc AREA = normalised weight (radius = 3.4 mm x sqrt(w / 0.25)); one hue, because it is the same four particles and only the weights change (maths rule 1). Weights 0.25 x 4 and (0.85, 0.05, 0.05, 0.05) are printed next to the discs. No ancestry arrows (the manuscript has no resampling example). The effective sample size is deliberately not in the picture (see caption text below).

## Claim-boundary text (footnote, 12 words)

"Worked examples with chosen numbers, not measured. No Omniverso output is shown." Status: one chevron band, "Full system / designed" (the guidance and SMC of section 208 belong to the full system; dashed lines are not used anywhere else).

## Panel titles dropped (for the caption)

- a: Metric + MGDA for two objectives
- b: Support needed for an importance ratio
- c: Concentrated weights shrink the effective sample size

Letters in this plate are a, b, c (they were b, c, d on the original plate; the original panel a, the guided step, is not redrawn: it repeats `fig_modules` c and was already cut in the alt and E versions).

## Words

Old E page: 187 words in the PDF. Now: 99 PDF tokens, of which 66 contain a letter. By the grammar's count (plain words plus one token per symbol, numbers and tick numbers not counted, footnote apart): a 15 (g1, g2, w, -w; gradients, min-norm, convex combinations, descent; 6 symbol tokens of the two equations), b 15 (proposal R, base K, admitted, rejected, outside R, next state, 5 equation tokens), c 5 (equal, concentrated, particle, area, weight), band 3 = 38. Longest label: 2 words. Footnote 12 words.

## Content moved out of the figure (exact text, and where it should go)

Caption, panel a (equation block of the old panel and its note):
"For G = I, g1 = (1, 0) and g2 = (0, 2) (axes: whitened state coordinates 1 and 2), the minimum-norm convex combination has lambda* = (0.8, 0.2) and w = 0.8 g1 + 0.2 g2 = (0.8, 0.4). Then g1^T w = g2^T w = |w|^2 = 0.8, so -w lowers both losses to first order. The dotted line joins the convex combinations; the small square marks the right angle."
Dropped from the picture: the lines "G = I", "lambda* = (0.8, 0.2)", "so -w lowers both losses to first order", the axis labels "whitened state coordinate 1 / 2" (the axes are unlabelled cross-hairs; the caption names them).

Caption, panel b:
"An importance ratio exists where the base kernel K_j has support inside that of the proposal kernel R_j (upper pair, admitted). Where part of the base support lies outside (hatched), the proposal is rejected. Bars show supports only." Dropped labels: "base support inside proposal support", "part of base support outside proposal", "no proposal support" (now "outside R"), "next state q_j" (now "next state"), and the second "proposal R" / "base K" labels (the second case repeats the order of the first).

Caption, panel c (effective sample size, equation block and sentences):
"Equal weights give an effective sample size (ESS) of 4.00; weights (0.85, 0.05, 0.05, 0.05) give 1/0.73 ~ 1.37. ESS = 1 / sum_k wbar_k^2; 1/(4 x 0.25^2) = 4.00; 1/(0.85^2 + 3 x 0.05^2) = 1/0.73 ~ 1.37. Four stored particles carry about 1.37 equally weighted trajectories in the second cloud. ESS is a diagnostic, not an error budget." Dropped from the picture: the column titles "Equal weights" and "Concentrated weights" (now "equal", "concentrated"), "ESS = 4.00" and "ESS = 1.37", the axis label "normalised particle weight", "particle k" (now "particle"), the bar charts themselves.

Optional caption sentence for the legend: "Solid arrows are vectors; the open head marks a derived direction; dotted line, convex combinations; hatched, base mass without proposal support; disc area is the normalised weight."

## Choices that deviate from the sources (for the author)

- Status band added (one, full width of panel a). Dashed means full-system status in this paper, so the old dashed -w arrow and the old dashed convex-combination line are drawn as an open-headed solid arrow and a dotted line (key inside the figure, three styles at most: solid, dotted, open head).
- Panel cards (state cards, transparent fill) around the three pictures; equations sit under the cards. Without the cards the empty-cell mark fails (40 % against 25 %); remove them if the author prefers an open layout.
- Disc colour is one hue (Okabe-Ito blue at 50 % alpha), not blue and vermilion as in the old bar charts, because the two columns are the same particles.
- Equation lines of the old panels are cut to two per panel; the dropped ones are in the caption text above.

## One toy per plate that returns

Not met in the strict sense. The three panels are separate worked examples of the supplement (a two-loss example, a pair of kernels, four weights) with numbers that may not be changed, so no single toy can run through them. What returns: the same weight-as-area language is used only in c, and panel c itself obeys rule 1 (same grid, same particles, only the weights change). I did not add discs to panel a for the lambda weights (it would add content that is not in the manuscript).

## QA (qa_fig.py, run from the repo root)

ink 9.1 %, empty cells 21.7 %, longest empty band 3.9 %, blank rectangle 4.1 %, smallest type 6.5 pt (6.55 pt in the PDF; text set at 6.6 pt because Chrome writes 6.5 pt as 6.49), no raster. All marks hold. PDF fonts: ArialMT, Arial-BoldMT, Arial-ItalicMT only. Colours: Okabe-Ito and design-E hex values only (tints by alpha). No overlap found by eye in two build-and-look rounds on the 600 dpi PNG (five rounds in all).

## Kit requests and local helpers

- Local helper `mx()` in the page (a copy of the kit's `M()` with omega, Psi, a double bar and a much-less-than sign made of two tight "<" characters; none of those glyphs exist in Arial). Request: add them to `M()`.
- The page overrides `.letter b` (9 pt) and `.band b` / `.band span` (7.5 and 7 pt) by CSS because the kit still has the old sizes.
- `state()` has no transparent option; the page sets `background: transparent` on the card so that the plot layer below stays visible.
- Request: a legend swatch helper (arrow, dotted line, patch) in the kit; here the swatches are drawn in the plot layer.
- qa_fig.py measures 6.5 pt text as 6.49 pt; a 6.6 pt setting passes. Suggest a tolerance of 0.05 pt.

## Open points

- Panel b shows the labels "proposal R" and "base K" for the first case only (heads once); the second case relies on position and colour.
- The legend word "descent" stands for "-w lowers both losses to first order"; the full phrase is in the caption text.
- I built `fig_flow_g` once at the start only to test the toolchain (same inputs, same outputs).
