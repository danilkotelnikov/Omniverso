# Unbalanced transport turns exposure and cost into a soft contact plan while preserving a separate debiased comparison

**Slug.** `fig-10-contact-uot`.

**Target section.** Engine.

**Panels (from build source).** A, B, C, D.

**Canvas.** 183 mm wide by 150 mm tall.

**Width class.** double_column.

**Aspect ratio.** 1.2200.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

$C_{\mathrm{pred}}$ is the learned conditioning output, $\Gamma^{(0)}$ is an optional nonnegative solver initialization and $\Gamma^*_{\mathrm{UOT}}$ is the accepted optimizer result with its residual, tolerance and cost digest.

## Prose prompt block

```
A print-ready scientific figure titled "Unbalanced transport turns exposure and cost into a soft contact plan while preserving a separate debiased comparison". The plate is a single vector figure, 183 millimetres wide by 150 millimetres tall, aspect ratio 1.2200. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panels C and D on the bottom. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is learned contact prediction, initialization and accepted UOT plan as separate objects. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "A". Panel A label: "Learned contact". Panel A label: "$C_{\rm pred}$". Panel A label: "Initialization". Panel A label: "$\Gamma^{(0)}\geq0$". Panel A label: "Accepted plan". Panel A label: "$\Gamma^*_{\rm UOT}$". Panel A label: "$p_\theta(X\mid A,E,F)=\int p_\theta(X\mid\Gamma,F)\,p_\theta(\Gamma\mid A,E,F)\,\mathrm{d}\Gamma$". Panel A label: "Prediction, initialization and optimizer result retain separate identifiers.". Panel B is literal contact plan, marginals, unmatched mass and generalized KL. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "rows = (0.4, 0.3)". Panel B label: "columns = (0.4, 0.3)". Panel B label: "marginal KL $\approx0.057$". Panel B label: "[per-item label: each value from the numeric table below, formatted to 1 decimal place]". Panel C is numerical decomposition of the entropic UOT objective. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "dimensionless objective contribution". Panel C label: "$\rho=1,\quad\varepsilon=0.1$". Panel C label: "[per-item label: each value from the numeric table below, formatted to 5 decimal places]". Panel D is separation of directional contact optimization and common-space Sinkhorn divergence. Panel D draws only the labels listed for panel D below, verbatim, in the order given. Panel D label: "D". Panel D label: "RE cost". Panel D label: "$C_{RE}$". Panel D label: "Contact plan". Panel D label: "$\Gamma^*_{\rm UOT}$". Panel D label: "Consumers". Panel D label: "condition, guide,\nevaluate". Panel D label: "Common space". Panel D label: "$\alpha,\beta$ on $\mathcal{Z}$". Panel D label: "Cross + self OT". Panel D label: "one symmetric cost". Panel D label: "Debiased report". Panel D label: "$S_{\varepsilon,\rho}(\alpha,\beta)$". Panel D label: "mass correction: $0.1(1.0-0.8)^2/2=0.002$". Panel D label: "The two lanes use different declared costs.". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `A`

- `Learned contact`

- `$C_{\rm pred}$`

- `Initialization`

- `$\Gamma^{(0)}\geq0$`

- `Accepted plan`

- `$\Gamma^*_{\rm UOT}$`

- `$p_\theta(X\mid A,E,F)=\int p_\theta(X\mid\Gamma,F)\,p_\theta(\Gamma\mid A,E,F)\,\mathrm{d}\Gamma$`

- `Prediction, initialization and optimizer result retain separate identifiers.`

### Panel B drawable labels

- `B`

- `rows = (0.4, 0.3)`

- `columns = (0.4, 0.3)`

- `marginal KL $\approx0.057$`

- `[per-item label: each value from the numeric table below, formatted to 1 decimal place]`

### Panel B source-only strings (present in build source, not drawn on canvas)

- `plan`

- `declared UOT KL values are inconsistent`

- `$E_1$`

- `$E_2$`

- `$R_1$`

- `$R_2$`

- `.1f`

### Panel C drawable labels

- `dimensionless objective contribution`

- `$\rho=1,\quad\varepsilon=0.1$`

- `[per-item label: each value from the numeric table below, formatted to 5 decimal places]`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `UOT objective terms do not sum to the declared total`

- `cost`

- `row KL`

- `column KL`

- `entropic`

- `total`

- `.5f`

### Panel D drawable labels

- `D`

- `RE cost`

- `$C_{RE}$`

- `Contact plan`

- `$\Gamma^*_{\rm UOT}$`

- `Consumers`

- `condition, guide,
evaluate`

- `Common space`

- `$\alpha,\beta$ on $\mathcal{Z}$`

- `Cross + self OT`

- `one symmetric cost`

- `Debiased report`

- `$S_{\varepsilon,\rho}(\alpha,\beta)$`

- `mass correction: $0.1(1.0-0.8)^2/2=0.002$`

- `The two lanes use different declared costs.`

### Panel D source-only strings (present in build source, not drawn on canvas)

- `mass correction example is inconsistent`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 0.03, 0.35, 8.5, 0.18, 8

### Panel B numeric literals

- 1, 0, 0.5, 2, 0.62, 8.5, 0.48, 0.3, 9.0, 0.75, 1e-09

### Panel C numeric literals

- 5, 0.68, 0.75, 0, 0.205, 0.02, 0.94, 8.5, 1e-09, 8, 1.14, 10, 0.075, 9.5

### Panel D numeric literals

- 8.0, 0.03, 0.15, 8.5, 0.06

## Panel geometry (grid position and span)

The 12-column grid is used by every plate.

Panel positions in the current plate follow the build source when the build renders more panels than the layout skeleton declares; otherwise they follow the layout skeleton.

panels A and B on the top; panels C and D on the bottom.

## Palette hexes with semantic roles

- `#E7F6F2`, Qualified, validated or accepted state (fill).

- `#247A73`, Qualified, validated or accepted state (stroke).

- `#E8F0FE`, Input, data or observation (fill).

- `#3F67A6`, Input, data or observation (stroke).

- `#F1EAFE`, Learned or trainable component (fill).

- `#685099`, Learned or trainable component (stroke).

- `#56616D`, Neutral line.

- `#EEF1F4`, Neutral structure or context (fill).

- `#5D6773`, Neutral structure or context (stroke).

- `#46515D`, Secondary text.

- `#16202A`, Primary text.

## Aspect ratio (from declared millimetres, not from rendered pixels)

aspect_ratio = width_mm / depth_mm = 183 / 150 = 1.220000.

## Target section

Target section for the manuscript: Engine.

Purpose recorded in the build source: Learned contact plans, unbalanced transport, debiased comparison.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **mass_correction_example** (panel D). Identity: 0.1 * (1.0 - 0.8)^2 / 2 = 0.1 * 0.04 / 2 = 0.002. Independent recomputation passes. Expected value: `0.002`.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: epitope, antigen.

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
