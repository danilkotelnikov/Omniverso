# Causal decoding links the transported state to a chemically valid molecular object

**Slug.** `fig-06-decoder`.

**Target section.** Engine.

**Panels (from build source).** A, B, C, D, E, F.

**Canvas.** 183 mm wide by 205 mm tall.

**Width class.** double_column.

**Aspect ratio.** 0.8927.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

The mixed law is evaluated in dependency order: transported-state density, editable-sequence probability, clamped context tokens, the deterministic Atom37 mask of the assembled sequence, and the conditional density of present non-$C_\alpha$ atoms.

## Prose prompt block

```
A print-ready scientific figure titled "Causal decoding links the transported state to a chemically valid molecular object". The plate is a single vector figure, 183 millimetres wide by 205 millimetres tall, aspect ratio 0.8927. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panels C and D on the middle; panels E and F on the bottom. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is causal partially latent decoder factorization. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "A". Panel A label: "1  State density". Panel A label: "$p_\theta(q\mid c)$". Panel A label: "input". Panel A label: "2  Editable sequence". Panel A label: "$p_\phi(s_d\mid q,c)$". Panel A label: "learned". Panel A label: "3  Fixed-token clamp". Panel A label: "$\delta_{s^c}$". Panel A label: "neutral". Panel A label: "4  Exact Atom37 mask". Panel A label: "$\delta_{M(s_m)}$". Panel A label: "accepted". Panel A label: "5  Remaining-atom density". Panel A label: "$p_\phi(y_e\mid s_m,M,q,c)$". Panel B is literal sequence and coordinate-density branch calculation. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "State". Panel B label: "$p_\theta(q\mid c)$". Panel B label: "Ser branch". Panel B label: "$P=0.7$". Panel B label: "Atom density". Panel B label: "$0.2$". Panel B label: "Other residues". Panel B label: "total $P=0.3$". Panel B label: "Contribution". Panel B label: "$0.7\times0.2$\n$=0.14$". Panel C is physical change of measure under coordinate and latent scaling. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "Dimensionless". Panel C label: "unit volume". Panel C label: "Physical chart". Panel C label: "$2^3\times2=16$". Panel C label: "Physical density". Panel C label: "$p_{\rm phys}=p/16$". Panel C label: "example: $p_{\rm phys}=p/(2^3\times2)=p/16$". Panel C label: "Larger physical volume gives a smaller density value.". Panel D is decoder training, qualification, freezing and dual interfaces. Panel D draws only the labels listed for panel D below, verbatim, in the order given. Panel D label: "D". Panel D label: "Train". Panel D label: "CE + coordinates\n+ KL". Panel D label: "Qualify". Panel D label: "identity\n+ geometry". Panel D label: "Freeze". Panel D label: "snapshot\n+ scales". Panel D label: "Continuous". Panel D label: "gradients + metric". Panel D label: "Hard output". Panel D label: "export + checks". Panel D label: "Frozen weights fix latent meaning.". Panel E is continuous-time sequence generator with a valid rate matrix. Panel E draws only the labels listed for panel E below, verbatim, in the order given. Panel E label: "E". Panel E label: "Ala". Panel E label: "Ser". Panel E label: "Tyr". Panel E label: "rate $0.2$". Panel E label: "rate $0.1$". Panel E label: "$P_{0.1}\approx(0.97,\;0.02,\;0.01)$". Panel F is idealized coordinate calculation for the ordered improper torsion. Panel F draws only the labels listed for panel F below, verbatim, in the order given. Panel F label: "F". Panel F label: "$\chi=-35^\circ$". Panel F label: "idealized". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `A`

- `1  State density`

- `$p_\theta(q\mid c)$`

- `input`

- `2  Editable sequence`

- `$p_\phi(s_d\mid q,c)$`

- `learned`

- `3  Fixed-token clamp`

- `$\delta_{s^c}$`

- `neutral`

- `4  Exact Atom37 mask`

- `$\delta_{M(s_m)}$`

- `accepted`

- `5  Remaining-atom density`

- `$p_\phi(y_e\mid s_m,M,q,c)$`

### Panel A source-only strings (present in build source, not drawn on canvas)

- `1  State density`

- `$p_\theta(q\mid c)$`

- `2  Editable sequence`

- `$p_\phi(s_d\mid q,c)$`

- `3  Fixed-token clamp`

- `$\delta_{s^c}$`

- `4  Exact Atom37 mask`

- `$\delta_{M(s_m)}$`

- `5  Remaining-atom density`

- `$p_\phi(y_e\mid s_m,M,q,c)$`

### Panel B drawable labels

- `B`

- `State`

- `$p_\theta(q\mid c)$`

- `Ser branch`

- `$P=0.7$`

- `Atom density`

- `$0.2$`

- `Other residues`

- `total $P=0.3$`

- `Contribution`

- `$0.7\times0.2$
$=0.14$`

### Panel C drawable labels

- `C`

- `Dimensionless`

- `unit volume`

- `Physical chart`

- `$2^3\times2=16$`

- `Physical density`

- `$p_{\rm phys}=p/16$`

- `example: $p_{\rm phys}=p/(2^3\times2)=p/16$`

- `Larger physical volume gives a smaller density value.`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `declared change-of-measure determinant is inconsistent`

### Panel D drawable labels

- `D`

- `Train`

- `CE + coordinates
+ KL`

- `Qualify`

- `identity
+ geometry`

- `Freeze`

- `snapshot
+ scales`

- `Continuous`

- `gradients + metric`

- `Hard output`

- `export + checks`

- `Frozen weights fix latent meaning.`

### Panel E drawable labels

- `E`

- `Ala`

- `Ser`

- `Tyr`

- `rate $0.2$`

- `rate $0.1$`

- `$P_{0.1}\approx(0.97,\;0.02,\;0.01)$`

### Panel E source-only strings (present in build source, not drawn on canvas)

- `rate matrix must have nonnegative off-diagonals and zero row sums`

### Panel F drawable labels

- `F`

- `$\chi=-35^\circ$`

- `idealized`

### Panel F source-only strings (present in build source, not drawn on canvas)

- `C$_\alpha$`

- `C$_\beta$`

- `idealized coordinate torsion differs from declared result`

- `Calpha`

- `Cbeta`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 8.1, 8.0

### Panel B numeric literals

- 8.1

### Panel C numeric literals

- 8.1, 0.03, 0.3, 8.5, 0.17, 8

### Panel D numeric literals

- 8.1, 0.03, 0.12, 8

### Panel E numeric literals

- 0.48, 0.73, 8, 0.39, 0.02, 0.16, 9.0, 0, 1

### Panel F numeric literals

- 0, 0.61, 0.55, 10.0, 0.42, 8.5, 1e-06, 1.25, 1, 55, 3

## Panel geometry (grid position and span)

The 12-column grid is used by every plate.

Panel positions in the current plate follow the build source when the build renders more panels than the layout skeleton declares; otherwise they follow the layout skeleton.

panels A and B on the top; panels C and D on the middle; panels E and F on the bottom.

## Palette hexes with semantic roles

- `#247A73`, Qualified, validated or accepted state (stroke).

- `#56616D`, Neutral line.

- `#46515D`, Secondary text.

## Aspect ratio (from declared millimetres, not from rendered pixels)

aspect_ratio = width_mm / depth_mm = 183 / 205 = 0.892700.

## Target section

Target section for the manuscript: Engine.

Purpose recorded in the build source: Causal decoding, discrete dynamics, molecular validity.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **total_probability_declared** (panel B). Identity: Total residue-mass probability declared as 0.3; verified in build.py against spec. Independent recomputation passes. Expected value: `0.3`.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: Atom37.

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
