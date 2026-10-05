# Generative Substrate

Omniverso represents one immunoglobulin design as an explicit $C\alpha$ trace paired
with a fixed-width residue latent. A frozen decoder maps that continuous state to
amino-acid probabilities, residue-specific atom masks, and all-atom coordinates.
Decoder qualification measures interface chemistry and stereochemistry before flow
training begins.

Let $L_{\max}$ be the padded tensor length. Three residue masks have distinct roles:

$$
d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}},
\qquad d_{\mathrm{res}},e_{\mathrm{res}},m_{\mathrm{res}}
\in\{0,1\}^{L_{\max}}.
$$

$m_{\mathrm{res}}$ marks active residues that the decoder assembles,
$e_{\mathrm{res}}$ marks residues whose coordinates and latent variables are
transported, and $d_{\mathrm{res}}$ marks residues whose amino-acid identity may be
designed. Write $n_m=\sum_i m_{\mathrm{res},i}$,
$n_e=\sum_i e_{\mathrm{res},i}$, and $n_d=\sum_i d_{\mathrm{res},i}$. Rows with
$m_{\mathrm{res},i}=0$ are padding and remain zero. Active rows outside
$e_{\mathrm{res}}$ are registered conditioning data. They are absent from the
transported random variable and its density. Residues in
$e_{\mathrm{res}}\setminus d_{\mathrm{res}}$ may move geometrically while their
amino-acid identity stays clamped. The residue latent width is $d_z=8$, and
$\ell_0>0$ is the registered coordinate scale in ångströms. Its value is bound
to the state schema and run-card identity.

Two coordinate profiles define the design vector $q\in\mathbb R^{d_{\mathrm{design}}}$:

| Coordinate profile | Coordinate state | Dimension |
|---|---|---:|
| `UNANCHORED_MONOMER` | transported-residue CoM-free coordinates in an intrinsic basis; admissible for $e_{\mathrm{res}}=m_{\mathrm{res}}$ in the context-free monomer profile | $d_{\mathrm{design}}=3(n_e-1)+8n_e=11n_e-3$ |
| `CONTEXT_ANCHORED` | transported antibody coordinates in the registered antigen or framework frame; required when $e_{\mathrm{res}}\prec m_{\mathrm{res}}$ or external/fixed context is present | $d_{\mathrm{design}}=3n_e+8n_e=11n_e$ |

For the unanchored profile, choose an orthonormal matrix
$B_e\in\mathbb R^{n_e\times(n_e-1)}$ satisfying

$$
B_e^\top B_e=I_{n_e-1},\qquad
B_eB_e^\top=I_{n_e}-\frac1{n_e}\mathbf1\mathbf1^\top.
$$

The coordinate vector is

$$
x^{\mathrm{design}}=
(B_e^\top\otimes I_3)\,x_{C\alpha,e}/\ell_0
\in\mathbb R^{3(n_e-1)}.
$$

For the context-anchored profile, the registered context frame $(R_c,a_c)$ gives

$$
x^{\mathrm{design}}_i=R_c^\top(x_{C\alpha,i}-a_c)/\ell_0
\in\mathbb R^3,\qquad i:e_{\mathrm{res},i}=1.
$$

This profile retains antibody translation relative to the antigen or fixed
framework, including the pose variable consumed by
[[Engine/02 Antigen Conditioning]]. Both coordinate profiles and the transported
latent $z_e$ are dimensionless. Packing and unpacking maps belong to the
`state_schema`; only packed $e_{\mathrm{res}}$ axes enter $q$.

> [!definition] Status of the substrate
> The equations in this chapter specify a model and its tests. The current lifecycle
> state is `specification`; downstream availability begins after the registered gate
> passes on a frozen manifest.

```mermaid
flowchart TB
    I["Sequence and Atom37 state"] --> E["Encoder"]
    E --> Q["Packed state q"]
    Q --> F["Two-schedule flow"]
    F --> D["Frozen decoder"]
    D --> S["Soft feature surface"]
    D --> H["Hard molecular object"]
    H --> V["Chemical validation"]
```

