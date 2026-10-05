# Full-text observations

Each entry names a locally held primary source, states what its measurement or construction supports for this vault, and marks the boundary of that support. Numbering follows `literature/REFERENCES.md`. Every entry names the exact local object; `literature/MANIFEST.json` records the sha256 and retrieval provenance for each object.

**v13 audit note.** Five entries have been updated to the published version of a preprint the corpus previously carried: #20, #41, #43, #59, #60. The observation text below reads against the published record; the preprint identifier is retained in `.omniverso/LITERATURE-AUDIT-13.json`. Entry #70 is new in v13.

**v13 ghost audit — 2026-09-03.** REFERENCES.md entries 22-70 were flagged in the v13 audit as "ghosts" — carried in the ledger but not cited by any `[n]` marker in project prose sections (Engine, Biological analysis, Architecture, Benchmarking, Data curation). A per-ghost classification was produced in `literature/GHOST-CLASSIFICATION.json` and per-integration record in `literature/GHOST-INTEGRATION.json`. Result: 41/49 held full text on disk; of those 38 are cited in body prose (via file-local reference lists), 3 (#40 Squidpy, #61 SCANPY, #69 Zheng 10x) hold full text but support no Omniverso project claim and are marked integrate_deferred. The 8 not-held (#28 Jain, #30 Jumper, #36 Mirdita, #38 North, #50 Steinegger, #55 Tsai, #58 Virtanen, #62 Wong) are on the prune list for the chair. Five ghost integrations (#22 Grünwald Safe Testing, #34 Levine Origin-1, #43 Ramdas SAVI, #59 Wang+Ramdas e-BH, #70 Angelopoulos+Bates conformal-prediction tutorial) were promoted from stub-only to body-cited in this pass through additive prose in `Engine/00 Mathematical Foundations.md`, `Engine/07 Cross-Reactivity Coverage-Gap Instrument.md`, and `Engine/10 Research programme and model alternatives.md`; the dead compound marker `[20,23]` in Math Foundations §sequential-evidence was resolved to `[14,15,16]` and expanded with the source-specific safety guarantee.

## 1 — ABlooper [1]

Local source: reader extract `literature/ablooper_cdr-loops.md`. The extract records the ABlooper method — fast accurate antibody CDR loop structure prediction with accuracy estimation. `Data curation & availability/02 Literature index.md` registers the extract under key `ablooper_cdr-loops`; no publisher PDF was retrieved this session. The reader extract supports method-identity and top-line accuracy reference; any per-loop RMSD or per-canonical value the vault quotes retains the source's evaluation set.


## 2 — Abdiche et al., epitope displacement and binning [2]

Local sources: `literature/abdiche-adjacent-epitopes-displacement.md` and `literature/abdiche-high-throughput-epitope-binning.md`. These reader extracts describe (a) the displacement of antibodies targeting closely adjacent or minimally overlapping epitopes and (b) a high-throughput binning assay for epitope diversity. `Biological analysis/01 Claim-to-source crosswalk.md` uses these as an established measurement basis when the platform reasons about epitope-overlap categories and cross-competition; the source measurement is the assay outcome, and any vault claim about competitive displacement carries the assay identity and the epitope-pair scope stated in the paper.

## 3 — AlphaFold 3 [3]

Local source: reader extract `alphafold3_abramson2024.md` (Markdown). The extract supports the platform statement that a jointly-trained diffusion-based model over sequence and structure token embeddings predicts complex geometry across biomolecular classes at a reported accuracy tier. Sections that name AlphaFold 3 as a candidate structure engine cite it as a modelling precedent; the source measurement is a benchmark accuracy score under a defined test set, and the vault preserves that scope when quoting the model.


## 4 — Chimera-Bench [4]

Local source: `full-text/chimera-bench_2603.13431.pdf` (sha256 recorded in `MANIFEST.json`). The source constructs epitope-group, antigen-fold, and temporal evaluation splits for epitope-conditioned CDR co-design. `Benchmarking/05 External benchmarks.md` and `Data curation & availability/00 Dataset Registry.md` therefore retain the three-split labelling and record split identity per evaluated model. The paper's reported benchmark values bind to the split they were computed on; any Omniverso claim that quotes a quoted benchmark value carries the split label and the citation.


## 5 — Stochastic Interpolants [5]

Local source: `full-text/stochastic-interpolants_2303.08797.pdf`. Albergo, Boffi, and Vanden-Eijnden derive interpolant paths connecting two densities with an SDE/ODE pair sharing a common marginal law. `Engine/00 Mathematical Foundations.md` cites the derivation as an existence and consistency result for continuous-time transport between prescribed endpoints; the paper's numerical benchmarks bound the empirical evidence to image-density and low-dimensional targets, and any protein or antibody claim in this vault names its own falsifier rather than transferring the paper's benchmark.


## 6 — Conformal risk control [6]

Local source: `full-text/conformal-risk-control_2208.02814.pdf`. The paper establishes finite-sample coverage for monotone losses under exchangeability. `Data curation & availability/03 Claim approval.md` uses the theorem to state the acceptance-record property that the model-set output achieves the declared risk at the declared level. A guarantee under exchangeability applies to a specific exchangeable draw; the vault's covariate-shift extensions (Barber et al., Fannjiang et al., Ding et al.) are cited separately with their own coverage identities.


## 7 — Arsiwala biophysical developability panel [7]

Local source: reader extract `arsiwala-developability-htp.md`. The source supplies protocol-level detail for the high-throughput biophysical panel that trains developability models. The vault's developability sections cite the panel as protocol precedent; any published bench value read from the paper carries the reagent, buffer, and instrument identity recorded in the extract, and Omniverso-generated developability scores carry their own assay-registry pointer.


## 8 — Latent-space oddity [8]

Local source: `full-text/latent-space-oddity_1710.11379.pdf`. Arvanitidis, Hansen, and Hauberg define an expected Riemannian metric on the latent space of a deep generative model — the mean of the generator's Jacobian-derived metric under the model's stochastic decoder (source term: "expected metric" / "stochastic Riemannian metric"). `Engine/00 Mathematical Foundations.md` and `Engine/01 Generative Substrate.md` cite the construction to justify treating the latent as a Riemannian manifold when defining geodesics for conditional generation. The image-decoder evidence in the source is empirical; the transfer to protein latents is an assumption checked by the vault's own geometry probes.


## 9 — I-JEPA [9]

Local source: `full-text/i-jepa_2301.08243.pdf`. Assran et al. define a joint-embedding predictive architecture in image space, showing that predicting context representations rather than pixels yields transferable representations. The vault treats I-JEPA as an architecture precedent for its cited clinical joint-embedding-predictive model; the image-based benchmark values do not port to protein or antibody performance.


## 10 — SNAC-DB [10]

Local source: `full-text/snac-db.pdf`. Gupta et al. release an antibody/nanobody–antigen structural dataset with expanded diversity relative to prior compilations. `Data curation & availability/00 Dataset Registry.md` registers SNAC-DB with the dataset digest, the schema, and the retention policy; the source's benchmarking splits determine which entries the vault marks as held-out.


## 11 — RoseTTAFold [11]

Local source: `full-text/10.1126_science.abj8754.xml`. The paper introduces the three-track network that jointly refines sequence, distance, and coordinate reasoning. `Data curation & availability/02 Literature index.md` registers RoseTTAFold and cites the architecture as a structure prediction precedent when discussing multi-track baselines; the reported CASP-14 accuracies bound the source measurement to that benchmark.


## 12 — Bennett RFdiffusion antibody design [12]

Local source: reader extract `bennett-rfdiffusion-de-novo-antibodies.md`. The source reports de novo antibody design against defined epitopes with experimental affinity and structural confirmation. `Data curation & availability/01 Source approval.md` cites the paper as external evidence that structure-conditioned generation can produce experimentally validated binders; the reported hit rate and affinity distribution belong to that campaign's target set and construct class.


## 13 — MultiFlow [13]

Local source: `full-text/multiflow_2402.04997.pdf`. Campbell et al. define generative flows that carry mixed discrete and continuous state, and apply them to protein co-design. `Engine/01 Generative Substrate.md` cites MultiFlow as the multimodal precedent for the vault's sequence-plus-structure transport formulation; the paper's design-recovery figures bound the empirical evidence to their in-silico evaluations.


## 14 — Riemannian flow matching [14]

Local source: `full-text/riemannian-flow-matching_2302.03660.pdf`. Chen and Lipman extend flow matching to Riemannian manifolds. `Engine/00 Mathematical Foundations.md` cites the manifold generalisation to justify defining conditional paths on SE(3) rather than in a Euclidean chart. The paper's manifold benchmarks measure sample quality on synthetic and small biomolecular manifolds; the vault's SE(3) usage cites the theorem, not those benchmarks, as its evidence.


## 15 — Chizat unbalanced transport [15]

Local source: `full-text/chizat-unbalanced-transport_1607.05816.pdf`. Chizat, Peyré, Schmitzer, and Vialard derive scaling algorithms for unbalanced optimal transport. `Engine/00 Mathematical Foundations.md` cites the divergence definitions and scaling proof when the vault's transport step admits mass creation or destruction. The convergence and mass-conservation claims are proved analytically; empirical rate constants are algorithm-and-cost-matrix specific.


## 16 — Chung IgE-driven anaphylaxis case series [16]

Local source: reader extract `chung-cetuximab-alpha-gal-anaphylaxis.md`. The clinical case series supports the vault's inclusion of alpha-Gal recognition as a residual-risk annotation in glycan-engineering discussion sections; the source establishes a case-frequency and an IgE-specificity result under the defined patient cohort. Application to a new candidate quotes the case-report identity, not a prevalence claim.


## 17 — BepiPred 3.0 [17]

Local source: reader extract `bepipred-3.0_epitope.md`. The paper trains a per-residue B-cell epitope classifier with a protein language model. The vault cites BepiPred as one epitope-prediction endpoint in `Data curation & availability/01 Source approval.md` and `Data curation & availability/03 Claim approval.md`; the reported AUC binds to the source's benchmark set. When a BepiPred score is quoted for an Omniverso target, the score carries the model version and the input construct identifier.


## 18 — ANARCI [18]

Local source: `full-text/PMC4708101.xml` (original JATS XML). Dunbar and Deane construct HMMs across six species to number a variable-domain sequence and to render one of five schemes. `Technical stack/00 Stack Lock.md`, `Engine/08 Immunoglobulin Contract and Nanobody Constraints.md`, and `Data pre- and postprocessing/00 Preprocessing contract.md` require that any ANARCI output carry the version, HMM digest, input sequence digest, selected scheme, and domain class. The source establishes residue correspondence for a numbered sequence; germline assignment, antigen binding, and developability come from separate tools registered elsewhere.


## 19 — Désidéri MGDA [19]

Local source: reader extract `desideri-mgda.md`. The source derives a multi-gradient descent step whose direction descends every objective jointly when one exists. `Engine/00 Mathematical Foundations.md`, `Engine/03 A-Priori Property Steering.md`, and `Data pre- and postprocessing/01 Postprocessing pipeline.md` cite MGDA for multi-objective training. The publisher PDF at `numdam.org` returned HTTP 403 on 2026-08-30 (the retrieval-blocked registry in `literature/MANIFEST.json`); the reader extract stands in for inspection, and any bench value the vault quotes from the paper is annotated with that provenance.


## 20 — Evaluating deep learning based structure prediction methods on antibody–antigen complexes [20]

*v13 supersession — this entry now points to the published record; the preprint identifier is retained in `.omniverso/LITERATURE-AUDIT-13.json`.*

Local source: reader extract `fromm-elofsson-abag-structure-prediction.md`. The source separates pose recovery from pose ranking for docking-style evaluation. `Benchmarking/05 External benchmarks.md` and `Benchmarking/10 Primary evidence map.md` retain that separation as a benchmark-design principle; the paired dataset record [47] on Zenodo carries the primary numeric ledger. The bioRxiv PDF returned HTTP 403 on 2026-08-30; the extract and the Zenodo entry together carry the source-side evidence the vault relies on.


## 21 — GlycoSHIELD [21]

Local source: reader extract `full-text/glycoshield-preprint.md`. The pipeline grafts glycan-conformer libraries onto protein structures for steric-exclusion analysis. Glycoengineering-adjacent sections cite the pipeline as a precedent for evaluating shielded-area under glycan attachment. The bioRxiv PDF returned HTTP 403 on 2026-08-30; the peer-reviewed cell publication [55] carries the reference identity for the current record.


## 22 — Safe testing [22]

Local source: `full-text/safe-testing_1906.07801.pdf`. Grünwald, de Heide, and Koolen construct e-value tests that remain valid under optional continuation. `Data curation & availability/03 Claim approval.md` and `Workflow/06 Campaign execution.md` cite the framework as the reason acceptance-record monitors can be updated as new evidence arrives while retaining a bounded type-I risk. The paper's theorems hold for the exact e-value construction they describe; each concrete acceptance test in this vault cites its own e-value or e-process and its terminal decision rule.


## 23 — ImmunoMatch [23]

Local source: `full-text/PMC12791012.xml` (Europe PMC open-access XML). Guo et al. train a heavy–light chain pairing model and report accuracy on held-out repertoires. `Biological analysis/00 Biological rationale.md`, `Biological analysis/01 Claim-to-source crosswalk.md`, and `Engine/08 Immunoglobulin Contract and Nanobody Constraints.md` cite the pairing signal for candidate ranking; the source's accuracy figures bind to the repertoire panel evaluated. The publisher PDF at `www.nature.com` returned HTTP 403 on 2026-08-30 (the retrieval-blocked registry in `literature/MANIFEST.json`); Europe PMC XML carries the peer-reviewed evidence.


## 24 — Gupta et al., SNAC-DB (2026) [24]

Local sources: `literature/full-text/snac-db.pdf` and the reader extract `literature/snac-db.md`. The paper introduces an ML-ready antibody and nanobody complex database with expanded structural diversity and independent Foldseek-Multimer clustering. `Biological analysis/01 Claim-to-source crosswalk.md` and `Data curation & availability/00 Dataset Registry.md` bind the dataset roster and its expanded-comparison figures (15,523 curated complexes and 13,919 filtered SAbDab complexes) to this source; any figure the vault quotes retains the filter chain stated in the paper (Fc trimming, cluster deduplication, deposition-date cutoff).

## 25 — Harvey polyreactivity [25]

Local source: `full-text/PMC9729196.xml` (Europe PMC open-access XML). Harvey et al. build an insect-cell membrane polyreactivity reagent, use FACS to form low- and high-polyreactivity sequence sets, and train models for prediction. The vault may quote a PSR-style value as one generic polyreactivity endpoint when the reagent, construct, protocol, and calibration set match the registered assay in `Data curation & availability/00 Dataset Registry.md` and `Data curation & availability/01 Source approval.md`. The source's FACS gating and reagent identity bound the interpretation; other polyreactivity assays are cited under their own identifiers. The publisher PDF at `www.nature.com` returned HTTP 403 on 2026-08-30; XML from Europe PMC carries the peer-reviewed evidence used here.


## 26 — Generator matching [26]

Local source: `full-text/generator-matching_2410.20587.pdf`. Holderrieth et al. generalise flow matching to Markov generators. `Engine/00 Mathematical Foundations.md` cites the generalisation to state that the vault's transport-and-jump substrate is a special case of a generator-matched process. The theoretical result carries a well-defined generator class; the paper's numerical examples bound the empirical demonstration to that class.


## 27 — FoldFlow-2 [27]

Local source: `full-text/foldflow-2_2405.20313.pdf`. Huguet et al. define SE(3)-equivariant flow matching for conditional backbone generation with a sequence-augmented conditioning stream. `Engine/01 Generative Substrate.md` cites the sequence-conditioned SE(3) construction as one operational precedent; the paper's backbone-recovery figures characterise the source's own evaluations and bind to those protein sets.


## 28 — Jain clinical-stage antibody landscape [28]

Local source: reader extract for the mAbs developability-panel paper. `Biological analysis/00 Biological rationale.md` and `Engine/09 Liability, Immunogenicity and Glycan Channels.md` cite the panel as evidence that a specific developability panel maps clinical-stage antibodies to a bounded region of the score space; the source measurement is the paper's cohort-level distribution, and any Omniverso candidate cited as "in-panel" carries the panel identity.


## 29 — Muyldermans nanobody review [29]

Local source: `full-text/PMC6985073.xml` (original JATS XML). Jovčevska and Muyldermans review nanobody therapeutic properties. Nanobody-oriented sections cite the review for structural context; the source's summarised measurements retain their original citation identity when the vault quotes a specific value.


## 30 — AlphaFold monomer [30]

Local source: reader extract for Jumper et al. `Technical stack/01 Co-Folding and Physics Stack.md` and `SaaS/00 Overview.md` cite AlphaFold as a monomer-structure prediction baseline; the reported CASP-14 accuracy binds to the CASP-14 evaluation and the specific network revision.


## 31 — Proteina-Complexa [31]

Local source: reader extract `proteina-complexa_2603.27950.md`. Didi et al. scale atomistic binder design with generative pretraining and test-time compute. `Architecture/01 Platform Architecture.md` cites the paper for its statement of test-time-compute scaling and the pretraining-then-guide construction; the paper's reported design-recovery figures bind to the target sets used in that campaign.


## 32 — Metric flow matching [32]

Local source: `full-text/metric-flow-matching_2405.14780.pdf`. Kapuśniak et al. define smooth interpolation along a data-manifold metric. `Engine/00 Mathematical Foundations.md` cites the construction when interpolation paths need a data-adapted metric rather than a Euclidean line. The paper's manifold experiments bound the empirical evidence; the vault's target-domain use records its own manifold-quality diagnostic.


## 33 — Wasserstein DRO [33]

Local source: `full-text/wasserstein-dro_1908.08729.pdf`. Kuhn et al. derive dual formulations for Wasserstein distributionally robust optimisation. `Engine/00 Mathematical Foundations.md` and `Engine/03 A-Priori Property Steering.md` cite the dual for shift-robust training; the paper's convergence and complexity results hold under the ambiguity radius and cost the user selects, and each vault application records those two values in its training log.


## 34 — Origin-1 platform [34]

Local source: reader extract. `Data curation & availability/02 Literature index.md` registers Origin-1 as a comparative platform for de novo antibody design against novel epitopes; the source's reported campaigns bind to the epitope, construct, and screen the paper used.


## 35 — Flow matching [35]

Local source: `full-text/flow-matching_2210.02747.pdf`. Lipman, Chen, Ben-Hamu, Nickel, and Le define flow matching as vector-field regression for a prescribed conditional probability path in a continuous normalising flow. `Engine/00 Mathematical Foundations.md` treats path, field, and ODE solve as three separate objects and cites Lipman et al. for that decomposition. The ImageNet evaluations bound the empirical evidence to image density; protein and antibody performance is a separate claim carrying its own falsifier.


## 36 — ColabFold [36]

Local source: reader extract for Mirdita et al. `Technical stack/00 Stack Lock.md` and `Data curation & availability/00 Dataset Registry.md` cite ColabFold as a deployable structure prediction pipeline with an MMseqs2 MSA search step; the source's runtime figures bind to the exact hardware and search parameters recorded in the paper.


## 37 — NetMHCIIpan [37]

Local source: `full-text/PMC7319546.xml` and `full-text/PMC10672173.xml` (original JATS XML). Nilsson et al. train a class-II presentation predictor with tailored data acquisition. Immunogenicity-adjacent sections cite the predictor as one presentation endpoint; the source's benchmark AUC binds to its evaluation set.


## 38 — North CDR clustering [38]

Local source: reader extract for North, Lehmann, Dunbrack 2011. `Data curation & availability/01 Source approval.md` and `Data curation & availability/03 Claim approval.md` cite the CDR-conformation cluster set for canonical-form assignment; the source's cluster definitions bind to the PDB subset the paper analysed.


## 39 — AbLang [39]

Local source: reader extract `ablang_antibody-lm.md`. The paper trains an antibody language model on heavy- and light-chain repertoires and reports sequence-restoration accuracy. `Data curation & availability/01 Source approval.md` and `Data curation & availability/03 Claim approval.md` cite the model as a sequence-completion precedent; the source's benchmark bounds the reported accuracy to the OAS-derived evaluation.


## 40 — Squidpy [40]

Local source: `full-text/10.1038_s41592-021-01358-2.pdf`. Palla et al. build a spatial-omics analysis framework. the (removed) export-profiles design note cites Squidpy Figure 1 as a plate-layout pattern; no file under the 15 authored sections currently names Squidpy; the source's benchmarking figures bind to the datasets it evaluated.


## 41 — Computational Optimal Transport with Applications to Data Sciences [41]

*v13 supersession — this entry now points to the published record; the preprint identifier is retained in `.omniverso/LITERATURE-AUDIT-13.json`.*

Local source: `full-text/peyre-cuturi-computational-ot_1803.00567.pdf`. Peyré and Cuturi review computational OT with algorithm complexity and application maps. `Engine/00 Mathematical Foundations.md` cites the review as a source for entropic and Sinkhorn variants; the review's numerical figures bind to the demonstration problems described in the paper.


## 42 — BioPhi [42]

Local source: `full-text/PMC8837241.xml` (original JATS XML). Prihoda et al. build a humanness scoring and humanisation platform on natural-repertoire language models. `Biological analysis/00 Biological rationale.md`, `Biological analysis/01 Claim-to-source crosswalk.md`, and `Engine/05 Maturation and Modification.md` cite BioPhi as one humanness endpoint; the source's OASis score is defined against a specific repertoire snapshot, and the vault preserves that snapshot identity when quoting a score.


## 43 — Game-Theoretic Statistics and Safe Anytime-Valid Inference [43]

*v13 supersession — this entry now points to the published record; the preprint identifier is retained in `.omniverso/LITERATURE-AUDIT-13.json`.*

Local source: `full-text/game-theoretic-statistics_2210.01948.pdf`. Ramdas et al. develop game-theoretic anytime-valid inference around e-processes. `Data curation & availability/03 Claim approval.md`, `Engine/00 Mathematical Foundations.md`, and `Workflow/06 Campaign execution.md` cite the framework as the underlying construction for optional-stopping-safe acceptance records; the paper's theorems apply to the exact martingale or e-process the user constructs, and each vault acceptance test carries its own construction.


## 44 — Therapeutic antibody profiler [44]

Local source: `full-text/PMC6410772.xml` (original JATS XML). Raybould et al. derive five computational developability flags with clinical-stage percentile thresholds. `Biological analysis/01 Claim-to-source crosswalk.md` and `Technical stack/02 Developability Predictor Stack.md` cite TAP as one developability endpoint; the reported thresholds bind to the paper's clinical-stage set, and Omniverso's developability report retains the threshold source when a candidate is rendered against TAP.


## 45 — NetMHCpan-4.1 / NetMHCIIpan-4.0 [45]

Local source: reader extract. Immunogenicity sections cite the predictor pair for class-I and class-II presentation; the source's benchmark AUC values bind to the evaluated sets described in the paper.


## 46 — Robert AbAg synthetic set [46]

Local source: `full-text/10.1038_s43588-022-00372-4.pdf`. Robert et al. generate synthetic antibody–antigen structures for methodology-driven ML evaluation. `Data curation & availability/01 Source approval.md` and `Data curation & availability/03 Claim approval.md` cite the synthetic set as a control corpus with an explicit generator; the paper's leakage-axis analysis bounds the source measurement to the constructed set.


## 47 — Fromm–Elofsson pose dataset [47]

Local source: reader entry for the paired dataset record (DOI `10.5281/zenodo.17978681`). `Benchmarking/05 External benchmarks.md` and `Benchmarking/10 Primary evidence map.md` cite the dataset as the numeric ledger paired with [20]; the dataset digest is the primary evidence, and any Omniverso value derived from it names the dataset record version.


## 48 — Multi-task as multi-objective [48]

Local source: `full-text/sener-koltun_1810.04650.pdf`. Sener and Koltun state multi-task learning as a multi-objective optimisation problem and derive an MGDA-based solver. `Engine/00 Mathematical Foundations.md`, `Engine/03 A-Priori Property Steering.md`, and `Data pre- and postprocessing/01 Postprocessing pipeline.md` cite the solver when two or more loss terms share parameters; the paper's experimental results bind to the tasks the paper measured.


## 49 — Smorodina structural plausibility [49]

Local source: `full-text/smorodina-iptm-cognate-discrimination.pdf`. Smorodina et al. show that ipTM and similar confidence scores rank cognate and non-cognate antibody–antigen complexes overlappingly, and quantify the failure mode across the three tested structure predictors (AlphaFold3, Boltz-2, Chai-1). `Benchmarking/05 External benchmarks.md` and `Benchmarking/03 Falsifier registry.md` cite the paper to require paratope-restricted scoring or an independent binding-specificity model when a confidence score is used for ranking; the source's tested predictor set bounds the demonstration to those predictors.


## 50 — MMseqs2 linear clustering [50]

Local source: reader extract for Steinegger and Söding 2018. `Technical stack/00 Stack Lock.md` and `Data pre- and postprocessing/00 Preprocessing contract.md` cite the linear-time clustering algorithm as the workflow's default clustering primitive; the paper's runtime figures bind to the CPU class and dataset size measured.


## 51 — Sydow Asn/Asp degradation sites [51]

Local source: `full-text/PMC4069079.xml` (Europe PMC open-access XML). Sydow et al. characterise Asn and Asp chemical liabilities under a defined stress experiment and show sequence-motif-plus-context interpretation. The registered liability-motifs entry in `Data curation & availability/00 Dataset Registry.md` therefore covers candidate annotation and downstream chemistry review, with the source's condition set bounding the motif interpretation. The publisher PDF at `journals.plos.org` returned HTTP 403 on 2026-08-30; XML from Europe PMC carries the peer-reviewed evidence.


## 52 — Sinkhorn divergences [52]

Local source: `full-text/sejourne-unbalanced-sinkhorn_1910.12958.pdf`. Séjourné et al. derive Sinkhorn divergences for unbalanced OT and establish positivity and convexity properties. `Engine/00 Mathematical Foundations.md` cites the definitions when unbalanced transport enters a training loss; the paper's numerical results bind to the demonstration examples.


## 53 — La-Proteina [53]

Local source: `full-text/la-proteina_2507.09466.pdf`. Geffner et al. keep C-alpha coordinates explicit and represent sequence plus non-C-alpha atoms with fixed-width per-residue latent variables. `Engine/01 Generative Substrate.md` cites the representation as evidence that a fixed-dimensional transport state can decode into sequence-dependent atom detail. The paper's protein-generation benchmarks bound the source measurement; an epitope-conditioned antibody campaign carries its own falsifier in this vault.


## 54 — OT-CFM [54]

Local source: `full-text/ot-cfm_2302.00482.pdf`. Tong et al. improve flow-matching training with minibatch optimal-transport couplings and report faster convergence on their benchmarks. `Engine/00 Mathematical Foundations.md` cites the coupling as one training-side variant; the paper's convergence figures bind to the datasets it tested.


## 55 — Glycan grafting (Tsai et al.) [55]

Local source: reader extract for the Cell 2024 paper. Glycoengineering-adjacent sections cite the grafting workflow as one operational precedent for glycan modelling; the source's simulation evidence binds to the systems reported.


## 56 — Van de Bovenkamp Fab N-glycosylation [56]

Local source: `full-text/PMC5828577.html` (original HTML). The paper describes N-linked variable-region glycosylation as an adaptive diversification route. Glycosylation-adjacent sections cite the paper as biological precedent; the reported frequencies bind to the repertoires analysed.


## 57 — Foldseek [57]

Local source: `full-text/10.1038_s41587-023-01773-0.pdf`. Van Kempen et al. define a structural-alphabet search index. `Technical stack/00 Stack Lock.md` and `Data curation & availability/00 Dataset Registry.md` cite Foldseek as the default structural search primitive; the paper's runtime and recall values bind to the tested databases.


## 58 — SciPy 1.0 [58]

Local source: reader extract for Virtanen et al. `Technical stack/00 Stack Lock.md` cites SciPy as one platform primitive; the paper's benchmarks bind to the specific SciPy version documented.


## 59 — False Discovery Rate Control with E-values [59]

*v13 supersession — this entry now points to the published record; the preprint identifier is retained in `.omniverso/LITERATURE-AUDIT-13.json`.*

Local source: `full-text/e-values-fdr_2009.02824.pdf`. Wang and Ramdas define e-value-based FDR-controlling procedures. `Data curation & availability/03 Claim approval.md`, `Engine/00 Mathematical Foundations.md`, and `Workflow/06 Campaign execution.md` cite the procedure when the vault reports a batch-level acceptance decision with an FDR budget; each application records the e-value construction and the target FDR level.


## 60 — Estimating means of bounded random variables by betting [60]

*v13 supersession — this entry now points to the published record; the preprint identifier is retained in `.omniverso/LITERATURE-AUDIT-13.json`.*

Local source: `full-text/betting-confidence-sequences_2010.09686.pdf`. Waudby-Smith and Ramdas derive anytime-valid confidence sequences for bounded means via betting. `Engine/00 Mathematical Foundations.md` and `Data curation & availability/03 Claim approval.md` cite the sequence for continuously monitored aggregate measurements; the anytime coverage holds under the exact betting scheme registered, and each vault instance records that scheme.


## 61 — Scanpy [61]

Local source: `full-text/10.1186_s13059-017-1382-0.txt` (Genome Biology text extraction). Wolf, Angerer, and Theis release Scanpy for single-cell analysis. the (removed) export-profiles design note cites Scanpy Figure 1 as a plate-layout pattern; no file under the 15 authored sections currently names Scanpy; the source measurement is method-level not endpoint-level, and the vault preserves that scope.


## 62 — Wong colour blindness note [62]

Local source: reader extract for the Wong colour-blindness note. `Formatting/01 Style guide.md` and `TUI/06 Accessibility floor.md` are the vault's palette-and-accessibility files; the specific citation to Wong currently appears in the (removed) export-profiles design note (figure-track asset outside the 15-section prose gate). Any Formatting/TUI palette claim that quotes Wong's colour-safe values retains that source.


## 63 — Twisted diffusion sampler [63]

Local source: `full-text/wu-twisted-diffusion-sampler_2306.17775.pdf`. Wu et al. derive an asymptotically exact conditional sampler for diffusion models via twisting. `Data curation & availability/03 Claim approval.md` and `Error management/03 Numerical and interface contracts.md` cite the sampler for conditional-generation tasks; the paper's convergence claims hold under the derivation's assumptions on the base diffusion.


## 64 — FoldBench [64]

Local source: `full-text/PMC12800276.xml` (Europe PMC open-access XML). Xu et al. benchmark all-atom biomolecular structure prediction across systems. `Benchmarking/05 External benchmarks.md` cites FoldBench as an external evaluation suite; per-system accuracy figures bind to the system class evaluated. The publisher PDF at `www.nature.com` returned HTTP 403 on 2026-08-30; Europe PMC XML carries the peer-reviewed evidence.


## 65 — Yaari S5F hypermutation [65]

Local source: `full-text/PMC3828525.xml` (Europe PMC open-access XML). Yaari et al. build the S5F model of somatic hypermutation targeting and substitution from synonymous-mutation counts. `Biological analysis/00 Biological rationale.md`, `Engine/05 Maturation and Modification.md`, and `Engine/08 Immunoglobulin Contract and Nanobody Constraints.md` cite the S5F targeting matrix for repertoire-informed priors; the source's estimation set bounds the matrix's application scope. The publisher PDF at `public-pages-files-2025.frontiersin.org` returned HTTP 403 on 2026-08-30; Europe PMC XML carries the peer-reviewed evidence.


## 66 — IgBLAST [66]

Local source: `full-text/PMC3692102.xml` (original JATS XML). Ye et al. build the immunoglobulin variable-domain sequence analysis tool. `Technical stack/00 Stack Lock.md`, `Data curation & availability/00 Dataset Registry.md`, and `Engine/08 Immunoglobulin Contract and Nanobody Constraints.md` require that a v-region call carry the tool version, database identity, and E-value cutoff; the source establishes the V-D-J alignment logic used, and downstream germline-specific claims cite the alignment record.


## 67 — FrameFlow [67]

Local source: `full-text/frameflow_2310.05297.pdf`. Yim et al. build fast SE(3) flow matching for protein backbones. `Engine/01 Generative Substrate.md` cites FrameFlow as a backbone-generation precedent; the paper's designability and diversity figures bind to the source's evaluation set.


## 68 — AbBiBench [68]

Local source: `full-text/abbibench_2506.04235.pdf`. Zhao et al. curate more than 184,500 antibody-mutant measurements over 14 antibodies and 9 antigens, and evaluate models at the antibody–antigen complex unit. `Data curation & availability/00 Dataset Registry.md` and `Benchmarking/05 External benchmarks.md` therefore retain separate complex, antigen, and epitope controls in their benchmark tables, matching the source's unit and split design. Any AbBiBench value quoted in the vault carries the split identity.


## 69 — 10x Genomics massively parallel single-cell [69]

Local source: `full-text/10.1038_ncomms14049.pdf`. Zheng et al. describe massively parallel digital transcriptional profiling of single cells. the (removed) export-profiles design note cites the Zheng 2017 figure as a plate-layout pattern; no file under the 15 authored sections currently names the paper; the source's droplet efficiency and cell-recovery figures bind to the platform version and reagent kit reported.

---

## Coverage note

Every source with a citation in `literature/REFERENCES.md` is either represented here by an entry that names its primary local object, or by a reader extract whose role is stated. the retrieval-blocked registry in `literature/MANIFEST.json` records the eight publisher endpoints that returned HTTP 403 on 2026-08-30, and each row names the local object that stands in.


## 70 — Angelopoulos & Bates, Gentle Introduction to Conformal Prediction [70]

Local source: `literature/gentle-intro-conformal-prediction_2107.07511.md` (Markdown full text). Angelopoulos and Bates present a tutorial treatment of conformal prediction and distribution-free uncertainty quantification, with the coverage guarantee derived from exchangeability of a nonconformity score. `Benchmarking/03 Falsifier registry.md` row `F-BAI` names conformal prediction as the uncertainty framework for held-out complex evaluation; the local full text supports that method identity and its stated marginal-coverage boundary. The tutorial's numerical examples bind to their listed datasets; any coverage figure the vault quotes carries the underlying assumption of exchangeable scores under the calibration set.

---

## v13 integration — twenty-three uncited full-text sources reinvestigated

Each entry below documents a full-text primary source that was held locally but uncited in the fifteen prose sections at the start of v13. Every entry is bound to the exact section-local citation number introduced by the v13 integration pass; that section number is listed in `INTEGRATION-23.json`. All prose citations and reference lines are recorded in the target section's own `## Recent related work — v13 integration` block and appended `## References` list.


### v13-int — abdpo (Engine/05 Maturation and Modification.md #6)

Antigen-Specific Antibody Design via Direct Energy-based Preference Optimization (AbDPO). The full text at literature/abdpo_2403.16576.md documents a residue-level decomposed energy preference-optimization scheme that fine-tunes a pre-trained CDR sequence-structure diffusion model against self-synthesized antibody samples scored for rationality and binding affinity, using gradient surgery to resolve conflicting attraction and repulsion energy gradients. This observation supports the claim that a generative substrate can be edited post-hoc via an energy-guided kernel rather than through full retraining, informing treatment of round-gated proposal kernels in maturation and modification. Its scope is limited to CDR-H3 co-design evaluated on the RAbD benchmark and does not establish generality to full-antibody or non-CDR structural edits.

### v13-int — adflip (Engine/01 Generative Substrate.md #7)

ADFLIP: All-atom Discrete FLow matching Inverse Protein folding. The local source at literature/adflip_2507.14156.md describes a discrete flow-matching generative model that designs protein sequences conditioned on all-atom structural context, including ligands, nucleotides, metal ions, and multi-state NMR ensembles. This observation supports the claim that discrete flow-matching over categorical sequence states is a viable alternative generative substrate for all-atom-conditioned sequence design distinct from continuous-coordinate decoders. The scope is bounded to sequence design conditioned on fixed or ensemble backbone/side-chain structure; the paper does not address antibody-specific conditioning, latent residue geometry, or CDR-focused design constraints.

### v13-int — agforce (Engine/02 Antigen Conditioning.md #6)

AgForce Enables Antigen-conditioned Generative Antibody Design. The full text is available at literature/agforce_2605.21610.md. The paper supports the observation that antigen-conditioning mechanisms in CDR generative models can fail through antigen blindness, vocabulary collapse, and a cross-entropy ceiling that drives predictions toward the positional marginal distribution regardless of antigen identity, measured on the Chimera-Bench epitope-group split (2338/292/292 train/val/test) across eleven retrained baseline architectures. This scope is limited to CDR-H3 sequence-structure co-design under equivariant graph neural network and MDN-Potts decoding and does not extend to hapten or small-molecule antigen conditioning.

### v13-int — fp-abdiff (Engine/01 Generative Substrate.md #8)

FP-AbDiff: Improving Score-based Antibody Design by Capturing Nonequilibrium Dynamics through the Underlying Fokker–Planck Equation. The full text is retained locally at literature/fp-abdiff_2511.03113.md. This source supports the claim that regularizing a score-based diffusion model with a Fokker–Planck residual over the joint R3×SO(3) CDR geometry improves structural fidelity (0.99 Å RMSDFv, 39.91% CAAR on de novo CDR-H3) and six-CDR co-design recovery (45.67% full-chain AAR on CDR-H3) on the RAbD benchmark. Its scope is limited to CDR loop generation conditioned on fixed antibody framework and antigen context, and does not establish generalization beyond the RAbD evaluation setting.

### v13-int — germline-absorbing-diffusion (Engine/05 Maturation and Modification.md #7)

Discrete diffusion antibody protein language model with germline absorbing state. This observation is drawn from literature/germline-absorbing-diffusion_2605.06720.md. The paper reports that using the germline sequence as the absorbing state of a discrete diffusion noise process raises non-germline residue prediction accuracy from 26% to 46% and produces designs with 48% higher Boltz-2 predicted antibody-antigen complex scores when optimizing Emibetuzumab affinity for HGFR, supporting claims that maturation processes conditioned on germline context can model somatic variation while reducing germline memorization. The scope is limited to sequence-level discrete diffusion with classifier guidance on antibody protein language models and does not establish structural or wet-lab validation of the generated variants.

### v13-int — igcraft (Engine/01 Generative Substrate.md #9)

IgCraft: A versatile sequence generation framework for antibody discovery and engineering. This observation is drawn from literature/igcraft_2503.19821.md. The paper supports the claim that a Bayesian Flow Network with a two-track transformer architecture (approximately 300M trainable parameters) can act as a single generative substrate for paired human antibody sequence design, spanning unconditional sampling, inpainting, inverse folding, and CDR grafting from one trained model. Its scope is bounded to sequence-level generation over VH/VL tokens trained on 118M/135M unpaired and 1.5M paired sequences and evaluated on holdout sets of 98 structures for inverse folding and 27 mouse antibody structures for CDR grafting; it does not address explicit Cα-trace or all-atom coordinate generation of the kind Omniverso's substrate performs.

### v13-int — raad (Engine/06 Complex Prediction.md #5)

Relation-Aware Equivariant Graph Networks for Epitope-Unknown Antibody Design and Specificity Optimization (RAAD). The full text at literature/raad_2501.00013.md describes a heterogeneous-graph representation of antigen-antibody complexes with 8 edge relation types, processed by multilayer RA-EGN layers to co-design CDR sequence and structure conditioned on the complete antigen rather than a declared epitope. This observation supports the complex-prediction claim that pose generation can proceed without a fixed epitope registration, deriving structural and specificity signal directly from antigen-antibody graph relations. The scope is limited to CDR-H1/H2/H3 design in the heavy-chain variable domain and does not extend to multimeric, small-molecule, or membrane-embedded antigen contexts.

### v13-int — residpo (Engine/05 Maturation and Modification.md #8)

Improving Protein Sequence Design through Designability Preference Optimization. This observation is drawn from literature/residpo_2506.00297.md. The source reports that residue-decoupled DPO fine-tuning of LigandMPNN (ResiDPO/EnhancedMPNN), using AlphaFold pLDDT as a per-residue reward, raises in silico enzyme design success rate from 6.56% to 17.57% and approximately doubles binder design success rate, supporting the general claim that preference-optimization-based fine-tuning can improve structural designability beyond sequence-recovery training objectives. The scope is limited to in silico pLDDT-based designability metrics on the enzyme and binder benchmarks reported by the authors; no wet-lab validation is reported in this excerpt.

### v13-int — surfdiff (Engine/07 Cross-Reactivity Coverage-Gap Instrument.md #5)

SurfDiff: a structure- and sequence-informed framework for protein surface comparison. The full text is stored at literature/surfdiff.md. The observation supports the claim that binder-agnostic, target-only structural and physicochemical scoring predicts cross-reactivity and selectivity gaps across viral variants, cytokine isoforms, GPCR subtypes, and species, as evidenced by a Pearson R = 0.96 correlation with COVOX-40 epitope IC50 fold-changes across SARS-CoV-2 variants. Its scope is limited to scoring derived from target structures alone; it does not model binder-specific pose or pair-binding probability and therefore cannot substitute for the pair-specific oracle used in panel-risk computation.

### v13-int — ophiuchus-ab (Engine/01 Generative Substrate.md #10)

Ophiuchus-Ab: a diffusion-based generative foundation model for paired antibody heavy/light chains. This observation is sourced from literature/ophiuchus-ab.md. The paper reports pre-training on around 2.5 million paired antibody sequences from the Observed Antibody Space database using a diffusion language modeling framework built on ESM-2 650M with inter-chain cross-attention, supporting the use of diffusion-based generation over paired-chain sequence representations as a generative substrate. The scope is limited to sequence-level generation and property prediction; the paper does not report all-atom coordinate generation or structural decoding of the kind used in Omniverso's residue latent and Cα trace representation.

### v13-int — evostruct (Engine/05 Maturation and Modification.md #9)

EvoStruct: Bridging Evolutionary and Structural Priors for Antibody CDR Design via Protein Language Model Adaptation. Local source: literature/evostruct_2605.21485.md. The observation supports the claim that CDR-H3 decoding heads trained purely on structural graph data collapse to an effective vocabulary (Veff 3.0-5.5) far below the native Veff of approximately 15.5, and that cross-attention adaptation of a frozen protein language model with GNN structural context recovers sequence diversity and lowers perplexity relative to GNN-only baselines. Its scope is limited to CDR-H3 loop sequence design conditioned on antigen structure via greedy decoding on the Chimera-Bench benchmark, and it does not address full-complex conformational sampling or affinity maturation beyond sequence recovery metrics.

### v13-int — aiki-genano (Engine/05 Maturation and Modification.md #10)

Aiki-GeNano: a three-stage language-model alignment pipeline for epitope-conditioned nanobody generation with integrated developability optimization. Source: literature/aiki-genano.md. The paper reports that Group Reward-Decoupled Policy Optimization, applied after supervised fine-tuning and DPO on 1.35 million nanobody-epitope pairs across 65 targets, raises predicted mean melting temperature by 6.6 °C and halves isomerization-motif severity relative to the supervised baseline, supporting the claim that developability optimization can be integrated directly into generative training rather than imposed as a post-hoc filter. The scope is limited to sequence-based predicted developability metrics (thermal stability, chemical liability motifs, solubility, humanness) for VHH nanobodies and does not establish wet-lab-measured stability, immunogenicity, or binding-affinity outcomes.

### v13-int — mp2d (Engine/03 A-Priori Property Steering.md #6)

Multi-Property Protein Diffusion: A Unified Framework for Multi-Objective Protein Sequence Optimization. The full text is retained at literature/mp2d_2605.05829.md. The paper supports the claim that multi-objective sequence steering can be performed at inference time via Pareto-guided, MCTS-based search over a fixed conditional masked diffusion model, without retraining, using a dynamic Pareto frontier constraint to bound candidate growth. The scope is limited to antimicrobial peptide and protein binder design tasks with four to five conflicting properties and does not address continuous, gradient-based master-clock steering of geometry-model or structure-prediction endpoints as used in Omniverso's guidance field.

### v13-int — clin-jepa (Engine/04 Interface-JEPA Predictive Layer.md #4)

Clin-JEPA: A Multi-Phase Co-Training Framework for Joint-Embedding Predictive Pretraining on EHR Patient Trajectories. The full-text extraction at literature/clin-jepa_2605.10840.md reports that a five-phase co-training curriculum jointly stabilizing an LLM-based encoder and a 92M-parameter latent predictor reduces 48-hour latent rollout drift to -15.7% versus +3% to +4951% for ablated or frozen-encoder baselines, and increases the deteriorating-versus-stable cohort displacement ratio to 4.83x versus ≤2.62x for baseline encoders. This observation supports claims that joint encoder-predictor training under a JEPA objective with an EMA target improves autoregressive rollout stability and latent discriminability, but the evidence is scoped to single-center MIMIC-IV ICU trajectories over 72-hour windows and does not establish cross-institution or non-ICU generalization.

### v13-int — llm-jepa (Engine/10 Research programme and model alternatives.md #5)

LLM-JEPA: Large Language Models Meet Joint Embedding Predictive Architectures. This observation is drawn from literature/llm-jepa_2509.14252.md. It supports the claim that a joint-embedding predictive loss can improve language-model finetuning and pretraining accuracy only when added to, not substituted for, the standard next-token generative loss, since the paper's own gamma=0 ablation shows a pure-JEPA objective collapsing to 0.00% accuracy with empty outputs. Its scope is bounded to text/code-paired token-sequence LLM training on the reported model families and datasets, and it does not establish results for continuous residue-latent or structural generative substrates.

### v13-int — mber (Engine/10 Research programme and model alternatives.md #6)

mBER: an open-source antibody-format binder design system. The full text is retained at literature/mber.md. The observation supports the claim that discrete, format-constrained sequence optimization through a frozen structure-prediction backbone (AlphaFold-Multimer conditioned on ESM2 sequence priors and NanoBodyBuilder2 templates) can achieve experimentally validated VHH binder design at double-digit percentage hit rates against specific epitopes, reporting 1,153,241 designed binders against 436 targets and significantly elevated on-design hit rates for 65/145 (45%) screened targets. Its scope is limited to VHH single-domain format, phage-display-measured hit rates, and AlphaFold-Multimer-based confidence filtering (ipTM); it makes no claim about paired-Fv, continuous residue-latent, or contact-first design arms.

### v13-int — boger-functional-protein-mining (Engine/07 Cross-Reactivity Coverage-Gap Instrument.md #6)

Functional Protein Mining with Conformal Guarantees. The source is filed locally at literature/boger-functional-protein-mining.md. The paper supports the claim that raw similarity scores from a protein search or retrieval model can be converted into calibrated, risk-controlled confidence sets via conformal risk control, isotonic regression, and Venn-Abers predictors, reporting FDR control at α = 0.1 yielding hits for 39.6% of un-annotated JCVI Syn3.0 genes and retrieval of roughly 25% of true positives. Its scope is limited to sequence/structure-embedding retrieval and enzyme-function annotation benchmarks; it does not address panel-relative cross-reactivity, pair-specific binding oracles, or polyspecificity reagent assays.

### v13-int — rosettafold-all-atom-rfdiffusionaa (Engine/06 Complex Prediction.md #6)

Generalized Biomolecular Modeling and Design with RoseTTAFold All-Atom. Reported in literature/rosettafold-all-atom-rfdiffusionaa.md, this source describes RFAA, a three-track network predicting protein-small-molecule, protein-nucleic-acid, and covalently modified biomolecular assemblies, registering 43% high-confidence CAMEO predictions (PAE Interaction < 10) with 77% of those below 2Å ligand RMSD. The observation supports claims that all-atom complex prediction extends to non-protein-protein interfaces including small molecules, metals, and covalent modifications. Its scope is limited to structure-prediction and de novo pocket-design benchmarks reported for CAMEO and PDB test sets; it contains no antibody-antigen pose or epitope-registration validation.

### v13-int — conformab (Engine/05 Maturation and Modification.md #11)

ConformAb: a guided discrete diffusion model for designing antibody sequences that conform to CDR canonical conformations (Stanton et al., bioRxiv 2025.11.12.688095). Sourced from literature/conformab.md. The paper supports the observation that CDR-conformation-preserving sequence diffusion, guided by canonical-class classifiers, achieves wet-lab binding rates of 15-60% and 3-5x affinity gains over seed across three antigen targets using fewer than 100 designs per target, without target-specific training data. Its scope is limited to one-shot lead optimization of existing binder seeds with defined CDR canonical clusters; it does not address de novo generation against a novel target or complex structure prediction accuracy.

### v13-int — protlid2 (Engine/06 Complex Prediction.md #7)

ProtLiD2: A Protein Ligand-conditioned Discrete Diffusion model for protein sequence-structure co-design. The full-text source is registered at literature/protlid2_2605.27413.md. The paper reports pocket co-design accuracy gains, reducing active-site BB-RMSD from 3.46/3.40 Å (FAIR/PocketGen) to 1.97 Å and raising ligand-aware combined pass rates from 14.86% to 59.73% (and from 6.08% to 23.49% under stricter thresholds), supporting claims about ligand-conditioned pocket and complex pose accuracy metrics. The observation is scoped to the ligand-conditioned sequence-structure co-design benchmarks reported in the source and does not establish antibody-antigen pose prediction performance, which lies outside the paper's evaluated setting.

### v13-int — doobs-lagrangian (Engine/00 Mathematical Foundations.md #13)

Doob's Lagrangian: A Sample-Efficient Variational Approach to Transition Path Sampling. This observation is sourced from literature/doobs-lagrangian_2410.07974.md. The paper supports the claim that Doob's h-transform admits a variational, simulation-free reformulation in which boundary conditions are enforced by the model parameterization rather than recovered through trajectory simulation or importance sampling. Its scope is limited to Brownian-motion reference dynamics with known drift and single-endpoint conditioning, and it does not itself establish results for the masked, partially latent molecular state space treated elsewhere in Omniverso.

### v13-int — tfg-flow (Engine/01 Generative Substrate.md #11)

TFG-Flow: Training-free Guidance in Multimodal Generative Flow. This observation is sourced from literature/tfg-flow_2501.14216.md. The paper reports that combining gradient-based SO(3)-equivariant continuous guidance with Monte-Carlo importance-sampling discrete guidance yields a +20.3% average relative improvement over the best baseline on quantum-property-targeted molecule generation and a similarity improvement of more than 20% over unconditional generation on structure-targeted generation. Its scope is limited to small-molecule multimodal flow models built on a Multiflow/EGNN backbone evaluated on quantum-property and structural-similarity benchmarks, and it does not establish results for antibody-scale residue-latent transport or decoder-qualified all-atom coordinate flows as used in Omniverso.

### v13-int — proteinguide (Engine/05 Maturation and Modification.md #12)

ProteinGuide: guide your favorite protein sequence generative model. This observation is drawn from literature/proteinguide_2505.04823.md. The paper supports the claim that a classifier trained on experimental assay data (TadA base-editor activity, two libraries of 2,000 variants each) can guide a pretrained generative model toward a second round of higher-activity designs without retraining, evidenced by the shift in mean log enrichment from -0.28±0.01 (round 1) to 0.66±0.02 (round 2). The scope is limited to predictor-guided discrete diffusion/flow sampling over masked language and order-agnostic autoregressive models; it does not establish generalization to continuous-state generative substrates or to properties lacking a trained predictive model.

