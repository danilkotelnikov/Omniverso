# Antigen Conditioning

The antigen channel exposes a residue-level description of a protein or peptide
epitope to the generative state in [[Engine/01 Generative Substrate]]. It predicts a
soft contact plan and then exposes the chemistry of the selected antigen residues to
the decoder. Geometry and chemistry share one interface: the plan states where a
contact may occur, and residue features state which interactions that contact can
support.

The executable antigen schemas are:

| Schema | Input | Required geometry | Status |
|---|---|---|---|
| `PROTEIN_EPITOPE` | one or more protein chains and an epitope residue set | residue frames and heavy atoms | active specification |
| `PEPTIDE_EPITOPE` | peptide chain and epitope residue set | residue frames where defined; fragment fallbacks at termini | active specification |
| `GLYCOPROTEIN_EPITOPE` | protein plus registered glycan scenarios | protein geometry and glycan ensemble | conditional on F-GLY |
| `SMALL_MOLECULE` | atom-and-bond graph | element, charge, bond order, stereochemistry | status `unavailable`; acceptance requires a separate schema and ligand-bearing validation set |

The fourth row is an interface boundary. Hapten conditioning requires atom, bond,
charge, and stereochemical tokens from a ligand schema.

```mermaid
flowchart TB
    A["Epitope and provenance"] --> T["Invariant residue tokens"]
    T --> C["Predicted contacts C_pred"]
    T --> M["Plan-gated chemistry"]
    C --> M
    Q["Editable antibody state q"] --> F["Context-anchored flow"]
    M --> F
    F --> P["Pose proposal"]
    P --> J["Independent pair judge"]
```

The registered epitope interface is shown in [[figures/prompts/fig-09-antigen-interface|Figure 9A–B]], with contact-object separation in [[figures/prompts/fig-10-contact-uot|Figure 10A]].

## 1. Conditioning contract

Let $A$ denote the complete antigen structure, $E\subseteq V_A$ the requested
epitope, $F$ the fixed antibody context, and $X$ the generated antibody state. Let
$C_{\mathrm{pred}}\in[0,1]^{|R_{\mathrm{CDR}}|\times |E|}$ be the predicted soft
paratope-epitope contact plan and $\chi_E(A)$ the chemical features of the epitope
residues. Omniverso defines

$$
p_\theta(X\mid A,E,F)
=\int p_\theta\!\left(X\mid C_{\mathrm{pred}},\,
C_{\mathrm{pred}}\odot\chi_E(A),\,F\right)
p_\theta(C_{\mathrm{pred}}\mid A,E,F)\,dC_{\mathrm{pred}}.
$$

The integral uses Lebesgue measure on the active entries of
$[0,1]^{|R_{\mathrm{CDR}}|\times|E|}$ under the registered residue masks. A different
plan parameterization must declare its base measure and change-of-variables rule.

Antigen-conditioned generation uses the `CONTEXT_ANCHORED` profile from
[[Engine/01 Generative Substrate]]. The random state $q=(x_e,z_e)$ is packed over the
transported antibody mask $e_{\mathrm{res}}$; antibody rows in
$m_{\mathrm{res}}\setminus e_{\mathrm{res}}$ and every antigen row are conditioning
data. The sequence-design mask $d_{\mathrm{res}}\preceq e_{\mathrm{res}}$ controls
which antibody identities may change. This contract retains antibody translation in
the registered antigen frame.

$C_{\mathrm{pred}}\odot\chi_E(A)$ denotes the following plan-gated antigen operator. For antibody
position $i$, the gated message is

$$
g_i=\sum_{j\in E} C_{\mathrm{pred},ij}\,\chi_j(A).
$$

This factorisation lets charge, polarity, hydrogen-bonding geometry, and side-chain
orientation reach the residue decoder at proposed contacts. It also gives the contact
plan a testable role. The primary model excludes an ungated global antigen embedding,
which would let target identity bypass the plan.

