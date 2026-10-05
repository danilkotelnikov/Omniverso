# Dataset registry

This registry specifies acquisition and curation for each proposed dataset and vendored asset. Scientific curation runs on Cluster A. An object may cross to Cluster B after its source, receipt, curation, and action-specific licence records pass D0 admission ([[File system/01 Data plane and provenance|File system/01 Data plane and provenance]]). The values in §7 are capacity reservations until receipt manifests measure the occupied bytes. Every row names an intended consumer, and every consumer resolves its inputs through this registry. Stage D0 checks that correspondence and halts on a mismatch.

```mermaid
flowchart TB
    subgraph S["Registered source families"]
        direction LR
        A["Structures"]
        B["Sequences"]
        C["Specificity"]
        D["Benchmarks and bins"]
        E["Reference databases"]
    end
    A --> R["Cluster A receipt and curation"]
    B --> R
    C --> R
    D --> R
    E --> R
    R --> G{"D0 passed?"}
    G -->|"no"| Q["Quarantine"]
    G -->|"yes"| X["Manifest-bound artefacts"]
    X -.-> Y["Cluster B consumers"]
```

The complete admission, leakage-control, and handoff lineage is shown in [[Formatting/04 Plate register#Figure 15 — Data curation and admission|Formatting/04 Plate register §Figure 15]].

## 0. Current status and claim classes

This directory contains the registry, [[Data curation & availability/01 Source approval|01 Source approval]], and `data/manifests/_schema.yaml`. Receipt manifests, realised count ladders, acquired-byte inventories, and action-specific licence reviews are produced during D0. The present rows therefore carry `engineering`, `planning`, `source-reported`, and `blocked` fields; none contains a `realised` field.

A realised field records the upstream identity, retrieval record, digest, reproducing query, and transformation chain required by `data/manifests/_schema.yaml`. Source-reported and realised values occupy separate manifest fields, and any difference produces a discrepancy record. Licence review follows its own object-and-action contract.

| Claim class | What it means | Approval rule |
|---|---|---|
| `source-reported` | A primary publication, official database page, or official release states the value. | Preserve the population and method and bind the claim to a complete local original plus exact locator. |
| `planning` | A requested snapshot, capacity reservation, workload estimate, or proposed acquisition. | Use for planning only; never report as receipt, measurement, or disk usage. |
| `realised` | The local manifest derives the value from acquired bytes. | Approve only with manifest path, query or filter expression, digest, and count ladder. |
| `engineering` | A project threshold, cap, policy, role, consumer, placement, or derivation rule. | Bind it before evaluation and identify the project as its owner. |
| `blocked` | The required primary text, exact locator, bytes, manifest, measurement, or reviewed licence record is absent. | The dependent use does not run and must report the missing object. |

Typing applies to each field. Dates under **Snapshot / count** are planning requests; **Planning reservation** carries capacity estimates; and `role`, `consumer`, and placement are engineering declarations. A published number becomes `source-reported` through [[Data curation & availability/01 Source approval|01 Source approval]]. Formulas, cutoffs, commands, and rules defined here are engineering choices. Licence labels remain source leads until a primary terms record and scoped review are attached.

## 1. Dataset roster

`role` is one of **pretrain** (unsupervised corpus for the generative substrate), **finetune** (supervised task data), **calibrate** (fixes a threshold, floor, or interval that a gate reads), **benchmark** (held out from training by construction), **panel** (off-target or self background for the specificity instrument), or **reference** (a consulted contract, controlled-term list, or annotation table).

### 1.1 Pretraining and structural ground truth

| Dataset | Planning snapshot / reported count | Planning reservation | `role` | `consumer` | Placement |
|---|---|---|---|---|---|
| PDB — dated mmCIF snapshot | 2026-05-28; first biological assembly per entry; entry and chain counts recorded in a future realised manifest | 120 GB | pretrain, reference | [[Engine/01 Generative Substrate|engine/01]] fixed-weight encoder–decoder and denoiser pretraining, [[Engine/06 Complex Prediction|engine/06]] reranker DockQ ground truth, [[Technical stack/01 Co-Folding and Physics Stack|tech/04]] physics inputs and MD starting coordinates | planned A → B, admitted derived outputs only |
| AlphaFold DB — Foldseek-clustered subset | `blocked` source lead: ~3 M cluster representatives → ~550 k after the listed pLDDT, length, and coil filters → ~350 k after the β-sheet filter; complete filter evidence is required by [[Data curation & availability/01 Source approval#Provisional source leads|01 Source approval]] | 60 GB (incl. Foldseek index) | pretrain | [[Engine/01 Generative Substrate|engine/01]] monomer pretraining of the encoder–decoder | planned A → B, admitted derived outputs only |
| Synthetic-dimer corpus (Teddymer, or rebuild from AFDB + TED) | `blocked` source lead: the Teddymer / Proteina-Complexa precedent begins with 3,556,223 pre-quality-filter synthetic-dimer clusters and retains 510,454 representatives for final training after `interface_length > 10`, `interface_pAE < 10`, and `interface_pLDDT > 70`; acquire Teddymer on release, or rebuild from the Foldseek-clustered AFDB subset and TED domain assignments on the Xeon head node; a local realised count needs its own manifest [2] | rebuild scratch on M.2 (§7.2); steady-state reservation unassigned until its manifest exists | candidate pretrain | [[Engine/01 Generative Substrate|engine/01]], [[Engine/02 Antigen Conditioning|engine/02]] context-anchored pose and complex prior | planned A quarantine (source approval or rebuild pending) |
| PDB multimer — filtered biological assemblies | `blocked` source lead: the source precedent retains 45,856 filtered structural multimers; the local object uses biological assemblies beyond the Ab–Ag subset from the dated PDB snapshot and records its own deduplication, quality filters and realised count [2] | included in PDB mmCIF snapshot leg | candidate pretrain | [[Engine/01 Generative Substrate|engine/01]], [[Engine/02 Antigen Conditioning|engine/02]] multimer and interface pretraining | planned A → B, review permitting |
| AbDb / abYbank | Planning snapshot 2026-05-28; provisional leads of ~10–11 k redundancy-free Fv structures and 866 Ab–Ag entries reducing to 825 complexes under a 4.0 Å filter; source approval pending | included in structural bundle | pretrain, finetune | [[Engine/01 Generative Substrate|engine/01]] Fv geometry prior, [[Engine/05 Maturation and Modification|engine/05]] parent pool | planned A → B |
| SAbDab | Planning snapshot 2026-05-28; provisional lead of 10,840 entries; §6 defines the future antigen-bound query | 50 GB (structural bundle) | finetune | [[Engine/01 Generative Substrate|engine/01]], [[Engine/02 Antigen Conditioning|engine/02]], [[Engine/05 Maturation and Modification|engine/05]] | planned A → B, review permitting |
| SAbDab-nano | Planning snapshot 2026-05-28; provisional leads of 2,246 entries and 86 affinity-labelled records; §6 defines the future antigen-bound query | included above | finetune | [[Engine/01 Generative Substrate|engine/01]] VHH scope, [[Engine/05 Maturation and Modification|engine/05]] | planned A → B, review permitting |
| SNAC-DB | 15,523 curated complexes and 13,919 filtered SAbDab complexes in the expanded comparison; after the stated Fc trimming and independent Foldseek-Multimer clustering, 31–37% more SNAC-DB clusters across TM-score thresholds 0.60–0.95; 33.5% versus 15.3% multi-chain antigens | included in structural bundle | finetune | [[Engine/02 Antigen Conditioning|engine/02]] training corpus and epitope extraction, [[Benchmarking/00 Overview|tech/07 §3]] | planned A → B |
| SNAC-DB — out-of-sample benchmark | 113 Ab–Ag complexes (38 public, 75 proprietary) and 101 VHH–Ag complexes (28 public, 73 proprietary) under the source's temporal and novelty procedure | < 1 GB | benchmark | [[Benchmarking/00 Overview|tech/07 §3]] out-of-sample Ab–Ag prediction, [[Engine/06 Complex Prediction|engine/06]] | planned A → B, review permitting |
| FoldBench | 1,522 biological assemblies across nine tasks, including 172 Ab–Ag pairs (123 antibodies, 46 nanobodies, 3 scFvs), under the source's post-cutoff low-homology construction [3] | 2 GB | benchmark | [[Benchmarking/00 Overview|tech/07 §3]] co-folding accuracy, [[Engine/06 Complex Prediction|engine/06]] | planned A → B |
| AACDB | `blocked` source lead: v1.0 with 7,498 complexes | 5 GB | candidate finetune | [[Engine/02 Antigen Conditioning|engine/02]], [[Engine/06 Complex Prediction|engine/06]] after source approval | planned A quarantine |
| Chimera-Bench | 20,509 initial SAbDab entries → 9,171 quality-passing → 2,981 deduplicated at 95% identity and 80% coverage → 2,922 validated complexes; epitope-group, antigen-fold, and temporal splits [4] | 3 GB | benchmark | [[Benchmarking/00 Overview|tech/07 §3]] epitope-specific design, [[Engine/02 Antigen Conditioning|engine/02]] | planned A → B |
| Independent IMGT audit set | `blocked`: exact roster absent; must contain solved VH, VL, and VHH domains with independently curated IMGT labels, conserved-anchor checks, and documented insertion / boundary cases; the minimum of 600 independent domains is a preregistered project-defined engineering value that remains unverified | < 1 GB | benchmark | F-IMGT, [[Engine/08 Immunoglobulin Contract and Nanobody Constraints|engine/08 §1]], [[Benchmarking/00 Overview|tech/07 §5]] | planned A → B after source and annotation admission |
| Independently characterised glycoprotein-contact set | `blocked`: exact roster absent; requires antibody–glycoprotein complexes with occupancy and glycoforms characterised independently of the shielding model, plus target class, raw surface accessibility, and structure-quality fields; the minimum of 120 is a preregistered project-defined engineering value that remains unverified | < 5 GB | benchmark | F-GLY, [[Engine/09 Liability, Immunogenicity and Glycan Channels|engine/09 §3]], [[Benchmarking/00 Overview|tech/07 §5]] | planned A → B after source and assay-provenance admission |
| PLAbDab | Planning snapshot 2026-05-28; `blocked` source lead of more than 150,000 paired sequences from patent and literature sources | 3 GB | candidate pretrain, reference | [[Engine/01 Generative Substrate|engine/01]], [[Engine/05 Maturation and Modification|engine/05]] after source approval | planned A quarantine |
| Thera-SAbDab | Planning snapshot 2026-05-28; therapeutic-antibody roster and count require an official snapshot record | < 1 GB | candidate reference | [[Engine/05 Maturation and Modification|engine/05]], [[Technical stack/02 Developability Predictor Stack|tech/05]] after source approval | planned A quarantine |
| OAS — unpaired | candidate compressed archive iterated shardwise; source count remains `blocked` pending an approved official snapshot record | 350 GB archive + 200 GB tokenised shards | pretrain | [[Engine/01 Generative Substrate|engine/01]] sequence and humanness pretrain, [[Engine/05 Maturation and Modification|engine/05]] mutational supply prior | planned A → B (review-permitted shards only) |
| OAS — paired | `blocked` source lead: 2,000,000 accepted pairs | 5 GB | candidate pretrain | [[Engine/01 Generative Substrate|engine/01]], [[Engine/05 Maturation and Modification|engine/05]] after official snapshot approval | planned A quarantine |
| MSA DB | planned UniRef30_2302 + colabfold_envdb_202108 identities; official release records and realised bytes absent | 1.0 TB | reference | [[File system/01 Data plane and provenance#2. The MSA service|File system/01 Data plane and provenance §2]] per-antigen `.a3m`, [[Technical stack/01 Co-Folding and Physics Stack|tech/04]] | planned local A storage |

PDB and a reproducibly filtered AlphaFold DB subset are candidate pretraining sources before antibody-specific fine-tuning. Learning curves and ablations against the antibody-only corpus decide the retained corpus mixture and model scale.

The synthetic-dimer and filtered PDB-multimer rows are candidate pretraining sources for the context-anchored and complex profiles. In the cited Teddymer / Proteina-Complexa construction, the 3,556,223 pre-quality-filter clusters reduce to 510,454 final training representatives under `interface_length > 10`, `interface_pAE < 10`, and `interface_pLDDT > 70`. The 4.1× to 24× loss in unique design successes when the synthetic-dimer corpus is withheld is arithmetic derived from the cited raw ablation values, rather than a ratio reported by the source. The corpus is therefore either acquired as Teddymer on release or rebuilt from the Foldseek-clustered AFDB subset and TED domain assignments on the Xeon head node. The construction is cited computational precedent, not an Omniverso result; admission still requires source approval and an acquisition or rebuild manifest [2].

The validation ladder in [[Benchmarking/00 Overview|tech/07 §3]] consumes SNAC-DB, FoldBench, Chimera-Bench, and the Smorodina panel after receipt and action-specific review. SNAC-DB reports 148 proprietary and 66 public benchmark complexes across its antibody and VHH arms. Each report prints the number of public objects actually acquired and admitted, followed by the corresponding public-subset result.

### Structural QC contract

`manifests/_schema.yaml` requires a non-null `qc` object for every source manifest. Sequence-only sources retain the same object with typed null or `not-applicable` values. D0 compares every field with this registry.

| `qc` field | Registry status | Value and scope |
|---|---|---|
| `resolution_max_angstrom` | **gated**, per row | 4.0 Å for the SAbDab, SAbDab-nano, and AbDb derivations in §6. Each published benchmark inherits the cutoff in its admitted source manifest. The provisional Hitawala–Gray lead is below 2.8 Å pending complete-source approval. The raw PDB row applies 4.0 Å to contact annotations and records pretraining-only geometry separately. |
| `r_free_policy` | **recorded, not gated** | `record-only` for structure sources and `not-applicable` for sequence-only sources. Curation retains deposited $R_\text{free}$ metadata and leaves the cross-source gate unset. |
| `min_occupancy` | **gated**, corpus-wide at 0.50 | Applies to atoms entering the 4.5 Å contact set shared with [[Engine/02 Antigen Conditioning|engine/02]]. This project-owned value changes through re-registration before a campaign. |
| `altloc_policy` | **gated** | `highest_occupancy` corpus-wide. |
| `missing_density_policy` | **gated** | `reject_if_interface` for every finetune and benchmark row; `model_gap` for pretraining-only rows, where no interface is read. |
| `missing_cdr_policy` | **gated** | `reject` corpus-wide, with no per-row exception: a record with an incomplete CDR never enters a contact annotation or a mask. |
| `numbering_scheme` | **gated** | `IMGT`; the value remains an engineering statement bound to the registry digest. |
| `numbering_tool_build` | **gated** | Curation records the admitted production numbering package, model / reference-asset digests, and fixture-set digest. The selected ANARCII 2.0.8 candidate remains unavailable until those assets exist; any ANARCI [1] / HMMER cross-check is recorded separately. The pre-admission statement carries `value: null`, `claim_type: blocked`, and the missing asset record in `note`. |
| `numbering_failures` | **gated** | Curation rejects numbering failures and records their realised count and exact invocation. The pre-curation field is a typed blocked or null quantity. |

Sequence-only sources set `resolution_max_angstrom.value` and `min_occupancy.value` to null, set structure-specific policies to `not-applicable`, and keep the exact `numbering_tool_build` key. These fields are record-admission conditions. Chain assignment, loop geometry, and other scientific checks remain separate QC outputs.


### 1.2 Specificity-instrument inputs

| Dataset | Planning snapshot / reported count | Planning reservation | `role` | `consumer` | Placement |
|---|---|---|---|---|---|
| PSR polyspecificity corpus | A synthetic VHH library larger than $2\times10^9$ sequences; 65,147 low- and 69,155 high-polyreactivity unique first-round sequences; expanded pools of 1,221,800 low and 1,058,842 high clones; solubilized-membrane PSR reagent and flow-cytometry readout [5] | 4 GB | finetune, single-domain constructs | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §4.2]], [[Engine/03 A-Priori Property Steering|engine/03 §3.4]] via [[Engine/04 Interface-JEPA Predictive Layer|engine/04 §3.4]], [[Technical stack/02 Developability Predictor Stack|tech/05]]; VHH campaigns | planned A → B |
| `omni-cal-binders-v1` — calibration designs | Planned cluster-disjoint binders with oracle-scorable panels; a future manifest records membership, $n$, folds, and `splits.json` | < 1 GB | calibrate | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §3.2 and §6.1]] | planned A → B, review permitting |
| Smorodina cognate / decoy panel | 106 cognate VHH–antigen complexes from 91 PDB entries. The abstract reports 11,342 decoys; the stated complete ordered shuffle gives $106^2-106=11{,}130$. Both values remain in the discrepancy record. | 6 GB (complexes and pairing table) | benchmark, panel | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §4.1]], [[Engine/06 Complex Prediction|engine/06]], [[Technical stack/01 Co-Folding and Physics Stack|tech/04]], [[Benchmarking/00 Overview|tech/07 §3]] | planned A → B |
| Absolut! synthetic Ab–Ag resource | `blocked` source lead: 159 lattice-discretised antigens, 6.9 M unique murine CDR-H3 sequences, about 1 B binding pairs, and a mean 3.5 Å lattice-fit RMSD; the complete original and exact passages are required by [[Data curation & availability/01 Source approval#Provisional source leads|01 Source approval]] [6] | 80 GB (planned slice) | pretrain | [[Engine/02 Antigen Conditioning|engine/02 §5]], [[Engine/04 Interface-JEPA Predictive Layer|engine/04 F-J1a-c and F-J4]], [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §6.1]] | planned A → B, review permitting |
| Reference proteomes — *Macaca fascicularis*, *Mus musculus*, *Rattus norvegicus* | Requested UniProt reference-proteome snapshot per species; exact entry and protein-coding-gene counts are `blocked` pending approved official snapshot records and reproducible per-species queries | 3 GB | panel | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §3.5]] ortholog tier of the signed panel, [[File system/01 Data plane and provenance#3. Self-proteome and paralog surfaces|File system/01 §3]] | planned A quarantine |
| AlphaFold DB — non-human structure subsets | Proposed canonical-model mapping per species plus campaign-selected orthologs; exact model, gene, ortholog, and paralog membership and counts are `blocked` pending approved source records, reproducible queries, and a realised gene-to-model mapping (§6) | 22 GB (incl. Foldseek indices) | panel | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §3.5]], [[File system/01 Data plane and provenance#3. Self-proteome and paralog surfaces|File system/01 §3]] | planned A → B surfaces, review permitting |
| UniProt human | UP000005640 requested snapshot; entry and protein-coding-gene counts are `blocked` pending an official snapshot record and reproducible query | < 1 GB | panel, reference | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §3.5]] self catalogue and provenance field $\xi_i$, [[Engine/03 A-Priori Property Steering|engine/03]] | planned A quarantine |
| Human Protein Atlas | Planning release request v25.1; official release record pending | 10 GB | candidate panel | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §3.5]], [[Engine/03 A-Priori Property Steering|engine/03]] after source approval | planned A quarantine |
| AlphaFold DB — human subset | Requested canonical-model snapshot plus campaign paralogs; model count and gene-to-model mapping are `blocked` pending official records and realised queries | 18 GB (incl. Foldseek index) | panel | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §3.5]] self surfaces, [[File system/01 Data plane and provenance#3. Self-proteome and paralog surfaces|File system/01 §3]] | planned A → B surfaces, review permitting |

The coverage-gap instrument has two separately admitted oracle families: an assay-trained generic-polyspecificity model and a docking model ([[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §4.2]]). The PSR evidence supports the assay-trained arm for VHH constructs from the stated assay and library scope [5]. A VHH campaign records the PSR receipt, format-matched validation, model digest, licence review, and admission decision. The docking arm has an independent receipt and validation chain. The inter-oracle divergence $\delta_\text{oracle}$ is computed when both format-matched arms are admitted; it measures disagreement between the two outputs.

Paired-Fv use needs a paired VH/VL polyreactivity dataset with a continuous score and binarised label. F-J8 registers an engineering evaluation target of 300 cluster-disjoint paired-Fv constructs and 300 held-out single-domain constructs. Until such a dataset is admitted, paired-Fv campaigns set $\lambda_\text{exp}=0$ with reason `out_of_scope_format`. A different assay also needs cross-assay calibration before its labels enter the same endpoint.

### 1.3 Absolut! slice calculation

The Absolut! row carries an 80 GB planning reservation. Once receipt records measure the retained bytes per antigen, $b_\text{ag}$, the admitted antigen count is

$$
n_\text{ag,res}=\min\!\left(\left\lfloor\frac{80\ \mathrm{GB}}{b_\text{ag}}\right\rfloor,159\right).
$$

Here $b_\text{ag}$ is the measured footprint of the retained representation, and 159 is a provisional source lead pending the complete primary manuscript. The engineering target $n_\text{ag,res}=140$ allocates about 571 decimal MB per antigen; a 159-antigen slice would allocate about 503 MB per antigen. D0 measures $b_\text{ag}$, commits the resulting count, and registers the right-hand limit of each coverage curve before generation. The source-dependent ceiling and evaluation interpretation remain blocked until `src-absolut-roster` receives complete-source approval.

### 1.4 Immunoglobulin contract

| Dataset | Planning snapshot / reported count | Planning reservation | `role` | `consumer` | Placement |
|---|---|---|---|---|---|
| IMGT germline reference | Planning snapshot of IMGT/GENE-DB V, D, and J sets; the manifest records species, database release, allele counts, and built-HMM digests | 2 GB (incl. built HMMs) | reference | registered production numbering and domain classification; separate ANARCI [1] / HMMER cross-check; separate IgBLAST germline-candidate alignment [7]; [[Engine/05 Maturation and Modification|engine/05]] germline-reversion operator; [[Engine/01 Generative Substrate|engine/01]] germline-conditioned priors | planned A quarantine |

IMGT is the canonical coordinate system for the curated corpus. The selected production package is ANARCII 2.0.8 candidate, subject to the asset and fixture gate above. The separate ANARCI method cross-check aligns an amino-acid sequence to germline-derived HMMs, discards alignments below bit score 100, classifies the variable-domain type from the highest-scoring admitted alignment, and renders the selected numbering scheme [1]. Germline gene and allele candidates come from the separate IgBLAST alignment record [7]. IgBLAST supplies the separate V/D/J reference-alignment record. Amino-acid input supports similarity to translated germline references; nucleotide input retains codons and junction bases needed for nucleotide-level rearrangement and lineage analysis. The data contract stores each tool build, reference-database digest, input alphabet, invocation, and output separately. The IMGT bytes and any derived annotation class remain in Cluster A quarantine until an action-specific review records their permitted scope.

### 1.5 Liability, immunogenicity and developability

| Dataset | Planning snapshot / reported count | Planning reservation | `role` | `consumer` | Placement |
|---|---|---|---|---|---|
| `liability-motifs.yaml` — proposed PTM and chemical-liability table | Planned families: deamidation NG/NS/NT/NN; isomerisation DG/DS/DT/DD/DH; N-glycosylation sequon N-X-S/T with $X\ne$ P; unpaired cysteine; and Met/Trp oxidation. The approved Asn/Asp evidence supports candidate flags under its stated stress condition [8]. The Bause sequon marker is scoped to the N-X-S/T pattern, X≠P exclusion, following-proline context, and no claim of construct occupancy | < 1 MB | reference | [[Technical stack/02 Developability Predictor Stack|tech/05]], [[Engine/03 A-Priori Property Steering|engine/03]], [[Engine/05 Maturation and Modification|engine/05]] | quarantine until the file and per-family approvals exist |
| LAP liability-population catalogue | 618 all therapeutics including 479 clinical-stage and 124 marketed antibodies, and 1,332,050 paired-human NGS sequences; surveyed populations average 3–4 liability motifs per paratope. These are population and catalogue prevalence values, not degradation probability and not an exclusion gate | < 1 GB | population reference; non-disqualifying motif baseline | [[Engine/09 Liability, Immunogenicity and Glycan Channels|engine/09 §2.1]]; [[Technical stack/02 Developability Predictor Stack|tech/05]] | planned A quarantine |
| MHC-II allele reference panel | Planned HLA-DR / DQ / DP panel enumerated from the admitted predictor release. The realised manifest records the exact paired-chain membership and count. | < 1 GB | reference | [[Engine/03 A-Priori Property Steering|engine/03]], [[Technical stack/02 Developability Predictor Stack|tech/05]] | planned A quarantine |
| Jain clinical-stage biophysical dataset | Provisional calibration lead; complete primary text and exact roster, assay-count, and result locators are required [9] | < 1 GB | candidate calibration context | no gate consumer assigned | planned A quarantine |
| TAP reference distributions | Five structure-derived metrics over 242 clinical-stage therapeutics: total CDR length, PSH, PPC, PNC, and SFvCSP, with the reported guideline bands | < 1 GB | calibrate, reference | [[Technical stack/02 Developability Predictor Stack|tech/05 §§1, 3]]; [[Benchmarking/00 Overview|tech/07 §2]] | planned A; reviewed cached outputs may enter B |
| PROPHET-Ab / GDPa1 | `blocked` source lead: 246 training, 80 held-out, 10 assays [10] | < 1 GB | candidate calibration | [[Technical stack/02 Developability Predictor Stack|tech/05 §2]] after source approval | planned A quarantine |
| NanoMelt | `blocked` source lead: 640 $T_m$ records | < 1 GB | candidate calibration | [[Technical stack/02 Developability Predictor Stack|tech/05 §1]] after source approval | planned A quarantine |
| TEMPRO | `blocked` source lead: 567 records | < 1 GB | candidate calibration | [[Technical stack/02 Developability Predictor Stack|tech/05 §1]] after source approval | planned A quarantine |
| OASis peptide database (BioPhi) | 139,000,294 distinct 9-mers from 118,713,869 sequences, 231 subjects, and 26 studies; 22 GB uncompressed under the paper's OAS filters [11] | 22 GB | reference | [[Engine/05 Maturation and Modification|engine/05 §§3.4, 6.2]]; [[Technical stack/02 Developability Predictor Stack|tech/05 §1]] | planned A quarantine |

BioPhi / Sapiens and the OASis record set are separate registry objects. The model and scoring code resolve through the vendored-asset row; the 9-mer index resolves through the dataset row. Each has its own receipt and review.

The paper reports OASis ROC-AUC 0.966 for separating its human and non-human therapeutic sets, plus $R=-0.53$ and $R^2=0.28$ over 217 therapeutics for association with anti-drug-antibody rates. Its germline-content baseline has AUC 0.968 and $R^2=0.25$; the reported MHC-II feature has $R^2=0.01$. Every quoted figure is a dataset-scoped classification or association result, not a universal population estimate [11].

The proposed liability table is project-authored and content-addressed. Each motif family carries its own evidence. Sydow et al. measured 60 modified sites among 559 Asn/Asp residues in 37 mAbs after two weeks at pH 6.0 and 40 °C, and their sequence motifs produced many false positives [8]. The approved use is candidate annotation followed by structure- and condition-aware evaluation.

NetMHCIIpan outputs a predicted peptide–MHC-II binding or presentation endpoint. The manifest pins the predictor version, allele or pair roster, input windowing, mode, and threshold convention.

TAP's five bands are reference distributions for the 242 modelled therapeutic variable domains used by Raybould et al. PROPHET-Ab, NanoMelt, TEMPRO, and Jain remain candidate calibration contexts until their complete source and receipt records are admitted.

### 1.6 Affinity and maturation

| Dataset | Planning snapshot / reported count | Planning reservation | `role` | `consumer` | Placement |
|---|---|---|---|---|---|
| AbBiBench | More than 184,500 measurements across 14 antibodies and 9 antigens; complex-as-unit scoring [12] | < 2 GB | benchmark | [[Benchmarking/00 Overview|tech/07 §3]], [[Engine/05 Maturation and Modification|engine/05]] | planned A → B |
| CR9114 / CR6261 anti-influenza HA deep mutational scans | Provisional Table 1 leads: CR9114 heavy-chain libraries of 65,094 variants against H1N1 and 65,535 against H3N2; CR6261 against H1N1 and H9N2 | < 1 GB | candidate calibration | [[Benchmarking/00 Overview|tech/07 §1]], [[Engine/05 Maturation and Modification|engine/05]] after primary-assay approval | planned A quarantine |
| Therapeutic-target mutational affinity panels | Provisional Table 1 leads: Trastuzumab–HER2 (1n8z), G6.31–VEGF (2fjg), D44.1–lysozyme (1mlc), AQC2–integrin $\alpha1$ (1mhp), and 5A12–Ang2; per-panel counts require primary-assay approval | < 1 GB | candidate calibration | [[Benchmarking/00 Overview|tech/07 §1]], [[Engine/05 Maturation and Modification|engine/05]] | planned A quarantine |
| Hitawala–Gray Ab/Nb docking benchmark | `blocked` source lead: 118 Ab–Ag and 70 Nb–Ag complexes, 2021-09-30 temporal boundary, resolution below 2.8 Å, and 95% identity filter | < 1 GB | candidate benchmark | [[Engine/06 Complex Prediction|engine/06]], [[Benchmarking/00 Overview|tech/07 §3]] after complete-source approval | planned A quarantine |
| AB-Bind | `blocked` source lead: 1,101 mutants across 32 complexes | < 1 GB | candidate calibration | [[Technical stack/01 Co-Folding and Physics Stack|tech/04]], [[Benchmarking/00 Overview|tech/07 §1]] after source approval | planned A quarantine |
| SKEMPI 2.0 | `blocked` source lead: 7,085 mutations | < 1 GB | candidate pretrain, calibration | [[Technical stack/01 Co-Folding and Physics Stack|tech/04]], [[Engine/05 Maturation and Modification|engine/05]] after source approval | planned A quarantine |

AbBiBench groups multiple deep-mutational-scanning and therapeutic-target systems under one benchmark [12]. Separate registry keys preserve assay-family and target-family stratification; realised overlap records prevent duplicate training or evaluation units.

F-DIV is a numerical diagnostic over synthetic vector fields ([[Engine/01 Generative Substrate|engine/01 §2.7]]). Its density and trace inputs come exclusively from `omni-div-toys-v1`; AbBiBench supplies the separate maturation benchmark.

### 1.7 Epitope-competition measurement

The epitope-competition matrix is measured on each delivered panel. It supplies the panel-relative bin label used by [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §4.8]] and the similarity matrix $\Sigma$ used in [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §4.9]].

