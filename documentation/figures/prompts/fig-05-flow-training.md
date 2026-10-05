# Conditional flow matching learns a deterministic master-time field from tractable path targets

**Slug.** `fig-05-flow-training`.

**Target section.** Engine.

**Panels (from build source).** A, B, C, D, E, F.

**Canvas.** 183 mm wide by 248 mm tall.

**Width class.** double_column.

**Aspect ratio.** 0.7379.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

The one-dimensional ODE $\mathrm dq/\mathrm du=-q$ carries $q_0=2$ to $q_1=2/e\approx0.736$ and contracts the initial crowd $p_0$ into $p_1$ by $e^{-1}$.

## Prose prompt block

```
A print-ready scientific figure titled "Conditional flow matching learns a deterministic master-time field from tractable path targets". The plate is a single vector figure, 183 millimetres wide by 248 millimetres tall, aspect ratio 0.7379. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panels C and D on the second; panel E on the third, spanning most of the width; panel F on the bottom, spanning most of the width. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is ODE trajectory and probability conservation. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "A". Panel A label: "ODE state and density transport". Panel A label: "$q_0$". Panel A label: "$q_1$". Panel A label: "$\mathrm{d}q/\mathrm{d}u=-q$". Panel A label: "initial crowd $p_0$". Panel A label: "$p_1$ contracted by $e^{-1}$". Panel B is paired linear and Gaussian conditional paths. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "Conditional training paths". Panel B label: "paired linear path". Panel B label: "$q_u=(1-u)q_0+uq_1$". Panel B label: "$v_{\mathrm{target}}=(4,-2)$". Panel B label: "Gaussian conditional path". Panel B label: "$q_u=\alpha(u)q_1+\sigma(u)\zeta$". Panel B label: "$\mathrm{d}q_u/\mathrm{d}u=3$". Panel C is endpoint coupling profiles. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "Endpoint coupling profiles". Panel C label: "high\ncost". Panel C label: "Each profile records its coupling.". Panel D is profile-normalized block loss. Panel D draws only the labels listed for panel D below, verbatim, in the order given. Panel D label: "D". Panel D label: "Block-normalized residual loss". Panel D label: "$L_{\mathrm{block}}=\lambda_x\|r_x\|_2^2/d_x+\lambda_z\|r_z\|_2^2/(8n_e)$". Panel D label: "Each term is a mean squared error over its own block.". Panel D label: "Coordinate\nblock". Panel D label: "$30/60=0.5$". Panel D label: "input". Panel D label: "Latent block". Panel D label: "$80/160=0.5$". Panel D label: "learned". Panel D label: "Total". Panel D label: "$0.5+0.5=1$". Panel D label: "accepted". Panel E is one master clock and two schedules. Panel E draws only the labels listed for panel E below, verbatim, in the order given. Panel E label: "geometry $t_x=2u-u^2$". Panel E label: "latent $t_z=u^2$". Panel E label: "master clock u". Panel E label: "block-clock progress". Panel E label: "E". Panel E label: "One master clock drives two schedules". Panel E label: "$u=0.25$: $\dot t_x=1.5,\ \dot t_z=0.5$". Panel F is training-to-sampling lifecycle. Panel F draws only the labels listed for panel F below, verbatim, in the order given. Panel F label: "F". Panel F label: "Training and sampling use the field differently". Panel F label: "TRAIN". Panel F label: "SAMPLE". Panel F label: "frozen field". Panel F label: "Endpoint + path". Panel F label: "Target velocity". Panel F label: "Regress field fθ". Panel F label: "$q_0\sim p_0$". Panel F label: "Integrate fθ". Panel F label: "Endpoint q1". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `A`

- `ODE state and density transport`

- `$q_0$`

- `$q_1$`

- `$\mathrm{d}q/\mathrm{d}u=-q$`

- `initial crowd $p_0$`

- `$p_1$ contracted by $e^{-1}$`

### Panel B drawable labels

- `B`

- `Conditional training paths`

- `paired linear path`

- `$q_u=(1-u)q_0+uq_1$`

- `$v_{\mathrm{target}}=(4,-2)$`

- `Gaussian conditional path`

- `$q_u=\alpha(u)q_1+\sigma(u)\zeta$`

- `$\mathrm{d}q_u/\mathrm{d}u=3$`

### Panel C drawable labels

- `C`

- `Endpoint coupling profiles`

- `high
cost`

- `Each profile records its coupling.`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `random pairing`

- `minibatch OT`

- `metric comparison`

### Panel D drawable labels

- `D`

- `Block-normalized residual loss`

- `$L_{\mathrm{block}}=\lambda_x\|r_x\|_2^2/d_x+\lambda_z\|r_z\|_2^2/(8n_e)$`

- `Each term is a mean squared error over its own block.`

- `Coordinate
block`

- `$30/60=0.5$`

- `input`

- `Latent block`

- `$80/160=0.5$`

- `learned`

- `Total`

- `$0.5+0.5=1$`

- `accepted`

### Panel D source-only strings (present in build source, not drawn on canvas)

- `Coordinate
block`

- `$30/60=0.5$`

- `Latent block`

- `$80/160=0.5$`

- `Total`

- `$0.5+0.5=1$`

### Panel E drawable labels

- `geometry $t_x=2u-u^2$`

- `latent $t_z=u^2$`

- `master clock u`

- `block-clock progress`

- `E`

- `One master clock drives two schedules`

- `$u=0.25$: $\dot t_x=1.5,\ \dot t_z=0.5$`

### Panel F drawable labels

- `F`

- `Training and sampling use the field differently`

- `TRAIN`

- `SAMPLE`

- `frozen field`

- `Endpoint + path`

- `Target velocity`

- `Regress field fθ`

- `$q_0\sim p_0$`

- `Integrate fθ`

- `Endpoint q1`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 0, 1, 200, 1.25, 28, 4, 0.1, 0.45, 8, 0.98, 0.5, 0.91, 8.5, 42, -0.55, 0.22, -0.95, -0.12, -1.02, -0.48, 12, 0.4, 0.2, -1.2, 0.72

### Panel B numeric literals

- 1.0, 30, 36, 0.8, 4, 0.18, 0.83, 8.5, 0.29, 0.16, 8, -2.7, 2.7, 220, 0.62, 0.44, 0.76, 0.5, 34, 0.75

### Panel C numeric literals

- 0.04, 0.37, 0.7, 0.83, 0.45, 8, 0.5, 0.1, 0.055, 0.65, 0.78, 8.5, 0.012

### Panel D numeric literals

- 0.5, 0.77, 9, 0.12, 8

### Panel E numeric literals

- 0, 1, 240, 1.25, 0.25, 0.75, 28, 4, 8, 0.62, 0.31, 0.21, 0.04, 0.78, 8.5

### Panel F numeric literals

- 0.08, 0.76, 8.5, 0.34, 0.82, 0.49, 8, 8.2

## Panel geometry (grid position and span)

The 12-column grid is used by every plate.

Panel positions in the current plate follow the build source when the build renders more panels than the layout skeleton declares; otherwise they follow the layout skeleton.

panels A and B on the top; panels C and D on the second; panel E on the third, spanning most of the width; panel F on the bottom, spanning most of the width.

## Palette hexes with semantic roles

- `#E7F6F2`, Qualified, validated or accepted state (fill).

- `#247A73`, Qualified, validated or accepted state (stroke).

- `#FFF1D6`, Conditional, external or optional step (fill).

- `#A46300`, Conditional, external or optional step (stroke).

- `#FBE8E7`, Failure, exclusion or blocked state (fill).

- `#A14E47`, Failure, exclusion or blocked state (stroke).

- `#D8DDE3`, Grid rule.

- `#E8F0FE`, Input, data or observation (fill).

- `#3F67A6`, Input, data or observation (stroke).

- `#685099`, Learned or trainable component (stroke).

- `#56616D`, Neutral line.

- `#46515D`, Secondary text.

## Aspect ratio (from declared millimetres, not from rendered pixels)

aspect_ratio = width_mm / depth_mm = 183 / 248 = 0.737900.

## Target section

Target section for the manuscript: Engine.

Purpose recorded in the build source: Deterministic transport, paths, schedules, loss, sampling.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **ode_endpoint_two_over_e** (panel A). Identity: q(1) = q(0) * exp(-1) = 2 * exp(-1) ≈ 0.7358. Independent recomputation passes. Expected value: `0.7357588823428847`.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: none identified beyond the generic set.

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