> [!example] Geometry and chemistry carry complementary information
> Suppose the plan assigns antibody position 105 to antigen residue 42 with weight
> $0.8$. If residue 42 is aspartate, its gated token carries a negative charge and
> carboxylate geometry. The decoder can then compare a lysine-like and a glutamine-like
> paratope proposal. The same incidence matrix paired with a phenylalanine token gives
> a different chemical problem even though the planned contact location is unchanged.

### 1.1 Epitope provenance

Every epitope record carries one of the following provenance types:

| `epitope_provenance` | Required payload | Interpretation |
|---|---|---|
| `experimental_contact` | structure identifier, chains, atom cutoff, residue map | contact set extracted from an experimental complex |
| `experimental_mapping` | assay, construct, residue-resolution map, uncertainty | experimentally mapped region that may be coarser than atomic contacts |
| `computational_pose` | pose model and version, input structures, confidence fields | contact set computed from a labeled pose |
| `predicted_patch` | predictor and version, threshold, calibration cohort | external surface prior |
| `user_declared_patch` | author, residue identifiers, structure version | operator-specified design region |

These types remain distinct in training and evaluation. A predicted patch defines a
design condition; native-contact metrics require a solved reference complex. The
CHIMERA Bench original provides a complete example of epitope-conditioned complex
curation and leakage-aware evaluation; Omniverso thresholds come from the registered
project gates.
[Ahmed et al., full text](../../literature/full-text/chimera-bench_2603.13431.md)

## 2. Contact geometry and epitope registration

For a decoded antibody pose $R$ and antigen $A$, define the contacted antigen
residues over the **full admitted variable domain** $R_{V}$, not the loops alone:

$$
\mathcal C(R,A)=\left\{j\in V_A:
\min_{i\in R_{V}}\min_{a\in H(i),\,b\in H(j)}
\|x_{ia}-X_{jb}\|_2<d_c\right\},
$$

where $H(i)$ is the set of present heavy atoms and $d_c$ is fixed in the evaluation
manifest. Epitope precision, coverage, and their harmonic mean are

$$
P_E=\frac{|\mathcal C\cap E|}{|\mathcal C|},\qquad
R_E=\frac{|\mathcal C\cap E|}{|E|},\qquad
\operatorname{EpiF1}=\frac{2P_ER_E}{P_E+R_E}.
$$

The scope is $R_{V}$ rather than $R_{\mathrm{CDR}}$ because framework residues
contact antigen often enough to change the verdict, and a CDR-only footprint is
blind to exactly the miss the gate exists to catch. Take an intended epitope of ten
residues, a candidate whose loop contacts cover all ten, and framework contacts on
ten further antigen residues outside $E$. A CDR-only footprint returns
$P_E=R_E=\operatorname{EpiF1}=1$ — a perfect placement score for a candidate whose
true footprint is half outside the requested patch. Over $R_{V}$ the same pose
returns $P_E=1/2$ and $\operatorname{EpiF1}=2/3$. Single-domain formats make this acute. Across 345 non-redundant single-domain
complexes, ten framework positions each appear in at least 10% of
interaction-defined paratopes, led by position 66 at 50.4%, then 52 at 31.6%,
55 at 27.2% and 42 at 24.1% [7]. Framework participation is therefore pervasive
rather than incidental, and the VHH format is the one this project prioritises.

The loop-restricted quantity remains available as a **separate** reported metric,
$\operatorname{EpiF1}^{\mathrm{CDR}}$, computed by substituting
$R_{\mathrm{CDR}}$ for $R_{V}$. It is diagnostic only and is never the admission
criterion. Training labels, the contact target of
[[Engine/04 Interface-JEPA Predictive Layer]] §1.1, and F-EPI must use one identical
residue scope, atom mask and cutoff $d_c$; the pair scope there is $V_B$, which is
$R_{V}$ under this definition, and the two were inconsistent before this revision.

A zero denominator returns zero. These quantities describe placement in a structure
proposal; they become native-pose metrics only when $E$ and the reference geometry
originate in an experimental complex. Their endpoint type is `epitope_metrics`,
consumed by F-EPI and the complex judge. Binding, affinity, and specificity use their
own typed assays.

