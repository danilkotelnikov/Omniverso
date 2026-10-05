# Guidance uses decoder-aware common descent while SMC requires an explicit stochastic support correction

**Slug.** `fig-08-guidance-smc`.


Domain terms used on this plate include effective sample size (ESS).
**Target section.** Engine.

**Panels (from build source).** A, B, C, D.

**Canvas.** 183 mm wide by 150 mm tall.

**Width class.** double_column.

**Aspect ratio.** 1.2200.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

With $G=I$, $g_1=(1,0)$ and $g_2=(0,2)$, the minimum-norm convex combination uses the callout $\lambda^*=(0.8,0.2)$ and gives the accepted combined direction $w=(0.8,0.4)$.

## Prose prompt block

```
A print-ready scientific figure titled "Guidance uses decoder-aware common descent while SMC requires an explicit stochastic support correction". The plate is a single vector figure, 183 millimetres wide by 150 millimetres tall, aspect ratio 1.2200. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panels C and D on the bottom. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is metric minimum-norm convex combination for two objectives. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "$g_1$". Panel A label: "$g_2$". Panel A label: "$w$". Panel A label: "whitened state coordinate 1". Panel A label: "whitened state coordinate 2". Panel A label: "$\lambda^*=(0.8,0.2)$". Panel B is typed decoder-aware guidance and hard molecular admission. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "Current state". Panel B label: "$\bar q_u$". Panel B label: "Clean estimate". Panel B label: "shared endpoint type". Panel B label: "Typed utilities". Panel B label: "scaled losses". Panel B label: "Metric + MGDA". Panel B label: "common direction". Panel B label: "Trust update". Panel B label: "$h\|w\|_G\leq\Delta_G$". Panel B label: "Hard decode". Panel B label: "molecular checks". Panel B label: "Hard construct rules remain outside the optimizer.\nA failed molecular check rejects the step.". Panel C is absolute-continuity support condition for stochastic SMC correction. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "base K". Panel C label: "proposal R". Panel C label: "admitted". Panel C label: "rejected". Panel D is effective sample size for equal and concentrated particle weights. Panel D draws only the labels listed for panel D below, verbatim, in the order given. Panel D label: "normalized particle weight". Panel D label: "ESS = 4.00". Panel D label: "ESS = 1.37". Panel D label: "ESS =\n$1/\sum_k \bar w_k^2$". Panel D label: "[per-item label: each value from the numeric table below, formatted to 2 decimal places]". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `$g_1$`

- `$g_2$`

- `$w$`

- `whitened state coordinate 1`

- `whitened state coordinate 2`

- `$\lambda^*=(0.8,0.2)$`

### Panel A source-only strings (present in build source, not drawn on canvas)

- `equal`

- `MGDA example is inconsistent`

- `box`

### Panel B drawable labels

- `B`

- `Current state`

- `$\bar q_u$`

- `Clean estimate`

- `shared endpoint type`

- `Typed utilities`

- `scaled losses`

- `Metric + MGDA`

- `common direction`

- `Trust update`

- `$h\|w\|_G\leq\Delta_G$`

- `Hard decode`

- `molecular checks`

- `Hard construct rules remain outside the optimizer.
A failed molecular check rejects the step.`

### Panel C drawable labels

- `C`

- `base K`

- `proposal R`

- `admitted`

- `rejected`

### Panel D drawable labels

- `normalized particle weight`

- `ESS = 4.00`

- `ESS = 1.37`

- `ESS =
$1/\sum_k \bar w_k^2$`

- `[per-item label: each value from the numeric table below, formatted to 2 decimal places]`

### Panel D source-only strings (present in build source, not drawn on canvas)

- `ESS examples are inconsistent`

- `equal weights`

- `concentrated weights`

- `.2f`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 1.25, 36, 4, 45, 5, 10, 0.98, 0.1, 8.5, 0.05, 2.02, 0.84, 0.48, -0.12, 1.35, -0.15, 2.25, 0.72, 9.0, 1, 0.0, 1.14, 0.13, 9.5

### Panel B numeric literals

- 8.1, 0.03, 0.14, 8

### Panel C numeric literals

- 7, 0.02, 0.72, 8.5, 0.58, 0.93, 0.65, 0.37, 0.23, 0.3

### Panel D numeric literals

- 4, 0.72, 0.75, -0.7, 9.0, 0, 1.0, 1.5, 0.92, 8.5, 6.7, 0.4, 0.66, 8, 1.14, 10, 0.13, 9.5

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

- `#3F67A6`, Input, data or observation (stroke).

- `#685099`, Learned or trainable component (stroke).

- `#5D6773`, Neutral structure or context (stroke).

- `#46515D`, Secondary text.

## Aspect ratio (from declared millimetres, not from rendered pixels)

aspect_ratio = width_mm / depth_mm = 183 / 150 = 1.220000.

## Target section

Target section for the manuscript: Engine.

Purpose recorded in the build source: Multi-objective guidance, support conditions, particle diagnostics.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **lambda_star_min_norm** (panel A). Identity: Minimum-norm combination of g1=(1,0) and g2=(0,2) under G=I over the simplex; l = 4/5 = 0.8 and 1-l = 0.2. Independent recomputation passes. Expected value: `[0.8, 0.2]`.

- **combined_direction** (panel A). Identity: w = 0.8*(1,0) + 0.2*(0,2) = (0.8, 0.4). Independent recomputation passes. Expected value: `[0.8, 0.4]`.

- **ess_uniform** (panel D). Identity: The effective sample size (ESS) equals 1 / sum(w_i^2); with w = (0.25, 0.25, 0.25, 0.25) that gives 4.00. Independent recomputation passes. Expected value: `4.0`.

- **ess_concentrated** (panel D). Identity: ESS = 1 / (0.85^2 + 3 times 0.05^2) = 1 / 0.73 ≈ 1.3698630137. Independent recomputation passes. Expected value: `1.3698630137`.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: ESS (effective sample size).

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