The clock and sampling lifecycle are shown in [[figures/prompts/fig-05-flow-training|Figure 5E–F]], and the decoder law and dual interfaces in [[figures/prompts/fig-06-decoder|Figure 6A,D]].

## 1. State, scope, and format profiles

For a VHH, $L=L_{\mathrm{VH}}$. For a paired Fv,
$L=L_{\mathrm{VH}}+L_{\mathrm{VL}}$ and every residue carries a chain identifier.
The chain break is fixed structural metadata outside the learnable residue alphabet. Three format
profiles control which operations are admitted:

| Profile | Generated state | Fixed information | Admission scope |
|---|---|---|---|
| `VHH_DE_NOVO` | one VH-like domain | format token | eligible after F-KEY, F-CHI, and the VHH gates in [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] |
| `FV_EDIT` | paired VH/VL state packed over $e_{\mathrm{res}}$, with sequence changes on $d_{\mathrm{res}}$ | chain register, context rows, optional constant-region context | eligible after edit validation in [[Engine/05 Maturation and Modification]] |
| `FV_DE_NOVO` | paired VH/VL state | format token only | status `unavailable`; admission requires paired-chain geometry, F-PAIR, and assembled-interface tests |

For context-free de novo generation, $d_{\mathrm{res}}=e_{\mathrm{res}}=
m_{\mathrm{res}}$. Antigen-conditioned de novo generation uses the same masks with
`CONTEXT_ANCHORED`. Editing uses $d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq
m_{\mathrm{res}}$ as specified in [[Engine/05 Maturation and Modification]].

Concatenating two chains supplies a legal tensor shape. `FV_DE_NOVO` admission
additionally requires paired-chain geometry, pairing-likeness, assembled-interface,
and product checks on that profile. Results from `VHH_DE_NOVO` and `FV_EDIT` remain
scoped to their own profiles.

## 2. Decoder factorisation

Let $s_m\in\mathcal A^{n_m}$ be the assembled active sequence,
$s_d$ its designable entries, $s_{m\setminus d}^{c}$ the clamped entries supplied by
context $c$, $M_{\mathrm{atom}}(s_m)\in\{0,1\}^{n_m\times37}$ the deterministic
Atom37 existence mask, and $y_e=x_{\neg C\alpha,e}$ the remaining coordinates of
transported residues. Omniverso uses the conditional factorisation

$$
p_{\theta,\phi}(q,s_m,M_{\mathrm{atom}},y_e\mid c)
=p_\theta(q\mid c)\,
p_\phi(s_d\mid x_{C\alpha,e},z_e,c)\,
\delta_{s_{m\setminus d}^{c}}(s_{m\setminus d})\,
\delta_{M_{\mathrm{atom}}(s_m)}(M_{\mathrm{atom}})\,
p_\phi(y_e\mid s_m,M_{\mathrm{atom}},x_{C\alpha,e},z_e,c).
$$

The sequence conditions the coordinate factor because side-chain atom identities and
their coordinate distribution depend on residue identity. The Atom37 mask is
evaluated after $s_d$ joins the clamped sequence. Coordinates and sequence outside
$e_{\mathrm{res}}$ remain context. Stochastic axes and density factors are restricted
to $e_{\mathrm{res}}$.

The encoder is

$$
q_\psi(z_e\mid x^{\mathrm{design}},y_m,s_m,c)=
\prod_{i:e_{\mathrm{res},i}=1}\mathcal N\!\left(z_i;\mu_{\psi,i},
\operatorname{diag}\sigma_{\psi,i}^2\right),
$$

with prior $p(z)=\mathcal N(0,I)$. The decoder is trained by the project-defined
objective

$$
\mathcal L_{\mathrm{AE}}
=\lambda_s\!\sum_{i:d_{\mathrm{res},i}=1}\operatorname{CE}(s_i,\ell_{\phi,i})
+\lambda_y\!\sum_{i:e_{\mathrm{res},i}=1}\sum_a M_{\mathrm{atom},ia}(s_m)
\left\|\frac{y_{ia}-\mu_{\phi,ia}(s_m,M_{\mathrm{atom}},q,c)}{\ell_0}\right\|_2^2
+\beta\,\operatorname{KL}\!\left(q_\psi\Vert\mathcal N(0,I)\right).
$$

