# Research programme and model alternatives

The research programme follows from the mathematical, biological and platform
contracts of the engine. Every model-performance, assay, throughput and
infrastructure endpoint here carries status `planned/unavailable` until a run card,
benchmark manifest and claim-approval entry replace that status with a measured
record.

The active deterministic partially-latent $C\alpha$-and-residue-latent flow is the reference arm because it is the smallest object that keeps the core design problem explicit: $C\alpha$ geometry is transported continuously, an eight-channel residue latent carries the unresolved local state, and a frozen decoder maps the endpoint to sequence and all-atom structure. See [[Engine/00 Mathematical Foundations]] and [[Engine/01 Generative Substrate]] for the definitions the arm rests on. The arm's central advantage is auditability: the probability law is declared on a finite-dimensional chart, the decoder metric admits local qualification, and the same mask, gauge and fixed-horizon evidence contract governs monomer, epitope-conditioned, maturation and portfolio runs.

The programme also records alternatives because antibody design will fail if one modelling choice hardens into ideology. The SE(3) frame-flow comparison tests whether residue-frame transport improves backbone realism, long-loop closure or co-folded pose quality enough to justify a more complex manifold state. FrameFlow and FoldFlow-2 supply source precedent for frame-based protein flows [1,2]; Omniverso must still qualify its own antibody masks, decoder and evidence gates. The contact-first arm tests a different causal order: predict or sample a calibrated paratope-epitope contact object first, then condition sequence and pose decoding on that object. The discrete-sequence contingency is the fallback for cases where continuous residue latents hide sequence failure. It retains the $C\alpha$ pose field but replaces part of the endpoint decoder with a discrete-sequence transition or generator-matching profile that exposes amino-acid vocabulary, residue coupling and antigen-dependence directly [3,4]. The paired-Fv extension adds paired VH/VL state, interface masks and paired humanness or pairing-likelihood channels; it lives in a separate format profile because VHH, VH-only and paired-Fv designs carry different framework constraints, liability surfaces and assay failure modes ([[Engine/08 Immunoglobulin Contract and Nanobody Constraints]]).

The proxy/assay boundary is strict. Co-folding confidence, `pose_score`, contact calibration, humanness, MHC-II presentation rank and generic PSR prediction are proxies; they may rank or quarantine candidates only inside their admitted endpoint scope. Binding, affinity, specificity, polyspecificity, immunogenicity, aggregation, expression and developability remain assay-family claims unless an admitted experimental or source-backed endpoint says otherwise. The programme optimises proxies only when the corresponding fixed-horizon evidence tuple is defined, and it reports every proxy-to-assay gap as a separate risk.

## 1. Frontier comparator map

The frontier comparator table is deliberately compact. It does not crown a winner and it does not import another paper's success rate into Omniverso. Its purpose is to keep the research programme honest about what current primary sources have actually demonstrated: wet-lab campaign evidence, computational benchmark evidence, or a modelling idea that still awaits local qualification.

