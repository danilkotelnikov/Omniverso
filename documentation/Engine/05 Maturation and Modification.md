# Maturation and Modification

Maturation is a stochastic editing kernel over the substrate in
[[Engine/01 Generative Substrate]]. Starting from a parent, the kernel corrupts the
declared transported state, integrates the guided field over the remaining master-
clock interval, restores fixed context, decodes, and applies sequence and chemistry
checks. Its public mathematical type is the reproducible proposal kernel
$K_{\mathrm{edit}}$.

```mermaid
flowchart TB
    P["Decoded parent"] --> E["Frozen encoder"]
    E --> U["Partial corruption at u*"]
    U --> G["Guided edit proposal"]
    C["Fixed parent context"] --> G
    G --> D["Restore context and hard decode"]
    D --> Q{"Round gates pass?"}
    Q -->|"yes"| V["Accepted variant"]
    Q -->|"no"| R["Rejected draw"]
    V --> K["Replayable K_edit outcome"]
    R --> K
```

A complete reproducible maturation round is shown in [[figures/prompts/fig-13-model-modules|Figure 13B]].

## 1. Editing contract

Let $m_{\mathrm{res}}$, $e_{\mathrm{res}}$, and $d_{\mathrm{res}}$ be the active,
transported, and sequence design masks from [[Engine/01 Generative Substrate]], with

$$
d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}}.
$$

The packed parent state is $q^{\mathrm{par}}=(x_e^{\mathrm{par}},z_e^{\mathrm{par}})$.
Rows in $m_{\mathrm{res}}\setminus e_{\mathrm{res}}$ are fixed parent or external
context. Rows in $e_{\mathrm{res}}\setminus d_{\mathrm{res}}$ carry transported
coordinates and latents while their amino-acid identities remain clamped. The emitted
variant is

$$
q'\sim K_{\mathrm{edit}}\!\left(
\cdot\mid q^{\mathrm{par}},m_{\mathrm{res}},e_{\mathrm{res}},d_{\mathrm{res}},
\mathcal S,c,u^*,\gamma,\omega
\right),
$$

where $\mathcal S_i$ is the allowed decoded residue set at position $i$, $c$ is
antigen and format context, $u^*$ is the re-entry clock, $\gamma$ names the guidance
configuration, and $\omega$ carries noise and decode seeds. For
$d_{\mathrm{res},i}=0$, $\mathcal S_i$ is the singleton containing the parent
residue. `K_edit` encompasses the declared corruption, guidance, numerical solver,
hard decode, context restoration, and rejection rules. The specification defines a
proposal kernel whose empirical transition law is measured by replay.

All per-residue edit profiles use `CONTEXT_ANCHORED`. The context frame is the
registered antigen frame when an antigen pose exists; otherwise the frame is a
deterministic parent-framework frame. An `UNANCHORED_MONOMER` parent is expanded
from its intrinsic basis, placed in that parent frame, and re-encoded as
`CONTEXT_ANCHORED` before a residue mask is applied. The construction retains
translation relative to the antigen and gives every transported residue an explicit
three-coordinate block. The editing density has dimension $11n_e$; fixed context
rows remain outside its base law, loss, velocity, and divergence.

Every position is addressed by the numbering contract in
[[Engine/08 Immunoglobulin Contract and Nanobody Constraints]]. Raw string offsets
serve as tensor indices; canonical chain-position labels define edit masks.

### 1.1 Format profiles

| Profile | $d_{\mathrm{res}}$: sequence design | $e_{\mathrm{res}}$: transported geometry | $m_{\mathrm{res}}\setminus e_{\mathrm{res}}$: fixed context | Additional gate |
|---|---|---|---|---|
| `VHH_CDR_EDIT` | selected VHH CDR positions | design positions plus registered peptide-seam neighbors | remaining framework and registered scaffold positions | VHH scaffold and cysteine ledger |
| `FV_CDR_EDIT` | selected VH/VL CDR positions | design positions plus registered peptide-seam neighbors | frameworks, chain register, and protected interface anchors | assembled VH/VL pairing and pose |
| `FRAMEWORK_HUMANIZE` | explicitly listed framework positions | design positions plus registered local geometry neighbors | all other positions and parental CDRs | humanness plus parental binding-mode retention |
| `LIABILITY_REPAIR` | residues in one registered liability window | design window plus registered local geometry neighbors | all remaining residues | liability removal and introduced-liability gate |

