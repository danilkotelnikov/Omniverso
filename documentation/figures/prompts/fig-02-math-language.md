# Notation array shape and probability type determine how an antibody-model expression is read

**Slug.** `fig-02-math-language`.

**Target section.** Formatting.

**Panels (from build source).** A, B, C.

**Canvas.** 183 mm wide by 170 mm tall.

**Width class.** intermediate.

**Aspect ratio.** 1.0765.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

In $n_e=\sum_{i=1}^{L_{\max}}e_{\mathrm{res},i}=20$, the binary value $e_{\mathrm{res},i}$ selects residue $i$, the summation traverses the padded record, and $n_e$ counts the transported residues.

## Prose prompt block

```
A print-ready scientific figure titled "Notation array shape and probability type determine how an antibody-model expression is read". The plate is a single vector figure, 183 millimetres wide by 170 millimetres tall, aspect ratio 1.0765. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panel A on the top, spanning the full width; panel B on the middle, spanning the full width; panel C on the bottom, spanning the full width. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is anatomy of a residue-counting formula. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "A". Panel A label: "Read a counting formula from the outside inward". Panel A label: "$n_e=\sum_{i=1}^{L_{\max}}e_{\mathrm{res},i}=20$". Panel A label: "Add the switches; twenty residue positions are selected.". Panel A label: "$e_{\mathrm{res},i}$". Panel A label: "binary residue switch". Panel A label: "Σ". Panel A label: "sum over padded record". Panel A label: "$n_e$". Panel A label: "transported-residue count". Panel A label: "20". Panel A label: "registered example". Panel B is scalar vector matrix and tensor shapes. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "Shape tells the reader how values are organized". Panel B label: "u". Panel B label: "Scalar". Panel B label: "one value". Panel B label: "$u\in\mathrm{R}$". Panel B label: "Vector". Panel B label: "one Cα position". Panel B label: "$x_i\in\mathrm{R}^3$". Panel B label: "Matrix". Panel B label: "contact table". Panel B label: "$C\in\mathrm{R}^{20\times10}$". Panel B label: "Tensor". Panel B label: "padded batch". Panel B label: "$X\in\mathrm{R}^{B\times L_{\max}\times3}$". Panel C is discrete probability and continuous density. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "Discrete probability and continuous density answer different questions". Panel C label: "probability mass". Panel C label: "amino-acid identity". Panel C label: "$\sum_s P(s\mid c_{\mathrm{gen}})=1$". Panel C label: "dimensionless coordinate q". Panel C label: "density per unit q". Panel C label: "continuous molecular coordinate". Panel C label: "$P(a\leq q\leq b\mid c_{\mathrm{gen}})=\int_a^b p(q\mid c_{\mathrm{gen}})\,\mathrm{d}q$". Panel C label: "Illustrative standard-normal density; shaded area is probability.". Panel C label: "[per-item label: each value from the numeric table below, formatted to 1 decimal place]". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `A`

- `Read a counting formula from the outside inward`

- `$n_e=\sum_{i=1}^{L_{\max}}e_{\mathrm{res},i}=20$`

- `Add the switches; twenty residue positions are selected.`

- `$e_{\mathrm{res},i}$`

- `binary residue switch`

- `Σ`

- `sum over padded record`

- `$n_e$`

- `transported-residue count`

- `20`

- `registered example`

### Panel A source-only strings (present in build source, not drawn on canvas)

- `$e_{\mathrm{res},i}$`

- `binary residue switch`

- `sum over padded record`

- `$n_e$`

- `transported-residue count`

- `20`

- `registered example`

### Panel B drawable labels

- `B`

- `Shape tells the reader how values are organized`

- `u`

- `Scalar`

- `one value`

- `$u\in\mathrm{R}$`

- `Vector`

- `one Cα position`

- `$x_i\in\mathrm{R}^3$`

- `Matrix`

- `contact table`

- `$C\in\mathrm{R}^{20\times10}$`

- `Tensor`

- `padded batch`

- `$X\in\mathrm{R}^{B\times L_{\max}\times3}$`

### Panel B source-only strings (present in build source, not drawn on canvas)

- `Scalar`

- `one value`

- `$u\in\mathrm{R}$`

- `Vector`

- `one Cα position`

- `$x_i\in\mathrm{R}^3$`

- `Matrix`

- `contact table`

- `$C\in\mathrm{R}^{20\times10}$`

- `Tensor`

- `padded batch`

- `$X\in\mathrm{R}^{B\times L_{\max}\times3}$`

- `contact`

### Panel C drawable labels

- `C`

- `Discrete probability and continuous density answer different questions`

- `probability mass`

- `amino-acid identity`

- `$\sum_s P(s\mid c_{\mathrm{gen}})=1$`

- `dimensionless coordinate q`

- `density per unit q`

- `continuous molecular coordinate`

- `$P(a\leq q\leq b\mid c_{\mathrm{gen}})=\int_a^b p(q\mid c_{\mathrm{gen}})\,\mathrm{d}q$`

- `Illustrative standard-normal density; shaded area is probability.`

- `[per-item label: each value from the numeric table below, formatted to 1 decimal place]`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `.1f`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 0.5, 0.73, 15, 0.035, 8, 0.3, 8.5, 0.18, 0.205, 0.26, 0.75

### Panel B numeric literals

- 0.1375, 0.45, 12, 0.56, 0.32, 0.135, 0.27, 0.81, 9, 0.72, 8, 0.13, 8.5, 0.125, 0.2, 0.75, 0.045, 0.14, 0.65, 0.22

### Panel C numeric literals

- 0.58, 0, 0.82, 8, 8.5, 6, 0.245, 0.16, -3.2, 3.2, 300, 1.25, -1, 0.55, 1, 0.44, 0.75, 0.5, 0.045

## Panel geometry (grid position and span)

The 12-column grid is used by every plate.

Panel positions in the current plate follow the build source when the build renders more panels than the layout skeleton declares; otherwise they follow the layout skeleton.

panel A on the top, spanning the full width; panel B on the middle, spanning the full width; panel C on the bottom, spanning the full width.

## Palette hexes with semantic roles

- `#E7F6F2`, Qualified, validated or accepted state (fill).

- `#247A73`, Qualified, validated or accepted state (stroke).

- `#D8DDE3`, Grid rule.

- `#E8F0FE`, Input, data or observation (fill).

- `#3F67A6`, Input, data or observation (stroke).

- `#F1EAFE`, Learned or trainable component (fill).

- `#685099`, Learned or trainable component (stroke).

- `#56616D`, Neutral line.

- `#EEF1F4`, Neutral structure or context (fill).

- `#5D6773`, Neutral structure or context (stroke).

- `#46515D`, Secondary text.

- `#16202A`, Primary text.

- `#FFFFFF`, Background.

## Aspect ratio (from declared millimetres, not from rendered pixels)

aspect_ratio = width_mm / depth_mm = 183 / 170 = 1.076500.

## Target section

Target section for the manuscript: Formatting.

Purpose recorded in the build source: Formula anatomy, shapes, probability and density.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **sum_e_res_equals_20** (panel A). Identity: sum(e_res_i for i in 1..L_max) with 20 ones and (L_max-20) zeros. Independent recomputation passes. Expected value: `20`.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: epitope.

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