| Comparator source | Evidence class | What the source supports | Omniverso arm or hypothesis affected | Boundary |
|---|---|---|---|---|
| Germinal | wet-lab campaign | Low-$n$ epitope-targeted campaign evidence on four diverse protein targets; the source reports testing 43-101 designs per antigen. | H1 antigen-dependence; H5 proxy-to-assay boundary; contact-first and paired-Fv planning | Not an Omniverso result; small source panel and source assays cannot define local success probability. |
| tFold System | wet-lab campaign | Four-target campaign with about 10,000 Fab pairs per target, followed by phage display and SPR/BLI validation. | H5 assay boundary; H6 paired-Fv transfer; paired-format data-plane planning | Not an Omniverso result; high-throughput library scale is a campaign precedent, not a low-cost local promise. |
| RFdiffusion antibody design | wet-lab campaign and scaffold precedent | VHH/scFv epitope design with framework-conditioned CDR and rigid-body placement; the source reports a low design success rate and wrong-epitope limits. | H1 antigen-dependence; H4 geometry; H6 paired-Fv transfer; scaffold-profile planning in [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] | Not an Omniverso result; format-specific scaffold precedent cannot bypass VHH/scFv/paired-Fv gates. |
| GeoGAD | computational benchmark | Computational-only benchmark over SAbDab and RAbD split details for sequence-structure co-modelling, CDR design and affinity optimisation. | H3 sequence diversity; discrete-sequence contingency; geometry-aware ablation ideas | Not an Omniverso result; no wet-lab validation admitted. |
| Origin-1 | wet-lab campaign | Zero-prior epitope campaign against ten targets with no available protein–protein complex structures and ≤60% sequence identity to proteins with known complexes; in fewer than one hundred design attempts per target the source reports developable, specific antibodies for four targets (COL6A3, AZGP1, CHI3L2, IL36RA) with cryo-EM confirmation of atomic accuracy (3.0-3.1 Å resolution; 0.73-0.83 DockQ) and AI-guided affinity maturation of the IL36RA antibody to a 104 nM antagonist. [7] | H1 antigen-dependence and the epitope-conditioning surface in [[Engine/02 Antigen Conditioning]]; H5 proxy-to-assay boundary; paired-Fv maturation planning in [[Engine/05 Maturation and Modification]] | Not an Omniverso result; a homology-restricted panel of ten source-selected antigens does not define a local success probability, and the source's co-folding-based scoring is not an Omniverso admitted judge. |

## 2. Model arms

| Arm | State and decoder | Primary question | Status |
|---|---|---|---|
| Reference partially-latent flow | Context-anchored or unanchored $C\alpha$ coordinates plus residue latents, decoded by the registered sequence/all-atom decoder. | Can the smallest auditable continuous state generate candidates that pass geometry, antigen-dependence and liability gates? | planned/unavailable |
| SE(3) frame-flow comparison | Per-residue frames with translation and rotation paths, plus a sequence/all-atom decoder or inverse-folding adapter. | Does explicit frame transport improve closure, chirality and co-folded pose selection enough to pay for the extra state? | planned/unavailable |
| Contact-first arm | Calibrated contact object first, then plan-gated chemistry, sequence and pose decoding. | Does making contacts explicit reduce antigen blindness compared with direct antigen embeddings? | planned/unavailable |
| Discrete-sequence contingency | Continuous pose with discrete-sequence transition, Potts-like coupling, or generator-matching profile. | Does direct sequence modelling prevent vocabulary collapse hidden by continuous latents? | planned/unavailable |
| Paired-Fv extension | Paired VH/VL masks, framework interfaces, paired decoder heads and paired liability channels. | Can the single-domain programme extend without confusing pairing, humanness and interface evidence? | planned/unavailable |

## 3. Six preregistered hypotheses

Each hypothesis names an estimand, a population and split, a comparator, the metrics, a falsifier, a compute tier and the promotion gate. A hypothesis is preregistered when all seven fields are frozen before outcomes are read.

### 3.1 H1 antigen-dependence

- **Estimand.** Mean paired cognate-minus-control improvement for the generated candidate under true antigen versus antigen ablation, antigen shuffle and same-antigen epitope swap.
- **Population and split.** CHIMERA-style epitope-group split, antigen-fold split and temporal split, with repeated antibody families kept inside one side of each split.
- **Comparator.** Framework-only baseline and ungated antigen embedding.
- **Metric.** CDR Hamming change, aligned CDR RMSD, contact calibration, EpiF1 and judge-selected pose margin.
- **Falsifier.** Any control has a nonpositive lower endpoint, or the framework-only baseline equals the full conditioner on contact quality.
- **Compute tier.** 2×A100-40GB for development; 4×A100-40GB for full split replay.
- **Promotion gate.** `F-CB`, `F-EPI`, `F-CYC` and the cross-layer shortcut checks pass together.

### 3.2 H2 contact calibration

