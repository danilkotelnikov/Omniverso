# figS_geom_g, grammar plate (2026-10-16; evening type ladder; Astra overclaim fixes applied)

Files (all under `manuscript/figures/web/`): `figs/figS_geom_g.html`, `plots/figS_geom_g.py` (+ `plots/figS_geom_g.svg`), build output `out/figS_geom_g.{html,pdf,png}`. Canvas 178 x 70 mm. Build: `py -3 -B manuscript/figures/web/plots/figS_geom_g.py`, then from `web`: `node build.mjs figS_geom_g 178 design_tokens_E.json`, then from the repo root `py -3 -B manuscript/figures/web/qa_fig.py figS_geom_g`. No structure render is used.

## Replaces
The plate replaces figS_math_2 panel c and figS_density panel d. No manuscript callout `{{REF:figS_geom}}` exists yet. The old callouts are `{{REF:figS_math}}` (with `{{REF:figS_guidance}}`) in `sections/s01-mathematical-supplement.md` line 503 (the decoder metric) and `{{REF:figS_density}}` at line 123; the plate list `{{IMG:figS_math}}`, `{{IMG:figS_density}}` in `sections/s07-supplementary-figures.md`. They must be re-pointed when the plate enters the manuscript.

## Message in one sentence
The regularised decoder metric turns a circle of equal-length steps into an ellipse of equal-metric-length steps (a step that is short in the plane can be dear), and an average of Hutchinson probes approaches the trace slowly, while an orthogonal pair in this 2 x 2 toy gives it exactly.

## What each panel shows, and from what data
- **a** (from figS_math_2 c). The plane of steps (Delta q_1, Delta q_2), grid cells of 0.1 x 0.1. Computed with J_h = diag(2, 1), W = I, tau = 0.1, so G = J_h^T W J_h + tau I = diag(4.1, 1.1) and ||Delta q||_G^2 = 0.085 (asserted in the script). Blue circle: all steps of the Euclidean length of Delta q = (0.1, 0.2). Vermillion ellipse: all steps of the same metric length ||Delta q||_G ~ 0.292. Black arrow: the step Delta q = (0.1, 0.2), which lies on both curves (asserted). **The ellipse includes the ridge term:** in the alt script (`alt/src/figS_math_2.py`) `G = J.T @ W @ J + tau * eye(2)` with tau = 0.1 and the ellipse is built from `G[0,0] = 4.1` and `G[1,1] = 1.1`, i.e. 4.0 + 0.1 and 1.0 + 0.1; without tau the diagonal would be (4, 1). That is why the key says "equal regularised metric length". The old dashed circle is a solid blue line (dashes mean the full system); circle and ellipse also differ in weight and in the key text.
- **b** (from figS_density d, plot only). Running means of xi^T J xi over Rademacher probes: five independent probe sequences of 32 probes each (grey; same draws as the alt script: seed 20261011, eight bridge variables drawn first, then the probes), the estimate from the orthogonal pair (1, 1) and (1, -1), (8 - 6)/2 = 1 at N = 2 (vermillion star, key "orthogonal pair, 2D toy"), and the line tr J = 1 (black, solid; it was dashed). J = [[2, 7], [0, -1]]; asserted: every probe gives 8 or -6, and the pair mean equals tr J.
- Line styles: heavy and medium solid (circle, ellipse, tr J, arrow), thin solid grey (probe sequences), grid hairlines. No dashes, no dots.

## Caption text to add
"The orthogonal probes recover this 2 x 2 trace exactly; two arbitrary probes need not." Also: "The blue circle holds steps of equal Euclidean length, the vermillion ellipse steps of equal metric length with G = J_h^T W J_h + tau I = diag(4.1, 1.1) (the ridge term tau I is included); Delta q = (0.1, 0.2) has metric length sqrt(0.085) ~ 0.292. Grey lines are the running means of five independent sequences of 32 Rademacher probes; the star is the mean of the orthogonal pair (1, 1) and (1, -1)." The source caption said "dashed circle" and "solid ellipse": change to "blue circle" and "vermillion ellipse".

## Claim boundary (in the figure, 8 words)
"Computed toy example; no Omniverso output is shown." Both panels are computed from the stated 2 x 2 matrices; nothing is output of the model.

## Panel titles dropped (for the caption)
- a: "Decoder metric and local step cost"
- b: "Two-probe Hutchinson trace"