| Source | Planning acquisition / engineering protocol | Planning reservation | `role` | `consumer` | Placement |
|---|---|---|---|---|---|
| Epitope-competition matrix — per delivered panel | Measure all $n(n-1)$ ordered pairs for an $n$-member panel in one registered assay format. Record both pairwise directions. Apply a registered concentration series with at least four points over two orders of magnitude to every competition-positive ordered pair. The campaign manifest stores every count and raw response trace. | < 1 GB per campaign | panel, calibrate | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §§4.8–4.9 and §5]]; [[Engine/08 Immunoglobulin Contract and Nanobody Constraints|engine/08 §9.1]] | planned A; off-platform measurement with admitted provenance |

The ordered-pair cost is $n(n-1)=O(n^2)$. For $n=8$, $20$, and $50$, the matrix contains 56, 380, and 2,450 ordered pairs. Applying four concentration points to every positive pair gives upper bounds of 224, 1,520, and 9,800 additional interactions. These values follow directly from the project protocol. Platform throughput figures and the experimental basis for the three assay formats remain provisional evidence leads until the complete Abdiche originals and exact method locators are stored ([[Data curation & availability/01 Source approval#Provisional source leads|01 Source approval]]).

Every bin partition carries a mandatory `bin_provenance` value:

- `measured`: derived from an admitted competition matrix with the assay format, concentration range, ordered-pair coverage, and receipt recorded.
- `modelled-flagged`: computed from sequence or structure and printed as a model output. It may supply $\Sigma$ in [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §4.9]] after validation; measured and modelled partitions occupy separate fields.

The enumeration has no default. A missing or unknown value fails the [[Engine/08 Immunoglobulin Contract and Nanobody Constraints|engine/08 §8]] contract. Licence review remains a separate object-and-action record.

The measured object is a competition group scoped to its `panel_id`. A structural-epitope field needs independent structural evidence. Ordered measurements preserve assay asymmetry, and the concentration series records dose-dependent displacement. The manifest stores the tested range as an observed protocol parameter; F-BIN has no source-approved universal sufficiency range.

### 1.8 Derived reference and decoy artefacts

Three falsifiers consume derived reference artefacts. Cluster A creates each artefact from admitted parent manifests and commits it after derivation, split, QC, and action-specific review. The future `manifest.yaml` names every parent and transformation.

| Artefact | Engineering derivation and required realised provenance | Planning reservation | `role` | `consumer` | Placement |
|---|---|---|---|---|---|
| `omni-chi-ref-v1` — $C\alpha$ improper-dihedral reference distribution | Would contain $\chi_\text{imp}(N, C\alpha, C, C\beta)$ over non-glycine residues of $\ge 200$ antibody structures selected from a future held-out split under the four-axis and temporal rules. Its future manifest would record the split label and digest, PDB accession and assembly list, QC filters, and the stereochemistry checker build. | < 1 GB | reference, calibrate | [[Engine/00 Overview|engine/00 §7]] / F-CHI (arm 2 reference distribution) | planned A → B, review permitting |
| `omni-div-toys-v1` — synthetic direct-trace numerical suite | Would contain immutable toy vector-field definitions, states, direct Jacobian traces for $D\le 64$, probe seeds and counts, fixed-step trajectories, and expected NFE for PT-29 through PT-31. It contains no antibody, affinity, or biological-support labels. | < 100 MB | numerical regression | [[Engine/01 Generative Substrate|engine/01 §2.7]] / F-DIV | planned A → B after implementation |
| `omni-panel-folds-v1` — delivered-panel evaluation records | Would comprise admitted delivered panels assembled from a future realised `omni-cal-binders-v1` roster over committed leave-one-cluster-out folds, each with admitted forbidden-tier ground truth and a deterministic coverage-only comparator. | < 1 GB | calibrate | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument|engine/07 §11.2]] / F-SET (panels nested within the held-out-fold evidence unit) | planned A → B, review permitting |