- **Estimand.** Difference between predicted contact probabilities and observed or admitted pseudo-labelled heavy-atom contacts.
- **Population and split.** Experimental-contact complexes and separately typed computational-pose pseudo-labels.
- **Comparator.** Direct antigen embedding without an explicit contact plan.
- **Metric.** Brier score, expected calibration error, calibration slope, contact precision and contact recall.
- **Falsifier.** Calibration slope outside the registered interval or ECE above the registered ceiling on any primary split.
- **Compute tier.** 2×A100-40GB for head training and bootstrap; CPU replay for calibration reports.
- **Promotion gate.** The contact plan may condition chemistry only after the head-specific `F-J` calibration checkpoint passes.

### 3.3 H3 sequence diversity without loss of specificity

- **Estimand.** Change in effective amino-acid vocabulary and motif diversity at CDR-H3 positions while preserving antigen-specific pose gates.
- **Population and split.** Held-out antigens under epitope-group and antigen-fold splits.
- **Comparator.** Reference flow decoder, contact-first arm and discrete-sequence contingency.
- **Metric.** Effective vocabulary, bigram diversity, amino-acid recovery, EpiF1 and cognate-versus-decoy AUC.
- **Falsifier.** Vocabulary improves while antigen-dependence or pose margins fail, or specificity improves only by collapsing to common residues.
- **Compute tier.** 2×A100-40GB for ablations; 4×A100-40GB for full replicate sweep.
- **Promotion gate.** The diversity head is retained only if specificity gates remain non-inferior.

### 3.4 H4 frame-flow value

- **Estimand.** Incremental value of SE(3) frame transport over $C\alpha$-and-residue-latent transport.
- **Population and split.** Long-loop and hard-pose subsets, with antigen-fold and temporal holdouts.
- **Comparator.** Reference partially-latent flow at matched candidate count and GPU-hours.
- **Metric.** Chirality failure rate, closure residual, top-1 DockQ, Enrichment@50, latency and memory.
- **Falsifier.** No lower-bound improvement on pose metrics or a memory/runtime penalty that breaches the selected hardware profile.
- **Compute tier.** 4×A100-40GB for matched training; 2×A100-40GB for reduced pilot.
- **Promotion gate.** The frame profile is promoted only if geometry gains survive cost and numerical qualification.

### 3.5 H5 proxy-to-assay boundary

- **Estimand.** Association between admitted proxy gates and assay-family outcomes without relabelling proxies as assays.
- **Population and split.** Frozen generator cohort $P_{\mathrm{gen}}$ and historical/calibration partitions kept separate.
- **Comparator.** Proxy-only triage versus assay-confirmed or source-admitted endpoint.
- **Metric.** Bad-among-admitted incidence, admission yield, assay-specific rank correlation and missingness-stratified risk.
- **Falsifier.** Proxy success with assay failure above the registered ceiling, or denominator changes after outcomes are inspected.
- **Compute tier.** CPU plus GPU judge replay; wet-lab assay cost is outside this compute tier and remains unavailable until sourced.
- **Promotion gate.** A proxy may triage only inside its endpoint scope; an assay claim requires assay-family evidence.

### 3.6 H6 paired-Fv transfer

- **Estimand.** Loss or gain in candidate quality when moving from VHH or single-chain profiles to paired VH/VL Fv.
- **Population and split.** Paired-Fv holdouts, VHH holdouts and format-specific temporal splits.
- **Comparator.** VHH profile, paired-Fv extension and paired-humanness/pairing-likelihood adapters.
- **Metric.** Pairing score, humanness, generic PSR, developability liabilities, pose score and antigen-dependence controls.
- **Falsifier.** Paired-Fv improves one proxy by breaking pairing, humanness or generic PSR gates.
- **Compute tier.** 4×A100-40GB for paired-state training; Xeon head for curation and numbering cross-checks.
- **Promotion gate.** The paired profile is released only under its own format gates, not by inheritance from VHH.

## 4. Ablation matrix

