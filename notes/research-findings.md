# Research findings, 5 to 6 October 2026

What the readers, the consultants (Sol = gpt-5.6-sol, Astra = gpt-6-astra) and the research workers found. Counts carry their check date. "Assumed" means a planning guess, not a measurement. "Unverified" means no primary text could be read. Links are the sources the workers used.

## 1. The documentation as it stands

`documentation/` is a detailed specification. Nothing in it is built or tested. Its own README calls it "a research specification, not a benchmark". 112 Markdown files outside `literature/`, about 1.76 MB.

**Where the science is.** Engine (the model, the maths, the modules), Data curation, Data pre- and postprocessing, Biological analysis, Benchmarking (acceptance gates), parts of Architecture, Workflow and Technical stack.

**Where the product is.** SaaS (7 files), TUI (7), Error management (8), Formatting (6), Guidelines (7), Workflow/08 (agent orchestration), Technical stack/03 (writing guard). The author has decided that SaaS and the terminal UI are part of the paper's subject, with the TUI first. The rest of the process material (agent rules, formatting, notification bus) stays out of the paper.

**The model as specified.**
- Partially latent conditional flow matching, La-Proteina style. State per moved residue: C-alpha position plus an 8-number latent. Anchored design dimension 11 n_e, unanchored 11 n_e - 3 (n_e = 130 gives 1,430 and 1,427).
- Frozen encoder-decoder trained first. Decoder maps latents to 20 sequence logits, 36 x 3 coordinate means and an Atom37 mask.
- Denoiser about 160 M parameters (167 M with triangular pair updates). The encoder and decoder add about 130 M, so the whole bundle is about 290 M. The La-Proteina model card gives about 420 M for its bundle. The author's "about 360 M" most likely means a whole bundle.
- Sampling modes: plain ODE, guided ODE (metric G = J^T W J + tau I, trust region, MGDA for several goals), stochastic SDE with twisted SMC, maturation by partial noise at depth u*, a sequence Markov chain, density evaluation. Only the plain ODE is marked active in the docs. The author decided to demote, not remove, the other modes.
- Conditioning: epitope tokens, antigen coordinates, chain ids, framework, contact plan (from the Interface-JEPA head), glycan features. There is no whole-antigen embedding, no per-residue chemistry input, no paratope-shape input and no self-proteome input. The self-proteome appears only as a cross-reactivity panel used after generation (Engine/07).
- Formats: VHH de novo and Fv editing admissible after gates. `FV_DE_NOVO` unavailable. F-PAIR `source_unavailable`. No scFv profile. Agonists not mentioned.
- Evaluation: 53 pre-registered pass/fail gates (Benchmarking/03). No product success target, no named competitor tool. 12 gates have symbolic thresholds and 7 have no sample size.