Profile-specific protected sites come from the campaign scaffold record. Paired Fv
uses its own protected set for the VH-VL interface.

## 2. Partial corruption on the master clock

The schedules $t_x(u)$ and $t_z(u)$ are those used to train the flow. Choose one
$u^*\in(0,1)$ and sample base noise $(x_e^0,z_e^0)$ in $\mathbb R^{11n_e}$. On the
packed transported state,

$$
x_{e,u^*}=
(1-t_x(u^*))x_e^0+t_x(u^*)x_e^{\mathrm{par}},
$$

$$
z_{e,u^*}=
(1-t_z(u^*))z_e^0+t_z(u^*)z_e^{\mathrm{par}}.
$$

One master re-entry clock keeps the edit trajectory on the registered sampling curve.
Backbone and latent corruption still differ through the two schedules. Selecting an
arbitrary pair $(t_x^*,t_z^*)$ outside the schedule curve is an experimental off-
trajectory mode and carries a separate identifier.

> [!example] Re-entry under the geometry-leading schedule
> For $t_x(u)=2u-u^2$, $t_z(u)=u^2$, and $u^*=0.75$, the parent contributes
> $t_x=0.9375$ of the editable coordinate endpoint and $t_z=0.5625$ of the editable
> latent endpoint. Sequence identities can change at $d_{\mathrm{res}}$ positions;
> $e_{\mathrm{res}}\setminus d_{\mathrm{res}}$ retains parent identities while its
> geometry follows the transported path.

### 2.1 Fixed-context assembly

After each solver step, the packed state is expanded into full storage by

$$
\operatorname{Assemble}_{e,c}(q_e)_i=
\begin{cases}
\operatorname{Unpack}(q_e)_i,&e_{\mathrm{res},i}=1,\\
c_i,&m_{\mathrm{res},i}=1,\ e_{\mathrm{res},i}=0,\\
0,&m_{\mathrm{res},i}=0.
\end{cases}
$$

The operation inserts conditioning data; it leaves the transported measure on
$\mathbb R^{11n_e}$ unchanged. Hard decode enforces $s_i\in\mathcal S_i$ and
therefore restores the parent identity throughout
$m_{\mathrm{res}}\setminus d_{\mathrm{res}}$. Atom-mask, bond, chirality, assembly,
and profile checks determine acceptance.

The mask-boundary seam check evaluates peptide-bond geometry, local clashes,
torsions, and continuous decoder residuals in a fixed window around every
$e_{\mathrm{res}}$ and $d_{\mathrm{res}}$ boundary.

## 3. Mutation-budget controller

For a grid of $u^*$ values, decode $R$ unguided proposals for each calibration parent
and estimate

$$
\widehat k(u^*;L,p)=
\frac1R\sum_{r=1}^{R}
d_H\!\left(s^{(r)}|_{d_{\mathrm{res}}},s^{\mathrm{par}}|_{d_{\mathrm{res}}}\right),
$$

conditioned on editable length $L$ and format profile $p$. The controller receives a
requested expected budget $k$ and interpolates the monotone calibration curve when
one exists.

An exact integer budget is a different mode. It accepts only decodes with

