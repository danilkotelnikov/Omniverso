# Ambiguity-aware exact-size portfolio design

**Slug.** `fig-11-risk-portfolio`.

**Target section.** Benchmarking.

**Panels (from build source).** A, B, C, D.

**Canvas.** 183 mm wide by 220 mm tall.

**Width class.** double_column.

**Aspect ratio.** 0.8318.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

three registered ambiguity families stress a common dimensionless utility (registered as such): a differentiable entropic penalty over finite worlds, a hard Kullback–Leibler (KL) ball, and an offline Wasserstein ball whose ground cost defines which scenario shifts are nearby.

## Prose prompt block

```
A print-ready scientific figure titled "Ambiguity-aware exact-size portfolio design". The plate is a single vector figure, 183 millimetres wide by 220 millimetres tall, aspect ratio 0.8318. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panels C and D on the bottom. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is compare three registered ambiguity families. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "A". Panel A label: "Three registered ambiguity families". Panel A label: "$U_{ent}=-\eta^{-1}\log\sum_j\pi_j e^{-\eta U_j}$". Panel A label: "$\min_{KL(\nu|\pi)\leq\delta}\sum_j\nu_jU_j$". Panel A label: "$\inf_{W_{c_W}(Q,\widehat P)\leq\rho_W}\,\mathrm{E}_Q[U]$". Panel A label: "Entropic penalty". Panel A label: "finite worlds\nfixed $\eta$\ndifferentiable". Panel A label: "learned". Panel A label: "Hard KL ball". Panel A label: "radius $\delta$\ndual chooses $\lambda$\nfinite worlds". Panel A label: "input". Panel A label: "Wasserstein ball". Panel A label: "ground cost $c_W$\nradius $\rho_W$\noffline stress". Panel A label: "optional". Panel B is show finite-world KL reweighting. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "Entropic reweighting of two surrogate worlds". Panel B label: "Reference $\pi$". Panel B label: "Adversarial $\nu^*$". Panel B label: "worlds 1, 2". Panel B label: "$\eta=2\;\Rightarrow\;U_{ent}\approx0.515$". Panel B label: "[per-item label: each value from the numeric table below, formatted to 3 decimal places]". Panel B label: "[per-item label: each value from the numeric table below, formatted to 3 decimal places]". Panel C is explain exact-size coverage and diminishing returns. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "Coverage grows with diminishing marginal gain". Panel C label: "Target 1". Panel C label: "Target 2". Panel C label: "$F_{cov}(\mathcal{B})=\sum_j w_j\log(1+\sum_{X\in\mathcal{B}}p_j(X))$". Panel C label: "Existing target coverage $S$". Panel C label: "gain". Panel C label: "Exact size". Panel C label: "$|\mathcal{B}|=N$". Panel C label: "Hard feasibility". Panel C label: "self-risk · collision\nformat · assembly". Panel C label: "[per-item label: "Candidate" followed by each value from the numeric table below, formatted to as listed]". Panel C label: "[per-item label: each value from the numeric table below, formatted to 1 decimal place]". Panel D is connect signed-panel calibration with F-COV and F-SET. Panel D draws only the labels listed for panel D below, verbatim, in the order given. Panel D label: "D". Panel D label: "Signed-panel calibration and delivered-set evidence". Panel D label: "Generic PSR". Panel D label: "separate candidate field". Panel D label: "F-COV". Panel D label: "$P_{cal}$". Panel D label: "$P_{gen}$". Panel D label: "later untouched cohort". Panel D label: "F-SET". Panel D label: "FDP UCL ≤ 0.30 / $\Delta D_{80}$ LCL ≥ 0.05". Panel D label: "panel export". Panel D label: "optional diversification". Panel D label: "Candidate $X$". Panel D label: "construct fixed". Panel D label: "input". Panel D label: "Signed panel $\Pi$". Panel D label: "required · forbidden". Panel D label: "neutral". Panel D label: "Pair oracle". Panel D label: "assay-mapped". Panel D label: "learned". Panel D label: "Signed losses". Panel D label: "$\ell_r$ · $\ell_f$". Panel D label: "fail". Panel D label: "$P_{cal}$". Panel D label: "fix thresholds". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `A`

- `Three registered ambiguity families`

- `$U_{ent}=-\eta^{-1}\log\sum_j\pi_j e^{-\eta U_j}$`

- `$\min_{KL(\nu|\pi)\leq\delta}\sum_j\nu_jU_j$`

- `$\inf_{W_{c_W}(Q,\widehat P)\leq\rho_W}\,\mathrm{E}_Q[U]$`

- `Entropic penalty`

- `finite worlds
fixed $\eta$
differentiable`

- `learned`

- `Hard KL ball`

- `radius $\delta$
dual chooses $\lambda$
finite worlds`

- `input`

- `Wasserstein ball`

- `ground cost $c_W$
radius $\rho_W$
offline stress`

- `optional`

### Panel A source-only strings (present in build source, not drawn on canvas)

- `Entropic penalty`

- `finite worlds
fixed $\eta$
differentiable`

- `Hard KL ball`

- `radius $\delta$
dual chooses $\lambda$
finite worlds`

- `Wasserstein ball`

- `ground cost $c_W$
radius $\rho_W$
offline stress`

### Panel B drawable labels

- `B`

- `Entropic reweighting of two surrogate worlds`

- `Reference $\pi$`

- `Adversarial $\nu^*$`

- `worlds 1, 2`

- `$\eta=2\;\Rightarrow\;U_{ent}\approx0.515$`

- `[per-item label: each value from the numeric table below, formatted to 3 decimal places]`

- `[per-item label: each value from the numeric table below, formatted to 3 decimal places]`

### Panel B source-only strings (present in build source, not drawn on canvas)

- `declared adversarial weights do not match the worked example`

- `declared entropic utility does not match the worked example`

- `$\eta=`

- `\;\Rightarrow\;U_{ent}\approx`

- `.3f`

### Panel C drawable labels

- `C`

- `Coverage grows with diminishing marginal gain`

- `Target 1`

- `Target 2`

- `$F_{cov}(\mathcal{B})=\sum_j w_j\log(1+\sum_{X\in\mathcal{B}}p_j(X))$`

- `Existing target coverage $S$`

- `gain`

- `Exact size`

- `$|\mathcal{B}|=N$`

- `Hard feasibility`

- `self-risk · collision
format · assembly`

- `[per-item label: "Candidate" followed by each value from the numeric table below, formatted to as listed]`

- `[per-item label: each value from the numeric table below, formatted to 1 decimal place]`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `Candidate `

- `.1f`

### Panel D drawable labels

- `D`

- `Signed-panel calibration and delivered-set evidence`

- `Generic PSR`

- `separate candidate field`

- `F-COV`

- `$P_{cal}$`

- `$P_{gen}$`

- `later untouched cohort`

- `F-SET`

- `FDP UCL ≤ 0.30 / $\Delta D_{80}$ LCL ≥ 0.05`

- `panel export`

- `optional diversification`

- `Candidate $X$`

- `construct fixed`

- `input`

- `Signed panel $\Pi$`

- `required · forbidden`

- `neutral`

- `Pair oracle`

- `assay-mapped`

- `learned`

- `Signed losses`

- `$\ell_r$ · $\ell_f$`

- `fail`

- `$P_{cal}$`

- `fix thresholds`

### Panel D source-only strings (present in build source, not drawn on canvas)

- `fig-11-risk-portfolio`

- `Ambiguity-aware exact-size portfolio design`

- `Four panels compare ambiguity families, show finite-world reweighting, explain diminishing-return exact-size selection, and bind signed-panel calibration to F-COV and F-SET evidence consumers.`

- `Candidate $X$`

- `construct fixed`

- `Signed panel $\Pi$`

- `required · forbidden`

- `Pair oracle`

- `assay-mapped`

- `Signed losses`

- `$\ell_r$ · $\ell_f$`

- `$P_{cal}$`

- `fix thresholds`

- `$P_{cal}$ LOCO gaps
both UCL ≤ `

- `FDP UCL ≤ `

- `
$\Delta D_{80}$ LCL ≥ `

- `.2f`

- `exports`

- `  `

- `utf-8`

- `__pycache__`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 4, 31.5, 44.5, 8.5, 91.5, 151.5, 55, 179, 0.75, 13, 26, 8.0, 1.05

### Panel B numeric literals

- 4, 59, 8.5, 8.0, 91.5, 98.5, 9.0, 105, 179, 0.75, 5e-11

### Panel C numeric literals

- 4, 109, 5, 153, 8.5, 0, 2.2, 120, 0.75, 1.25, 155, 77, 135, 8.0, 139, 119, 40, 14, 137, 17, 163, 179, 1.05

### Panel D numeric literals

- 4, 167, 201, 37, 14, 49, 94, 38, 140, 39, 67.5, 218, 8.0, 159.5, 8.5, 1.05

## Panel geometry (grid position and span)

The 12-column grid is used by every plate.

Panel positions in the current plate follow the build source when the build renders more panels than the layout skeleton declares; otherwise they follow the layout skeleton.

panels A and B on the top; panels C and D on the bottom.

## Palette hexes with semantic roles

- `#E7F6F2`, Qualified, validated or accepted state (fill).

- `#247A73`, Qualified, validated or accepted state (stroke).

- `#FFF1D6`, Conditional, external or optional step (fill).

- `#A46300`, Conditional, external or optional step (stroke).

- `#FBE8E7`, Failure, exclusion or blocked state (fill).

- `#A14E47`, Failure, exclusion or blocked state (stroke).

- `#E8F0FE`, Input, data or observation (fill).

- `#3F67A6`, Input, data or observation (stroke).

- `#F1EAFE`, Learned or trainable component (fill).

- `#685099`, Learned or trainable component (stroke).

- `#56616D`, Neutral line.

- `#EEF1F4`, Neutral structure or context (fill).

- `#5D6773`, Neutral structure or context (stroke).

- `#46515D`, Secondary text.

## Aspect ratio (from declared millimetres, not from rendered pixels)

aspect_ratio = width_mm / depth_mm = 183 / 220 = 0.831800.

## Target section

Target section for the manuscript: Benchmarking.

Purpose recorded in the build source: Surrogate-world ambiguity, calibration, exact-size selection.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- No derived numeric identity is asserted on this plate; every drawn number is a registered input, not a computed prediction.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: CDR (complementarity-determining region), antigen, Kullback–Leibler, Wasserstein.

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
