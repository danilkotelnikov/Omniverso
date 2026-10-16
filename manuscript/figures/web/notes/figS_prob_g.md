# figS_prob_g, grammar plate (2026-10-16; evening type ladder; Astra overclaim fixes applied)

Files (all under `manuscript/figures/web/`): `figs/figS_prob_g.html`, `plots/figS_prob_g.py` (+ `plots/figS_prob_g.svg`), build output `out/figS_prob_g.{html,pdf,png}`. Canvas 178 x 61 mm. Build: `py -3 -B manuscript/figures/web/plots/figS_prob_g.py`, then from `web`: `node build.mjs figS_prob_g 178 design_tokens_E.json`, then from the repo root `py -3 -B manuscript/figures/web/qa_fig.py figS_prob_g`. No structure render is used.

## Replaces
The plate replaces figS_math_1 panel c, figS_math_3 panel a and figS_density panel a. No manuscript callout `{{REF:figS_prob}}` exists yet. The old callouts are `{{REF:figS_density}}` in `sections/s01-mathematical-supplement.md` line 123 (worked examples of the bridge, the score and density tracking) and the plate list `{{IMG:figS_math}}`, `{{IMG:figS_density}}` in `sections/s07-supplementary-figures.md`; they must be re-pointed when the plate enters the manuscript.

## Message in one sentence
A probability is an area under a density, and when the state moves along the path the density moves with it: the same canvas (time u across, state q up) carries the transported density of the ODE (b) and the Gaussian kernel of the noise bridge (c), two different analytic constructions.

## What each panel shows, and from what data
Running toy: the ODE dq/du = -q with the initial crowd p_0 = N(2, 0.25^2) (figS_math_3 a), and the bridge with interpolant I(u) = 2u and gamma(u) = 1.6 u (1 - u) (figS_density a). The state axis q (-0.4 to 3.0) has the same height in a (right tile), b and c, and b and c have the same size and time axis, so the ticks a and b line up across a and b.
- **a** (from figS_math_1 c). Left tile: the discrete mass 0.7, 0.2, 0.1 over Ser, Gly, Ala. Right tile: the density p_0 of the toy, drawn with q vertical; the shaded area between a and b is the probability. Change against the source: the interval is a = 1.5, b = 2.5 (standard normal with a = -1 and b = 1.25 before), so that a and b are the start points of the two grey ODE paths of b; the symbols are unchanged and no value is printed.
- **b, headed "ODE"** (from figS_math_3 a). Heat map of p_u(q) = p_0(q e^u) e^u over (u, q), computed from the change of variables for dq/du = -q (asserted: p_1 integrates to 1, its peak is e times that of p_0). ODE paths q_0 = 1.5, 2, 2.5 (q_0 = 2 in blue with the dots q_0 and q_1 = 2/e, the other two in grey). Labels p_0, q_0, q_1, p_1; the equation dq/du = -q and the colour key (one gradient bar, "density") sit in the band above the plot.
- **c, headed "Bridge"** (from figS_density a). Same canvas: eight bridge draws (grey, key text "analytic bridge draws", seed 20261011, same call order as the alt script), interpolant I (blue), the kernel at u = 0.5 (vermillion profile, key text "analytic Gaussian kernel", dotted guide, black dot at the marked state, arrow for the direction of the score), gamma(u) as a strip above (0.4 at u = 0.5, zero at both ends). The heat map behind the draws is the kernel N(I(u), gamma(u)^2) at every u (new against the source, which drew only the slice at u = 0.5; the slice is the vermillion profile).
- **Displayed equation of c:** `s_0.5(0.8) = 1.25`, the score at the marked point only (u = 0.5, q = 0.8), not a formula for all q. Checked against the alt script: I(0.5) = 1, gamma(0.5) = 0.4, E[zeta | q] = -0.5 at the marked state, so q = I + gamma E[zeta | q] = 0.8 (`Q_SCORE`) and s = -E[zeta | q] / gamma = 1.25; the script asserts both and also the Gaussian-kernel form -(q - I)/gamma^2 = 1.25.
- Line styles: heavy solid (path, interpolant, kernel), thin solid grey (other paths, draws), dotted (the u = 0.5 guide, a construction line). No dashes. Heat maps of b and c share one colour scale (power 0.5 of the density, the top of the scale is the peak of p_1).

## Caption text to add
"Panels b and c show distinct analytic constructions; neither uses a learned field." Also: "In b the density is p_u(q) = p_0(q e^u) e^u, the change of variables for dq/du = -q with p_0 = N(2, 0.25^2); a = 1.5 and b = 2.5 are the start points of the grey paths, so the area in a is the mass between them. In c the shading is the Gaussian kernel with mean I(u) and standard deviation gamma(u); the displayed score is the value at u = 0.5 and q = 0.8 only, where E[zeta | q] = -0.5 and gamma = 0.4."

## Claim boundary (in the figure, 8 words)
"Computed toy example; no Omniverso output is shown." Both heat maps are computed from the equations of Supplementary Section S1; nothing in this plate is output of the model.

## Panel titles dropped (for the caption)
- a: "Probability mass and density" (the bold object names "Discrete" and "Continuous" stay)
- b: "ODE state and density transport" (now the 1-word heading "ODE")
- c: "Bridge noise and the score" (now the 1-word heading "Bridge")

