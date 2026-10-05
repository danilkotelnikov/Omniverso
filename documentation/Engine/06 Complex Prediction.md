# Complex Prediction

The complex prediction tier proposes and ranks antibody-antigen poses. Its primary
output is `pose_score`. DockQ is a native-reference evaluation label and is populated
when an experimental reference complex is supplied.

```mermaid
flowchart TB
    C["Candidate and antigen state"] --> E["Fixed-seed co-fold ensemble"]
    E --> G["Pose clusters and epitope gate"]
    G --> R["Within-target reranker"]
    R --> P["Selected pose and pose_score"]
    C --> X["Qualified pair models"]
    X --> B["Pair binding"]
    X --> A["Affinity"]
    X --> O["Off-target"]
    P --> T["Typed candidate record"]
    B --> T
    A --> T
    O --> T
```

Pose search, selection, physics, and endpoint separation are shown in [[figures/prompts/fig-13-model-modules|Figure 13C]].

## 1. Judge scope

The judge consumes a candidate sequence or structure, a protein-antigen record, a
declared epitope, and an antigen-state profile. It returns an ensemble of proposed
complexes and a selected pose. The executable profiles are:

| Profile | Antibody format | Antigen context | Required report |
|---|---|---|---|
| `VHH_PROTEIN_POSE` | VHH | one protein state | pose ensemble, selected pose, epitope metrics |
| `FV_PROTEIN_POSE` | paired Fv | one protein state | chain-pairing checks plus pose outputs |
| `STATE_RESOLVED_POSE` | VHH or Fv | registered conformational states | one pose report per state and a geometric state margin |
| `PEPTIDE_POSE` | VHH or Fv | peptide antigen | peptide-frame provenance and pose outputs |

Small-molecule, membrane-environment, glycan-explicit, covalent, and higher-order
assembled-complex records carry status `profile_unavailable` pending a dedicated
input schema and validation set.

The judge returns geometry fields: `cofold_pose_ensemble`, `judge_selected_pose`,
epitope registration, and `pose_score`. Qualified pair models and assays own
`pair_binding_probability`, `affinity_value`, `pair_off_target`, and kinetic
constants. The stored cognate-discrimination study supports separate geometry and
specificity fields in its evaluated nanobody-antigen setting.
[Smorodina et al., full text](../../literature/full-text/smorodina-iptm-cognate-discrimination.md)

## 2. Input identity and provenance

Every antigen residue is identified by

$$
(\text{structure checksum},\ \text{model},\ \text{chain},\
\text{author residue id},\ \text{insertion code},\ \text{normalised index}).
$$

The epitope uses the same tuple. A chain letter and integer alone are insufficient
because structure revisions, biological assemblies, and insertion codes can shift
the referenced atom set. Antigen conformers additionally carry a state label and a
structure-source record.

The judge version binds model weights, database/template cutoff, allowed templates,
MSA/search databases, recycle count, diffusion settings, seed-generation algorithm,
atom schema, and hardware precision. The test manifest excludes the native test
complex from antibody templates.

## 3. Fixed-seed ensemble

For candidate $a_i$ and a registered seed roster
$\mathcal S=\{s_1,\ldots,s_S\}$, the co-folder returns poses

$$
\mathcal X_i=\{x_{ij}:j=1,\ldots,S\}.
$$

$S$ is fixed for a release-bearing profile. A different seed count defines a new
evaluation procedure and requires a new calibration record. Seed replicates measure
algorithmic variability for the same pair. Binding validation uses independent
candidates and antigens with assay endpoints.

### 3.1 Pose clustering and majority rule

Poses are clustered by a registered antibody-antigen interface RMSD after antigen
alignment. The clustering algorithm, cutoff, linkage, atom mask, and treatment of
missing residues are fixed. Let clusters be $C_{i1},\ldots,C_{im}$ and define

$$
c_i^*=\operatorname*{arg\,max}_{c}
\left(|C_{ic}|,\ \max_{j\in C_{ic}}r_{ij},\ -\min_{j\in C_{ic}}j\right)
$$

