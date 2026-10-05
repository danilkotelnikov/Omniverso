# Registered epitope geometry conditions generation and defines placement metrics

**Slug.** `fig-09-antigen-interface`.

**Target section.** Biological analysis.

**Panels (from build source).** A, B, C.

**Canvas.** 183 mm wide by 92 mm tall.

**Width class.** double_column.

**Aspect ratio.** 1.9891.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

An epitope record binds residue identifiers to chain mapping, source provenance and a deterministic local-frame policy.

## Prose prompt block

```
A print-ready scientific figure titled "Registered epitope geometry conditions generation and defines placement metrics". The plate is a single vector figure, 183 millimetres wide by 92 millimetres tall, aspect ratio 1.9891. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panel C on the bottom, spanning the full width. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is epitope provenance, deterministic residue frames and invariant tokens. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "A". Panel A label: "Epitope record". Panel A label: "IDs + chain\nprovenance". Panel A label: "requested residue set E". Panel A label: "local frame". Panel A label: "Invariant token". Panel A label: "identity\n+ geometry + masks". Panel A label: "Glycan envelope". Panel A label: "value + width + support". Panel A label: "Abstract residue-index geometry; unavailable directions remain masked.". Panel B is contact-gated cross-attention and anchored pose proposal. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "Antibody\nstate". Panel B label: "editable rows". Panel B label: "Epitope\ntokens". Panel B label: "$\{c_j,r_j\}$". Panel B label: "Cross-attention". Panel B label: "$+\log(C_{{\rm pred},ij}+\epsilon_C)$". Panel B label: "Anchored\ngenerator". Panel B label: "Pose\njudge". Panel B label: "$\alpha_{ij}\propto\exp[q_i^\top k_j/\sqrt{d_h}+b_{\rm geo}(\|\bar x_i-r_j\|)+\log(C_{{\rm pred},ij}+\epsilon_C)]$". Panel C is heavy-atom contact set and literal epitope precision, coverage and F1 example. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "$<d_c$". Panel C label: "antibody atom". Panel C label: "antigen atom". Panel C label: "6 overlap". Panel C label: "4 epitope only". Panel C label: "2 contact only". Panel C label: "$\mathrm{EpiF1}=0.667$". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `A`

- `Epitope record`

- `IDs + chain
provenance`

- `requested residue set E`

- `local frame`

- `Invariant token`

- `identity
+ geometry + masks`

- `Glycan envelope`

- `value + width + support`

- `Abstract residue-index geometry; unavailable directions remain masked.`

### Panel B drawable labels

- `B`

- `Antibody
state`

- `editable rows`

- `Epitope
tokens`

- `$\{c_j,r_j\}$`

- `Cross-attention`

- `$+\log(C_{{\rm pred},ij}+\epsilon_C)$`

- `Anchored
generator`

- `Pose
judge`

- `$\alpha_{ij}\propto\exp[q_i^\top k_j/\sqrt{d_h}+b_{\rm geo}(\|\bar x_i-r_j\|)+\log(C_{{\rm pred},ij}+\epsilon_C)]$`

### Panel C drawable labels

- `C`

- `$<d_c$`

- `antibody atom`

- `antigen atom`

- `6 overlap`

- `4 epitope only`

- `2 contact only`

- `$\mathrm{EpiF1}=0.667$`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `epitope metric example is inconsistent`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 8.1, 0.08, 0.5, 1.25, 1, 0.29, 0.25, 8, 25, 0.9, 3, 0.61, 0.27, 8.5, 0.02, 0.1

### Panel B numeric literals

- 8.0, 8.1, 0.03, 0.17

### Panel C numeric literals

- 65, 1.0, 1.25, 0.155, 0.68, 8.5, 0.08, 0.46, 8, 0.23, 0.37, 0.96, 0.79, 0.58, 0.82, 0.62, 0.27, 9.0, 0.64, 55, 0.9, 0.5

## Panel geometry (grid position and span)

The 12-column grid is used by every plate.

Panel positions in the current plate follow the build source when the build renders more panels than the layout skeleton declares; otherwise they follow the layout skeleton.

panels A and B on the top; panel C on the bottom, spanning the full width.

## Palette hexes with semantic roles

- `#E7F6F2`, Qualified, validated or accepted state (fill).

- `#247A73`, Qualified, validated or accepted state (stroke).

- `#FFF1D6`, Conditional, external or optional step (fill).

- `#A46300`, Conditional, external or optional step (stroke).

- `#E8F0FE`, Input, data or observation (fill).

- `#3F67A6`, Input, data or observation (stroke).

- `#F1EAFE`, Learned or trainable component (fill).

- `#685099`, Learned or trainable component (stroke).

- `#56616D`, Neutral line.

- `#5D6773`, Neutral structure or context (stroke).

- `#46515D`, Secondary text.

## Aspect ratio (from declared millimetres, not from rendered pixels)

aspect_ratio = width_mm / depth_mm = 183 / 92 = 1.989100.

## Target section

Target section for the manuscript: Biological analysis.

Purpose recorded in the build source: Epitope registration, antigen conditioning, interface metrics.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **epi_f1_example** (panel C). Identity: F1 = 2*overlap / (2*overlap + epitope_only + contact_only) = 2*6 / (2*6 + 4 + 2) = 12/18 ≈ 0.6667. Independent recomputation passes. Expected value: `0.6666666666666666`.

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