## Words and type
PDF count 60 words; 20 are tick numbers, so 40 remain besides ticks (36 by the visible strings; limit 40). No label has more than 6 words; the footnote has 8. Equations: one in a (`||Delta q||_G ~ 0.292`), none in b. Type (PDF): panel letters 9 pt, labels 7 pt, maths 8.4 pt (scripts 6.55 pt), tick labels 6.5 pt, footnote 6.5 pt; smallest text 6.5 pt.

## Left out (handled by someone else; not drawn here)
- figS_math_1: a (counting formula, strip), b (scalar, vector, matrix, tensor)
- figS_math_2: a (derivative and chain rule with the three-box chain: equation block), b (Jacobian table with numbers: equation block)
- figS_math_3: b (two conditional paths), c (block-normalised loss), d (coordinate profiles and dimension count)
- figS_density: b (velocity, transport PDE, marginal), c (divergence and log density)
- (c of figS_math_1, a of figS_math_3 and a of figS_density go to the plate figS_prob_g.)

## Content that moved out of the figure (exact text, where it goes)
Caption or equation block of the plate (all from the sources; nothing new):
- From figS_math_2 c: `G = J_h^T W J_h + tau I`; `G = diag(4.1, 1.1)`; `J_h = diag(2, 1), W = I, tau = 0.1, Delta q = (0.1, 0.2)`; `||Delta q||_G = sqrt(4.1 (0.1)^2 + 1.1 (0.2)^2) = sqrt(0.085)`.
- From figS_density d (caption list): "Jacobian J" with the matrix [[2, 7], [0, -1]]; "Probe (1,1)": `xi^T J xi = 8`; "Probe (1,-1)": `xi^T J xi = -6`; "Paired mean": `(8 - 6)/2 = 1`; `E[xi^T J xi] = tr(J) = 1`; "Finite independent probe averages usually retain sampling variation."
- Old key texts replaced: "equal decoded-feature cost" by "equal regularised metric length"; "running means of five runs" by "five independent probe sequences"; "paired estimate" by "orthogonal pair, 2D toy". The y title "mean of xi^T J xi" and the x title "probes N" are as in the source.

## QA output (`qa_fig.py figS_geom_g`)
ink 3.8 % **FAIL** (limit 9), cells 39.6 % **FAIL** (limit 25), band 2.8 % ok, blank 6.4 % **FAIL** (limit 6), type 6.5 pt ok, no raster (n/a), words 60, size 178.1 x 70.2 mm, fonts Arial regular, bold and italic only. PDF text-box collision check (`collide.py` in the session scratchpad): no overlap.
- Reason for ink, cells and blank: the plate is two hairline plots with a key column each (the grammar ink mark is set for pale diagrams with fills). The empty cells are the plot interiors outside the circle and the ellipse, the free upper right of the estimator plot and the empty top and bottom of the two key columns. An 89 mm version with a above b should raise the ink share (an estimate, not built or tested).
- Build and look rounds: six.

## Colours
Design-E values only (ink #111111, line #222222, sub #444444, rule #8A8A8A, grey fill #EEEEEE for the grid) and Okabe-Ito data colours (blue, vermillion, black). No raster layer, so the build-time remap reaches every colour.

## Kit requests and local helpers
1. `kit.js` `M()` has no gamma, zeta, xi and no `\Vert`: the page writes the Unicode characters (all in Arial) and a local wrapper in `R()` sets the Greek letters italic. Please map them in the kit.
2. `f.rich` still defaults to `fs = 6.2`; the page passes `fs: 7` and `mfs: 8.4` through its `R()` helper.
3. The star in the key is a local SVG polygon (the glyph for a star is not in Arial).

## Open points
- The brief named the idea of a unit square and its image (Arvanitidis). The plate shows the grid cell of the step plane and the two unit curves; a drawn image of the square under the metric would need the map G^(1/2) and numbers (2.025, 1.049) that the sources do not contain, so it was not drawn.
- The two panels use two different 2 x 2 matrices (G in a, J in b), as in the sources, so no single toy runs through the plate; the shared parts are the plot size, the axis style and the colour code.
- "Orthogonal pair" is a property of the two probes (1, 1) and (1, -1) in this toy; the star is not an estimate that holds for arbitrary probes.
- Option: a one-column 89 mm version (a above b); say if wanted.