under lexicographic ordering. Cluster size decides first, the best reranker score
breaks a size tie, and the smallest seed index makes the result deterministic if
both remain tied. `seed_majority` means

$$
|C_{ic_i^*}|>S/2.
$$

When every cluster has size at most $S/2$, the status is `pose_multimodal`; the
largest cluster supplies an optional descriptive representative with
`seed_majority=false`.

## 4. Within-target pose reranking

For a reference complex during training, each sampled pose has a geometric label such
as DockQ. Training pairs are formed within the same target:

$$
\mathcal L_{\mathrm{rank}}=
-\sum_t\sum_{(u,v)\in\mathcal E_t}
w_{uv}\log\sigma\!\left(r_\eta(x_u)-r_\eta(x_v)\right),
\qquad Y_u>Y_v.
$$

The objective learns the ordering of pose seeds within one antibody-antigen pair.
Cross-candidate binding order is a separate endpoint evaluated on candidate sets
with matched assay labels.

For a new design, the selected pose is

$$
j_i^*=\operatorname*{arg\,max}_{j\in C_{ic_i^*}}r_\eta(x_{ij}),
\qquad x_i^*=x_{ij_i^*}.
$$

The emitted `pose_score` is a frozen monotone readout of the reranker and ensemble
features and retains its model-specific scale. A `DockQ` field is added when a
reference complex exists and the registered DockQ calculation runs.

> [!example] Selection and evaluation
> Five seeds form clusters of sizes three and two. The size-three cluster is selected.
> Its reranker scores are $(0.4,0.7,0.6)$, so the pose with score $0.7$ is emitted.
> For a benchmark complex, that pose may later receive DockQ $0.31$ against the native
> reference. For a new candidate, DockQ is absent; $0.7$ remains a model score.

The stored antibody-antigen structure benchmarks provide comparison protocols and
document pose-selection performance within their populations. Omniverso results use
the local frozen benchmark and judge manifest. [FoldBench full text](../../literature/full-text/foldbench.md)
[Fromm and Elofsson, full text](../../literature/full-text/fromm-elofsson-abag-structure-prediction.md)

## 5. Epitope registration

For selected pose $x_i^*$, compute the contact set and epitope precision/coverage from
[[Engine/02 Antigen Conditioning]]. The judge reports

$$
(P_E,R_E,\operatorname{EpiF1},\operatorname{contact\_count},
\operatorname{epitope\_provenance}).
$$

When the epitope is a predicted or user-declared patch, these values are placement
descriptors relative to that patch. When a native complex is available, the report
may also carry interface RMSD, ligand RMSD, fraction of native contacts, and DockQ
under the benchmark's exact atom and alignment rules.

### 5.1 F-C2: registration gate

F-C2 uses at least 100 off-epitope designs and 100 confirmed on-epitope references.
The frozen registration rule requires epitope recall at least $0.70$ and contact-set
Jaccard at least $0.50$ on the seed-majority pose. Acceptance requires the one-sided
95% exact-binomial lower limit for off-epitope rejection to reach $0.90$ and the upper
limit for on-epitope rejection to remain at or below $0.10$.

## 6. State-resolved judging

For antigen conformers $A^{(1)},\ldots,A^{(m)}$, run the same seed profile for every
state and define

$$
\Delta_{\mathrm{state}}(a)=
r_{\mathrm{pose}}(a,A^{(\mathrm{intended})})-
\max_{k\ne\mathrm{intended}}r_{\mathrm{pose}}(a,A^{(k)}).
$$

This is a geometric state margin. A binding-selectivity claim requires assays
against both the intended and the unintended states.

### 6.1 F-C3: state-margin validation

F-C3 uses at least 30 target-binder pairs whose targets have two experimentally
resolved states and whose binders have measured state-selectivity labels. It reads the
one-sided 95% target-cluster-bootstrap lower bound on the AUC of
$\Delta_{\mathrm{state}}$. Acceptance requires that lower bound to reach $0.70$.
Per-state poses remain descriptive when the criterion is unmet.