$\ell_\phi$ are sequence logits on $d_{\mathrm{res}}$, and $\mu_\phi$ are continuous
coordinate means on $e_{\mathrm{res}}$. The weights $\lambda_s$, $\lambda_y$, and
$\beta$ are selected on the decoder qualification manifest. The latent model and
separate structure/sequence decode follow the all-atom latent construction described
by Geffner et al.; Omniverso retains its own factorisation and gates because the
antibody and interface scope is a new use case.
[Geffner et al., full text](../../literature/full-text/la-proteina_2507.09466.md)

### 2.1 The differentiable decoder surface

The guidance Jacobian is defined on the deterministic soft-token feature map
$h_\phi$ from [[Engine/00 Mathematical Foundations]] §10. At a designable residue,
$\pi_i=\operatorname{softmax}(\ell_{\phi,i})$; at a clamped residue, $\pi_i$ is the
one-hot context identity. Define

$$
\overline M_{ik}=\sum_{r=1}^{20}\pi_{ir}M_{\neg\mathrm C\alpha}(r)_k,
\qquad
\widetilde E_i=\sum_{r=1}^{20}\pi_{ir}E_{\mathrm{aa},r}.
$$

One joint decoder-mean call with the assembled soft embeddings produces
$\widetilde\mu_{\phi,e}\in\mathbb R^{n_e\times36\times3}$. Transported means are
joined with fixed context coordinates. Cartesian channels are expressed in the
selected coordinate profile and divided by $\ell_0$; amino-acid probabilities are
centered and divided by their registered channel scales. The continuous interface is
the exact alias

$$
\begin{aligned}
D_\phi^{\mathrm{cont}}(q,c_{\mathrm{gen}})
&\equiv h_\phi(q,c_{\mathrm{gen}})\\
&=
\begin{bmatrix}
\operatorname{vec}_m(\bar x_{C\alpha,m}^{(g)})\\
\operatorname{vec}_m(\overline M\odot
\bar{\widetilde\mu}_{\phi,m}^{(g)})\\
\operatorname{vec}_m(\widetilde\pi_m)
\end{bmatrix}
\in\mathbb R^{131n_m}.
\end{aligned}
$$

The hard interface is

$$
D_\phi^{\mathrm{hard}}(q,c_{\mathrm{gen}})
=\left(\hat s_m,\;M_{\mathrm{atom}}(\hat s_m),\;\mu_\phi(\hat s_m,q,c_{\mathrm{gen}})\right),
\qquad
\hat s_i=\arg\max_a\ell_{\phi,ia}\ \text{for }d_{\mathrm{res},i}=1,
\quad \hat s_i=s_i^c\ \text{for }d_{\mathrm{res},i}=0.
$$

$D_\phi^{\mathrm{cont}}\equiv h_\phi$ supplies the exact continuous Jacobian

$$
J_h(q,c_{\mathrm{gen}})
=\frac{\partial h_\phi(q,c_{\mathrm{gen}})}{\partial q}
\in\mathbb R^{131n_m\times d_{\mathrm{design}}}.
$$

The hard interface returns the molecule that is checked and exported. Any
straight-through estimator carries a separate estimator identifier; the metric
interface uses $J_h$.

The steering context supplies a symmetric positive-semidefinite relative feature-weight matrix $W_{\mathrm{interface}}(c_{\mathrm{guide}})$. The decoder-Jacobian preconditioner is

$$
G_\phi(q;c_{\mathrm{gen}},c_{\mathrm{guide}})
=J_h(q;c_{\mathrm{gen}})^\top
W_{\mathrm{interface}}(c_{\mathrm{guide}})
J_h(q;c_{\mathrm{gen}})
+\tau_G I,\qquad \tau_G>0.
$$

For any non-zero $a$,

$$
a^\top G_\phi a
=\left\|W_{\mathrm{interface}}(c_{\mathrm{guide}})^{1/2}
J_h(q;c_{\mathrm{gen}})a\right\|_2^2
+\tau_G\|a\|_2^2>0,
$$