## Words and type
By the PDF count the plate has 66 words; 26 of them are tick numbers, tick letters and bar values, so 40 remain besides ticks (39 by the visible strings, equations counted as tokens); limit 40. No label has more than 6 words; the footnote has 8. Type (PDF): panel letters 9 pt, headings and object names 7.5 pt bold, labels 7 pt, maths 8.4 pt (scripts 6.55 pt), tick labels 6.5 pt, footnote 6.5 pt; smallest text 6.5 pt. Equations: one in the band above b, one under c.

## Left out (handled by someone else; not drawn here)
- figS_math_1: a (counting formula with the 25-cell strip: equation block and one sentence), b (scalar, vector, matrix, tensor: table)
- figS_math_2: a (derivative and chain rule: equation block), b (Jacobian table with numbers: equation block)
- figS_math_3: b (two conditional paths: equation block), c (block-normalised loss: caption sentence), d (coordinate profiles and dimension count: table)
- figS_density: b (velocity, transport PDE, marginal: equation block), c (divergence and log density: caption sentence)
- (c of figS_math_2 and d of figS_density go to the plate figS_geom_g.)

## Content that moved out of the figure (exact text, where it goes)
To the caption or the equation block of the plate (all from the sources; nothing new):
- Equations dropped from panel a: `sum_s P(s | c_gen) = 1` and `P(a <= q <= b | c_gen) = integral from a to b of p(q | c_gen) dq`. Caption sentence kept from the source: "Probability mass of one amino-acid position (0.7, 0.2, 0.1) and the probability of an interval from a to b as the shaded area under a density." Abbreviations: Ala, alanine; Gly, glycine; Ser, serine.
- Dropped from panel b: "q_0 = 2, q_1 = 2/e ~ 0.736"; "initial crowd p_0" (label now p_0); "p_1 contracted by e^-1" (label now p_1); "master time u" (now u).
- Dropped from panel c: the general formula `s(q) = -E[zeta | q] / gamma` (it is now the single value s_0.5(0.8) = 1.25) and the line "u = 0.5: gamma = 0.4, E[zeta | q] = -0.5" (in the caption text above); "state coordinate" (the q axis is that of b); "master time u" (now u); "interpolant I" (now I); "bridge draws" and "kernel" (now with the word "analytic").
- Dropped from panel a: x titles "amino-acid identity" (the tick names Ser, Gly, Ala say it) and "density per unit q"; the old title "dimensionless coordinate q" is replaced by the shared q axis. Old caption words that need a change: "kernel (orange)" is vermillion.
- Dropped from the key: "low" and "high" at the ends of the gradient (caption: "darker, denser").

## QA output (`qa_fig.py figS_prob_g`)
ink 11.8 % ok, cells 40.4 % **FAIL** (limit 25), band 3.3 % ok, blank 6.2 % **FAIL** (limit 6.0), type 6.5 pt ok, renders 50.0 and 48.5 mm ok (the two heat maps, 600 dpi), words 66, size 178.1 x 61.0 mm, fonts Arial regular, bold and italic only. PDF text-box collision check (`collide.py` in the session scratchpad, pairwise overlap of text spans): no overlap.
- Reason for cells and blank: the empty cells are the state space of the two heat maps (the triangles above and below the ribbon, white because the density there is zero), the white above the Gly and Ala bars and the free right side of the density tile; the largest empty rectangle (6.2 %) is the lower-left triangle of b. This is empty space that encodes a quantity (grammar rule 19), not a gutter.
- Build and look rounds: six (the first four at the old type ladder; the fifth at the evening ladder; the sixth after the overclaim review).

## Colours
Design-E values only (ink #111111, line #222222, sub #444444, rule #8A8A8A, indigo fill #D9DBFB and edge #3C34D6) and Okabe-Ito data colours (blue, sky, vermillion, black). The heat-map ramp (white, indigo fill, indigo edge) is baked into the raster layer of the plot SVG, so the build-time remap cannot recolour it: for a new palette change `IND_FILL` and `IND_EDGE` in `plots/figS_prob_g.py` and `RAMP` in the page, then re-run the plot script.

## Kit requests and local helpers
1. `kit.js` `M()` has no gamma, zeta, xi (and no `\leq`, `\sum`, `\int`, `\Vert`): the page writes the Unicode characters (all in Arial: checked in arial.ttf and ariali.ttf) and a local wrapper in `R()` sets the Greek letters italic. Please map them in the kit.
2. Chrome's PDF printer rasterises CSS and SVG gradients (a 36 x 6 px image appeared and `qa_fig` counted it as a 12 mm render); the colour key is 40 vector steps drawn by the page.
3. `plots_common.save_plot_layer` has no dpi argument, so images in the SVG are resampled at 100 dpi; the plot script sets `matplotlib.rcParams["savefig.dpi"] = 600` before saving. A dpi argument would be cleaner.
4. `f.rich` still defaults to `fs = 6.2`; the page passes `fs: 7` and `mfs: 8.4` through its `R()` helper.

## Open points
- The heat map of c and the interval a = 1.5, b = 2.5 are new against the sources (consequences of the stated equations); the author should look at them.
- If the author prefers the old standard normal in the right tile of a, the link between a and b is lost; the symbols and the caption sentence stay.
- The equation dq/du = -q sits above b with the colour key, instead of an aligned row under the three panels; the other equations moved to the caption because of the 40-word limit.