> [!example] Precision and coverage answer different questions
> Let $|E|=10$. A predicted complex contacts eight antigen residues, six of which lie
> in $E$. Then $P_E=6/8=0.75$, $R_E=6/10=0.60$, and
> $\operatorname{EpiF1}=0.667$. The design is concentrated on the requested patch but
> leaves four requested residues untouched. Thresholds belong to a registered
> campaign profile; the numbers in this example are arithmetic only.

The contact plan can be supervised against the binary matrix

$$
Y_{ij}=\mathbb 1\!\left[
\min_{a\in H(i),b\in H(j)}\|x_{ia}-X_{jb}\|_2<d_c\right]
$$

for experimental complexes. Pseudo-labeled poses use a separate target type and a
separate loss weight and retain the `computational_pose` target type throughout
training and evaluation.

## 3. Antigen residue encoder

Each epitope residue $j$ contributes an invariant token. For atom slot
$\xi\in\{N,C,O,C_\beta\}$,

$$
h_{j\xi}=\left[
E_{\mathrm{aa}}(s_j),E_{\mathrm{chain}}(j),E_{\mathrm{relpos}}(j),m_{j\xi},
\operatorname{RBF}\!\left(\frac{\|X_{j\xi}-X_{j,C\alpha}\|}{\ell_0}\right),
m_{j\xi}Q_j^\top\frac{X_{j\xi}-X_{j,C\alpha}}
{\max(\|X_{j\xi}-X_{j,C\alpha}\|,\epsilon)}
\right].
$$

$Q_j\in\mathrm{SO}(3)$ is a right-handed local frame. A masked sum creates one
token per residue:

$$
c_j=W_{\mathrm{pool}}\sum_\xi m_{j\xi}\Phi(h_{j\xi}).
$$

Relative position includes signed within-chain offsets and a contiguity flag. The
encoder omits deposited absolute residue numbers because they shift under harmless
renumbering and can encode target identity.

### 3.1 Frame fallbacks

The primary frame uses $N$, $C\alpha$, and $C$. The parser applies this deterministic
fallback sequence:

1. use the primary residue frame when all three atoms are present and non-collinear;
2. for a peptide terminus with one missing backbone atom, construct the tangent from
   the adjacent residue and mark `frame_source=fragment_fallback`;
3. for glycine, construct a virtual $C\beta$ from the registered tetrahedral
   convention and mark the atom as virtual;
4. when frame construction fails, mask directional features and mark
   `frame_source=direction_unavailable`;
5. reject an epitope when the fraction of unavailable frames exceeds the
   profile-specific limit.

The fallback flag is embedded; the model therefore distinguishes measured,
constructed, and unavailable directions.

### 3.2 Cross-attention in an epitope-centered frame

Let $r_E=|E|^{-1}\sum_{j\in E}X_{j,C\alpha}$ and
$r_j=(X_{j,C\alpha}-r_E)/\ell_0$. Generated antibody coordinates use this registered
context anchor. Here $\bar x_i$ is the dimensionless coordinate after transported
rows have been unpacked and fixed rows inserted. Attention from antibody residue $i$
to antigen residue $j$ is

$$
\alpha_{ij}=\operatorname{softmax}_{j\in E}\left(
\frac{q_i^\top k_j}{\sqrt{d_h}}+
b_{\mathrm{geo}}(\|\bar x_i-r_j\|_2)+\log(C_{\mathrm{pred},ij}+\epsilon_C)
\right),qquad
o_i=\sum_{j\in E}\alpha_{ij}v_j.
$$

Pair distances are invariant under a joint rigid transformation. F-CB includes a
joint rotation/translation equivalence check and a residue-renumbering check. The
geometric bias is ablated by master-clock interval because it may carry little signal
while $\bar x$ is close to base noise.

## 4. Contact-plan objective

The predicted plan and the optimized transport plan are distinct schema objects:

$$
C_{\mathrm{pred}}
\xrightarrow{\text{registered nonnegative projection and exposure scaling}}
\Gamma^{(0)}
\xrightarrow{\text{UOT solver}}
\Gamma^*_{\mathrm{UOT}}.
$$