so the linear solve is well posed. This algebra shows positive definiteness of the ridge-added form; the
biological value of the preconditioner is evaluated by F-Gphi in
[[Engine/00 Mathematical Foundations]].

> [!example] Why the continuous interface is necessary
> Suppose one residue has logits $(2.0,1.0)$ for amino-acids A and V. A small latent
> step changes them to $(1.9,1.1)$. The softmax probabilities change smoothly, so a
> derivative exists. The hard decoded residue remains A on both sides of the step and
> has derivative zero almost everywhere. At the decision boundary, `argmax` jumps and
> is discontinuous. Guidance therefore follows the smooth amino-acid probabilities
> and their joint decoder means, then is judged on the hard decoded molecule.

## 3. One sampling clock and two schedules

Backbone and residue chemistry may resolve at different rates, but a numerical
trajectory needs one independent variable. Let $u\in[0,1]$ be the master sampling
clock and let

$$
t_x=t_x(u),\qquad t_z=t_z(u),qquad
t_x(0)=t_z(0)=0,qquad t_x(1)=t_z(1)=1,
$$

with both schedules absolutely continuous and non-decreasing. For paired base and
data endpoints $(x^0,z^0)$ and $(x^1,z^1)$ packed over $e_{\mathrm{res}}$ in the
selected coordinate profile, define

$$
x_u=(1-t_x(u))x^0+t_x(u)x^1,\qquad
z_u=(1-t_z(u))z^0+t_z(u)z^1.
$$

Differentiation with respect to the master clock gives

$$
\frac{dx_u}{du}=\dot t_x(u)(x^1-x^0),
\qquad
\frac{dz_u}{du}=\dot t_z(u)(z^1-z^0).
$$

The two network heads are schedule-time fields. For the linear block paths their CFM
targets are the endpoint differences, so the regression objective is

$$
\mathcal L_{\mathrm{flow}}=
\mathbb E_{u,q^0,q^1}\!\left[
\left\|v_\theta^x(q_u,t_x,t_z)-(x^1_e-x^0_e)\right\|_2^2
+\left\|v_\theta^z(q_u,t_x,t_z)-(z^1_e-z^0_e)\right\|_2^2
\right].
$$

Sampling applies the schedule derivatives explicitly:

$$
\frac{dx}{du}=\dot t_x(u)\,v_\theta^x(q,t_x(u),t_z(u)),
\qquad
\frac{dz}{du}=\dot t_z(u)\,v_\theta^z(q,t_x(u),t_z(u)),
\qquad q(0)\sim p_0.
$$

Independent draws of $t_x$ and $t_z$ would train a field over a square while leaving
the sampling curve unspecified. The master-clock contract fixes that curve. The
equal-clock control is $t_x(u)=t_z(u)=u$. A geometry-leading candidate is
$t_x(u)=2u-u^2$ and $t_z(u)=u^2$; both reach the same endpoints, and
$t_x(u)\ge t_z(u)$ holds in the interior.

> [!example] Chain-rule calculation
> At $u=0.25$, the geometry-leading schedules give $t_x=0.4375$ and $t_z=0.0625$.
> Their derivatives are $\dot t_x=1.5$ and $\dot t_z=0.5$. If a one-dimensional
> coordinate moves from $-1$ to $3$ and its latent moves from $0$ to $2$, the
> schedule-time head targets are $4$ and $2$. The master-clock velocities are then
> $1.5(4)=6$ and $0.5(2)=1$. The larger coordinate velocity is a consequence of the
> schedule; both schedules retain the same endpoint.

The base law follows the coordinate profile:

$$
x^0\sim
\begin{cases}
\mathcal N(0,I_{3(n_e-1)}),&\texttt{UNANCHORED\_MONOMER},\\
\mathcal N(0,I_{3n_e}),&\texttt{CONTEXT\_ANCHORED},
\end{cases}
\qquad
z^0_e\sim\mathcal N(0,I_{8n_e}).
$$