The planned chimaera derivation uses the IMGT germline reference in §1.4. ANARCI [1] supplies IMGT numbering and domain classification; IgBLAST [7] supplies separate V/D/J germline-candidate alignments. A digest-bound derivation manifest stores both outputs, the split, the construction code, and the reviewed output class.

F-SET has an engineering target of 400 delivered designs across at least 8 leave-one-cluster-out folds and 20 delivered panels, with at least 8 members per panel. One held-out antigen fold is the fixed-horizon evidence unit; panels and designs are nested observations and remain attached to their original fold and antigen context. D0 computes the realised panel and fold counts after admission and split commitment. A smaller feasible count is re-registered before campaign outcomes are observed.


## 2. Vendored models and tools

Dataset receipts identify record collections; asset receipts identify executable code, weights, and supporting databases. Each object stays in Cluster A quarantine until its receipt and action-specific review pass D0. Source versions are planning pins; roles, consumers, and quarantine actions are engineering fields.

| Asset | Planning source or pin | Engineering consumer | Licence label currently reported (not approved) | Primary record locator to preserve | Status and engineering containment |
|---|---|---|---|---|---|
| AbNatiV / AbNatiV2 / p-AbNatiV2 | `abnativ` 2.0.8 | [[Technical stack/02 Developability Predictor Stack|tech/05 §1]] | CC BY-NC-SA 4.0 | https://creativecommons.org/licenses/by-nc-sa/4.0/ plus the exact release record | `blocked`; do not acquire, execute, or vendor until both records are hashed and reviewed |
| ImmunoMatch, ImmunoMatch-$\kappa$, ImmunoMatch-$\lambda$ | AntiBERTa2 fine-tunes; release identifier and three weight digests required | [[Engine/08 Immunoglobulin Contract and Nanobody Constraints|engine/08 §7]], F-PAIR | release terms plus any base-model obligations | scientific basis: local corpus `literature/full-text/immunomatch-vh-vl-pairing.md`, Figure 1 and light-chain-specific training section | `blocked`; weight and base-model reviews pending |
| BioPhi (Sapiens + OASis scorer) | commit and file digests required | [[Engine/05 Maturation and Modification|engine/05 §§3.4, 6.2]]; [[Technical stack/02 Developability Predictor Stack|tech/05 §1]] | platform label pending | scientific basis: [11] | `blocked`; tool and database reviewed separately |
| NanoMelt | source commit and digest required | [[Technical stack/02 Developability Predictor Stack|tech/05 §1]] | author terms | primary record absent | `blocked`; no execution or vendoring |
| TEMPRO | source commit, environment, and digest required | [[Technical stack/02 Developability Predictor Stack|tech/05 §1]] | author terms | primary record absent | `blocked`; no execution or vendoring |
| CamSol service | optional external annotation | [[Technical stack/02 Developability Predictor Stack|tech/05 §1]] | service terms | exact service terms and disclosure approval absent | `blocked`; excluded from the offline and gating paths |
| TAP service | optional external annotation | [[Technical stack/02 Developability Predictor Stack|tech/05 §1]] | OPIG service terms | https://opig.stats.ox.ac.uk/webapps/sabdab-sabpred/ | `blocked`; excluded from the offline and gating paths |
| NetMHCIIpan | predictor build and digest required | [[Engine/03 A-Priori Property Steering|engine/03]]; [[Technical stack/02 Developability Predictor Stack|tech/05]] | DTU academic-use label currently reported | scientific and input contract: local corpus `literature/full-text/PMC7319546.xml`, `literature/full-text/PMC10672173.xml`, `literature/official-docs/netmhciipan-4.3-service.html` | `blocked`; predictor and distilled-output reviews pending |
| ANARCI | release and HMM digests required | [[File system/01 Data plane and provenance#1. The curation DAG|File system/01 §1]] | tool and germline-data terms reviewed separately | scientific basis: [1] | `blocked`; tool and HMM-data reviews pending |
| IgBLAST | exact NCBI release and digest required | [[File system/01 Data plane and provenance#1. The curation DAG|File system/01 §1]] | reported public-domain label | scientific and input contract: [7], `literature/official-docs/ncbi-igblast-documentation.html` | `blocked`; primary terms and review pending |
| MMseqs2 | `18-8cc5c` | [[File system/01 Data plane and provenance#1. The curation DAG|File system/01 §§1, 4]] | MIT label currently reported | https://github.com/soedinglab/MMseqs2 | `blocked`; release licence blob and review absent |
| Foldseek | `10-941cd33` | [[File system/01 Data plane and provenance#1. The curation DAG|File system/01 §§1, 3, 4]] | GPL-3.0 label currently reported | https://github.com/steineggerlab/foldseek [13] | `blocked`; release licence blob and review absent |
| ColabFold | `1.6.1` | [[File system/01 Data plane and provenance#2. The MSA service|File system/01 §2]] | MIT label currently reported | https://github.com/sokrypton/ColabFold | `blocked`; code, weights, and database components reviewed separately |
| Boltz | `2.2.1` | [[Engine/06 Complex Prediction|engine/06]]; [[Technical stack/01 Co-Folding and Physics Stack|tech/04]] | MIT label currently reported | https://github.com/jwohlwend/boltz | `blocked`; code and weights reviewed separately |
| chai-lab | `0.6.1` | [[Engine/06 Complex Prediction|engine/06]]; [[Technical stack/01 Co-Folding and Physics Stack|tech/04]] | Apache-2.0 code label; separate weight terms reported | https://github.com/chaidiscovery/chai-lab | `blocked`; code and each weight object reviewed separately |
| IgFold | `0.4.0` | [[Technical stack/01 Co-Folding and Physics Stack|tech/04]] | JHU academic-use label currently reported | https://github.com/Graylab/IgFold | `blocked`; primary record and review absent |
| Rosetta | `2025.39` | [[Technical stack/01 Co-Folding and Physics Stack|tech/04]] | RosettaCommons academic-use label currently reported | https://rosettacommons.org/software/licensing/ | `blocked`; exact release and intended-use review absent |
| OpenMM / AmberTools / PLUMED | `8.5.2` / `25` / `2.9.3` | [[Technical stack/01 Co-Folding and Physics Stack|tech/04]] | MIT / LGPL / LGPL labels currently reported | component-specific release records required | `blocked`; each component reviewed separately |

ImmunoMatch reports $\kappa$ accuracy 0.817, $\lambda$ accuracy 0.764, mixed-model AUC 0.75 on 23,388 withheld pairs, and AUC 0.66 on three unseen donors under its training and pseudo-negative construction. Omniverso pins every routed variant and evaluates it on the admitted donor-disjoint split before consuming its score.

## 3. Licence and redistribution — datasets

This section is the primary-record queue for licence review. Landing-page and SPDX labels are provisional fields. Approval for an action needs the retrieved governing terms, their SHA-256 digest, the governed object, and a scoped review record. Quarantine is the engineering state while those records are pending.

| Dataset or object | Reported label (not approved) | Known primary locator | Current status |
|---|---|---|---|
| PDB mmCIF snapshot | CC0 1.0 | https://www.rcsb.org/pages/usage-policy | `blocked`; exact terms and review absent |
| AlphaFold DB subsets | CC BY 4.0 | https://alphafold.ebi.ac.uk/about | `blocked`; models and any index or derivative scope unreviewed |
| AbDb / abYbank | academic / author terms | http://www.abybank.org/abdb/ | `blocked`; primary terms absent |
| SAbDab, SAbDab-nano, TAP references | OPIG academic-use label | https://opig.stats.ox.ac.uk/webapps/sabdab-sabpred/sabdab/ | `blocked`; raw and derived-output scopes unreviewed |
| SNAC-DB database and public benchmark | author release | release locator absent | `blocked` |
| FoldBench | CC BY 4.0 reported for article [3] | https://doi.org/10.1038/s41467-025-67127-3 | `blocked`; article licence does not automatically establish dataset-object terms |
| AACDB | author terms | primary record absent | `blocked` |
| Chimera-Bench | author release [4] | https://github.com/mansoor181/chimera-bench | `blocked`; exact dataset licence blob not preserved |
| PLAbDab | OPIG academic-use label | https://opig.stats.ox.ac.uk/webapps/plabdab/ | `blocked` |
| Thera-SAbDab | OPIG academic-use label | https://opig.stats.ox.ac.uk/webapps/sabdab-sabpred/sabdab/therasabdab/ | `blocked` |
| OAS unpaired and paired | OPIG terms / attribution label | https://opig.stats.ox.ac.uk/webapps/oas/ | `blocked`; raw, tokenised, and derived-output scopes unreviewed |
| UniRef30 and ColabFold environmental database | UniProt CC BY label plus component-specific terms | https://www.uniprot.org/help/license | `blocked`; each component and derived `.a3m` scope unreviewed |
| PSR corpus | CC BY 4.0 article and supplement label [5] | https://doi.org/10.1038/s41467-022-35276-4 | `blocked`; exact supplementary-object record absent |
| `omni-cal-binders-v1` | derived object | parent and output records absent | `blocked`; no automatic inheritance conclusion |
| Smorodina panel | CC BY 4.0 preprint label | https://www.biorxiv.org/content/10.64898/2026.03.02.709004v1 | `blocked`; released-structure object terms unreviewed |
| Absolut! | CC BY 4.0 article label [6] | https://doi.org/10.1038/s43588-022-00372-4 | `blocked`; software / data release terms absent |
| UniProt reference proteomes | CC BY 4.0 label | https://www.uniprot.org/help/license | `blocked`; exact snapshot terms and derived-output scope unreviewed |
| Human Protein Atlas | CC BY-SA 3.0 label | https://www.proteinatlas.org/about/licence | `blocked`; exact snapshot and share-alike implications unreviewed |
| IMGT germline reference | IMGT academic-use label | https://www.imgt.org/about/termsofuse.php | `blocked`; bytes and assignment-output scope unreviewed |
| `liability-motifs.yaml` | project-authored | repository licence record absent | `blocked`; authorship does not substitute for an explicit distribution record |
| MHC-II allele panel and distilled table | derived from predictor outputs | predictor and output records absent | `blocked`; no automatic permission for distilled output |
| Jain clinical-stage data | journal supplementary / academic-use label [9] | https://doi.org/10.1073/pnas.1616408114 | `blocked`; supplementary-object terms absent |
| PROPHET-Ab / GDPa1 | consortium terms [10] | primary record absent | `blocked` |
| NanoMelt / TEMPRO record sets | author terms | primary records absent | `blocked` |
| AbBiBench and DMS strata | CC BY 4.0 dataset label [12] | https://huggingface.co/datasets/AbBibench | `blocked`; exact dataset-card / licence blob not preserved |
| Hitawala–Gray benchmark | CC BY 4.0 release label | https://zenodo.org/records/14722282 | `blocked`; exact record not preserved and reviewed |
| AB-Bind and SKEMPI 2.0 | academic / author terms | https://life.bsc.es/pid/skempi2 | `blocked`; objects reviewed separately |
| OASis peptide database | OAS-derived object | OAS primary record plus BioPhi / OASis release record required | `blocked`; derivative / reconstruction status is not inferred |
| Per-campaign competition records | campaign-generated measurement | assay contract and ownership record required | `blocked` for distribution until the campaign record is reviewed |
| `omni-chi-ref-v1`, `omni-div-toys-v1`, `omni-panel-folds-v1` | derived objects | all parent records plus output-class review required | `blocked`; output-class review pending |

The build gate reads a review decision, not a guessed boolean. Its permitted states are `allow`, `restrict`, or `blocked`, each scoped to a named object and action and valid only when the review record digest is present. In this snapshot every row resolves to `blocked`.

## 4. Cross-source deduplication

SAbDab, SAbDab-nano, SNAC-DB, AbDb, AACDB, Chimera-Bench, FoldBench, the Smorodina panel, and the Hitawala–Gray benchmark are PDB-derived views and may share depositions. Realised overlap queries produce the shared-key counts. Deduplication runs before clustering so one deposition receives one set of group identifiers.

**Canonical key.** Every future admitted structure-derived record would be reduced to

```
dedup_key = sha256( pdb_id ‖ assembly_id ‖ sorted(auth_asym_id of antibody chains) ‖ sorted(auth_asym_id of antigen chains) )
```

The key would be computed against the admitted PDB mmCIF snapshot's biological assembly, never against a source's own local identifier. Author chain identifiers would be normalised to that snapshot's `auth_asym_id`; entity-level renaming by an upstream curator would not change the key. Future admitted non-structural records would key on the SHA-256 of the ANARCI-numbered VH ‖ VL sequence pair.

**Annotation precedence** — which source supplies the authoritative record for a shared key:

> SNAC-DB → SAbDab / SAbDab-nano → AbDb → AACDB → the raw PDB snapshot.

SNAC-DB leads because its biological-assembly curation resolves multi-chain epitopes consumed by the conditioning channel. The paper reports 33.5% multi-chain-antigen complexes for SNAC-DB and 15.3% for its SAbDab comparison.

**Partition precedence** — which split a shared key lands in, applied after annotation precedence and overriding it:

> benchmark ∪ temporal holdout → calibration → training.

A key claimed by any future admitted benchmark manifest (Chimera-Bench test split, the SNAC-DB benchmark, FoldBench, the Smorodina panel, the Hitawala–Gray benchmark, or AbBiBench complexes) would be removed from every training and pretraining manifest, including PDB and AbDb, and from `omni-cal-binders-v1`. This engineering rule is intended to prevent benchmark structures from entering training; compliance is not established until the realised overlap and removal counts pass D0.

Each realised source manifest carries the schema-defined `overlaps` array. For every `other_registry_key`, it records `shared_before_precedence` and `removed_by_precedence` with value, unit, claim type, basis digest, exact query, and uncertainty. D0 compares recomputed counts with the committed partition artefact and needs zero post-precedence benchmark overlap with training.

## 5. Splits, leakage control, and the temporal holdout

### 5.1 The four leakage axes

Leakage control uses four registered axes: antigen sequence, antigen structure, epitope contact-set overlap, and CDR-H3 sequence. Whole-Fv identity is omitted because conserved frameworks can dominate that comparison while the antigen-contacting loops remain distinct.

This subsection owns each leakage threshold. An axis is defined by its threshold, coverage condition, tool build, and exact invocation. For example, A1 means at least 40% identity at at least 80% coverage under the command and coverage mode printed below.

| Axis | Object | Rule | Threshold |
|---|---|---|---|
| **A1** | Antigen sequence | MMseqs2 [14] clustering, single-linkage | $\ge 40\,\%$ identity at $\ge 80\,\%$ coverage |
| **A2** | Antigen structure | Foldseek [13] clustering | TM-score $\ge 0.50$ at $\ge 80\,\%$ coverage |
| **A3** | Epitope residue set | Jaccard over the 4.5 Å contacting-residue set on the antigen, single-linkage | Jaccard $\ge 0.30$ |
| **A4** | CDR-H3 | MMseqs2 clustering over IMGT 105–117, single-linkage | $\ge 80\,\%$ identity at $\ge 80\,\%$ coverage |

```bash
# A1 — antigen sequence identity
mmseqs easy-cluster antigens.fasta clust/ag_seq tmp/ag_seq \
  --min-seq-id 0.40 -c 0.80 --cov-mode 0 --cluster-mode 0 --threads 76

# A2 — antigen structural identity
foldseek easy-cluster antigen_pdbs/ clust/ag_str tmp/ag_str \
  --alignment-type 1 --tmscore-threshold 0.50 -c 0.80 -e 0.001 --threads 76

# A4 — CDR-H3 identity, ANARCI-extracted at IMGT 105–117
mmseqs easy-cluster cdrh3.fasta clust/h3 tmp/h3 \
  --min-seq-id 0.80 -c 0.80 --cov-mode 1 --cluster-mode 1 --threads 76
```

The split manifest binds each invocation to the admitted MMseqs2 or Foldseek build from §2. A1 uses `--cov-mode 0 --cluster-mode 0`; A4 uses `--cov-mode 1 --cluster-mode 1`. The A4 FASTA contains the complete IMGT CDR3 interval 105–117, including ordered insertion labels where present.

A3 uses the 4.5 Å contact annotation shared with [[Engine/02 Antigen Conditioning|engine/02]] and a deterministic single-linkage pass over pairwise Jaccard similarity. Chimera-Bench groups identical sorted epitope residue sets, corresponding to Jaccard 1 [4]. Omniverso selects 0.30 as its preregistered engineering threshold for shared discontinuous epitopes.

Each curated record carries $(g_{A1},g_{A2},g_{A3},g_{A4})$. The split operates over connected components of the union of the four grouping graphs. Test components are disjoint from training and calibration on every axis, and calibration designs use the same component map.

### 5.2 Temporal holdout

Chimera-Bench and FoldBench retain their published date rules within their own benchmark manifests. Omniverso also fixes a corpus-wide temporal cutoff

$$T^\ast = \text{2024-06-01, by PDB initial deposition date,}$$

against the requested dated PDB snapshot of §1.1. In a future admitted split, every record whose initial deposition date is on or after $T^\ast$ would be assigned to the **temporal holdout** and excluded from every training, pretraining, and calibration manifest by the partition precedence of §4, regardless of which curated source supplied it.

SNAC-DB constructs its public benchmark subset from PDB entries deposited between 30 May 2024 and 31 March 2025, supplements it with proprietary experimentally determined structures, and lists the documented PDB training cutoffs of the seven evaluated predictors, including Boltz-2 and Chai-1. Omniverso uses $T^\ast$ to control overlap with disclosed training sets and reports the claim with that scope.

The temporal label and four-axis component label are both stored per record. A temporal-holdout record removes its complete A1–A4 component from training. Cluster A commits and hashes `splits.json` before image assembly and binds the digest into `curate/data.lock` ([[File system/01 Data plane and provenance#4. Splits and leakage control|File system/01 §4]]).

### 5.3 Named evaluation splits required by registered falsifiers

Six falsifiers use named evaluation splits. `splits.json` stores each identifier beside the A1–A4 and temporal labels. D0 resolves the parent receipt, membership, and split digest before running the consumer.

| Split identifier | Parent row | Disjointness condition | Consumer |
|---|---|---|---|
| `pairing-eval-donor-disjoint` | OAS — paired (§1.1) | Donor-disjoint from admitted ImmunoMatch training donors and disjoint under A1–A4; one shuffled-partner counterpart per cognate pair | F-PAIR arm 1; engineering target 2,000 cognate / shuffled pairs; [[Engine/08 Immunoglobulin Contract and Nanobody Constraints|engine/08 §7]] |
| `tts-holdout-12ag` | Antigen-bearing structural sources (§1.1) | Twelve antigens disjoint under A1–A4 from all admitted steering-surrogate and verifier training sets; engineering target 200 designs per antigen per arm | F-TTS, [[Engine/03 A-Priori Property Steering|engine/03 §7.4]] |
| `jepa-consequence-stream` | Admitted antigen-bearing complexes with realised outcomes (§1.1) | Disjoint under A1, A3, and A4 from head-training data and the conformal calibration split | F-J7, [[Engine/04 Interface-JEPA Predictive Layer|engine/04 §5.1]] |
| `chi-ref-holdout` | PDB snapshot (§1.1), antibody subset | Drawn from the held-out partition and temporal holdout; engineering target at least 200 structures | F-CHI arm 2 via `omni-chi-ref-v1` (§1.8) |
| `imgt-heldout-independent` | Independent IMGT audit set (§1.1) | Disjoint from caller and acceptance-floor development; stratified VH/VL/VHH roster with insertion and boundary cases; whole-domain Bernoulli unit; engineering target $n\ge600$ | F-IMGT, [[Engine/08 Immunoglobulin Contract and Nanobody Constraints|engine/08 §1]] |
| `glycan-contact-heldout` | Independently characterised glycoprotein-contact set (§1.1) | Target-cluster disjoint from shielding-profile development; occupancy and glycoforms not produced by the evaluated shielding model; engineering target $n\ge120$ | F-GLY, [[Engine/09 Liability, Immunogenicity and Glycan Channels|engine/09 §3]] |

Donor-level disjointness applies alongside A1–A4. The `pairing-eval-donor-disjoint` split carries donor identifiers and enforces disjointness when the split artefact is committed. Verification covers the donor identifiers available in admitted source records; an unavailable ImmunoMatch training-donor roster leaves this condition `blocked`.

F-J7 evaluates $\mathbf{1}\{\mu_t<s^\beta\}$ from a realised consequence at each query, using measured contact recovery or near-nativeness. Its engineering target is at least 1,000 simulated streams across regimes and horizons registered before generation. Structural-source receipts, pose QC, label derivation, double-disjoint split commitment, and reproducible queries are the D0 prerequisites; the stream remains `blocked` until they resolve.

### 5.4 Verifiable split-disjointness predicate

A committed split satisfies the *disjointness predicate*
$\mathrm{Disjoint}(T,C)$ between a test partition $T$ and a training/pretraining/
calibration partition $C$ when every one of the following conditions holds and
each is verified by a deterministic pass over `splits.json` and the committed
manifests. This is the mechanical part of leakage control; the honest
statement about what it does not cover follows the table.

| Condition | Rule | Owning tool |
|---|---|---|
| **C1 — temporal** | Every $x\in T$ has PDB initial deposition date strictly after the preregistered cutoff $T^\ast$. | `tooling/data/check_split_disjointness.py` |
| **C2 — sequence identity** | No pair $(x,y)\in T\times C$ has MMseqs2 sequence identity above the A1 threshold ($\ge 40\%$ on antigen sequences at $\ge 80\%$ coverage; A4 threshold $\ge 80\%$ on CDR-H3). | same |
| **C3 — structural homology** | No pair $(x,y)\in T\times C$ has Foldseek TM-score above the A2 threshold ($\ge 0.50$ at $\ge 80\%$ coverage). | same |
| **C4 — epitope overlap** | No pair $(x,y)\in T\times C$ has epitope-Jaccard above the A3 threshold ($\ge 0.30$). | same |

**Executable falsification.** The predicate is exercised by an executable
falsification demo: `.omniverso/verify-leakage.json` runs the pass on a
synthetic clean split (which passes) and on a planted near-duplicate at
identity $0.91$ and TM-score $0.88$ (which fails on C2 and C3). A committed
release must attach the check output to `curate/data.lock` alongside the
`splits.json` digest.

**Why conjunctive.** Identity alone misses remote structural homologues;
structure alone misses high-identity sequences whose structures were never
solved; a temporal cutoff alone misses re-depositions of older entities;
epitope overlap alone misses antigen-antibody pairs that share neither an
epitope contact set nor a fold. Any one condition can produce a passing
report on a leaked split; the conjunction is the mechanical floor.

> [!warning] The conjunction is insufficient by itself
> Recent literature identifies at least three leakage channels that no
> combination of temporal, identity, structural-homology and epitope-Jaccard
> checks catches:
>
> - **Interface geometry.** Pairs sharing binding-interface geometry can
>   survive temporal and low-identity splits (Bushuiev et al. 2024,
>   arXiv:2404.10457). Interface-structure clustering is the additional
>   registered check.
> - **Foundation-model pretraining overlap.** A pair absent from the
>   supervised split can still sit in the encoder's pretraining corpus
>   (Hermann et al. 2024, doi:10.1101/2024.07.23.604678). Encoder-pretraining
>   provenance must be recorded per checkpoint and cross-checked against the
>   test split.
> - **Group-level channels.** Lineages, epitope families, mutational series,
>   assay plates, campaigns, template libraries, MSA sources, retrieval
>   databases (DataSAIL, doi:10.1038/s41467-025-58606-8). Any of these can
>   couple test and train even after A1–A4 and $T^\ast$ pass.
>
> The registered channels above are the *reachable* mechanical checks;
> pretraining-overlap accounting and interface-geometry clustering are
> pending admission of the corresponding tools and reference sets. **No
> finite conjunction of metadata checks substitutes for a hidden prospective
> cohort.** For any claim whose failure mode is "the model memorised the
> answer," the release requires a prospective cohort collected after the
> model was frozen, whose members share no admitted identifier with any
> training or calibration record. Every other check is a necessary floor,
> not a sufficient guarantee.


## 6. Counts, derivations, and flagged figures

[[Data curation & availability/01 Source approval|01 Source approval]] owns source-reported counts. Each realised derived count carries its exact filter expression and query. D0 checks snapshot identity, checksums, schema, source and review records, and count conservation. A source-versus-receipt difference creates a discrepancy record containing both values.

### SAbDab antigen-bound derivation

Chimera-Bench reduces 20,509 SAbDab entries to 9,171 after its protein / peptide-antigen, paired-chain, antigen-annotation, and 4.0 Å quality filters [4]. SNAC-DB reports 13,919 SAbDab complexes under its matched protein-antigen comparison. The realised Omniverso value follows the explicit project filter:

```yaml
derivations:
  - output_field: "counts.realised.with_antigen"
    filter_expression: >
      antigen_type in {protein, peptide} and antigen_chain_annotated
      and paired_VH_VL and resolution_angstrom <= 4.0
    implementation_sha256: "<future implementation digest>"
    output_claim_type: blocked
```

The same requirement applies to SAbDab-nano, where the `paired_VH_VL` predicate is replaced by `single_domain` and the fraction is correspondingly different.

### Gene and structure counts

Gene, proteome-entry, structure-model, ortholog, and paralog counts are separate typed quantities. The provisional human leads of 20,652 genes, 147,506 UniProt entries, and 20,652 canonical AlphaFold models await official snapshot records and reproducible queries. Each campaign records $N_\text{paralog}$ and its selected members from a digest-bound query.

### Source-manifest example

Every received source carries `manifest.yaml` under `manifests/_schema.yaml`. The example below uses `example.invalid`, zero-valued quantities, and placeholder digests as sentinels. A realised manifest replaces each sentinel from the received bytes and reviewed records.

```yaml
schema_id: "omniverso/source-manifest"
dataset_registry_key: "example-only"
manifest_status: "blocked"
snapshot_request:
  value: "example-release"
  claim_type: "planning"
  basis_record_sha256: "<registry digest>"
  note: "requested identity; not proof of receipt"
receipt:
  upstream_url: "https://example.invalid/source"
  retrieved_utc: "1970-01-01T00:00:00Z"
  retrieval_host: "example-host"
  retrieval_command: "example retrieval invocation"
  checksums:
    sha256: "<object-set digest>"
    files:
      - path: "example.bin"
        sha256: "<file digest>"
        bytes: 0
    files_sha256: "<canonical file-list digest>"
    total_bytes:
      value: 0
      unit: "bytes"
      claim_type: "realised"
      basis_record_sha256: "<receipt digest>"
      method_or_query: "filesystem stat over checksummed files"
      uncertainty: null
source_approvals: []
licence_review:
  object_id: "example-only"
  primary_record_sha256: null
  requested_action: "acquire"
  decision: "blocked"
  review_record_sha256: null
counts:
  reported:
    headline:
      value: null
      unit: "records"
      claim_type: "blocked"
      basis_record_sha256: null
      method_or_query: null
      uncertainty: null
  realised:
    raw:
      value: 0
      unit: "records"
      claim_type: "realised"
      basis_record_sha256: "<receipt digest>"
      method_or_query: "exact raw-record query"
      uncertainty: null
    deduplicated:
      value: 0
      unit: "records"
      claim_type: "realised"
      basis_record_sha256: "<curation digest>"
      method_or_query: "exact deduplication query"
      uncertainty: null
    leakage_removed:
      value: 0
      unit: "records"
      claim_type: "realised"
      basis_record_sha256: "<split digest>"
      method_or_query: "exact precedence query"
      uncertainty: null
    accepted:
      value: 0
      unit: "records"
      claim_type: "realised"
      basis_record_sha256: "<curation digest>"
      method_or_query: "exact acceptance query"
      uncertainty: null
    with_antigen: null
    with_affinity: null
    by_split:
      train:
        value: 0
        unit: "records"
        claim_type: "realised"
        basis_record_sha256: "<split digest>"
        method_or_query: "count where split = train"
        uncertainty: null
      test:
        value: 0
        unit: "records"
        claim_type: "realised"
        basis_record_sha256: "<split digest>"
        method_or_query: "count where split = test"
        uncertainty: null
      calibration:
        value: 0
        unit: "records"
        claim_type: "realised"
        basis_record_sha256: "<split digest>"
        method_or_query: "count where split = calibration"
        uncertainty: null
  conservation_check:
    expression: "raw = deduplicated + duplicate_exclusions"
    status: "blocked"
scope_excluded:
  non_protein_antigen: null
  non_protein_self_entry: null
qc:
  claim_type: "engineering"
  registry_sha256: "<registry digest>"
  resolution_max_angstrom:
    value: null
    unit: "angstrom"
    claim_type: "engineering"
    basis_record_sha256: "<registry digest>"
    method_or_query: "registry-owned admissibility rule"
    uncertainty: null
  r_free_policy:
    value: "not-applicable"
    claim_type: "engineering"
    basis_record_sha256: "<registry digest>"
    note: "sequence-only example"
  min_occupancy:
    value: null
    unit: "fraction"
    claim_type: "engineering"
    basis_record_sha256: "<registry digest>"
    method_or_query: "registry-owned admissibility rule"
    uncertainty: null
  altloc_policy:
    value: "not-applicable"
    claim_type: "engineering"
    basis_record_sha256: "<registry digest>"
    note: null
  missing_density_policy:
    value: "not-applicable"
    claim_type: "engineering"
    basis_record_sha256: "<registry digest>"
    note: null
  missing_cdr_policy:
    value: "reject"
    claim_type: "engineering"
    basis_record_sha256: "<registry digest>"
    note: null
  numbering_scheme:
    value: "IMGT"
    claim_type: "engineering"
    basis_record_sha256: "<registry digest>"
    note: null
  numbering_tool_build:
    value: null
    claim_type: "blocked"
    basis_record_sha256: null
    note: "asset receipt absent"
  numbering_failures:
    value: null
    unit: "records"
    claim_type: "blocked"
    basis_record_sha256: null
    method_or_query: null
    uncertainty: null
derivations: []
deduplication:
  key_algorithm: "assembly_authchain_sha256"
  implementation_sha256: "<deduplication implementation digest>"
  n_keys:
    value: 0
    unit: "keys"
    claim_type: "realised"
    basis_record_sha256: "<curation digest>"
    method_or_query: "count distinct dedup_key"
    uncertainty: null
overlaps: []
```

### Small-molecule and hapten dependency

Small-molecule and hapten-bearing complexes need the atom–bond-graph antigen representation specified as a future dependency in [[Engine/02 Antigen Conditioning|engine/02 §1]]. The dependency carries `claim_type: blocked` and `reason_code: blocked-on-representation`. Once that representation has a field contract, the registry can add a ligand-source row with count, reservation, placement, receipt, and review requirements.

D0 halts on checksum or schema failure, a review decision that does not permit the requested action, inconsistent count conservation, snapshot substitution, or a derivation-versus-filter mismatch. Source-versus-receipt differences become discrepancy records. `data.lock` names the active, rollback, and benchmark manifest sets, and every run-card carries the resolved profile identifier ([[Architecture/00 Automation Controller|tech/02 §3]]).

## 7. Storage budget

The declared Cluster-A capacity is a 2.3 TB RAID array (treated here as 2,300 decimal GB) plus an approximately 1 TB M.2 scratch device (planned as 1,000 decimal GB); the underlying host layout is recorded in [[Hardware/00 Compute Topology and Job Distribution|Hardware/00]]. Every value in §§7.1–7.2 is a project reservation, not observed utilisation. Filesystem overhead, RAID presentation, free-space reserve, temporary duplication, and decimal / binary unit conversion must be measured before admission.

### 7.1 Steady state — RAID leg

| Item | Reservation |
|---|---|
| MSA DB (formatted, disk-backed) | 1,000 GB |
| OAS unpaired — planned compressed-archive reservation | 350 GB |
| OAS unpaired — tokenised training shards | 200 GB |
| PDB mmCIF snapshot (compressed, first biological assembly) | 120 GB |
| Feature stores ($\le 50\,\text{k}$ structures + $\le 150\,\text{k}$ self entries) | 120 GB |
| Absolut! pre-registered antigen slice | 80 GB |
| Foldseek-clustered AFDB pretraining subset (+ index) | 60 GB |
| Structural Ab–Ag bundle (SAbDab, -nano, SNAC-DB, AbDb, AACDB, Chimera-Bench, FoldBench, Smorodina, Hitawala–Gray) | 70 GB |
| AlphaFold structure subsets — human, cyno, mouse, rat, campaign paralogs (+ Foldseek indices) | 40 GB |
| Sequence and contract sources (OAS paired, PLAbDab, Thera-SAbDab, IMGT germline, reference proteomes, MHC-II panel, liability table) | 30 GB |
| OASis peptide database (inverted index, §1.5) | 22 GB |
| Self-surface 3Di stores | 15 GB |
| Human Protein Atlas | 10 GB |
| PSR corpus | 4 GB |
| Affinity, assay, and developability sources (AbBiBench, DMS strata, target panels, AB-Bind, SKEMPI, PROPHET-Ab, NanoMelt, TEMPRO, Jain, TAP, calibration designs) | 6 GB |
| Vendored scorer and classifier checkpoints (ImmunoMatch × 3 variants, BioPhi/Sapiens, AbNatiV/p-AbNatiV2, NanoMelt, TEMPRO) | 3 GB |
| Derived falsifier artefacts (`omni-chi-ref-v1`, `omni-div-toys-v1`, `omni-panel-folds-v1`, per-campaign competition matrices) | 2 GB |
| **Planned steady-state total** | **2,132 GB of a nominal 2,300 GB — 92.7% before filesystem and operational reserve** |

### 7.2 Peak — M.2 scratch leg

| Scratch consumer | Reservation |
|---|---|
| MMseqs2 `linclust` scratch for the OAS corpus, sharded eight ways | 450 GB |
| Image-assembly staging (SIF build plus vendored assets) | 200 GB |
| Foldseek clustering scratch (AFDB subset and antigen structure sets) | 150 GB |
| Snapshot staging during a registry refresh | 150 GB |
| **Planned scratch total** | **950 GB of a nominal 1,000 GB — 95% before filesystem and operational reserve** |

| | |
|---|---|
| **Planned aggregate reservation** | **3,082 GB of a nominal 3,300 GB — not a measured simultaneous peak** |

The planning rows sum to 2,132 GB on RAID and 950 GB on scratch, leaving nominal margins of 168 GB and 50 GB before filesystem overhead and the safety reserve. The 22 GB OASis value is source-reported from [11]. Every other byte value is a planning reservation. Admission needs a free-space probe and a minimum-reserve policy.

The planned scratch reservation stays at 950 GB (row total of §7.2) only if the OASis index is acquired as a prepared artefact and no hidden construction scratch is required. That condition must be verified from the acquired asset and tool invocation.

### 7.3 What the budget forces

The scratch DAG serialises the listed consumers, probes usable bytes before each stage, and writes to stage-specific directories. OAS clustering is sharded; qualification measurements select the shard count.

A refresh preserves its verified predecessor until replacement bytes and counts pass verification. When local capacity cannot hold both snapshots, authorised external staging transfers the replacement in manifest-checked tranches, or the refresh waits for additional capacity. The active pointer changes after verification.

The network-connected staging tier in [[Technical stack/00 Stack Lock|tech/00 §2]] records the URL, retrieval record, digest, byte count, licence evidence, and resolver invocation. A later acquisition reproduces the same object when the returned bytes match its digest. Tranche transfer allows verification without one staging filesystem holding the complete profile.

The four largest RAID-leg rows in §7.1 — MSA DB 1,000 GB, OAS unpaired compressed archive 350 GB, OAS tokenised shards 200 GB, and the PDB mmCIF snapshot 120 GB — sum to 1,670 GB, and the full §7.1 RAID reservation is 2,132 GB. Restore-time qualification also measures upstream throttling, authentication, retries, checksums, review, and curation. A wall-clock bound is set after an acquisition drill.

Checksums test upstream drift during re-acquisition. A moved locator is updated through a recorded resolver; changed bytes produce a new digest and stop D0. Rolling or withdrawable releases receive an authorised retention policy and measured acquisition drill before the project claims a rollback bound.

Offline curation streams admitted OAS shards from local Cluster-A storage. A chunked reader decompresses one bounded shard at a time. The tokenised-shard reservation carried by §7.1 (200 GB) applies until a receipt measures the archive, membership, and realised bytes.

Raw-archive retirement needs a realised capacity check, an authorised retention decision, and verification that required derivations can be reproduced. Each stage isolates its scratch and releases it after outputs and manifests verify; failed-stage scratch follows a bounded diagnostic-retention policy.

The table reserves 92.7% of nominal RAID capacity before the safety reserve. Qualification measures the usable high-water mark and sets the reserve policy. Any corpus reduction reopens the affected learning-curve or coverage benchmark. Large source databases remain on Cluster A; reviewed derived artefacts may cross to B ([[File system/01 Data plane and provenance#5. Provenance discipline|File system/01 §5]]).

## 8. Curation DAG

Curation is specified as a deterministic, content-addressed future pipeline ([[Architecture/00 Automation Controller|tech/02]]):

> future raw bytes (quarantined) → checksum + primary-source evidence + primary licence record + scoped review record + `manifest.yaml` → schema normalise → **canonical `dedup_key` and cross-source precedence (§4)** → **registered production numbering (IMGT); separate method cross-check** → structure and sequence QC → epitope, paratope, contact annotation (4.5 Å, shared with [[Engine/02 Antigen Conditioning|engine/02]]) → **leakage axes A1–A4 (§5.1)** → temporal-holdout assignment at $T^\ast$ (§5.2) → commit and hash splits → feature stores ($\le 50\,\text{k}$ structures, $\le 150\,\text{k}$ self entries) → model-ready shards → Cluster B only when the object-specific review record permits that action.

## 9. Fetching scripts and workflows

Real, runnable fetch entry points live under `$OMNI/tooling/data/`. Each script writes a `manifest.yaml` next to the retrieved bytes with an object digest and a UTC retrieval timestamp, and refuses to run without an approved licence record on disk. The scripts are inert without acquisition approval; the entry list is the roster of intended actions.

| Script | Object family | Reviewed action fetched |
|---|---|---|
| `tooling/data/fetch_pdb_snapshot.py` | PDB dated mmCIF snapshot (§1.1) | date-pinned mmCIF bundle + assembly index |
| `tooling/data/fetch_alphafolddb_subset.py` | AlphaFold DB Foldseek-clustered subset (§1.1) | cluster-representative bundle + Foldseek index |
| `tooling/data/fetch_oas.py` | OAS unpaired and paired shards (§1.1) | shard listing + per-shard integrity check |
| `tooling/data/fetch_msa_db.py` | UniRef30 + colabfold_envdb (§1.1) | disk-backed formatted-database bundle |
| `tooling/data/fetch_snac_db.py` | SNAC-DB database and public benchmark (§1.1) | released structures + benchmark index |
| `tooling/data/fetch_foldbench.py` | FoldBench (§1.1) | assembly bundle + task manifests |
| `tooling/data/fetch_chimera_bench.py` | Chimera-Bench (§1.1) | dataset + epitope, antigen-fold, and temporal splits |
| `tooling/data/fetch_absolut.py` | Absolut! (§1.2) | antigen slice under the receipt-driven cap |
| `tooling/data/fetch_psr.py` | Harvey PSR corpus (§1.2) | sequences + labels + supplementary counts |
| `tooling/data/fetch_biophi_oasis.py` | OASis 9-mer index (§1.5) | 22 GB inverted index + subject metadata |
| `tooling/data/fetch_igblast.py` | IgBLAST + admitted germline reference (§1.4) | executable + reference databases |
| `tooling/data/fetch_imgt_hmms.py` | IMGT built HMMs (§1.4) | HMM set + version manifest |
| `tooling/data/fetch_hpa.py` | Human Protein Atlas (§1.2) | release bundle + version tag |
| `tooling/data/fetch_uniprot_refprot.py` | UniProt reference proteomes (§1.2) | per-species snapshot + query record |
| `tooling/data/fetch_abbibench.py` | AbBiBench (§1.6) | dataset card + record bundle |

Every script uses a single retrieval library and writes into `data/<object>/<snapshot>/` under [[File system/00 Repository layout|File system/00 Repository layout]]. Retrieval failure raises a non-zero exit; a partial download is quarantined under `data/quarantine/`. The script never edits or removes the parent directory.

## References

1. Dunbar J, Deane CM. ANARCI: antigen receptor numbering and receptor classification. *Bioinformatics*. 2016;32(2):298–300. doi:10.1093/bioinformatics/btv552. Local corpus: `literature/full-text/PMC4708101.xml`.
2. Didi K, Zhang Z, Zhou G, Reidenbach D, Cao Z, Cha S, Geffner T, Dallago C, Tang J, Bronstein MM, et al. Scaling atomistic protein binder design with generative pretraining and test-time compute. *arXiv preprint* arXiv:2603.27950. 2026.
3. Xu M, Chen X, Gao Z, Wang Y, Xu C, Song Y, et al. Benchmarking all-atom biomolecular structure prediction with FoldBench. *Nat Commun.* 2025. doi:10.1038/s41467-025-67127-3. Local corpus: `literature/full-text/foldbench.md`.
4. Ahmed M, Taj N, Khan IU, Venkateswara H, Patterson M. Chimera-Bench: a benchmark dataset for epitope-specific antibody design. *arXiv preprint* arXiv:2603.13431. 2026. Local corpus: `literature/full-text/chimera-bench_2603.13431.md`.
5. Harvey EP, Shin JE, Skiba MA, Nemeth GR, Hurley JD, Wellner A, et al. An in silico method to assess antibody fragment polyreactivity. *Nat Commun.* 2022;13:7554. doi:10.1038/s41467-022-35276-4. Local corpus: `literature/full-text/harvey-psr-polyreactivity.md`.
6. Robert PA, Akbar R, Frank R, Pavlović M, Widrich M, Snapkov I, et al. Unconstrained generation of synthetic antibody–antigen structures to guide machine learning methodology for antibody specificity prediction. *Nat Comput Sci.* 2022;2:845–865. doi:10.1038/s43588-022-00372-4.
7. Ye J, Ma N, Madden TL, Ostell JM. IgBLAST: an immunoglobulin variable domain sequence analysis tool. *Nucleic Acids Res.* 2013;41:W34–W40. doi:10.1093/nar/gkt382. Local corpus: `literature/full-text/PMC3692102.xml`.
8. Sydow JF, Lipsmeier F, Larraillet V, Hilger M, Mautz B, Mølhøj M, et al. Structure-based prediction of asparagine and aspartate degradation sites in antibody variable regions. *PLoS One.* 2014;9(6):e100736. doi:10.1371/journal.pone.0100736. Local corpus: `literature/full-text/sydow-asn-asp-degradation-sites.md`.
9. Jain T, Sun T, Durand S, Hall A, Houston NR, Nett JH, et al. Biophysical properties of the clinical-stage antibody landscape. *Proc Natl Acad Sci USA.* 2017;114(5):944–949. doi:10.1073/pnas.1616408114.
10. Arsiwala-Scheppach L, Rossum J, Sivasubramanian A, Tessier PM. A high-throughput platform for biophysical antibody developability assessment to enable AI/ML model training. *mAbs.* 2025. doi:10.1080/19420862.2025.2593055.
11. Prihoda D, Maamary J, Waight A, Juan V, Fayadat-Dilman L, Svozil D. BioPhi: A platform for antibody design, humanization and humanness evaluation based on natural antibody repertoires and deep learning. *mAbs.* 2022;14(1):e2020203. doi:10.1080/19420862.2021.2020203. Local corpus: `literature/full-text/PMC8837241.xml`.
12. Zhao X, Tang YC, Singh A, Cantu VJ, An K, Lee J, et al. AbBiBench: a benchmark for antibody binding affinity maturation and design. *arXiv preprint* arXiv:2506.04235. 2025. Local corpus: `literature/full-text/abbibench_2506.04235.md`.
13. van Kempen M, Kim SS, Tumescheit C, Mirdita M, Lee J, Gilchrist CLM, et al. Fast and accurate protein structure search with Foldseek. *Nat Biotechnol.* 2024;42:243–246. doi:10.1038/s41587-023-01773-0.
14. Steinegger M, Söding J. Clustering huge protein sequence sets in linear time. *Nat Commun.* 2018;9:2542. doi:10.1038/s41467-018-04964-5.