$C_{\mathrm{pred}}$ is the learned conditioning output. $\Gamma^{(0)}$ is an
optional solver initialization. $\Gamma^*_{\mathrm{UOT}}$ is the accepted optimiser
result with its residual, tolerance and cost digest. Consumers declare which object
they read.

Let $\mu_R$ and $\mu_E$ be normalized exposure weights on editable antibody
positions and epitope residues. A candidate contact plan is the solution of the
project-defined unbalanced objective

$$
\begin{aligned}
\mathcal L_{\mathrm{plan}}(\Gamma)=
&\left\langle\Gamma,c_{\mathrm{geom}}+\beta_c c_{\mathrm{chem}}\right\rangle
+\rho\,\operatorname{KL}(\Gamma\mathbf1\Vert\mu_R)\\
&+\rho\,\operatorname{KL}(\Gamma^\top\mathbf1\Vert\mu_E)
+\varepsilon\,\operatorname{KL}(\Gamma\Vert\mu_R\otimes\mu_E),
\qquad \Gamma\ge0.
\end{aligned}
$$

The KL marginal penalties admit unmatched residues, which is appropriate when only
part of a declared patch participates in the interface. The ground costs,
normalization, mass correction, solver tolerance, and accepted residual enter the run
card. The stored optimal-transport originals supply the mathematical context for this
construction.
[Chizat et al., full text](../../literature/full-text/chizat-unbalanced-transport_1607.05816.md)
[Peyré and Cuturi, full text](../../literature/full-text/peyre-cuturi-computational-ot_1803.00567.md)

The Contact-JEPA head in [[Engine/04 Interface-JEPA Predictive Layer]] predicts the
masked latent representation of $Y$ or $\Gamma$. Its output may initialize or bias
the plan after the F-J1a/F-J1b/F-J1c conjunction passes. Its endpoint type
`contact_prediction` is consumed by antigen conditioning; binding and affinity retain
separate heads.

## 5. Fidelity controls

### 5.1 Format-aware framework dropout

Framework dropout is a tunable training intervention. If $\mathcal F_p$ is the
framework index set for format profile $p$, then

$$
h_i^{\mathrm{train}}=
\begin{cases}
0,&i\in\mathcal F_p\setminus\mathcal P_p\ \text{and}\ m_i=1,\\
h_i,&\text{otherwise},
\end{cases}\qquad m_i\sim\operatorname{Bernoulli}(p_{\mathrm{drop}}).
$$

$p_{\mathrm{drop}}$ is selected by a registered sweep; $0.3$ may appear as one
candidate arm. The selected value belongs to the named format profile.
$\mathcal P_p$ contains structural positions protected by the profile. For VHH it may
include the FR2 former VH-VL-interface positions; for paired Fv those positions are
ordinary inter-chain interface residues under the paired profile. Numbering is
assigned with ANARCI and stored with the original sequence.
[Dunbar and Deane, full text](../../literature/full-text/PMC4708101.xml)

### 5.2 Same-antigen patch contrast

The auxiliary retrieval loss distinguishes the requested patch from non-overlapping,
area- and accessibility-matched patches on the same antigen:

$$
\mathcal L_{\mathrm{patch}}=-\log
\frac{\exp(r^\top e_+/\tau)}
{\sum_{k=1}^{K}\exp(r^\top e_k/\tau)}.
$$

$r$ is derived from continuous decoder logits, and $e_k$ is a patch embedding. The
negative patches carry the endpoint type `registration_contrast`. The implementation
records $K$, temperature, patch overlap, matching variables, and the soft-to-hard
retrieval gap.

### 5.3 Contrastive dependence diagnostic (F-MI)

For a frozen design and one uniformly sampled unmasked CDR position, define

$$
D_{\mathrm{cond}}=\log K+s(z,M^+,f,r)
-\operatorname{LSE}_{k=1}^{K}s(z,M^{(k)},f,r).
$$

Candidate memories share the same framework, position, length, and format
condition. The value is averaged within a design, then across designs. It is a bounded
critic-separation diagnostic with ceiling $\log K$ and registry id F-MI. Its output
type is `condition_matched_contrastive_score`. A run with an empty matched-negative
pool returns `unavailable_matched_negative_pool`.