The unanchored coordinate state is intrinsic to the transported-residue CoM-free
subspace. Expanding it with $B_e\otimes I_3$ preserves zero CoM. This profile is
defined for $e_{\mathrm{res}}=m_{\mathrm{res}}$ when no fixed or external frame is
present. The anchored state uses all $3n_e$ coordinate degrees of freedom relative to
$(R_c,a_c)$. Padded rows remain zero; active rows outside $e_{\mathrm{res}}$ retain
their context values. Only packed $e_{\mathrm{res}}$ axes receive velocity, flow
loss, base noise, or a density contribution. The denoiser uses the symmetry contract
associated with its coordinate profile. Related equivariant and multimodal flow
constructions are documented in the stored FrameFlow, FoldFlow-2, and MultiFlow
originals; registered Omniverso gates set the acceptance thresholds.
[FrameFlow full text](../../literature/full-text/frameflow_2310.05297.md)
[FoldFlow-2 full text](../../literature/full-text/foldflow-2_2405.20313.md)
[MultiFlow full text](../../literature/full-text/multiflow_2402.04997.md)

## 4. Architecture and lifecycle

The model is built in three stages.

1. **Decoder qualification.** Train the encoder and decoder. Freeze them after
   sequence recovery, all-atom reconstruction, rotamer, bond-geometry, chirality,
   clash, and perturbation-locality gates pass.
2. **Substrate training.** Train the equivariant flow on encoded states. Compare the
   equal-clock and geometry-leading schedules with matched data, seeds, solver
   tolerances, and function-evaluation budgets.
3. **Conditional training.** Add the typed antigen and edit interfaces from
   [[Engine/02 Antigen Conditioning]] and
   [[Engine/05 Maturation and Modification]]. A decoder update creates a new decoder
   version and repeats stage 1.

The denoiser uses residue features, chain identifiers, pair features, and
equivariant coordinate updates. Hidden width, depth, triangular pair updates, and
attention sparsity are capacity-study variables. For transported length $n_e$, the
unanchored design vector has $11n_e-3$ scalars and the context-anchored vector has
$11n_e$. At $n_e=250$, the counts are $2{,}747$ and $2{,}750$. Pair tensors scale as
$O(n_m^2C_p)$ within the assembled antibody and $O(n_mN_AC_p)$ across an antigen of
active length $N_A$.

## 5. Typed outputs

Every generated record carries the fields below before another engine may read it.

| Field | Type | Meaning |
|---|---|---|
| `state_schema` | enum | $m_{\mathrm{res}}$, $e_{\mathrm{res}}$, $d_{\mathrm{res}}$, packing order, coordinate profile, intrinsic-basis rule, context frame, latent width, coordinate scale, chain layout, decoder version |
| `format_profile` | enum | `VHH_DE_NOVO`, `FV_EDIT`, or `FV_DE_NOVO` |
| `sequence` | categorical array | hard decoded amino-acids |
| `atom37_coordinates_A` | float array | hard decoded coordinates in ångströms |
| `generator_pose_proposal` | structure proposal | flow-decoder geometry endpoint consumed as an input or comparison object by [[Engine/06 Complex Prediction]] after F-C2 |
| `chemical_validity` | gate result | stereochemistry, bonds, clashes, and atom masks |
| `flow_divergence_diagnostic` | optional numeric diagnostic | field-arithmetic endpoint consumed by numerical QA after F-DIV |

The `generator_pose_proposal` type is a flow-decoder structure proposal. Binding, affinity, pair-specific off-target
binding, generic polyspecificity, immunogenicity, and assay outcomes are separate
endpoint types defined by later chapters.

## 6. Numerical divergence diagnostic

For the implemented master-clock field on the packed transported design vector,

$$
f_\theta(q,u;c)=
\begin{bmatrix}
\dot t_x(u)v_\theta^x(q,t_x,t_z;c)\\
\dot t_z(u)v_\theta^z(q,t_x,t_z;c)
\end{bmatrix},
$$

Omniverso may report

$$
D_{\mathrm{flow}}(q_0,c)=
\int_0^1\operatorname{tr}\!\left(\frac{\partial f_\theta}{\partial q}
(q_u,u;c)\right)du.
$$

A Hutchinson estimate uses probes $\xi_{\mathrm H}$ with
$\mathbb E[\xi_{\mathrm H}\xi_{\mathrm H}^\top]=I$:

$$
\mathbb E\left[\xi_{\mathrm H}^\top J_f\xi_{\mathrm H}\right]
=\operatorname{tr}(J_f).
$$

The trace spans exactly $d_{\mathrm{design}}$ transported axes: $11n_e-3$ for
`UNANCHORED_MONOMER` and $11n_e$ for `CONTEXT_ANCHORED`. Active rows outside
$e_{\mathrm{res}}$ and every padded row are excluded. The report stores field
version, condition, state schema, all three residue masks, packing order, coordinate
profile, context-frame identifier where applicable, integration direction, solver
tolerances, probe distribution, probe count, seed, standard error, and function-
evaluation count. F-DIV compares the estimate against an exact trace on a small
state and repeats it under tighter tolerances. The field diagnostic is active after
F-DIV acceptance; decoded-molecule admission follows its own chemical gates.
Continuous change-of-variables and latent-metric theory in the stored originals
supports later density-model work; the current field diagnostic uses only the
displayed project definition.
[Arvanitidis et al., full text](../../literature/full-text/latent-space-oddity_1710.11379.md)
[Chen and Lipman, full text](../../literature/full-text/riemannian-flow-matching_2302.03660.md)

## 7. Keystone gates

### 7.1 Decoder qualification checkpoint

The decoder checkpoint is evaluated on domain-cluster-disjoint structures. The
manifest fixes the Atom37 convention, coordinate alignment, contact definition,
sample count, and thresholds. Admission requires every one of the following:

- interface sequence recovery and calibration;
- all-atom RMSD after registered framework alignment;
- bond-length, bond-angle, rotamer, clash, and missing-atom rates;
- the D-amino-acid and improper-dihedral checks specified by F-CHI in
  [[Engine/00 Mathematical Foundations]];
- locality under single-residue latent perturbations; and
- aggregate latent diagnostics against the declared $\mathcal N(0,I)$ prior.

### 7.2 F-KEY: interface parity

On at least 200 antibody-antigen complexes, subject to a prior power calculation,
F-KEY compares the partially latent substrate with an explicit discrete or hybrid
sequence baseline. Complexes are disjoint from training by antibody, antigen, and
epitope cluster. Both arms use the same native backbone, antigen, CDR-H3 mask, number
of samples, and compute budget.

The primary endpoints are:

1. recovery at CDR-H3 positions whose heavy atoms lie within $5\ \text{\AA}$ of an
   antigen heavy atom;
2. decoded-versus-refolded CDR-H3 heavy-atom RMSD; and
3. Jaccard similarity of decoded and refolded antibody-antigen contact sets.

The non-inferiority margin, RMSD upper limit, Jaccard lower limit, refolding model,
and bootstrap unit are registered before training. Passing the test licenses the
latent state for the tested format and population. A missed criterion moves sequence
tokens for the affected locus into an explicit categorical flow. The explicit
discrete-flow control is grounded in MultiFlow's categorical generator construction.
[Campbell et al., full text](../../literature/full-text/multiflow_2402.04997.md)

### 7.3 Schedule and parameter-sharing ablations

The schedule ablation compares the two-schedule sampler against $t_x=t_z=u$. The
parameter-sharing ablation compares one shared substrate against matched task-
specific models. Each test reports quality against function evaluations, wall time,
memory, and numerical error. Separate schedules and parameter sharing are retained
when they improve their registered endpoint while preserving the decoder checkpoint
and F-KEY.

## 8. Evidence register

The chapter cites a source only where a complete original exists in
`literature/full-text`. Equations labeled as Omniverso definitions are owned by this
project.

| Topic | Stored original | Approved endpoint and consumer | Implementation acceptance |
|---|---|---|---|
| partially latent all-atom generation | [1] | precedent for an atom-to-latent generative construction | antibody and paired-Fv validity |
| equivariant protein flows | [2], [3] | relevant backbone-flow comparison arms | matched Omniverso schedule and all-atom results |
| discrete sequence/structure generation | [4] | explicit categorical-flow control | antibody-interface parity |
| decoder geometry | [5], [6] | mathematical context for Jacobian geometry and manifold flows | empirical value of $G_\phi$ |
| joint VH/VL de novo generation | project definition | `FV_DE_NOVO` state profile | F-PAIR, paired geometry, assembled-interface, and product gates |