## 7. Candidate-level ranking and assay boundary

Candidate ranking may combine the `pose_score` with a separately qualified
`pair_binding_probability` or `affinity_value` through the typed multi-objective
procedure in [[Engine/03 A-Priori Property Steering]]. The report keeps each component
visible, and every scalar input retains its endpoint type and provenance.

Cross-candidate validation requires a panel in which every candidate was assayed
under the same construct, antigen, concentration or kinetic protocol, and selection
rule. Within-target seed reranking and cross-candidate assay ranking are two
different experiments.

## 8. Bad-admission incidence and yield

Let $A_i=1$ when candidate $i$ passes the computational pose gate, let $Y_i=1$
when the registered external endpoint succeeds, and write $B_i=1-Y_i$. Report

$$
\widehat{\operatorname{BAI}}=\frac1n\sum_{i=1}^{n}A_iB_i,
\qquad
\widehat y_{\mathrm{admit}}=\frac1n\sum_{i=1}^{n}A_i,
$$

$$
\widehat\pi_{\mathrm{bad}\mid\mathrm{admit}}=
\frac{\sum_iA_iB_i}{\sum_iA_i},
\qquad
\widehat y_{\mathrm{good}}=\frac1n\sum_{i=1}^{n}A_iY_i.
$$

The conditional incidence has status `undefined_zero_admissions` when
$\sum_iA_i=0$. Population BAI, admission yield, conditional bad-among-admitted
fraction, and good-candidate yield are reported together.

The evaluation cohort is sampled from $P_{\mathrm{gen}}$, an untouched set drawn
from a frozen generator, steering policy, triage rule, and judge profile. Historical
experimental binders belong to $P_{\mathrm{hist}}$ and support training or
historical performance descriptions.

### 8.1 F-BAI: generator-cohort admission test

F-BAI evaluates 1,000 design-derived, pose-resolved complexes from the frozen
$P_{\mathrm{gen}}$ profile. Its primary statistic is
$n^{-1}\sum_iA_iB_i$, with a fixed-horizon one-sided binomial upper confidence limit.
Acceptance requires the upper limit to be at most $0.10$. Admission yield and the
observed bad-among-admitted fraction accompany the primary statistic. Failed or
missing assays follow the preregistered denominator rule.

## 9. Core validation suite

### 9.1 F-JUDGE: multi-seed judge value

F-JUDGE compares the judge plus learned reranker with native co-folder confidence,
uniform-random ordering, and a qualified single-pose physics ranker on at least 200
training-disjoint benchmark targets deposited after the co-folder cutoff. Target-
cluster bootstrap lower bounds are read for top-1 DockQ and Enrichment@50. Acceptance
requires improvements of at least $(0.05,0.10)$ over native confidence, positive
improvements of at least $0.01$ over random ordering, and non-negative improvements
over the physics ranker on the two respective axes.

### 9.2 F-C1: reranker objective value

F-C1 compares the ranking-trained reranker with a pointwise-regression reranker at
matched capacity, features, training data, and pose ensembles on 200 benchmark
targets. Acceptance requires the one-sided 99% target-cluster-bootstrap lower bounds
to reach $+0.01$ for top-1 DockQ and $+0.02$ for Enrichment@50.

### 9.3 Seed-profile qualification

Candidate seed counts are compared at matched total compute. The report records
oracle-best pose, selected pose, multimodal-cluster rate, latency, memory, and
function evaluations. The development check selects the smallest fixed
$S_{\mathrm{profile}}$ that clears the registered pose margin and F-BAI yield
requirements before release evaluation.

### 9.4 Endpoint-schema check

Co-folder confidence, `pose_score`, DockQ, pair-binding probability, affinity,
pair-specific off-target, and generic polyspecificity occupy distinct schema fields.
The implementation acceptance test confirms that specificity and affinity consumers
read their qualified endpoint fields.

### 9.5 F-C4: offline adaptive-schedule replay