F-MI reads the lower one-sided design-cluster-bootstrap endpoint at a fixed horizon.
Acceptance requires that endpoint to meet the registered $I_{\min}$ and
$I_{\min}<\log K_{\min}$. Training proceeds to conditioning evaluation after this
criterion clears; F-CB owns conditioning admission.

## 6. Glycan-aware accessibility

The antigen token may include the accessibility envelope defined in
[[Engine/09 Liability, Immunogenicity and Glycan Channels]]:

$$
\underline\sigma_j=\min_{h\in\mathcal H}\sigma_j^{(h)},\qquad
\overline\sigma_j=\max_{h\in\mathcal H}\sigma_j^{(h)}.
$$

The feature vector contains a registered central value, the interval width, and a
support mask. The campaign gate reads the lower envelope over required epitope
residues. When the registered scenarios fall on both sides of a threshold, the
result is `glycan_unresolved`. An absent glycan scenario record maps to an unresolved
support mask. F-GLY determines whether the feature may affect admission; before that
gate the feature is descriptive. Claim `BIO-GLYCOSHIELD-01` supports ensemble
accessibility within the stored source's declared scope.
[GlycoSHIELD preprint, full text](../../literature/full-text/glycoshield-preprint.md)

## 7. Evaluation gates

### 7.1 F-CB: channel dependence and direction

For each held-out antibody-antigen complex, generate with matched base noise under
the true condition, a matched decoy antigen or same-antigen patch, antigen removal,
and a renumbered copy of the true antigen.

The sensitivity arm reports paired CDR Hamming distance and aligned CDR RMSD. The
direction arm evaluates every generated antibody against the true antigen with a
parameter-separated complex predictor. For a registered pose metric $Q$,

$$
\Delta_{\mathrm{CB}}=
Q(\operatorname{judge}(R_{\mathrm{true}},A))-
Q(\operatorname{judge}(R_{\mathrm{decoy}},A)).
$$

The lower one-sided cluster-bootstrap limit must exceed the registered practical
margin. The renumbering arm imposes upper limits on Hamming distance and aligned
RMSD. F-CB licenses antigen dependence and directional pose improvement on the
tested population. Its permitted consumers are pose generation and pose triage.

### 7.2 F-EPI: epitope placement

F-EPI applies $P_E$, $R_E$, and EpiF1 to an independently generated pose. Results
are stratified by `epitope_provenance`. Experimental-contact and predicted-patch
strata report separate conclusions and never pool.

### 7.3 F-CYC: patch retrieval

F-CYC reports same-antigen patch-retrieval accuracy by antigen-fold cluster, patch
area, accessibility, CDR-H3 length, and format. The auxiliary loss is active after
F-CYC acceptance; F-CB and F-EPI retain their registered procedures.

### 7.4 Peptide-frame robustness check

The peptide-frame check compares the primary and fragment-fallback frame paths on
peptide complexes. The upper cluster-bootstrap limits on the change in contact plan
calibration and pose score must remain inside registered equivalence margins.
Results are stratified by terminal versus internal epitope position.

## 8. Implementation record

Each conditional sample stores:

- antigen structure checksum and chain map;
- antigen schema and epitope provenance;
- epitope residue identifiers in author and normalized numbering;
- contact cutoff and coordinate scale;
- frame-source mask and virtual-atom convention;
- contact plan model, solver settings, residual, and seed;
- glycan scenario-set identifier and accessibility status;
- format profile and framework-dropout configuration; and
- generator, decoder, and judge versions.

## 9. Evidence register

| Topic | Stored original | Approved endpoint and consumer | Implementation acceptance |
|---|---|---|---|
| epitope-conditioned benchmark construction | [1] | source context for epitope-aware, leakage-controlled evaluation | Omniverso performance |
| unbalanced contact plan mathematics | [2], [3] | mathematical basis for penalized unmatched mass | biological calibration of contact mass |
| immunoglobulin numbering software | [4] | ANARCI method and numbering/classification scope | official IMGT rule snapshot and deterministic insertion-code map |
| glycan shielding | [5] | `BIO-GLYCOSHIELD-01`: ensemble accessibility in the source scope | F-GLY target-specific predictive validation |
| small-molecule conditioning | project definition | `SMALL_MOLECULE` schema status `unavailable` | atom-level schema, primary sources, and ligand-bearing benchmark |

