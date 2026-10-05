# Literature and evidence guide

The corpus separates three objects that serve different purposes:

1. [[Data curation & availability/03 Claim approval|03 Claim approval]] states each proposition admitted into the design, its scope, and its exact source locator.
2. [[Data curation & availability/04 Original source objects|04 Original source objects]] records every stored original and official-document snapshot with a SHA-256 digest.
3. The explanatory Markdown notes indexed below explain and cross-index the papers for Obsidian reading.

A load-bearing citation in the engine resolves through the claim register to a complete local original. The explanatory notes remain useful for navigation and comparison; the original object controls the approved wording.

## Sequential reading path

The reading order below groups the corpus into nine curricula. Each row names the concepts a reader should learn from the group and the primary local originals to open first.

| Read in this order | Purpose | Primary local originals |
|---:|---|---|
| 1 | Probability paths, conditional velocity regression, and stochastic interpolants | `literature/full-text/flow-matching_2210.02747.md`, `literature/full-text/stochastic-interpolants_2303.08797.md` |
| 2 | Protein state, geometry, and partially latent decoding | `literature/full-text/la-proteina_2507.09466.md`, `literature/full-text/riemannian-flow-matching_2302.03660.md`, `literature/full-text/latent-space-oddity_1710.11379.md` |
| 3 | Conditional steering, particles, and effective sample size | `literature/full-text/wu-twisted-diffusion-sampler_2306.17775.md` |
| 4 | Contact transport, ambiguity aggregation, and multi-objective descent | `literature/full-text/peyre-cuturi-computational-ot_1803.00567.md`, `literature/full-text/sejourne-unbalanced-sinkhorn_1910.12958.md`, `literature/full-text/desideri-mgda.md` |
| 5 | Antibody numbering, repertoire semantics, pairing, and chemical liabilities | `literature/full-text/PMC4708101.xml`, `literature/full-text/PMC3692102.xml`, `literature/full-text/immunomatch-vh-vl-pairing.md`, `literature/full-text/sydow-asn-asp-degradation-sites.md` |
| 6 | Pose assessment, affinity benchmarks, and generic polyspecificity | `literature/full-text/fromm-elofsson-abag-structure-prediction.md`, `literature/full-text/abbibench_2506.04235.md`, `literature/full-text/harvey-psr-polyreactivity.md` |
| 7 | MHC-II presentation, developability references, and glycan scenarios | `literature/full-text/PMC10672173.xml`, `literature/full-text/PMC6410772.xml`, `(local corpus: absent)` |
| 8 | Fixed-horizon and future sequential evidence | `literature/full-text/safe-testing_1906.07801.md`, `literature/full-text/game-theoretic-statistics_2210.01948.md`, `literature/full-text/e-values-fdr_2009.02824.md` |
| 9 | NVIDIA / PyTorch qualification and optimisation | see [[Data curation & availability/04 Original source objects#Official implementation documentation|04 Original source objects §Official implementation documentation]] |

## Corpus inventory

- 160 explanatory source notes in the `literature/` directory.
- 43 scientific source objects in `literature/full-text/`.
- 47 official implementation snapshots in `literature/official-docs/` (see [[Formatting/03 Tool documentation index|Formatting/03 Tool documentation index]]).
- one proposition-level approval register at [[Data curation & availability/03 Claim approval|03 Claim approval]].
- one hash-bound original-object register at [[Data curation & availability/04 Original source objects|04 Original source objects]].

## Explanatory notes

The following table lists the explanatory Markdown notes shipped alongside the corpus. Each note synthesises the paper's method and Omniverso's use of it and links back to the full-text object under `literature/full-text/`. The list is sorted by note key.

| Note key | Subject |
|---|---|
| `abbibench_2506.04235` | AbBiBench: a benchmark for antibody binding affinity maturation and design |
| `abdpo_2403.16576` | Antibody direct preference optimisation |
| `ablang_antibody-lm` | AbLang: an antibody language model for completing antibody sequences |
| `ablooper_cdr-loops` | ABlooper: fast accurate antibody CDR loop structure prediction with accuracy estimation |
| `adflip_2507.14156` | ADFlip: adaptive flow-matching design |
| `agforce_2605.21610` | Antigen-guided force optimisation of antibody design |
| `aiki-genano` | AIKI GenAno: generative nanobody design |
| `alphafold3_abramson2024` | Accurate structure prediction of biomolecular interactions with AlphaFold 3 |
| `anarci-numbering` | ANARCI and IMGT numbering |
| `arsiwala-developability-htp` | A high-throughput platform for biophysical antibody developability assessment (PROPHET-Ab) |
| `bennett-rfdiffusion-de-novo-antibodies` | Atomically accurate de novo design of antibodies with RFdiffusion |
| `bepipred-3.0_epitope` | BepiPred-3.0: improved B-cell epitope prediction using protein language models |
| `biophi_humanness` | BioPhi: a platform for antibody design, humanisation, and humanness evaluation |
| `boger-functional-protein-mining` | Boger et al.: functional protein mining |
| `chai-2` | Chai-2 co-folding stack |
| `chimera-bench_2603.13431` | Chimera-Bench: benchmark for epitope-specific antibody design |
| `chizat-scaling-unbalanced-ot_1607.05816` | Scaling algorithms for unbalanced transport problems |
| `chung-cetuximab-alpha-gal-anaphylaxis` | Cetuximab-induced anaphylaxis and IgE specific for galactose-α-1,3-galactose |
| `clin-jepa_2605.10840` | Clinical JEPA: JEPA in clinical structure prediction |
| `conformab` | ConformAb: conformational antibody design |
| `conformal-risk-control_2208.02814` | Conformal risk control |
| `desideri-mgda` | Multiple-gradient descent algorithm (MGDA) for multi-objective optimisation |
| `doobs-lagrangian_2410.07974` | Lagrangian Doob's h-transform for diffusions |
| `evostruct_2605.21485` | EvoStruct: evolutionary structure prediction |
| `flow-matching_2210.02747` | Flow matching for generative modeling |
| `foldbench` | Benchmarking all-atom biomolecular structure prediction with FoldBench |
| `foldflow-2_2405.20313` | Sequence-augmented SE(3) flow matching for conditional protein backbone generation (FoldFlow-2) |
| `fp-abdiff_2511.03113` | FP-AbDiff: floating-point antibody diffusion |
| `frameflow_2310.05297` | Fast protein backbone generation with SE(3) flow matching (FrameFlow) |
| `fromm-elofsson-abag-structure-prediction` | Evaluating deep-learning-based structure prediction methods on antibody–antigen complexes |
| `generator-matching_2410.20587` | Generator matching |
| `gentle-intro-conformal-prediction_2107.07511` | A gentle introduction to conformal prediction and distribution-free uncertainty quantification |
| `germline-absorbing-diffusion_2605.06720` | Germline absorbing diffusion for antibody design |
| `glycoshield` | Rapid simulation of glycoprotein structures by grafting and steric exclusion of glycan conformer libraries (GlycoSHIELD) |
| `harvey-psr-polyreactivity` | The polyspecificity reagent (PSR) assay and sequence determinants of polyreactivity |
| `i-jepa_2301.08243` | Self-supervised learning from images with a joint-embedding predictive architecture (I-JEPA) |
| `igcraft_2503.19821` | IgCraft: antibody design and CDR grafting |
| `immunomatch-vh-vl-pairing` | ImmunoMatch learns and predicts cognate pairing of heavy and light immunoglobulin chains |
| `la-proteina_2507.09466` | La-Proteina: atomistic protein generation via partially latent flow matching |
| `latent-space-oddity_1710.11379` | Latent space oddity: on the curvature of deep generative models |
| `llm-jepa_2509.14252` | LLM-JEPA: large language models meet joint-embedding predictive architectures |
| `lsd-latent-structure-diffusion_2504.09374` | Hierarchical protein backbone generation with latent and structure diffusion |
| `mber` | mBER: minority binder evaluation and ranking |
| `metric-flow-matching_2405.14780` | Metric flow matching for smooth interpolations on the data manifold |
| `mp2d_2605.05829` | MP2D: multi-property diffusion for protein design |
| `multiflow-discrete-flow-models_2402.04997` | Multiflow: discrete flow models |
| `muyldermans-nanobody-review` | Nanobody fundamentals (Muyldermans reviews) |
| `non-exchangeable-conformal-risk-control_2310.01262` | Non-exchangeable conformal risk control |
| `ophiuchus-ab` | Ophiuchus antibody design |
| `origin-1` | Origin-1 antibody generative model |
| `ot-cfm_2302.00482` | Improving and generalising flow-based generative models with minibatch OT (OT-CFM) |
| `peyre-cuturi-computational-ot_1803.00567` | Computational optimal transport (Peyré and Cuturi) — balanced Sinkhorn contraction rate |
| `proteina-complexa_2603.27950` | Scaling atomistic protein binder design with generative pretraining and test-time compute |
| `proteinguide_2505.04823` | ProteinGuide: sequence-guided protein design |
| `protlid2_2605.27413` | ProtLid2: latent protein design |
| `raad_2501.00013` | Retrieval-augmented antibody design (RAAD) |
| `ramdas-game-theoretic-statistics-savi_2210.01948` | Game-theoretic statistics and safe anytime-valid inference (SAVI) |
| `residpo_2506.00297` | Residpo: residue-level DPO |
| `riemannian-flow-matching_2302.03660` | Flow matching on general geometries |
| `rosettafold-all-atom-rfdiffusionaa` | Generalised biomolecular modelling and design with RoseTTAFold All-Atom |
| `sejourne-unbalanced-sinkhorn-divergences_1910.12958` | Sinkhorn divergences for unbalanced optimal transport |
| `sener-koltun-mtl-as-moo_1810.04650` | Multi-task learning as multi-objective optimisation |
| `smorodina-iptm-cognate-discrimination` | Structural plausibility without binding specificity: limits of AI-based Ab–Ag confidence scores |
| `snac-db` | SNAC-DB dataset |
| `stochastic-interpolants_2303.08797` | Stochastic interpolants: a unifying framework for flows and diffusions |
| `surfdiff` | SurfDiff: surface-diffusion for binders |
| `sydow-asn-asp-degradation-sites` | Asn deamidation and Asp isomerisation liability motifs in antibody variable regions |
| `tfg-flow_2501.14216` | TFG-flow: two-flow gradient sampling |
| `van-de-bovenkamp-fab-n-glycosylation` | Adaptive antibody diversification through N-linked glycosylation of the Ig variable region |
| `wang-ramdas-fdr-e-values_2009.02824` | FDR control with e-values (Wang and Ramdas) — the e-BH procedure |
| `wasserstein-dro_1908.08729` | Wasserstein distributionally robust optimisation |
| `waudby-smith-ramdas-betting-bounded-means_2010.09686` | Estimating means of bounded random variables by betting |
| `wu-twisted-diffusion-sampler_2306.17775` | Practical and asymptotically exact conditional sampling in diffusion models |
| `yaari-s5f-shm-targeting` | Models of somatic hypermutation targeting and substitution (S5F) |