$$
d_H(s'|_{d_{\mathrm{res}}},s^{\mathrm{par}}|_{d_{\mathrm{res}}})=k
$$

and reports rejection rate. The words `expected_budget` and `exact_budget` therefore
refer to different algorithms.

An iso-$k$ contour may fail to exist for three reasons: only one master-clock curve
is active, the decoded edit count is non-monotone, or the requested $k$ lies
outside the observed range. In each case the controller returns
`budget_unavailable` and reports the realised edit-count distribution.
Interpolation is restricted to the calibration grid.

### 3.1 Budget fidelity (F-M4)

On held-out parents, F-M4 reports mean absolute error, bias, standard deviation, tail
probabilities $\Pr(K_{\mathrm{real}}>k+\delta)$, and results by editable-length and
format stratum. Acceptance requires the per-cell deviation UCL to meet
$\tau_k=\max\{1,0.2k\}$ and exact monotonicity/invertibility over each qualified
length band, using 300 parents per length decile and registered $k$.

## 4. Guided editing

Guidance follows the endpoint and preconditioning contracts in
[[Engine/03 A-Priori Property Steering]]. For an affinity change model, Omniverso
uses the standard sign

$$
\Delta\Delta G=\Delta G_{\mathrm{variant}}-\Delta G_{\mathrm{parent}},
$$

so negative $\Delta\Delta G$ predicts stronger binding under the same thermodynamic
convention. A model that predicts $\Delta\log_{10}K_D$ emits that endpoint with molar
units under the name `delta_log10_KD`.

The affinity utility can be

$$
U_{\mathrm{aff}}=-\widehat{\Delta\Delta G},
$$

and the guided update is

$$
\Delta_{\mathrm{guide}}=
\operatorname{TrustCap}_{G_\phi(q;c)}\!\left(
G_\phi(q;c)^{-1}\nabla_q U_{\mathrm{aff}}
\right)
$$

on packed $e_{\mathrm{res}}$ axes, with sequence-derived utility gradients entering
through $d_{\mathrm{res}}$ logits. Pose, pair-binding, affinity, generic
polyspecificity, and pair-specific off-target scores retain the types defined in
[[Engine/03 A-Priori Property Steering]].

Writing $\Delta_{\mathrm{guide}}=(\Delta_x,\Delta_z)$ in master-time units, the edit
solver first assembles the schedule-scaled base field and then adds the registered
block guidance gain:

$$
\frac{d}{du}
\begin{bmatrix}x_e\\z_e\end{bmatrix}
=
\begin{bmatrix}
\dot t_x(u)v_\theta^x\\
\dot t_z(u)v_\theta^z
\end{bmatrix}
+
\begin{bmatrix}
\kappa_x(u)I&0\\
0&\kappa_z(u)I
\end{bmatrix}
\Delta_{\mathrm{guide}}.
$$

The schedule derivatives act once on the base heads. The master-time gains
$\kappa_x,\kappa_z$ act once on the capped guidance direction and are stored with
the edit profile. The scalar-gain case sets $\kappa_x=\kappa_z=\kappa$ and recovers
the controlled-field convention in [[Error management/03 Numerical and interface contracts]] §7.1.

The fixed context assembly from §2.1 is applied after each accepted solver step.

### 4.1 Guidance calibration over re-entry depth

A property model trained only on completed molecules may be unreliable on partially
corrupted states. The guidance-depth check evaluates each proposed schedule on a
frozen grid of $u^*$ values. For matched guided and unguided edits it measures:

- agreement between continuous-decoder and hard-decoder score changes;
- independent ranker or assay enrichment;
- chemical-validity and mask-boundary failure rates;
- parent-pose retention; and
- diversity at the requested mutation budget.

A schedule is active over the $u$ interval that clears every check. Soft-to-hard
disagreement routes the descriptor to finished-design triage through F-Dev.

## 5. Mutation supply and lineage scope

### 5.1 Uniform amino-acid proposal

The default editor proposes amino-acid changes at $d_{\mathrm{res}}$ positions
through the learned latent kernel. Its endpoint type is `amino_acid_edit_proposal`;
biological somatic-hypermutation rates belong to a nucleotide-context profile.

### 5.2 S5F nucleotide proposal (F-M5)

The S5F branch schema applies when the parent has an observed nucleotide sequence,
a declared species and chain class within the admitted model scope, and a lineage
context compatible with the analysis. For nucleotide position $i$ and substitution
$b\to b'$,

$$
Q_{\mathrm{S5F}}(i,b\to b')\propto
\mu_{\mathrm{mut}}(c_5(i))\,\sigma(b\to b'\mid c_5(i))
\exp\{\gamma U(\operatorname{translate}(s_{\mathrm{nt}}^{i\to b'}))\}.
$$

$\mu_{\mathrm{mut}}$ and $\sigma$ describe mutation supply; $U$ describes model
selection. Stops, frameshifts, forbidden cysteine changes, and protected residues
receive zero admissible weight. F-M5 activates production after the exact motif
assets, source scope, and fixed-horizon comparison against uniform targeting are
registered. A reverse-translated protein sequence carries status
`nucleotide_context_unobserved`. The stored S5F original supports the context-
dependent targeting/substitution construction within its stated lineage scope.
[Yaari et al., full text](../../literature/full-text/yaari-s5f-shm-targeting.md)

Production uses the uniform amino-acid proposal in §5.1 until F-M5 clears.

## 6. Holding the framework and revising it deliberately

### 6.1 Amino-acid reference reversion (F-M6)

When only protein sequence is available, the reference tool in
[[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] may return a nearest
translated V reference. An edit toward that sequence is named
`aa_reference_reversion`; exact germline-allele and V(D)J-lineage fields require
observed nucleotide evidence.

For candidate reversion set $R$, the constrained selection problem is

$$
\max_{S\subseteq R,\ |S|\le k_R}
U_{\mathrm{human}}(X_S)
\quad\text{subject to}\quad
\begin{cases}
\operatorname{PosePass}(X_S)=1,\\
\widehat{\Delta\Delta G}(X_S)\le\delta_G,\\
\operatorname{LiabilityPass}(X_S)=1.
\end{cases}
$$

Single-site greedy selection is a heuristic because mutation effects may interact.
The implementation runs exact enumeration for small $|R|$, a registered beam width
for larger sets, and a final joint evaluation of the assembled subset. Beam results
carry `search_method=bounded_beam` and the explored-state count.

F-M6 evaluates at least 100 held-out parents under one registered affinity assay.
Acceptance requires the lower parent-cluster-bootstrap endpoint for median OASis gain
to reach $0.05$, the exact-binomial lower endpoint for measured-affinity
non-inferiority to reach $0.90$, and exact enumeration to find zero newly introduced
structure-adjudicated liabilities.
[BioPhi and OASis full text](../../literature/full-text/PMC8837241.xml)

### 6.2 Hard and soft preservation

Hard preservation covers chain register, sequence identities outside
$d_{\mathrm{res}}$, coordinates outside $e_{\mathrm{res}}$, disulfide topology,
required scaffold positions, and atom/chemistry validity. Soft preservation may
penalize movement from the parent:

$$
\delta_G(X,X^{\mathrm{par}})=
\sqrt{\Delta q^\top G_\phi(q^{\mathrm{par}};c)\Delta q}.
$$

This local, parent-anchored quadratic cost carries a directed parent-to-variant
interpretation.

## 7. Liability-aware editing

### 7.1 Introduced-liability gate (F-M7)

Every hard-decoded proposal is scanned by
[[Engine/09 Liability, Immunogenicity and Glycan Channels]]. Introduced motifs are
tracked separately from inherited motifs:

$$
\mathcal L_{\mathrm{new}}(X',X^{\mathrm{par}})=
\mathcal L(X')\setminus\mathcal L(X^{\mathrm{par}}).
$$

Sequence motifs nominate structure-context checks; structure-confirmed liabilities
drive rejection according to the campaign profile. The Sydow primary study supports
the interpretation of Asn/Asp sequence motifs in structural context under its tested
stress conditions.
[Sydow et al., full text](../../literature/full-text/sydow-asn-asp-degradation-sites.md)

F-M7 reads the one-sided binomial UCL of structure-confirmed CDR liabilities absent
from the parent across 500 accepted variants; acceptance requires UCL $\le0.02$ and
reports rejection yield. Generic polyspecificity is also re-evaluated after each
accepted round as a candidate-level measurement. Pair-specific off-target evaluation
uses its own panel.
[Harvey et al., full text](../../literature/full-text/harvey-psr-polyreactivity.md)

## 8. Alternating proposal kernels

The editor may alternate two proposal kernels:

1. `K_structure`: partial-noise flow editing of the packed $e_{\mathrm{res}}$ state under antigen context;
2. `K_sequence`: fixed-backbone categorical or inverse-folding proposals followed by
   side-chain reconstruction.

After either proposal, the same hard decoder, format profile, pose judge, typed
affinity model, cross-reactivity instrument, and liability gates are applied. The
alternation is a heuristic over a constrained design space. Each accepted round
stores the parent, proposal kernel, seeds, rejected alternatives, and every endpoint
value.

### 8.1 Fixed-schedule replay (F-M8)

F-M8 compares the fixed schedule with a candidate evidence-allocated schedule on at
least 200 held-out parents at matched judge calls. It reports band-membership yield
and F-M4 budget fidelity. The research targets are yield improvement $\ge0.08$ and
retained F-M4 fidelity. The production schedule remains fixed for every F-M8 result.

## 9. Portfolio maturation

For a starting set $\mathcal B_0=\{X_1^0,\ldots,X_r^0\}$, define

$$
\mathcal B^*=\operatorname*{arg\,max}_{\mathcal B\in\mathcal N(\mathcal B_0)}
F_{\mathrm{portfolio}}(\mathcal B;\mathcal T)
-\lambda_{\mathrm{drift}}\sum_{i=1}^{r}
\delta_G(X_i,X_i^0).
$$

$F_{\mathrm{portfolio}}$ may reward target coverage and non-overlapping escape
profiles, while applying clone-level hard gates. For a multispecific construct, the
assembled molecule is re-evaluated after arm editing for steric compatibility, chain
pairing, avidity, and product behavior.

## 10. Evaluation

### 10.1 AbBiBench track

The stored AbBiBench manuscript defines affinity-ranking and optimization tasks.
The track activates with its dataset objects, license, split manifest, and assay
semantics. Whole-complex and CDR-only scores remain separate fields.
[AbBiBench full text](../../literature/full-text/abbibench_2506.04235.md)

### 10.2 Maturation acceptance (F-MAT)

On held-out parents with measured affinity, compare matured candidates with the
parent and a registered edit baseline. The co-primary endpoints are:

1. assay-confirmed change in the registered affinity quantity under matched
   conditions;
2. retained target pose and epitope registration;
3. pair-specific off-target margin on a held-out panel;
4. generic polyspecificity response;
5. exact and expected mutation-budget fidelity;
6. introduced-liability and scaffold compliance; and
7. diversity of accepted variants by parent cluster.

The parent is the statistical unit. Thresholds, sample counts, assay conditions,
missing-data handling, and cluster-bootstrap margins are registered before results
are read. Computational shortlist yield and assay success are reported as different
endpoints.

The registered F-MAT row has three arms. F1 requires both computational-shortlist
yield-difference lower endpoints, versus parent and comparator, to reach
$\delta_{\mathrm{yield}}>0$. F2 requires both whole-complex AbBiBench Spearman-
difference lower endpoints to exceed zero after the assets clear. F3 requires every
emitted humanness and developability value to meet $\tau_H$ and $\tau_D$. F-M4 through
F-M8 carry the budget, S5F, reversion, introduced-liability, and schedule rows.

### 10.3 Mask-boundary seam check

The seam check compares mask-boundary geometry with the same windows in unedited parents and
unconstrained decodes. It reports peptide-bond length/angle deviations, Ramachandran
outliers, clashes, decoder residuals, and rejection rate. A failing mask/profile
combination is disabled.

### 10.4 Fixed rounds

The number of rounds, mutation budgets, guidance schedules, and judge budgets are
fixed before release-bearing evaluation. Adaptive stopping may be explored by replay
over completed traces as an offline engineering comparison. A separately registered
sequential procedure defines any future adaptive consumer.

## 11. Evidence register

| Topic | Stored original | Approved endpoint and consumer | Implementation acceptance |
|---|---|---|---|
| antibody affinity benchmark | [1] | benchmark task and source-reported evaluation protocol | `unavailable_assets`; activate with local dataset objects, license, split, and runnable manifest |
| nucleotide SHM context | [2] | context-dependent mutation-supply construction in the source scope | `unavailable_assets`; activate F-M5 with exact motifs and fixed-horizon comparison |
| structural chemical liabilities | [3] | structure-aware Asn/Asp motif interpretation in the tested conditions | calibrate each additional chemistry and formulation condition |
| generic polyspecificity | [4] | candidate-level PSR endpoint | retain a separate pair oracle for named off-targets |
| amino-acid germline analysis | [5] | IgBLAST algorithmic context | use observed nucleotide input for allele, V(D)J, and lineage fields |
| scaffold-specific humanization substitutions | project profile schema | profile-bound edit constraints | attach primary scaffold experiment, exact construct scope, and F-VHH |

## Evidence register

This subsection lists the fixed-horizon gate names owned by this chapter that admit or withhold engine capability. Full acceptance criteria are recorded in the corresponding entries under [[Data curation & availability/03 Claim approval]] and their computational endpoints are audited in [[Benchmarking/00 Overview]] and [[Error management/00 Overview]].

- F-M4 budget fidelity
- F-M5 S5F nucleotide proposal
- F-M6 amino-acid reference reversion
- F-M7 introduced-liability gate
- F-M8 fixed-schedule replay
- F-MAT maturation acceptance

## Recent related work — v13 integration

The following primary sources were integrated in the v13 literature reconciliation. Each source is bound to the specific claim class of this chapter above; scope and reservations remain those of the cited paper and are recorded per-entry in `literature/FULL-TEXT-OBSERVATIONS.md`.

AbDPO fine-tunes a pre-trained conditional diffusion model over CDR sequences and structures using a residue-level decomposed energy preference, applying gradient surgery to mitigate conflicts between attraction and repulsion energy terms during post-hoc optimization of already-sampled antibodies [6]. The method operationalizes a steric clash as van der Waals radii overlap exceeding 0.6Å, giving a quantitative chemistry-check criterion distinct from likelihood-based metrics such as amino-acid recovery. This decomposed-energy fine-tuning procedure bears on the maturation and modification kernel because it demonstrates that post-hoc, energy-guided editing of decoded CDR structures can be formalized as a preference-optimization step layered on a frozen generative substrate rather than as retraining of the base model. The reported clash threshold offers a concrete criterion applicable to round-gate validation of edited variants within such a kernel.

Germline absorbing diffusion replaces the masked-token absorbing state of standard discrete diffusion with the germline sequence itself, restricting the learned trajectory to germline-to-observed somatic variation rather than V(D)J recombination statistics. This substitution raises non-germline residue prediction accuracy from 26% to 46% on held-out antibody sequences, approaching the reported upper bound set by biological variability. In a directed-evolution task optimizing Emibetuzumab affinity for HGFR, classifier-guided sampling under this absorbing process yields designs with 48% higher Boltz-2 predicted antibody-antigen complex scores on average. These results support the Omniverso claim that maturation kernels which restore fixed parent context and clamp germline-consistent identities can model somatic variation while mitigating germline memorization bias [7].

Xue et al. adapt Direct Preference Optimization to protein sequence design by introducing Residue-level Designability Preference Optimization (ResiDPO), which decouples the DPO loss per residue using AlphaFold pLDDT as the reward signal, prioritizing preference reward at low-pLDDT residues and KL regularization at high-pLDDT residues. Fine-tuning LigandMPNN with ResiDPO to produce EnhancedMPNN raises in silico design success rate on an enzyme design benchmark from 6.56% to 17.57%, against a reported RFDiffusion+ProteinMPNN baseline of approximately 3%, and yields an approximately 2-fold improvement in binder design success rate. This supports the Omniverso claim that maturation kernels can be refined post hoc by preference-based fine-tuning toward structural designability rather than sequence recovery alone, without discarding already well-folded regions of a candidate [8].

Ahmed et al. report that greedy-decoding GNN baselines for CDR-H3 design collapse to an effective vocabulary (Veff) of 3.0-5.5 against a native Veff of approximately 15.5, and that their EvoStruct adapter, which cross-attends a frozen ESM-2 language model to an E(3)-equivariant GNN's structural context, improves sequence recovery by 16% and reduces perplexity by 43% relative to the best GNN baselines while recovering 2.3x greater amino-acid diversity [9]. This bears on §Maturation and Modification because the sequence design mask $d_{\mathrm{res}}$ and allowed residue set $\mathcal S_i$ in the editing contract govern exactly the CDR-H3 decoding step where such vocabulary collapse is reported to occur. The finding supports the Omniverso claim that maturation kernels drawing on evolutionary substitution priors, rather than structure-only decoders trained de novo, are needed to avoid degenerate amino-acid usage at decode time.

Aiki-GeNano implements a three-stage language-model alignment pipeline—supervised fine-tuning, Direct Preference Optimization, and Group Reward-Decoupled Policy Optimization (GDPO)—that integrates developability signals directly into epitope-conditioned nanobody generation rather than applying them as a post-hoc filter. Trained on 1.35 million nanobody-epitope pairs across 65 target epitopes and refined with 522,800 DPO preference pairs, the GDPO(DPO) checkpoint raises predicted mean melting temperature by 6.6 °C over the supervised baseline and halves isomerization-motif severity. Generated sequences differ from the nearest training sequence by a mean of 8.1-9.0 amino acids out of 126, indicating that the reward-optimized policy produces edited variants proximal to, but distinct from, parent sequences. This supports the Omniverso claim that maturation and modification can embed developability optimization within the generative editing kernel itself rather than as a downstream sequence-and-chemistry check [10].

ConformAb designs antibody sequences via a guided discrete diffusion model with masking noise, jointly trained with six CDR-specific canonical-conformation classifiers to steer generation toward the seed's CDR canonical classes during a maturation-style edit of the lead sequence. Wet-lab testing across three antigen targets reports binding rates of 15-60% using fewer than 100 designs per target, with a 3-5x improvement in binding affinity over the seed for two of the three targets, achieved without target-specific training data. ConformAb-predicted canonical classes agree with ABB2 structural assignments at ≥95% for H1, H2, L1, and L2, and at 86% and 90% for H3 and L3 respectively, indicating that the edit preserves the seed's CDR backbone conformation during sequence mutation. This supports the Omniverso claim that a maturation kernel can propose edited sequence variants that retain declared transported CDR loop structure while improving affinity in data-scarce, one-shot lead-optimization settings [11].

ProteinGuide reframes masked language models and order-agnostic autoregressive models as discrete-state diffusion processes, enabling predictor guidance to steer an inverse-folding or sequence model toward a specified property without retraining the pretrained generative model. In an experimental maturation cycle on the adenine base editor TadA, the authors assay a first library of 2,000 variants (mean log enrichment -0.28±0.01), train a classifier on those measurements, and use it to guide a second library of 2,000 variants (mean log enrichment 0.66±0.02). This two-round design supports the Omniverso claim that maturation proceeds as a guided edit proposal restored against fixed parent context and gated by round acceptance criteria, because the classifier-guided round functions as the guided field steering K_edit toward higher-activity variants [12].

## References

1. Zhao X, Tang Y, Singh A, Cantu VJ, An K, Lee J, et al.. AbBiBench: A Benchmark for Antibody Binding Affinity Maturation and Design. 2025. arXiv:2506.04235 Local corpus: [abbibench_2506.04235.md](../../literature/full-text/abbibench_2506.04235.md).

2. Yaari G, Vander Heiden JA, Uduman M, Gadala-Maria D, Gupta N, Stern JNH, et al.. Models of Somatic Hypermutation Targeting and Substitution Based on Synonymous Mutations from High-Throughput Immunoglobulin Sequencing Data. Frontiers in Immunology. 2013. doi:10.3389/fimmu.2013.00358 Local corpus: [yaari-s5f-shm-targeting.md](../../literature/full-text/yaari-s5f-shm-targeting.md).

3. Sydow JF, Lipsmeier F, Larraillet V, Hilger M, Mautz B, Mølhøj M, et al.. Structure-Based Prediction of Asparagine and Aspartate Degradation Sites in Antibody Variable Regions. PLoS ONE. 2014. doi:10.1371/journal.pone.0100736 Local corpus: [sydow-asn-asp-degradation-sites.md](../../literature/full-text/sydow-asn-asp-degradation-sites.md).

4. Author list recorded in local corpus header. Polyreactivity assay reagent for antibody profiling. Local corpus: [harvey-psr-polyreactivity.md](../../literature/full-text/harvey-psr-polyreactivity.md). Note: locally held preprint; external DOI could not be verified in this build.

5. J Y, N M, TL M, JM O. IgBLAST: an immunoglobulin variable domain sequence analysis tool. Nucleic acids research. 2013. doi:10.1093/nar/gkt382 PMC3692102 Local corpus: [PMC3692102.xml](../../literature/full-text/PMC3692102.xml).

6. Zhou X, Xue D, Chen R, Zheng Z, Wang L, Gu Q. Antigen-Specific Antibody Design via Direct Energy-based Preference Optimization. 2024. arXiv:2403.16576 Local corpus: [abdpo_2403.16576.md](../../literature/full-text/abdpo_2403.16576.md).

7. Sanders J, Giancardo L, Guo L, Zhao Y, Sonmez K, Cheng N, et al. Conditional generation of antibody sequences with classifier-guided germline-absorbing discrete diffusion. 2026. arXiv:2605.06720 Local corpus: [germline-absorbing-diffusion_2605.06720.md](../../literature/full-text/germline-absorbing-diffusion_2605.06720.md).

8. Xue F, Kubaney A, Guo Z, Min JK, Liu G, Yang Y, et al. Improving Protein Sequence Design through Designability Preference Optimization. 2025. arXiv:2506.00297 Local corpus: [residpo_2506.00297.md](../../literature/full-text/residpo_2506.00297.md).

9. Ahmed M, Lee S, Khayaz U, Patterson M. EvoStruct: Bridging Evolutionary and Structural Priors for Antibody CDR Design via Protein Language Model Adaptation. 2026. arXiv:2605.21485 Local corpus: [evostruct_2605.21485.md](../../literature/full-text/evostruct_2605.21485.md).

10. Meda RS, Doshi J, Iyer E, Shastry S, Mysore V. Aiki-GeNano: Multi-Stage Preference Optimization for Generative Design of Developable Nanobodies. 2026. doi:10.64898/2026.04.28.721526 Local corpus: [aiki-genano.md](../../literature/full-text/aiki-genano.md).

11. Sinha I, Stanton S, Lillington S, Robinson SA, Nerli S, Zadorozhny K, et al. CDR Conformation Aware Antibody Sequence Design with ConformAb. 2025. doi:10.1101/2025.11.12.688095 Local corpus: [conformab.md](../../literature/full-text/conformab.md).

12. Xiong J, Gaur I, Lukarska M, Nisonoff H, Oltrogge LM, Savage DF, et al. ProteinGuide: On-the-fly property guidance for protein sequence generative models. 2025. arXiv:2505.04823 Local corpus: [proteinguide_2505.04823.md](../../literature/full-text/proteinguide_2505.04823.md).