## Evidence register

This subsection lists the fixed-horizon gate names owned by this chapter that admit or withhold engine capability. Full acceptance criteria are recorded in the corresponding entries under [[Data curation & availability/03 Claim approval]] and their computational endpoints are audited in [[Benchmarking/00 Overview]] and [[Error management/00 Overview]].

- F-CB channel dependence and direction
- F-EPI epitope placement
- F-CYC patch retrieval
- F-MI contrastive dependence diagnostic
- Peptide-frame robustness check

## Recent related work — v13 integration

The following primary sources were integrated in the v13 literature reconciliation. Each source is bound to the specific claim class of this chapter above; scope and reservations remain those of the cited paper and are recorded per-entry in `literature/FULL-TEXT-OBSERVATIONS.md`.

Ahmed and Patterson show that equivariant graph neural network methods for CDR design exhibit antigen blindness: dyMEAN produces only 20.9% unique sequences across distinct antigens, with a per-position entropy ratio of 0.40 relative to native diversity, while RAAD and MEAN produce 76.4% and 66.8% unique sequences with entropy ratios of 0.48 and 0.45. The authors attribute this behavior to a cross-entropy ceiling in which the optimal per-position predictor converges to the positional marginal distribution independent of the conditioning context. AgForce, an encoder-decoder architecture combining framework dropout, hyperbolic cross-attention, and an MDN-Potts decoder trained via annealed multiple choice learning, improves amino acid recovery by 8% over the strongest sequence baseline on Chimera-Bench and nearly doubles the effective vocabulary of GNN methods. This bears on §Antigen Conditioning because it demonstrates that antigen-conditioning mechanisms in CDR generative models can fail while appearing structurally intact, requiring explicit architectural and loss-level interventions to enforce antigen-specific design [6].

## References

1. Ahmed M, Taj N, Khan IU, Venkateswara H, Patterson M. CHIMERA-Bench: A Benchmark Dataset for Epitope-Specific Antibody Design. 2026. arXiv:2603.13431 Local corpus: [chimera-bench_2603.13431.md](../../literature/full-text/chimera-bench_2603.13431.md).

2. Chizat L, Peyré G, Schmitzer B, Vialard F. Scaling Algorithms for Unbalanced Transport Problems. 2016. arXiv:1607.05816 Local corpus: [chizat-unbalanced-transport_1607.05816.md](../../literature/full-text/chizat-unbalanced-transport_1607.05816.md).

3. Peyré G, Cuturi M. Computational Optimal Transport. 2018. arXiv:1803.00567 Local corpus: [peyre-cuturi-computational-ot_1803.00567.md](../../literature/full-text/peyre-cuturi-computational-ot_1803.00567.md).

4. J D, CM D. ANARCI: antigen receptor numbering and receptor classification. Bioinformatics (Oxford, England). 2016. doi:10.1093/bioinformatics/btv552 PMC4708101 Local corpus: [PMC4708101.xml](../../literature/full-text/PMC4708101.xml).

5. Author list recorded in local corpus header. GlycoSHIELD: grafting sampled glycan conformers onto protein structures. Local corpus: [glycoshield-preprint.md](../../literature/full-text/glycoshield-preprint.md). Note: locally held preprint; external DOI could not be verified in this build.

6. Ahmed M, Patterson M. AgForce Enables Antigen-conditioned Generative Antibody Design. 2026. arXiv:2605.21610 Local corpus: [agforce_2605.21610.md](../../literature/full-text/agforce_2605.21610.md).
7. Gordon GL, Capel HL, Guloglu B, Richardson E, Stafford RL, Deane CM. A comparison of the binding sites of antibodies and single-domain antibodies. Frontiers in Immunology. 2023;14:1231623. doi:10.3389/fimmu.2023.1231623.