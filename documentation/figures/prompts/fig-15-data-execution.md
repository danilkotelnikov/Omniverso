# Data admission, cluster handoff and transactional checkpointing

**Slug.** `fig-15-data-execution`.

**Target section.** File system.

**Panels (from build source).** A, B, C, D.

**Canvas.** 183 mm wide by 230 mm tall.

**Width class.** double_column.

**Aspect ratio.** 0.7957.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

all source families enter quarantine.

## Prose prompt block

```
A print-ready scientific figure titled "Data admission, cluster handoff and transactional checkpointing". The plate is a single vector figure, 183 millimetres wide by 230 millimetres tall, aspect ratio 0.7957. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panels C and D on the bottom. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is map quarantined bytes through D0 to model-ready shards. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "A". Panel A label: "Source bytes cross D0 before tensor construction". Panel A label: "digest mismatch, unsupported action or count failure stops the dependent consumer". Panel A label: "Structures". Panel A label: "Sequences". Panel A label: "Assays". Panel A label: "Benchmarks". Panel A label: "Normalize". Panel A label: "schema". Panel A label: "Deduplicate". Panel A label: "precedence". Panel A label: "Number + QC". Panel A label: "ANARCI / IMGT". Panel A label: "Annotate". Panel A label: "patches + contacts". Panel A label: "Leakage groups". Panel A label: "A1–A4". Panel B is show four leakage axes and later frozen-generator cohort creation. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "Four biological leakage axes define components". Panel B label: "A1". Panel B label: "antigen sequence". Panel B label: "A2". Panel B label: "antigen structure". Panel B label: "A3". Panel B label: "contact-set overlap". Panel B label: "A4". Panel B label: "CDR-H3 sequence". Panel C is show manifest-verified Cluster-A to Cluster-B handoff. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "Two clusters exchange manifest-verified files". Panel C label: "Self-describing directories". Panel C label: "each directory carries manifest.json + run-card.json". Panel D is show atomic checkpoint publication and fault rejection. Panel D draws only the labels listed for panel D below, verbatim, in the order given. Panel D label: "D". Panel D label: "Checkpoint publication is an atomic transaction". Panel D label: "All ranks together form the complete checkpoint payload". Panel D label: "Fault: partial/corrupt staging → no publication or load". Panel D label: "Recovery: new unique generation; full cursor restored". Panel D label: "Ranks". Panel D label: "Staging". Panel D label: "Verifier". Panel D label: "Committed". Panel D label: "Loader". Panel D label: "assigned shards +\nrank-local state". Panel D label: "hash files\nload-check + sync". Panel D label: "atomic\nCOMMITTED.json". Panel D label: "verify manifest\nload generation". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `A`

- `Source bytes cross D0 before tensor construction`

- `digest mismatch, unsupported action or count failure stops the dependent consumer`

- `Structures`

- `Sequences`

- `Assays`

- `Benchmarks`

- `Normalize`

- `schema`

- `Deduplicate`

- `precedence`

- `Number + QC`

- `ANARCI / IMGT`

- `Annotate`

- `patches + contacts`

- `Leakage groups`

- `A1–A4`

### Panel A source-only strings (present in build source, not drawn on canvas)

- `D0 admission`

- `checksum · approvals
licence · schema · counts`

- `Temporal holdout`

- `component partition first`

- `Committed splits`

- `hash + immutable manifest`

- `Shards`

- `tensors + masks`

- `Structures`

- `Sequences`

- `Assays`

- `Benchmarks`

- `quarantined`

- `Normalize`

- `schema`

- `Deduplicate`

- `precedence`

- `Number + QC`

- `ANARCI / IMGT`

- `Annotate`

- `patches + contacts`

- `Leakage groups`

- `A1–A4`

### Panel B drawable labels

- `B`

- `Four biological leakage axes define components`

- `A1`

- `antigen sequence`

- `A2`

- `antigen structure`

- `A3`

- `contact-set overlap`

- `A4`

- `CDR-H3 sequence`

### Panel B source-only strings (present in build source, not drawn on canvas)

- `Union components`

- `partition before holdout`

- `Committed split`

- `train · cal · benchmark`

- `Per-antigen MSA`

- `manifest-bound .a3m`

- `Self surfaces`

- `candidate-agnostic`

- `$P_{gen}$ on Cluster B`

- `after policy freeze`

- `A1`

- `antigen sequence`

- `A2`

- `antigen structure`

- `A3`

- `contact-set overlap`

- `A4`

- `CDR-H3 sequence`

### Panel C drawable labels

- `C`

- `Two clusters exchange manifest-verified files`

- `Self-describing directories`

- `each directory carries manifest.json + run-card.json`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `Cluster A · networked`

- `acquire → curate → MSA
pack shards → build image`

- `File handoff`

- `reviewed files + digests`

- `Cluster B · offline`

- `verify → qualify → train
sample → judge → report`

### Panel D drawable labels

- `D`

- `Checkpoint publication is an atomic transaction`

- `All ranks together form the complete checkpoint payload`

- `Fault: partial/corrupt staging → no publication or load`

- `Recovery: new unique generation; full cursor restored`

- `Ranks`

- `Staging`

- `Verifier`

- `Committed`

- `Loader`

- `assigned shards +
rank-local state`

- `hash files
load-check + sync`

- `atomic
COMMITTED.json`

- `verify manifest
load generation`

### Panel D source-only strings (present in build source, not drawn on canvas)

- `assigned shards +
rank-local state`

- `hash files
load-check + sync`

- `verify manifest
load generation`

- `fig-15-data-execution`

- `Data admission, cluster handoff and transactional checkpointing`

- `Four panels map quarantined source bytes through D0 and leakage-controlled splits, show the Cluster-A to Cluster-B file handoff, and summarize committed-only checkpoint publication.`

- `Ranks`

- `Staging`

- `Verifier`

- `Committed`

- `Loader`

- `exports`

- `  `

- `utf-8`

- `__pycache__`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 4, 145, 12, 34, 17, 39, 57, 48, 14, 96, 151, 28, 74, 8.0, 78, 179, 0.75, 29, 13, 36, 30, 15, 8.4, 1.02

### Panel B numeric literals

- 4, 82, 42, 114, 55, 14, 106, 134, 48, 13, 59, 65, 149, 179, 0.75, 93, 39, 8.4, 8.0, 1.02

### Panel C numeric literals

- 4, 153, 163, 55, 21, 68, 47, 124, 188.5, 8.5, 179, 193, 8.0, 196, 0.75, 8.4, 1.02

### Panel D numeric literals

- 4, 199, 91.5, 222.4, 8.0, 229.0, 179, 206, 208, 220, 0.5, 211.5, 1.0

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

aspect_ratio = width_mm / depth_mm = 183 / 230 = 0.795700.

## Target section

Target section for the manuscript: File system.

Purpose recorded in the build source: Data admission, cluster handoff, transactional checkpointing.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- No derived numeric identity is asserted on this plate; every drawn number is a registered input, not a computed prediction.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: paratope, epitope, CDR (complementarity-determining region), antigen.

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
