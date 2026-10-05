# Distributed training step and component lifecycle

**Slug.** `fig-14-training-lifecycle`.


Domain terms used on this plate include joint embedding predictive architecture (JEPA).
**Target section.** Workflow.

**Panels (from build source).** A, B, C.

**Canvas.** 183 mm wide by 225 mm tall.

**Width class.** double_column.

**Aspect ratio.** 0.8133.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

an admitted training step preserves sample identifiers, residue masks and data digests from batch construction through forward computation, loss, backward propagation, distributed synchronization and the optimizer update.

## Prose prompt block

```
A print-ready scientific figure titled "Distributed training step and component lifecycle". The plate is a single vector figure, 183 millimetres wide by 225 millimetres tall, aspect ratio 0.8133. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panel A on the top, spanning the full width; panels B and C on the bottom. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is show shared training-step order and conditional events. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "A". Panel A label: "One qualified training step". Panel A label: "Teaching example: $\theta_{new}=1.5-0.01(0.4)=1.496$". Panel A label: "production optimizer owns momentum and second moments". Panel A label: "ids · masks · digest". Panel A label: "autocast profile". Panel A label: "FP32 · finite". Panel A label: "unscale + checks". Panel A label: "DDP / FSDP". Panel A label: "AdamW + counters". Panel B is compare decoder flow and Interface-JEPA training stages. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "Training stages share mechanics, not objectives". Panel B label: "external cofolders, physics and construct checks run under evaluation contracts". Panel B label: "Stage". Panel B label: "Input". Panel B label: "Forward". Panel B label: "Loss". Panel B label: "Dependency /\nboundary". Panel B label: "Artifact". Panel C is record component fit freeze and campaign roles. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "Component lifecycle contract". Panel C label: "Violet learned · blue derived/calibrated · amber external/conditional · grey deterministic". Panel C label: "Component". Panel C label: "Fit or source". Panel C label: "Freeze boundary". Panel C label: "Campaign use". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `A`

- `One qualified training step`

- `Teaching example: $\theta_{new}=1.5-0.01(0.4)=1.496$`

- `production optimizer owns momentum and second moments`

- `ids · masks · digest`

- `autocast profile`

- `FP32 · finite`

- `unscale + checks`

- `DDP / FSDP`

- `AdamW + counters`

### Panel A source-only strings (present in build source, not drawn on canvas)

- `ids · masks · digest`

- `autocast profile`

- `FP32 · finite`

- `unscale + checks`

- `DDP / FSDP`

- `AdamW + counters`

- `Invalid gradient`

- `skip step · diagnostic`

- `JEPA EMA`

- `after optimizer`

- `Checkpoint`

- `when scheduled`

### Panel B drawable labels

- `B`

- `Training stages share mechanics, not objectives`

- `external cofolders, physics and construct checks run under evaluation contracts`

- `Stage`

- `Input`

- `Forward`

- `Loss`

- `Dependency /
boundary`

- `Artifact`

### Panel B source-only strings (present in build source, not drawn on canvas)

- `Stage`

- `Input`

- `Forward`

- `Loss`

- `Dependency /
boundary`

- `Artifact`

- `$q_0$, encoded $q_1$
$u$, context`

- `coordinate +
latent velocity`

- `sequence CE
coord MSE + KL`

- `endpoint-difference
regression`

- `visible +
masked target`

- `online + predictor
+ EMA target`

- `latent + anchors
variance/covariance`

- `representation
before calibration`

- `decoder +
schedules`

- `flow checkpoint`

- `EMA + typed
head checkpoints`

- `decoder +
schema digests`

### Panel C drawable labels

- `C`

- `Component lifecycle contract`

- `Violet learned · blue derived/calibrated · amber external/conditional · grey deterministic`

- `Component`

- `Fit or source`

- `Freeze boundary`

- `Campaign use`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `Component`

- `Fit or source`

- `Freeze boundary`

- `Campaign use`

- `Encoder + decoder`

- `Sequences + all-atom structures`

- `Encode; decode`

- `Encoded endpoints + bases`

- `Generate; edit`

- `Complexes + epitope records`

- `Before calibration + Pgen`

- `Representation; triage`

- `Historical typed assays`

- `Guide or score`

- `Frozen decoder + weights`

- `Precondition gradients`

- `Held-out edit replay`

- `Budget → depth`

- `Native + decoy poses`

- `Select fixed-seed pose`

- `Before platform qualify`

- `Pose ensembles`

- `Physics + hard checks`

- `Tools + fixed rules`

- `Protocol + fixtures qualify`

- `Coverage thresholds`

- `Frozen-cohort eval`

- `Ig + motif rules`

- `Versioned fixed contracts`

- `Before outcomes`

- `Exact size / infeasible`

- `fig-14-training-lifecycle`

- `Distributed training step and component lifecycle`

- `Three panels show a qualified training step, compare decoder flow and Interface-JEPA stages, and record thirteen component fit, freeze and campaign-use contracts.`

- `exports`

- `  `

- `utf-8`

- `__pycache__`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 4, 64, 38, 43, 14, 114, 30, 149, 57, 8.5, 179, 8.0, 62, 0.75, 15, 25, 17, 8.4, 1.02

### Panel B numeric literals

- 4, 66, 0.75, 179, 143.5, 8.0, 148, 1.0

### Panel C numeric literals

- 4, 152, 218.4, 8.0, 0.35, 2.0

## Panel geometry (grid position and span)

The 12-column grid is used by every plate.

Panel positions in the current plate follow the build source when the build renders more panels than the layout skeleton declares; otherwise they follow the layout skeleton.

panel A on the top, spanning the full width; panels B and C on the bottom.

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

aspect_ratio = width_mm / depth_mm = 183 / 225 = 0.813300.

## Target section

Target section for the manuscript: Workflow.

Purpose recorded in the build source: Distributed training step and component ownership over time.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **theta_new_step** (panel A). Identity: theta_new = 1.5 - 0.01 * 0.4 = 1.5 - 0.004 = 1.496. Independent recomputation passes. Expected value: `1.496`.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: JEPA (joint embedding predictive architecture).

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