| Axis | Ablation | Endpoint readout | Failure meaning |
|---|---|---|---|
| Antigen channel | true antigen, antigen ablation, antigen shuffle, same-antigen epitope swap | `F-CB`, `F-EPI`, contact calibration, judge margin | Missing separation means target conditioning is unavailable. |
| Framework shortcut | full framework, framework dropout, framework-only baseline | sequence recovery, effective vocabulary, contact quality | Framework-only success means antigen evidence is not causal enough for admission. |
| Contact object | no contact plan, predicted plan, UOT-refined plan, contact-first arm | Brier score, ECE, EpiF1, pose score | Miscalibrated contact plans cannot drive chemistry. |
| Decoder | continuous latent decoder, discrete-sequence contingency, paired-Fv decoder | vocabulary, liabilities, pairing, chirality | Decoder-specific gains are not portable across formats without gates. |
| Geometry | $C\alpha$-and-residue-latent flow versus SE(3) frame-flow comparison | closure, DockQ, Enrichment@50, memory, latency | Geometry gains must beat resource cost and numerical risk. |
| Evidence | fixed-horizon release tuple versus exploratory sequential interface | endpoint-specific interval and multiplicity records | Sequential looks cannot be reused as fixed-horizon release evidence. |

## 5. Failure analysis plan

A failed hypothesis is not averaged into a larger narrative. It receives a typed disposition, the split on which it failed, the smallest reproducible artefact that triggers the failure, and a proposed repair that changes exactly one causal layer. Antigen failures route first to antigen ablation, antigen shuffle, same-antigen epitope swap, and framework-only diagnostics. Contact failures route to calibration, measure and cost, and pseudo-label provenance. Geometry failures route to gauge, chirality, decoder differentiability, and co-folded-pose selection. Specificity failures route to panel construction, pair-specific oracle scope, generic PSR, and temporal or antigen-fold shift. Compute failures route to memory, activation checkpointing, data loading, collective traces, and storage high-water marks. The failure report must say whether the outcome is source-backed, project-defined, measured, or `planned/unavailable`. No local model is described as trained, validated, released, or production-bearing from this chapter alone.

## 6. Limitations that follow from the contracts

1. No local performance number exists. Every table above lists a status of `planned/unavailable`. A tier or arm becomes evaluable only after its own run card, benchmark manifest and claim-approval entry exist.
2. Proxy-to-assay identification is prohibited. Contact calibration, humanness, MHC-II rank, PSR prediction and co-folding confidence are gates. Binding, immunogenicity, aggregation and developability remain assay-family claims.
3. Wet-lab endpoints are outside this compute tier. They are not blocked by the design; they are not funded by the design. The programme names them explicitly so the boundary is visible in the same document as the model arms.
4. Fixed-horizon evidence cannot be spent twice. A sequential preview is a different evidence object from a release-bearing endpoint; the two obey different multiplicity and error rules.
5. The paired-Fv format inherits nothing from VHH. A humanness or pairing gate that has been qualified on VHH is not treated as qualified on paired Fv until its own gate passes.

## 7. Future development tracks

Three research tracks are named because their contracts are already partly written down and their costs are budgetable; none constitutes a promise.

1. **Frame-flow ablation on hard-pose subsets.** The reference partially-latent flow is compared with a source-registered SE(3) frame-flow variant at matched candidate count and GPU-hours. The falsifier is symmetric: either the frame profile earns a lower-bound improvement on chirality, closure and DockQ, or it is retired for this cost tier.
2. **Contact-first calibration head.** A separate contact-plan head is trained with a debiased unbalanced-Sinkhorn cost; its calibration is qualified before it is allowed to condition chemistry.
3. **Paired-Fv qualification track.** The paired format profile is treated as a fresh admission problem; humanness, pairing-likelihood, and generic PSR gates each carry their own `F-*` acceptance rule and are not inherited from VHH runs.

## 8. Cross-references and evidence

Approved claims used in this chapter are recorded in [[Data curation & availability/03 Claim approval]]. The full-text sources named below are the local originals; a chapter-local reference number is used inside the text.

## Recent related work — v13 integration

The following primary sources were integrated in the v13 literature reconciliation. Each source is bound to the specific claim class of this chapter above; scope and reservations remain those of the cited paper and are recorded per-entry in `literature/FULL-TEXT-OBSERVATIONS.md`.