**Contradictions and gaps that change code** (each to be fixed per component with the author's approval):
1. Training-time sampling: Architecture/01 section 3 says the two flow times are sampled independently over the square. Engine/01 section 3 trains through one master clock.
2. Guidance estimator: Engine/00 Overview section 6.5 uses clean-endpoint utilities. Mathematical Foundations section 8.1 uses a head trained on noisy states. The clean-endpoint estimator is not given.
3. Mathematical Foundations section 9 says the log of the SMC estimate is biased low. Section 17.1 calls it an unbiased estimate of log Z_M.
4. `thm:zero-variance` (monograph, formal/17-uot-smc.tex around line 409) is false as stated. Also: 3.16e-3 versus 3.18e-3 at MF line 466, and H5 big-O versus little-o.
5. Interface-JEPA: "four typed heads" in the intro, "the eight heads" in section 7a.4.
6. Engine/07 section 4: the two-threshold rule is not a scalar nested family, so its guarantee fails as registered. It cannot advertise risk control and report conditional FDR together.
7. Unset: loss weights (lambda_s, lambda_y, beta), denoiser width and depth, ell_0, mu_z, sigma_z, schedules t_x and t_z, ODE solver and step count, EMA schedule, tau_ridge, trust radius, many thresholds.
8. The decoder: training data, latent regulariser, and whether general-protein weights are reused are not stated.
9. Data: every dataset licence "blocked", no realised counts, no split fractions, no validation set. T* is "on or after" in one place and "strictly after" in another. The union of four single-linkage graphs may collapse into one component (untested).
10. Platform assumptions: Slurm clusters, Apptainer, 2 to 4 A100-40GB, offline Cluster B. Nothing about Google Cloud, a budget, or GPU-hours per campaign.
11. Inconsistent state vocabularies (ten, nine, nine, seven, six status lists), "nine phases" listing ten, v11 and v12 labels, a threshold named in one file and unset in another.
12. References: six unresolved in CITATIONS files, wrong citation numbers in Engine/00 Overview (sections 5.5, 6.5, 7.3, 11.3, 13.4), authors that differ between CITATIONS.json and the Markdown files.
13. `omniverso-pkg/` exists (stdlib Python, real PDB fetch, split certificate, toy trainer; the torch backend is a stub), although the docs say no code exists.
14. Two documentation files carry uncommitted "dissertation" paragraphs from the monograph run (Workflow/08 section 2.3, Guidelines/05 section 1). They contradict the reframe.
15. Prose: internal labels ("falsifier", "chair's earlier form", "v13 integration"), 60-word sentences, headings glued to sentences in Mathematical Foundations section 1.2, one 300-word paragraph in section 9.

**Paper roles (screening result).** Introduction: Biological analysis/00, Engine/10 comparators, Engine/00 Overview section 1. Methods: Engine (MF sections 1-5, 7-10, 13-16; Overview sections 3-7, 12-14; chapters 01-09), Data registry sections 4, 5, 8, the preprocessing and postprocessing contracts, File system/01, Workflow/01-02, TUI/03. Results-to-be: the gates in Benchmarking and each Engine chapter. Supplement: proofs, derivations, hardware qualification, schemas, registry.

**Missing for a paper.** A problem statement and gap, related work on antibody generators, a dataset table with realised counts, a split specification, a training recipe, a compute and cost table, results, baselines, a success target, example output with its trace.

## 2. Compute and budget

**Resources.** Laptop: RTX 4060 Laptop 8 GB, 16 cores, 167 GB free. Institution: GPU node with 2 x A100-40GB (Xeon Gold 6248, 128 GB RAM, no SSD per the author) available until the project ends; CPU node (author's own) Xeon Platinum 8368, 512 GB RAM, about 2.5 TB free SSD, no GPU. Google Cloud: $300 credit, upgrade to paid reportedly done, GPU quota unknown. Google Drive: several 5 TB plans (archive only).

**Google Cloud rules.** A free-trial account cannot attach GPUs or raise quota until upgraded to paid; the credit stays; the upgrade cannot be undone; credit expires 90 days after sign-up ([docs](https://docs.cloud.google.com/free/docs/free-cloud-features)). One trial per person: do not plan on stacking credits. Research credits: up to $1,000 a year for PhD students, $5,000 for faculty and postdocs, decision in 6 to 8 weeks ([programme](https://cloud.google.com/edu/researchers)). Assumed spot prices from search results: L4 about $0.22 to 0.70 per hour, A100-40GB about $1.15 to 1.60, H100 about $2.25 and up. Check the live price page.

**What the documents imply.** The judge cascade (15 seeds, MD, MM-GBSA, Flex-ddG) is about 980 GPU-hours plus 980 CPU-hours per 1,500 survivors, about $3,600 at A100 on-demand (assumed), about 12 times $300. Inference precedent from Proteina-Complexa: about 400 GPU-hours for 20 targets.

**From-scratch training on 2 x A100-40GB (Sol and Astra, low confidence, 45%).** Throughput guesses differ by 3 to 5 times, so measure first (300 to 500 optimiser steps at crop lengths 300, 450, 600, with and without triangle updates).
- Sol, 160 M denoiser without triangles, mixed lengths: 35 to 55 complexes/s, 36 to 57 M samples in 14 days, 77 to 121 M in 30 days. 360 M: 16 to 30/s. With global triangles: 3 to 8/s.
- Astra, 160 M without triangles: 10 to 40/s at 300 residues, 3 to 12/s at 600. 360 M: 5 to 20 and 1.5 to 6.
- Proteina-Complexa's own geometry is about 374 M denoiser sample exposures plus a 120 M VAE. A 30-day 160 M run reaches about 20 to 30% of that, a 360 M run about 10 to 18%.
- Both advise: scaling study at 50 M, 100 M and 160 M at fixed data and GPU-hours; promote about 100 M unless 160 M shows a clear slope on antigen-family-disjoint validation; defer a 360 M denoiser. Expect 6 to 12 weeks compute-only for the full 160 M bundle after profiling.
- Sol's staged plan: encoder-decoder (100 to 200 k steps), general flow on monomers, generic complexes (Teddymer-style plus PDB multimers), antibody specialisation (2 to 5 k independent Fv-antigen clusters, 0.5 to 1.5 k VHH-antigen clusters, 10 to 50 k filtered pseudo-complexes).
- Teacher distillation (guess): 100 k antibody monomer predictions 140 to 640 A100-hours; 100 k antibody-antigen poses 200 to 1,700 A100-hours per seed. $300 suits a 2 to 20 k calibration tranche only. Disclose teacher-derived supervision and run a no-teacher ablation.
- Likely failures and cheap tests: memory and speed (timing at both crop limits), VAE losing CDR-H3 or VH/VL geometry (overfit 1 k structures first), model ignoring the antigen (same-noise antigen swaps), leakage (nearest-neighbour audit), teacher and evaluator sharing errors (second co-folder), bigger models undertrained (fixed-GPU-hour 50/100/160 M pilot).

**Evaluation cost (Sol).** Boltz-2 about 0.02 to 0.06 L4-hours per complex warm (1 to 4 minutes), Chai-1 about 0.04 to 0.15 (low confidence; 24 GB is marginal for long antigens). Smallest evaluation a referee would accept: 20 held-out antigen clusters x 4 methods x 100 designs; co-fold 4 top and 4 random per method-target pair; Boltz-2 on all, Chai-1 on finalists; one seed broadly, three for each best design; native complex plus two mismatched decoys per target for calibration; analyse at the target-cluster level; about 50 to 200 L4-hours. MD, MM-GBSA and Flex-ddG only as 8 to 12 exploratory case studies.

## 3. Novelty map (search cut-off 6 October 2026)

As a method, almost no single piece is new. As one system measured against Proteina-Complexa and others, parts can stand. Every competitor on the whole-system claim is wet-lab validated; Omniverso's claim must rest on measured computational wins. Corrections: Origin-1 is Absci's (AbsciDiff, IgDesign2, AbsciBind). Latent Labs makes Latent-X and Latent-X2.

| Piece | Closest prior art | Verdict |
|---|---|---|
| Free-framework epitope-conditioned generation (framework, CDRs, placement) | [IgGM](https://proceedings.iclr.cc/paper_files/paper/2025/hash/fa5b423e24b442180bcd4e13ae75a27f-Abstract-Conference.html), [TFDesign-sdAb](https://doi.org/10.1038/s41421-025-00843-8), JAM-2 (partly), [AgForce](https://arxiv.org/abs/2605.21610) (CDR only), IgDiff, IgFlow, MAGE (sequence only) | Partly new; the strongest. RFantibody, Germinal, Latent-X2, BoltzGen, mBER fix the framework. Chai-2 uses chosen frameworks (architecture undisclosed). |
| Partially latent flow for antibodies | [La-Proteina](https://arxiv.org/abs/2507.09466), [Proteina-Complexa](https://arxiv.org/abs/2603.27950) (antibodies only as future work), [UniMoMo](https://arxiv.org/abs/2503.19300), FlowDesign, AbFlow, dyAb, TiDE-Ab | Partly; an application port |
| Editing by partial noise with a calibrated mutation budget | SDEdit, RFdiffusion partial diffusion, DiffAb, IgGM, PPIFlow, LaMBO-2, CoSiNE | Method not new; budget controller partly |
| Interface-JEPA critic heads | I-JEPA, ProteinJEPA, ProtJEPA, Kukulu (JEPA plus diffusion for CDR loops) | Partly; upside bet |
| Unbalanced optimal transport contact plan | LieOTDock, EquiBind, OTalign, ConTact (contact-first, no OT) | Defensible, narrow |
| Multi-seed co-fold judge with clustering and reranker | AFsample, MassiveFold, Hitawala and Gray 2025, ABAG-Rank, ClusPro | Not new |
| Self-proteome panel with coverage report | Odin-Multi 2026, SOAPIA 2025, Liu et al. Science 2025, BindCraft2 (detarget), BoltzGen | Panel protocol partly new; steering loss not |
| Metric-scaled guidance with MGDA | PROUD (MGDA in diffusion, tested on antibody sequences), MOG-DFM, Diffeomorphic Optimization 2026, OC-Flow, VLGPO, Proteina-Complexa search | Partly; weakest |
| Exact-size portfolio, typed refusal, risk bounds | Conformal selection (Jin and Candes), CRC, Learn-then-Test, BoltzGen quality-diversity, ProtLib-Designer, MIRADOR | Partly; the statistics are prior art. The composed scan realises 0.109 to 0.283 against alpha 0.10 |
| Evidence trace per design | PROV-O, Workflow Run RO-Crate, model cards, Proteinbase | Partly; engineering |
| Liability, MHC-II, glycan channels | TAP, BioPhi, AbNatiV, Latent-X2 | Not new (antigen-glycan occlusion gate possibly partly) |
| IMGT contract and VHH rules | ANARCI, RFantibody, Germinal | Not new |
| Whole combination | Origin-1 (Absci 2026), Chai-2, Latent-X2, JAM-2, IASO | Partly, as system and benchmark claim |

**Already published ideas that overlap the docs.** AgForce used framework dropout at p = 0.3. DiffAb, PPIFlow and IgGM use partial noising. ABAG-Rank does learned reranking. UniMoMo uses an 8-number latent plus coordinates. Kukulu does JEPA on antibody-antigen complexes. ConTact does contact-first CDR design. PROUD does MGDA guidance on antibody sequences. Odin-Multi, SOAPIA, BindCraft2 and Liu et al. cover the negative-design steering loss. BoltzGen and ProtLib-Designer cover exact-size and diverse selection. To resolve before submission: the JAM-2 framework-residue claim, how AbFlow uses optimal transport, the Chai-2 architecture.

**Headline chosen by the author (6 October):** (1) six-input, free-framework, epitope-conditioned generation for VHH and Fv; (2) panel-aware self-proteome selection. Known ideas stay, with credit, as ablation arms; new inventions or improvements are wanted too. Not yet searched: the six-input conditioning itself (antigen chemistry, whole-antigen summary, surroundings, user-set paratope shape, self-proteome as input), plus Proteina-Complexa's full conditioning list.

**Evidence that would turn each claim into a result.** Free versus fixed framework at matched compute with the same generator, on-epitope rate with independent co-folders, epitopes the fixed arm cannot reach, antigen-swap test. Panel: calibrate a pair oracle on held-out experimental all-against-all data split by antigen family (candidates: mBER, over 10^8 interactions over 145 targets; SEPIA, 26 M on/off-target measurements; access unconfirmed); report required coverage at matched forbidden-hit rate with a family-clustered bound. Sol's caution: calling the panel "control" overclaims; "predicted off-target risk screen" is the honest name until shown.

## 4. Dataset atlas (checked 5 to 6 October 2026)

The structure atlas (PDB, SAbDab, SAbDab-nano, SNAC-DB, AbDb, PLAbDab, AACDB, PINDER, AFDB, Teddymer and the training sets of La-Proteina, Proteina-Complexa, RFantibody, BoltzGen, Germinal) did **not finish**. Its worker was stopped when the session ended. Rerun it first. Only what the other two atlases reported about structures is below.

### 4.1 Sequences and proteomes

| Item | Contents | Licence | Verdict |
|---|---|---|---|
| OAS unpaired | 2,428,152,691 sequences, 91 studies; 1.115 TB (registry reserved 350 GB); Briney 2019 plus Soto 2019 are 72%; camel 1.61 M | CC BY 4.0 | Use with conditions: donor-capped, 95%-clustered subsample, prior and auxiliary loss only |
| OAS paired | 3,087,576 pairs, 21 studies, 3.54 GB; Jaffe 2022 is 45% | CC BY 4.0 | Use with conditions; hold out whole donors; CDR-H3 80% check against SAbDab and CoV-AbDab |
| ABodyBuilder2 OAS models | about 1.5 M paired Fv models, 91.8 GB (Zenodo 10280181) | CC BY 4.0; code BSD-3 | Use (teacher errors apply) |
| IgFold OAS models | 104,994 clusters plus 1,340,180 human | JHU academic licence; data licence unstated | Quarantine |
| SAbDab2 (2026-09-30) | 22,548 structures, 11,667 PDB ids, 6,927 antibodies, 20,111 with antigen; ML set v0.2.0 15,810 structures, 5,424 antibodies | CC BY 4.0 | Use |
| CoV-AbDab (2024-02-08) | 12,916 entries | CC BY 4.0 | Use (leakage check) |
| Thera-SAbDab (2025-03-18) | 1,133 entries | none stated | Contamination reference |
| PLAbDab (2024-08-28) | 176,894 rows, 78,868 unique pairs, 76.6% organism unknown, 12,778 PDB-derived | none found (code BSD-3) | Reference only until OPIG gives written terms |
| PLAbDab-nano | 4,913 sequences (4,457 VHH) | none found | Same |
| INDI2 (2026) | about 30 M NGS VHH, 67,479 patent, 2,768 Nb-antigen complexes | non-commercial organisations only | Eval-only (or NC weights) |
| INDI1 | 11,228,600 NGS VHH | licence unverified | Use with conditions after a licence check |
| PairedAbNGS | 7,200,634 sequences (4,280,331 unique) | non-commercial organisations only | Eval-only |
| iReceptor | 5.9 B annotated sequences, login | commercial users pay since 2026-08-31 | Skip for open weights |
| NanoLAS, cAb-Rep | derivative, no licence | none | Skip |
| IMGT/GENE-DB v3.1.43 | 12,912 genes, 18,271 alleles | CC BY 4.0 (tools separate) | Use |
| Language-model corpora | IgBert 2.04 B + 1.99 M paired (Zenodo 10876909, CC BY 4.0), p-IgGen 1,800,545 paired (Zenodo 13880874), AbNatiV2 20.2 M VHH | IgBert, p-IgGen: use; AbNatiV2: NC-SA | IgBert, p-IgGen frozen priors; AbNatiV2 eval-only |
| UniProt 2026_03 | Swiss-Prot 575,748; TrEMBL 149,430,635; UniRef100/90/50 221 M / 121 M / 38.8 M | CC BY 4.0 | Use |
| Reference proteomes | human 147,520 proteins / 20,652 genes / 20,416 reviewed; cyno 23,292 genes; mouse 21,860; rat 21,471; rhesus, rabbit, pig, marmoset | CC BY 4.0 | Use |
| HPA v25.1 | 20,162 genes | CC BY 4.0 | Use |
| AlphaFold DB v6 (2025-09-15) | 241,070,489 structures; human 23,586 (5.18 GB), mouse 21,452, rat 22,152; no macaque, rabbit, pig or dog archives | CC BY 4.0 | Use |
| SURFY / CSPA / OpenCell | 2,886 / 1,492 human / 1,310 | SURFY CC BY-NC-ND 4.0; CSPA none stated; OpenCell images CC BY-SA | SURFY eval-only (re-derive from UniProt); CSPA with conditions; OpenCell skip |
| MSA databases | ColabFold uniref30_2302 about 103 GB, envdb_202108 about 118 GB; BFD about 292 GB; MGnify 2026_07 over 5.7 B | CC BY 4.0 (ColabFold, BFD); CC0 (MGnify) | Use; pin archive hashes |
| Glycosylation | GlyConnect 2.6.0; GlyGen 2.11.1 (human glyco-site rows 27,052); my count 59,520 N-X-S/T sequons in 15,384 of 20,427 sequences | GlyConnect CC BY 4.0; GlyGen CC BY 4.0 except UniCarbKB CC BY-NC-ND 3.0 and OMA CC BY-SA 2.5 | Use with conditions (filter by source) |
| IEDB (2026-09-28) | B-cell assays 1,692,919; T-cell 578,203; MHC ligand 6,258,853; 5,888 BCR groups, 3,639 with PDB ids | CC BY 4.0 | Use (epitope annotation, benchmark) |
| HGNC / Ensembl | gene groups; Compara paralogs | CC0 / unrestricted | Use for paralog neighbours |

**OAS without structures.** About half the paired set already has structures (ABodyBuilder2). Folding a 100 k Fv sample (about 10 k cluster-weighted, 70 k balanced by sqrt of study size with Jaffe capped at 10%, 20 k diversity tails) costs about 250 to 1,600 GPU-hours (unmeasured; pilot 1,000 Fv first; ceiling near 3,000). Without folding: a frozen paired-Fv language model (IgBert) as encoder or likelihood score, a small-weight product-of-experts term, a germline/pairing/CDR-length prior. Failure modes: donor and clone bias read as biology, sequence loss swamping geometry.

**Proposed self-proteome panel.** Human 20,652 genes (about 11.4 M residues); surface priority subset about 5.9 k (GO plasma membrane 5,869, TM 5,241); orthologs cyno, mouse, rat (about 66.6 k gene representatives); paralog neighbours from Ensembl Compara plus HGNC groups, then MMseqs2 (E at most 1e-5, at least 30% identity over at least 70% of the domain; high risk 50%/80%), same Pfam family, Foldseek TM at least 0.5 (high risk 0.65 plus an exposed patch). Record N_paralog with a digest-bound query. Storage: FASTA under 100 MB; AFDB tars human 5.18, mouse 3.78, rat 3.78 GB.

### 4.2 Labels, properties, benchmarks

| Item | Counts | Licence | Verdict |
|---|---|---|---|
| SKEMPI 2.0 (2018-06-06) | 7,085 rows, 345 PDBs; antibody-antigen 1,211 rows, 55 PDBs | CC BY 4.0 | Use (ddG head, calibration) |
| AB-Bind | 1,101 mutants, 32 complexes | none stated | Eval-only |
| AbBiBench | 184,500 rows (paper), 14 sets, 9 antigens; 71% CR9114 | CC BY 4.0 | Eval-only |
| SAAINT-DB v20260827 | 11,695 PDBs; 1,331 with affinity; 2,589 numeric KD rows | MIT repo; Zenodo CC BY 4.0 | Use |
| PDBbind v2025 | 35,924 entries | paid; bars redistribution | Skip |
| PPB-Affinity | 12,062 rows; antibody-antigen 1,407 | CC BY 4.0 but 3,600 rows from PDBbind | Use with conditions |
| Phillips 2021 CR9114/CR6261 | CR9114 65,091 variants; CR6261 1,812 | CC BY; repo MIT | Use |
| Engelhart 2022 AlphaSeq | 71,384 scFv, log10 nM | CC BY 4.0 | Use |
| Makowski 2022; Shanehsazzadeh 2023 | 4,000 labelled sequences; SPR KD of trastuzumab designs | CC BY 4.0; BSD | Use with conditions |
| Mason 2021, Koenig 2017, Warszawski 2019, Adams 2016, Greaney/Starr escape maps | enrichment or binary labels | mixed, some none | Eval-only (Adams skip) |
| Absolut! | 159 antigens, 6.9 M CDR-H3, 1.1 B structures, 72.3 GB | data CC BY-NC 4.0; software restrictive | Eval-only |
| ANDD (2026) | 48,683 sequences, 9,557 affinities (2,271 predicted) | CC BY 4.0 | Use with conditions (flag predicted rows) |
| Graphinity ddG | 942,723 FoldX plus 20,829 Flex labels | CC BY 4.0 | Use with conditions (computed, not measured) |
| AbAgym, ASD v2.0, AbRank | 323,752; 1,177,819; 381,713 | non-commercial | Eval-only |
| TAP / Jain 2017 | 137 mAbs, 12 assays; TAP bands revised 2025-02-24 | none stated | Re-implement metrics; Jain eval-only |
| GDPa1 (Ginkgo, v1.2) | 246 IgGs, 10 assays (GDPa3 80, GDPa5 160 VHH-Fc) | custom licence, gated | Use with conditions (GDPa2.1-5 unverified) |
| Harvey 2022 PSR | 65,147 low, 69,155 high first-round VHH | CC BY 4.0; repo MIT | Use with conditions |
| Boughter 2020 | 1,053 Fv (529 polyreactive) | CC BY; repo MIT | Use with conditions |
| NanoMelt | 640 VHH Tm | CC BY-NC-SA 4.0 | Eval-only |
| NbThermo / TEMPRO | 564 / 567 | papers CC BY; repos none | NbThermo data only |
| Tsuboyama 2023 | about 776,000 stabilities | CC BY 4.0 | Use with conditions (generic prior) |
| IEDB MHC-II (2026-09-28) | class II rows 1,975,591 | CC BY 4.0 | Use (retrain own head) |
| NetMHCIIpan 4.3k | over 650,000 points | internal research only | Eval-only; ask DTU |
| HLA Ligand Atlas | 142,625 class II peptides | CC BY 4.0 | Use |
| OASis DB | 139,000,294 9-mers, 231 subjects | CC BY 4.0; code MIT | Use (human-only; penalises VHH) |
| Sapiens, AbLang2 | | MIT; BSD-3 | Use |
| AbNatiV / AbNatiV2 | v2: 20.2 M VHH | CC BY-NC-SA 4.0 | Eval-only |

**Training signal (proposed):** SKEMPI, SAAINT-DB, PPB-Affinity without PDBbind rows, Phillips, Engelhart, Makowski, Harvey, Boughter, IEDB, HLA Ligand Atlas, OASis, Sapiens, AbLang2, OAS. Conditional: GDPa1, CoV-AbDab, ANDD, Graphinity, Tsuboyama, NbThermo. Calibration only: Jain, TAP, ADA tables, AbBiBench panels. Evaluate only: AB-Bind, Mason, Koenig, Warszawski, escape maps, AbAgym, Chimera-Bench, FoldBench, Hitawala-Gray, Smorodina, NanoMelt, AbNatiV, NetMHCIIpan. Excluded: SNAC-DB (reserves AI training), PDBbind.

**Competitor benchmark targets and cut-offs.** Chai-2: 52 targets (cutoff 2021-09-30; short names only). RFantibody: HIV Env 2NY7, RBD 6M0J, RSV-F 7LVW/7LUC, HA 5VLI, TcdB 6C0B/7ML7, IL-7Ra 3DI3 (SAbDab to 2023-01-13; high leakage). Germinal: PD-L1, IL3, IL20, BHRF1. BoltzGen: 3QKG, 1G13, 1JQD, 2PNY, 7AAH, 3APU, 2A1X, 3CH4, 1NB0 plus PD-L1, TNF, IL-7Ra, PDGFRb, InsulinR (release to 2023-06-01). Proteina-Complexa: 19 protein targets, no antibody task; training list max deposit 2024-08-02, so a test cut-off of 2024-08-22 or later is needed (the registry's T* = 2024-06-01 does not clear it). mBER: 145 screened of 436 targets, list unpublished. Adaptyv EGFR and Nipah competitions (ODbL, share-alike). The Anthropic x Adaptyv design competition runs 28 September to 31 October 2026 with free testing; targets are set by the organisers and entries are capped (check the rules).

### 4.3 Proposed benchmark panel: 25 antigens

Chosen as: antibody or nanobody with a soluble protein antigen, resolution at most 3.5 A, deposited 2025-01-07 to 2026-07-17 (after every competitor cut-off above and Proteina-Complexa's last training entry), no earlier antibody complex on the same UniProt, no 40%-identical chain in a pre-cutoff Ig entry. Cx counts Proteina-Complexa training-list entries at 40%/70% identity. Grade A: none at 40%.

| Antigen | PDB (deposit) | Ref | Res | aa | Cx | Grade |
|---|---|---|---|---|---|---|
| CD30 | 13HA (2026-05) | Fab | 2.0 | 101 | 0/0 | A |
| Oncostatin M | 9VWO (2025-07) | VHH | 2.45 | 187 | 0/0 | A |
| Rel, C. tepidum | 9S6K (2025-08) | VHH | 3.15 | 346 | 0/0 | A |
| Measles H | 9Q1Z (2025-08) | Fab | 3.05 | 617 | 0/0 | A |
| B7-H3 | 9LY5 (2025-02) | Fab | 2.98 | 448 | 0/0 | A |
| GITR | 9P8X (2025-06) | Fab | 2.86 | 130 | 0/0 | A |
| Langya G | 9LEO (2025-01) | Fab | 2.92 | 447 | 0/0 | A |
| Canine IL-31 | 9UK5 (2025-04) | Fab | 1.9 | 144 | 0/0 | A |
| Kasokero L endonuclease | 9UZB (2025-05) | Fab | 1.9 | 295 | 0/0 | A |
| P. vivax CSS-PTRAMP | 9NSD (2025-03) | VHH | 3.14 | 279 | 0/0 | A |
| IL-33 | 9X0J (2025-09) | 2 Fabs | 2.57 | 158 | 1/1 | B |
| AZGP1 | 13BR (2026-04) | Fab | 3.1 | 284 | 1/1 | B |
| CCHFV nucleoprotein | 9ZMQ (2025-12) | Fab | 2.79 | 482 | 1/0 | B |
| CbpE | 12QJ (2026-04) | Fab | 3.35 | 394 | 2/0 | B |
| IZUMO1 (mouse) | 9MYL (2025-01) | Fab | 3.18 | 238 | 3/0 | B |
| Leptin | 9PUO (2025-07) | Fab | 3.1 | 146 | 1/1 | B |
| VWF (macaque) | 9QRV (2025-04) | Fab | 2.5 | 113 | 2/1 | B |
| Ara h 9 | 9NCD (2025-02) | Fab | 1.6 | 93 | 4/0 | B |
| Cathepsin D1, S. mansoni | 9RXI (2025-07) | VHH | 2.59 | 381 | 8/0 | B |
| CD44 HABD | 32NZ (2026-07) | scFv | 1.8 | 134 | 2/2 | B-high |
| SARS-CoV-2 nsp14 | 9TH6 (2025-12) | VHH | 2.27 | 547 | 6/6 | B-high |
| CEACAM1 | 23VF (2026-02) | Fab | 1.79 | 110 | 17/16 | B-high |
| HCMV assemblin | 9Y7M (2025-09) | Fab | 2.57 | 263 | 9/9 | B-high |
| Mouse MPO | 21RN (2025-12) | 2 Fabs | 2.95 | 476 | 25/25 | B-high |
| Heparanase | 9S8W (2025-08) | Fab | 3.49 | 386 | 16/16 | B-high |

Report all 25 plus a run without B-high. Design both VHH and Fv arms on every epitope. IL-33, AZGP1, Leptin and Oncostatin M appear in Latent-Y, Origin-1 and Chai-2, so published hit rates can be compared. Limits: homologs at 40 to 70% exist for B-grade antigens, so "held out" means an unseen antibody interface, not an unseen antigen. AFDB and Teddymer exposure is unchecked (run Foldseek against both). Epitope-level checks (contact-set overlap, iAlign) are still to do. Use a hidden scorer plus leave-one-scorer-out; bootstrap over antigens (about +/-18 points at n = 30).

### 4.4 Licence conditions that limit a release most

1. SNAC-DB reserves AI training. The old registry planned it as a training corpus.
2. Non-commercial data in the weight lineage: Teddymer (CC BY-NC 4.0, the Proteina-Complexa synthetic dimers), Absolut! (CC BY-NC 4.0 plus a restrictive software licence), ASD v2, AbAgym, INDI2, PairedAbNGS.
3. NC-SA scorers used as labels or steering (AbNatiV, NanoMelt): scores may sit outside the licence, distilled heads do not.
4. Dataset terms that bar sale, transfer or licensing (GDPa1), bar redistribution (PDBbind), or are unverified (GDPa2.1-5).
5. Public but unlicensed, so all rights reserved: AB-Bind, Mason, Absolut! GitHub, TEMPRO, Jain SI, PLAbDab, PLAbDab-nano, Thera-SAbDab, cAb-Rep. NetMHCIIpan is internal-research only. Adaptyv ODbL is share-alike. AGPL on code does not license weights or data.
Also: ND and SA components (SURFY, UniCarbKB, OpenCell, OMA); IgFold and its structure archives.

### 4.5 Errors in the project's Dataset Registry

- SKEMPI is CC BY 4.0, not "academic". AB-Bind states no terms.
- OAS unpaired archive is 1.115 TB, not 350 GB; the 2,132 GB steady-state plan exceeds the 2,300 GB RAID once corrected. OAS paired is 3,087,576, not 2,000,000. OAS licence is CC BY 4.0.
- SAbDab, IMGT and HPA are now CC BY 4.0. SAbDab "10,840 entries" and nano "2,246" are stale.
- FoldBench article is CC BY-NC-ND, the data is unlicensed. Teddymer is CC BY-NC 4.0. Absolut! data is CC BY-NC.
- T* = 2024-06-01 does not clear Proteina-Complexa; use 2024-08-22 or later.
- "20,652 canonical AlphaFold models" is the gene count; AFDB v6 human has 23,586 structures.
- PLAbDab "over 150,000 paired" counts duplicates (78,868 unique pairs).
- AbBiBench Hugging Face id is wrong; CR9114 counts differ from Phillips.
- Missing rows: SAAINT-DB, PPB-Affinity, CoV-AbDab, IEDB, HLA Ligand Atlas, Engelhart, Makowski, GDPa2.1-5, NbThermo, IDC DB, iReceptor, INDI/INDI2, PairedAbNGS, NanoLAS, cAb-Rep, HGNC/Ensembl, GlyGen/GlyConnect/GlyTouCan, MGnify/BFD, SURFY/CSPA, ready-made folded OAS sets.
- Unverified: GDPa LICENSE.md text, GDPa2.1-5 terms, Jain SI licence, Koenig licence, IEDB ML statement, Chai-2 PDB ids, Chimera-Bench cutoff, RFantibody loop-set cutoff, PLAbDab/Thera/cAb-Rep licences, INDI1 licence, AbNatiV2 Zenodo record, GlyConnect and GlyTouCan counts, per-study OAS licences.

## 5. The author's prose (style card)

Sources read: NanoDeNovo ([doi 10.3390/ijms26199262](https://doi.org/10.3390/ijms26199262), Int J Mol Sci 2025, 26, 9262; the author wrote the first draft per CRediT), three Russian papers (TRPM8 docking, herbicide binding, Sechenov Vestnik 2023; his voice there is inferred, 4 to 8 authors), and an ncRNA review (low weight). The author wants more sources: his other papers plus open-access Nature, ACS and OA Bioinformatics papers of his field.

**Numbers (NanoDeNovo body):** median sentence 27 words, 90th percentile 51; passive 43% (Methods 68%, Results 37%, Discussion 22%, Introduction 10%); "we/our" 21% of sentences (Introduction 0%, Discussion 37%); 3.8 sentences per paragraph; about 4.7 numeric tokens per 100 words (Results 7.4); 1.1 citations per cluster, numeric in order of first appearance. Russian papers: median 19, passive 49%, "we" 3%.

**Structure.** Unstructured abstract (8 sentences, 185 words). Introduction of 7 short paragraphs narrowing from field fact (with a number) to disease, tool, existing work, gap, ending in one aim sentence ("The aim of this paper was..."), no result preview. Results mirror the pipeline stages: stage statement, counts as "X out of Y", threshold, figure panel, short interpretation. Methods: one subsection per stage in execution order, tool, version, parameters, thresholds, then the reason. Discussion: success claim, field gap, recap with numbers, comparison, "we state" verdict, limitations, next experiments. Captions average 128 words with panel-by-panel description then one interpretive sentence. Conclusions 3 sentences. Data availability: GitHub.

**Voice.** Methods in past tense, passive for operations, "we" for choices ("we empirically determined"). Software as "name (ver. x.y)", config keys in quotes, thresholds as symbols with units and direction glosses ("the higher the better"), hardware stated ("38 cores/76 threads, 512GB RAM"), web tools with "(accessed on date)". Hedges: possible, can, remain, may, arbitrary. Certainty words only after a stated in silico criterion (validated, successful, reproducible). Frequent: pipeline, performed, utilizing, based on, resulted in, Overall, correspondingly. Never in the main text: novel, robust, crucial, comprehensive, landscape, moreover, importantly, "taken together", "in conclusion".

**Rules for a rewriter.** (1) Open with a field-level fact that carries a number. (2) Keep Introduction paragraphs to 1 to 4 sentences. (3) End the Introduction on one aim sentence. (4) One Methods subsection per stage, in run order. (5) For every tool give name, version, key parameters, a numeric threshold, then the reason. (6) Write thresholds as symbols with units and say where the value came from. (7) Passive for operations, "we" for decisions. (8) Report outcomes as "X out of Y", slash triplets, mean +/- SD, "from A to B". (9) Admit arbitrary choices and failed designs where introduced. (10) Let long sentences carry the Results, panels in parentheses. (11) Use "validated", "successful", "reproducible" only after a stated criterion, and add a limitations paragraph. (12) Cite tools in numeric brackets at first mention. Do not: hype words; previews or "here we show" in the Introduction; punchy one-line paragraphs; parameters without value and reason; any implied wet-lab validation.

**Russian profile.** Introduction of 6 to 10 paragraphs from general biology to target, ending "Цель работы..." or "Целью данного исследования было...". Methods stepwise ("На первом этапе..."), versions in parentheses, "(дата обращения: ...)". Results short and table-driven. Hedges: потенциальн*, возможно, "можно утверждать". No инновационный, революционный, прорыв. Median sentence 19 words.

**NanoDeNovo itself (the predecessor).** Target VP3 of poliovirus I Sabin (PDB 8E8Z; hotspots from 3JBC-3JBF, 5KTZ, 5KU0, 5KU2, 5KWL via PLIP). Stages: Ig-VAE 1,000 scaffolds, ProteinMPNN 6,000 sequences, tFold-Ab (LDDT-Ca over 0.90, pTM over 0.85), USalign filter (1,743 kept), tFold-Ag (ipTM over 0.7), OpenMM minimisation, ANARCI and NanoBodyBuilder2 (15 validated), RFantibody (5,000 designs per scaffold, CDR lengths 10/7/10, pAE/ipAE under 4), Rosetta, ClusPro2, ReplicaDock 2.0, Llamanade and AbNatiV humanisation, GROMACS 2023.3 (100 ns), Uni-GBSA, NanoMelt, CamSol, AlgPred2. Result: three humanised nanobodies, binding free energies -37.66 +/- 10.35, -40.11 +/- 20.01 and -48.62 +/- 11.21 kcal/mol; no wet lab. Code: github.com/danilkotelnikov/NanoDeNovo. Open points for a successor: manual CDR edits, web-server stages, ad hoc pAE cut-offs, CDR3 fixed at 10, low high-quality yield. Slips not to copy: "Four" humanised nanobodies listed as three, 1392 versus 1382 structures, ions 0.15 mM versus 0.15 M.

## 6. Prior work on the repository state (local vault facts)

- The vault is a git repository (base commit 63b0251). Gates need Linux (no `make` on Windows); run in WSL on a scratch copy. Passing at the last run: links, digests, citations, conservation, numerics, math. Prose fails on one real finding ("comprehensive" at documentation/SaaS/06 Regulatory boundary.md line 35). Lean fails by design (toolchain 4.15.0 excluded).
- Lean plan: `notes/lean-formalization.md` (inventory of 48 statements, toolchain move to Lean 4.34.1 with Mathlib v4.34.1 in a WSL ext4 tree, milestones M1 clean rebuild and M3 conformal risk control on a finite grid, status table). The author chose M1 and M3.
- Open gaps: `notes/open-gaps.md` classifies the 15 entries of `OPEN-GAPS.json` (12 closable now, 3 narrow-only: OT-SCALE-01, ML-05, parts of BIO-04 and BIO-07). Decisions made earlier: demote the ODE sampler mode, correct the zero-variance theorem and H5 now, download the JAM-2 primary PDF, workers pick values for ML-01 to ML-04 and the author approves the diff.
- Figures/render test: `notes/render-test.md` (Blender 5.2.2 with MolecularNodes v520.2.0 versus ChimeraX on 7BZ5). The 16 figure prompts in `documentation/figures/prompts` are vector schematics.
- Housekeeping done: LF endings via `.gitattributes`, 45 gate inputs restored, fixed hard-coded paths in gate scripts.