F-C4 replays a candidate schedule over 600 resolved-pose cases, including at least
200 `would_close` labels, against the flat $S=15$ planning comparator. The terminal
report contains population BAI, admission yield, conditional bad-among-admitted
fraction, GPU-hour cost, top-1 DockQ, Enrichment@50, and futility closures. Its
research targets are BAI UCL $\le0.10$, cost reduction $\ge30\%$, DockQ
non-inferiority within $0.02$, and enrichment non-inferiority within $0.05$.
Production continues to use the pre-qualified fixed $S_{\mathrm{profile}}$.

## 10. Fixed-horizon rule

Release-bearing judging uses the fixed seed roster and fixed action sequence. An
offline replay may study early stopping or multi-fidelity allocation on completed
traces. Adaptive observations define a new sampling path, so any future adaptive
profile receives its own calibration, statistical procedure, and untouched
$P_{\mathrm{gen}}$ cohort before admission use.

## 11. Emitted record

| Field | Type |
|---|---|
| `judge_profile_id` | immutable configuration identifier |
| `antigen_state_id` | structure and state provenance |
| `seed_roster` | exact PRNG seeds and generation algorithm |
| `generator_pose_proposal` | optional flow-decoder input or comparison pose; separate provenance |
| `cofold_pose_ensemble` | all fixed-seed cofolder poses, coordinates, masks and per-seed provenance |
| `pose_cluster_id` | selected cluster and membership |
| `pose_multimodal` | boolean |
| `judge_selected_pose` | coordinates, atom masks and selected-ensemble member identifier |
| `pose_score` | model-specific ordinal or calibrated pose score |
| `epitope_metrics` | $P_E$, $R_E$, EpiF1, provenance |
| `native_metrics` | optional; only with an experimental reference |
| `pair_binding_probability` | optional external head; separate provenance |
| `affinity_value` | optional external model or assay; units and conditions required |

## 12. Evidence register

| Topic | Stored original | Approved endpoint and consumer | Implementation acceptance |
|---|---|---|---|
| antibody-antigen pose benchmarking | [1], [2] | source protocols and source-scoped pose-selection difficulty | local runnable benchmark assets and Omniverso results |
| confidence versus cognate discrimination | [3] | source-scoped warning that structural confidence is a poor specificity proxy | a qualified pair-specific off-target model |
| public/proprietary benchmark scope | [4] | source roster and domain-shift context | locally received, licensed, checksum-verified target roster |
| generated-candidate admission incidence | project definition | population BAI consumed by F-BAI | untouched assayed $P_{\mathrm{gen}}$ cohort |

## Evidence register

This subsection lists the fixed-horizon gate names owned by this chapter that admit or withhold engine capability. Full acceptance criteria are recorded in the corresponding entries under [[Data curation & availability/03 Claim approval]] and their computational endpoints are audited in [[Benchmarking/00 Overview]] and [[Error management/00 Overview]].

- F-C1 reranker objective value
- F-C2 registration gate
- F-C3 state-margin validation
- F-C4 offline adaptive-schedule replay
- F-JUDGE multi-seed judge value
- F-BAI generator-cohort admission test

## Recent related work — v13 integration

The following primary sources were integrated in the v13 literature reconciliation. Each source is bound to the specific claim class of this chapter above; scope and reservations remain those of the cited paper and are recorded per-entry in `literature/FULL-TEXT-OBSERVATIONS.md`.

Wu et al. represent each antigen-antibody complex as an attributed heterogeneous graph with 8 distinct edge relation types spanning sequential, internal-spatial, external-spatial, and global connections, and process this graph with multilayer Relation-Aware Equivariant Graph Networks (RA-EGN) to jointly generate CDR sequence and structure. The framework conditions generation on the complete antigen structure rather than a pre-given static epitope, addressing a candidate search space exceeding 20^60 possible CDR sequences, and targets the 3 CDRs (CDR-H1, CDR-H2, CDR-H3) of the heavy-chain variable domain. This bears on complex prediction because it supports the Omniverso claim that pose and epitope registration can be derived from relational graph message passing over the full antigen state rather than from a declared, fixed epitope [5].