LLM-JEPA augments the standard autoregressive language-model loss with a cosine-similarity joint-embedding prediction term computed between paired text and code views, using a tied-weights predictor and a block-causal attention mask to extract both embeddings in two forward passes. On Llama-3.2-1B-Instruct fine-tuned on NL-RX-SYNTH the hybrid objective raises exact-match accuracy from 57.29% (baseline) to 71.46% (LLM-JEPA), p=1.0e-3, and on GSM8K from 32.36% to 36.36%, p=9.6e-5; removing the language-model term entirely (a pure-JEPA ablation) collapses accuracy to 0.00%, producing only empty outputs. This pattern bears on the research programme and model alternatives because it supports the Omniverso claim that embedding-space prediction is a viable training-objective alternative only when hybridized with a generative loss, constraining any JEPA-style contingency arm considered here to retain a decoder-facing generative term rather than replace it [5].

mBER performs backpropagation-based design through a frozen AlphaFold-Multimer network, using ESM2-sampled sequence priors and NanoBodyBuilder2-folded structural templates to constrain VHH framework sequence during optimisation, and reports design of 1,153,241 unique VHH binders against 436 targets with elevated on-design hit rates for 65 of 145 (45%) experimentally screened targets [6]. This result bears on the discrete-sequence contingency arm of the research programme because it demonstrates that discrete-sequence sampling constrained by format-specific priors, rather than continuous residue-latent transport, can reach double-digit percentage binding rates to specific epitopes, as high as 38% in a filtered set of designs, without additional folding- or language-model training. The reported median on-design hit rate of approximately 0.4%, ranging from 0.02% to 8% across the 78 of 145 targets showing any binding, sets a benchmark scale against which the paired-Fv extension and contact-first arm should be measured before either is qualified as a candidate reference arm for VHH-format design.

## References

1. Yim J, Campbell A, Foong AYK, Gastegger M, Jiménez-Luna J, Lewis S, et al. Fast protein backbone generation with SE(3) flow matching. 2023. arXiv:2310.05297 Local corpus: [frameflow_2310.05297.md](../../literature/full-text/frameflow_2310.05297.md).

2. Huguet G, Vuckovic J, Fatras K, Thibodeau-Laufer E, Lemos P, Islam R, et al. Sequence-Augmented SE(3)-Flow Matching for Conditional Protein Backbone Generation. 2024. arXiv:2405.20313 Local corpus: [foldflow-2_2405.20313.md](../../literature/full-text/foldflow-2_2405.20313.md).

3. Holderrieth P, Havasi M, Yim J, Shaul N, Gat I, Jaakkola T, et al. Generator Matching: Generative modelling with arbitrary Markov processes. 2024. arXiv:2410.20587 Local corpus: [generator-matching_2410.20587.md](../../literature/full-text/generator-matching_2410.20587.md).

4. Campbell A, Yim J, Barzilay R, Rainforth T, Jaakkola T. Generative Flows on Discrete State-Spaces: Enabling Multimodal Flows with Applications to Protein Co-Design. 2024. arXiv:2402.04997 Local corpus: [multiflow_2402.04997.md](../../literature/full-text/multiflow_2402.04997.md).

5. Huang H, LeCun Y, Balestriero R. LLM-JEPA: Large Language Models Meet Joint Embedding Predictive Architectures. 2025. arXiv:2509.14252 Local corpus: [llm-jepa_2509.14252.md](../../literature/full-text/llm-jepa_2509.14252.md).

6. Swanson E, Nichols M, Ravichandran S, Ogden P. mBER: Controllable de novo antibody design with million-scale experimental screening. 2025. doi:10.1101/2025.09.26.678877 Local corpus: [mber.md](../../literature/full-text/mber.md).

7. Levine S, King JE, Stern J, Grayson D, Wang R, Yin R, et al. Origin-1: a generative AI platform for de novo antibody design against novel epitopes. 2026. doi:10.64898/2026.01.14.699389 Local corpus: [origin-1.md](../literature/origin-1.md).