## Evidence register

This subsection lists the fixed-horizon gate names owned by this chapter that admit or withhold engine capability. Full acceptance criteria are recorded in the corresponding entries under [[Data curation & availability/03 Claim approval]] and their computational endpoints are audited in [[Benchmarking/00 Overview]] and [[Error management/00 Overview]].

- F-KEY interface parity
- Decoder qualification checkpoint
- Schedule and parameter-sharing ablations

## Recent related work — v13 integration

The following primary sources were integrated in the v13 literature reconciliation. Each source is bound to the specific claim class of this chapter above; scope and reservations remain those of the cited paper and are recorded per-entry in `literature/FULL-TEXT-OBSERVATIONS.md`.

ADFLIP formulates inverse protein folding as a discrete flow-matching process that maps a masked amino-acid sequence to a target sequence conditioned on all-atom protein-complex structure, including non-protein ligands, nucleotides, and metal ions. The model progressively incorporates predicted side-chain conformations as structural context during sequence generation, using a multi-scale graph neural network denoiser that integrates atom- and residue-level information. ADFLIP supports ensemble sampling across multiple structural states obtained from NMR-determined structure ensembles, enabling sequence design for dynamic protein complexes rather than single static conformations. This bears on the generative substrate because it demonstrates that a discrete flow-matching backbone, operating over categorical sequence states rather than continuous coordinates, can serve as an alternative generative mechanism to continuous decoder-based transport for all-atom-conditioned antibody design [7].

FP-AbDiff enforces Fokker–Planck equation consistency along the entire reverse diffusion trajectory over the mixed R3×SO(3) manifold of CDR translations and rotations, coupling a variance-preserving SDE for backbone coordinates with a variance-exploding SDE for residue-frame orientations [8]. On the RAbD benchmark this physics-informed regularizer yields a mean RMSDFv of 0.99 Å for de novo CDR-H3 design, a reported 25% improvement over the prior AbX model, together with the highest reported Contact Amino Acid Recovery of 39.91% [8]. In six-CDR co-design, the same regularizer reduces average full-chain RMSD by approximately 15% and attains a full-chain Amino Acid Recovery of 45.67% on the CDR-H3 loop [8]. These results support the Omniverso claim that the generative substrate benefits from trajectory-level physical consistency constraints on the C-alpha and orientation state, rather than pointwise denoising-score objectives alone [8].

IgCraft implements a Bayesian Flow Network over paired VH/VL antibody sequence tokens, using a two-track transformer with cross-chain interaction blocks and an ESM3-derived structure encoder, comprising approximately 300M trainable parameters trained on 118M unpaired VH sequences, 135M unpaired VL sequences, and 1.5M paired VH/VL sequences. A single trained model supports unconditional sampling, sequence inpainting, inverse folding, and CDR grafting without task-specific retraining, and unconditional sampling yields VH/VL novelty of 10.5/2.7 against a reference-set value of 10.2/2.7 and a p-IgGen baseline of 10.4/3.1. CDR grafting was evaluated on a holdout set of 27 paired mouse antibody structures. This supports the Omniverso claim that a single generative substrate, rather than task-specific architectures, can parameterize paired antibody sequence design across unconditional, conditional, and structure-guided regimes [9].

Ophiuchus-Ab formulates the generative substrate as a diffusion language model trained directly on paired heavy- and light-chain sequences, using an inter-chain-aware cross-attention backbone built on the pre-trained ESM-2 650M and pre-training on around 2.5 million paired antibody sequences drawn from the Observed Antibody Space database. The model assigns independent noise levels per chain, applies focal loss to down-weight well-predicted tokens, and uses complementary masking so that each token position contributes to training, contrasting with the fixed-width residue latent and frozen all-atom decoder used in the Omniverso generative substrate. This supports the Omniverso claim that a diffusion-based process over amino-acid sequence space constitutes a viable generative substrate for antibody design, independent of the explicit Cα-trace parameterization [10].