RoseTTAFold All-Atom (RFAA) extends complex prediction beyond protein-protein poses by combining sequence-based representations of proteins and nucleic acids with atom-bond graph representations of small molecules within a single three-track network. In blind CAMEO evaluation, RFAA registers high-confidence predictions (PAE Interaction < 10) in 43% of cases, of which 77% achieve ligand RMSD < 2Å, and on cases shared with AutoDock Vina, RFAA reports 32% success versus 8% for Vina. Against the deep-learning docking method DiffDock, RFAA predicts 42% of complexes successfully compared to 38% for DiffDock, and on post-training-cutoff PDB entries RFAA registers 41% success on novel sequence clusters versus 23% on clusters overlapping the training set. These reported benchmarks support the Omniverso claim that complex prediction can generalize to protein-small-molecule and covalently modified assemblies rather than protein-protein poses alone [6].

ProtLiD2 conditions a masked discrete diffusion model on explicit ligand geometry via cross-attention to jointly generate protein sequence and structure tokens, and reports pocket co-design results that bear on complex prediction because they quantify pose accuracy under ligand constraints. The paper reports active-site BB-RMSD reduced from 3.46/3.40 Å for FAIR/PocketGen to 1.97 Å for ProtLiD2, and ligand-aware combined pass rates improved over PocketGen from 14.86% to 59.73%, and from 6.08% to 23.49% under stricter docking thresholds. For whole-protein ligand-conditioned design, ProtLiD2 raises TM-score from 0.672 (Complexa) to 0.802 and pLDDT from 64.55 to 73.00. These reported metrics support the Omniverso claim that pose selection and epitope-adjacent geometry can be evaluated through standardized structural accuracy thresholds analogous to those used in the complex-prediction judge's pose scoring [7].

## References

1. Author list recorded in local corpus header. FoldBench: A low-homology structure benchmark. Local corpus: [foldbench.md](../../literature/full-text/foldbench.md). Note: locally held preprint; external DOI could not be verified in this build.

2. Author list recorded in local corpus header. Antibody-antigen structure prediction: pose recovery vs pose ranking. doi:10.5281/zenodo.17978681 Local corpus: [fromm-elofsson-abag-structure-prediction.md](../../literature/full-text/fromm-elofsson-abag-structure-prediction.md). Note: locally held preprint; external DOI could not be verified in this build.

3. Author list recorded in local corpus header. Discriminating cognate and shuffled antibody-antigen pairs by ipTM. Local corpus: [smorodina-iptm-cognate-discrimination.md](../../literature/full-text/smorodina-iptm-cognate-discrimination.md). Note: locally held preprint; external DOI could not be verified in this build.

4. Author list recorded in local corpus header. SNAC-DB: A structural nanobody and antibody complex database. doi:10.5281/zenodo.15870002 Local corpus: [snac-db.md](../../literature/full-text/snac-db.md). Note: locally held preprint; external DOI could not be verified in this build.

5. Wu L, Lin H, Huang Y, Gao Z, Tan C, Liu Y, et al. Relation-Aware Equivariant Graph Networks for Epitope-Unknown Antibody Design and Specificity Optimization. 2024. arXiv:2501.00013 Local corpus: [raad_2501.00013.md](../../literature/full-text/raad_2501.00013.md).

6. Krishna R, Wang J, Ahern W, Sturmfels P, Venkatesh P, Kalvet I, et al. Generalized biomolecular modeling and design with RoseTTAFold All-Atom. 2024. doi:10.1126/science.adl2528 Local corpus: [rosettafold-all-atom-rfdiffusionaa.md](../../literature/full-text/rosettafold-all-atom-rfdiffusionaa.md).

7. Wei C, Xu F, Sun M, Liu Z, Wang L, Jia T, et al. Ligand-Conditioned Discrete Diffusion for Protein Sequence-Structure Co-Design. 2026. arXiv:2605.27413 Local corpus: [protlid2_2605.27413.md](../../literature/full-text/protlid2_2605.27413.md).
