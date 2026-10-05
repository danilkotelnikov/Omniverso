# NVIDIA training and inference qualification

**Slug.** `fig-16-platform`.


Domain terms used on this plate include non-uniform memory access (NUMA), NVIDIA collective communications library (NCCL), compute unified device architecture (CUDA).
**Target section.** Hardware.

**Panels (from build source).** A, B, C, D.

**Canvas.** 183 mm wide by 232 mm tall.

**Width class.** double_column.

**Aspect ratio.** 0.7888.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

the realized hardware, driver, CUDA and library stack, CPU/NUMA placement and interconnect topology are inventoried before CUDA runtime and NCCL collective tests.

## Prose prompt block

```
A print-ready scientific figure titled "NVIDIA training and inference qualification". The plate is a single vector figure, 183 millimetres wide by 232 millimetres tall, aspect ratio 0.7888. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panels C and D on the bottom. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is show the numerical and distributed backend ladder. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "A". Panel A label: "Measured training-backend ladder". Panel A label: "Direct DDP path applies when FSDP does not enable a required bucket or win the registered objective". Panel A label: "Signed inventory". Panel A label: "GPU · driver · topology". Panel A label: "CUDA runtime". Panel A label: "smoke + errors". Panel A label: "NCCL". Panel A label: "collective correctness". Panel A label: "T0 · FP32". Panel A label: "eager reference". Panel A label: "T1 · precision". Panel A label: "BF16 / TF32 parity". Panel A label: "learned". Panel A label: "T2 · DDP". Panel A label: "four-GPU baseline". Panel A label: "T3 · FSDP". Panel A label: "measured candidate". Panel A label: "optional". Panel A label: "T4 · selected". Panel A label: "backend + buckets". Panel A label: "valid". Panel B is show cross-cutting precision memory data checkpoint and telemetry contracts. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "Cross-cutting contracts preserve scientific identity". Panel B label: "160M-parameter FP32 AdamW ledger: 0.64 GB parameters + 0.64 GB gradients + 1.28 GB moments = 2.56 GB". Panel B label: "Accounting example; excludes activations, buffers and implementation copies". Panel B label: "Tensor precision". Panel B label: "roles + sensitive numerics". Panel B label: "Input identity". Panel B label: "rank/worker cursor". Panel B label: "Checkpoint". Panel B label: "complete state + commit". Panel B label: "Memory reserve". Panel B label: "every enabled bucket". Panel B label: "Telemetry". Panel B label: "per-rank raw evidence". Panel C is show eager-first inference qualification. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "Eager inference is the operational baseline". Panel C label: "Quantized or distilled model → new profile id + full scientific validation". Panel C label: "torch.compile". Panel C label: "CUDA Graph". Panel C label: "TensorRT". Panel D is enumerate the ten Q-PLATFORM arms under one digest. Panel D draws only the labels listed for panel D below, verbatim, in the order given. Panel D label: "D". Panel D label: "Q-PLATFORM binds ten arms to one digest". Panel D label: "One digest; compiler may be not_enabled, while the inference arm still requires eager". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `A`

- `Measured training-backend ladder`

- `Direct DDP path applies when FSDP does not enable a required bucket or win the registered objective`

- `Signed inventory`

- `GPU · driver · topology`

- `CUDA runtime`

- `smoke + errors`

- `NCCL`

- `collective correctness`

- `T0 · FP32`

- `eager reference`

- `T1 · precision`

- `BF16 / TF32 parity`

- `learned`

- `T2 · DDP`

- `four-GPU baseline`

- `T3 · FSDP`

- `measured candidate`

- `optional`

- `T4 · selected`

- `backend + buckets`

- `valid`

### Panel A source-only strings (present in build source, not drawn on canvas)

- `Signed inventory`

- `GPU · driver · topology`

- `CUDA runtime`

- `smoke + errors`

- `NCCL`

- `collective correctness`

- `T0 · FP32`

- `eager reference`

- `T1 · precision`

- `BF16 / TF32 parity`

- `T2 · DDP`

- `four-GPU baseline`

- `T3 · FSDP`

- `measured candidate`

- `T4 · selected`

- `backend + buckets`

### Panel B drawable labels

- `B`

- `Cross-cutting contracts preserve scientific identity`

- `160M-parameter FP32 AdamW ledger: 0.64 GB parameters + 0.64 GB gradients + 1.28 GB moments = 2.56 GB`

- `Accounting example; excludes activations, buffers and implementation copies`

- `Tensor precision`

- `roles + sensitive numerics`

- `Input identity`

- `rank/worker cursor`

- `Checkpoint`

- `complete state + commit`

- `Memory reserve`

- `every enabled bucket`

- `Telemetry`

- `per-rank raw evidence`

### Panel B source-only strings (present in build source, not drawn on canvas)

- `Selected backend`

- `same batch · order
optimizer · initialization`

- `Tensor precision`

- `roles + sensitive numerics`

- `Input identity`

- `rank/worker cursor`

- `Checkpoint`

- `complete state + commit`

- `Memory reserve`

- `every enabled bucket`

- `Telemetry`

- `per-rank raw evidence`

### Panel C drawable labels

- `C`

- `Eager inference is the operational baseline`

- `Quantized or distilled model → new profile id + full scientific validation`

- `torch.compile`

- `CUDA Graph`

- `TensorRT`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `Eager`

- `BF16 / FP32`

- `CUDA Graph`

- `TensorRT`

- `Eager record`

- `required · self-contained`

- `Equivalence`

- `enabled profile ↔ eager`

- `Profile record`

- `shapes · cache · cold/warm`

- `feature conditional`

### Panel D drawable labels

- `D`

- `Q-PLATFORM binds ten arms to one digest`

- `One digest; compiler may be not_enabled, while the inference arm still requires eager`

### Panel D source-only strings (present in build source, not drawn on canvas)

- `Inventory`

- `CUDA runtime`

- `NCCL`

- `Precision`

- `Distributed`

- `Memory`

- `Checkpoint`

- `Compiler`

- `Inference`

- `Telemetry`

- `fig-16-platform`

- `NVIDIA training and inference qualification`

- `Four panels show the reference-first backend ladder, cross-cutting platform contracts, eager-first inference profiles, and the ten-arm Q-PLATFORM binding.`

- `compiler`

- `exports`

- `  `

- `utf-8`

- `__pycache__`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 4, 61, 8.0, 64.5, 179, 0.75, 14, 40, 16, 38, 8.4, 1.02

### Panel B numeric literals

- 4, 68.5, 68, 81, 47, 22, 134, 8.0, 179, 138, 142, 0.75, 20, 8.4, 1.02

### Panel C numeric literals

- 4, 146, 157, 34, 17, 181, 45, 70, 43, 124, 55, 202, 8.0, 204, 179, 0.75, 8.4, 1.02

### Panel D numeric literals

- 4, 207, 179, 231.2, 8.0, 5, 31, 8.4, 1.02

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

aspect_ratio = width_mm / depth_mm = 183 / 232 = 0.788800.

## Target section

Target section for the manuscript: Hardware.

Purpose recorded in the build source: NVIDIA platform and inference qualification.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **adamw_params_bytes** (panel B). Identity: 160 million parameters times 4 bytes per FP32 word divided by 1e9 gives 0.64 GB. Independent recomputation passes. Expected value: `0.64`.

- **adamw_total_state** (panel B). Identity: 0.64 GB parameters + 0.64 GB gradients + 1.28 GB moments (two moments of 0.64 GB each) = 2.56 GB. Independent recomputation passes. Expected value: `2.56`.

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