TFG-Flow introduces a training-free guidance method for multimodal generative flow models that steers continuous coordinates and discrete atom types toward target properties without additional training, combining gradient-based SO(3)-equivariant guidance for continuous variables with unbiased Monte-Carlo importance-sampling guidance for discrete variables inside a flow-matching framework. On quantum-property-targeted molecule generation the method reports an average relative improvement of +20.3% over the best baseline, and on structure-targeted generation it improves similarity to target structures by more than 20% over unconditional generation. These findings support the Omniverso claim that the generative substrate can accommodate plug-and-play, training-free steering of a flow-matching process spanning continuous coordinate and discrete residue-identity variables without retraining the frozen decoder or the flow model itself [11].

## References

1. Geffner T, Didi K, Cao Z, Reidenbach D, Zhang Z, Dallago C, et al.. La-Proteina: Atomistic Protein Generation via Partially Latent Flow Matching. 2025. arXiv:2507.09466 Local corpus: [la-proteina_2507.09466.md](../../literature/full-text/la-proteina_2507.09466.md).

2. Yim J, Campbell A, Foong AYK, Gastegger M, Jiménez-Luna J, Lewis S, et al.. Fast protein backbone generation with SE(3) flow-matching. 2023. arXiv:2310.05297 Local corpus: [frameflow_2310.05297.md](../../literature/full-text/frameflow_2310.05297.md).

3. Huguet G, Vuckovic J, Fatras K, Thibodeau-Laufer E, Lemos P, Islam R, et al.. Sequence-Augmented SE(3)-Flow Matching For Conditional Protein Backbone Generation. 2024. arXiv:2405.20313 Local corpus: [foldflow-2_2405.20313.md](../../literature/full-text/foldflow-2_2405.20313.md).

4. Campbell A, Yim J, Barzilay R, Rainforth T, Jaakkola T. Generative Flows on Discrete State-Spaces: Enabling Multimodal Flows with Applications to Protein Co-Design. 2024. arXiv:2402.04997 Local corpus: [multiflow_2402.04997.md](../../literature/full-text/multiflow_2402.04997.md).

5. Arvanitidis G, Hansen LK, Hauberg S. Latent Space Oddity: on the Curvature of Deep Generative Models. 2017. arXiv:1710.11379 Local corpus: [latent-space-oddity_1710.11379.md](../../literature/full-text/latent-space-oddity_1710.11379.md).

6. Chen RTQ, Lipman Y. Flow Matching on General Geometries. 2023. arXiv:2302.03660 Local corpus: [riemannian-flow-matching_2302.03660.md](../../literature/full-text/riemannian-flow-matching_2302.03660.md).

7. Yi K, Jamali K, Scheres SHW. All-atom inverse protein folding through discrete flow-matching. 2025. arXiv:2507.14156 Local corpus: [adflip_2507.14156.md](../../literature/full-text/adflip_2507.14156.md).

8. Chen J, Xiong Y, Li K, Zhang H, Cai X, Hu W, et al. FP-AbDiff: Improving Score-based Antibody Design by Capturing Nonequilibrium Dynamics through the Underlying Fokker-Planck Equation. 2025. arXiv:2511.03113 Local corpus: [fp-abdiff_2511.03113.md](../../literature/full-text/fp-abdiff_2511.03113.md).

9. Greenig M, Zhao H, Radenkovic V, Ramon A, Sormanni P. IgCraft: A versatile sequence generation framework for antibody discovery and engineering. 2025. arXiv:2503.19821 Local corpus: [igcraft_2503.19821.md](../../literature/full-text/igcraft_2503.19821.md).

10. Zhu Y, Ma J, Yin M, Wu J, Tang L, Zhang Z, et al. Ophiuchus-Ab: A Versatile Generative Foundation Model for Advanced Antibody-Based Immunotherapy. 2026. doi:10.64898/2026.02.02.703197 Local corpus: [ophiuchus-ab.md](../../literature/full-text/ophiuchus-ab.md).

11. Lin H, Li S, Ye H, Yang Y, Ermon S, Liang Y, et al. TFG-Flow: Training-free Guidance in Multimodal Generative Flow. 2025. arXiv:2501.14216 Local corpus: [tfg-flow_2501.14216.md](../../literature/full-text/tfg-flow_2501.14216.md).
