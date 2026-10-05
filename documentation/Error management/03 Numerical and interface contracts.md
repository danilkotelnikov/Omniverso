# Numerical and interface contracts

This chapter binds the mathematical objects in
[[Engine/00 Mathematical Foundations]]–[[Engine/09 Liability, Immunogenicity and Glycan Channels]]
to typed implementation interfaces. A contract becomes admissible when its
property tests, mutation cases, regression vector, failure behaviour, and
numerical profile pass on the locked platform. The text specifies future
implementation evidence; it reports no completed test or model result.

The text below is merged from the 10.1 technical specification tech/08 and
the 10.5 revision chapter 24 [1]. The 10.5 revision restructures headings
and rewrites the state-schema and precision paragraphs; every claim,
identifier, quantity, module name and normative statement present in either
predecessor is preserved. Notation follows 10.1.

```mermaid
flowchart TB
    S["Packed state and master clock"] --> D["Hard decode and soft features"]
    D --> M["Metric and numerical solvers"]
    M --> G["Guidance or stochastic SMC"]
    P["Q-PLATFORM digest"] --> E["Fixed-horizon evidence"]
    G --> E
    E --> C["Scientific capability gates"]
```

The component contracts are detailed in Figure 4A,C (see [[Formatting/02 Figure toolchain]] and skeleton `fig-04-state-coordinates`), Figure 6A,D (skeleton `fig-06-decoder`), Figure 8B–D (skeleton `fig-08-guidance-smc`), Figure 12A,D (skeleton `fig-12-evidence-capability`), and Figure 16D (skeleton `fig-16-platform`).

## 1. State schema, precision, and storage

### 1.1 Packed state

**Module.** `omniverso.model.state_schema`.

Padded storage uses $L_{\max}$ rows and the masks

$$
d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}}.
$$

`state_schema` packs only rows selected by $e_{\mathrm{res}}$. Rows in $m_{\mathrm{res}}\setminus e_{\mathrm{res}}$ remain conditioning data, and rows outside $m_{\mathrm{res}}$ remain padding. The transported vector contains an intrinsic coordinate block and eight standardised latent channels per transported residue. The state and decoder representation follow [[Engine/00 Mathematical Foundations]] §§1 and 5, [[Engine/01 Generative Substrate]] §§1–3, and the stored partially latent protein-model original. [La-Proteina, arXiv:2507.09466](../../literature/full-text/la-proteina_2507.09466.md)

| Coordinate profile | Coordinate packing | $d_x$ | $d_{\mathrm{design}}=d_x+8n_e$ | Required context |
|---|---|---:|---:|---|
| `UNANCHORED_MONOMER` | $(B_e^\top\otimes I_3)x_{C\alpha,e}/\ell_0$ | $3n_e-3$ | $11n_e-3$ | context-free monomer with $e_{\mathrm{res}}=m_{\mathrm{res}}$ |
| `CONTEXT_ANCHORED` | $R_c^\top(x_{C\alpha,i}-a_c)/\ell_0$ for each transported residue | $3n_e$ | $11n_e$ | antigen, fixed framework, external frame, or $\operatorname{supp}(e_{\mathrm{res}})\subsetneq\operatorname{supp}(m_{\mathrm{res}})$ |

$B_e\in\mathbb R^{n_e\times(n_e-1)}$ is digest-bound and satisfies

$$
B_e^\top B_e=I,
\qquad
B_eB_e^\top=I-\frac{1}{n_e}\mathbf{1}\mathbf{1}^\top.
$$

The unanchored inverse map returns the centre-of-mass-free representative. The anchored inverse map returns $a_c+R_c(\ell_0x_i^{\mathrm{design}})$ and retains antibody translation relative to context. The schema binds $B_e$ or $(R_c,a_c)$, $\ell_0$, latent location and scale, residue order, all three masks, chain layout, base-law identifier, and decoder version.

```python
class StateSchema(Protocol):
    coordinate_profile: Literal["UNANCHORED_MONOMER", "CONTEXT_ANCHORED"]
    d_design: int

    def pack(
        self,
        x_ca_A: Tensor,        # [B, L_max, 3]
        z: Tensor,             # [B, L_max, 8]
        e_res: Tensor,         # [B, L_max] bool
        context: ContextBatch,
    ) -> Tensor: ...           # [B, d_design], dimensionless

    def unpack(
        self, q: Tensor, context: ContextBatch
    ) -> StoredState: ...      # padded x_ca_A, z, masks, and profile fields
```

Schema construction rejects $n_e<1$. `UNANCHORED_MONOMER` additionally rejects $n_e<2$, for which its intrinsic coordinate dimension would be zero. Both profiles reject mask-order violations, an ineligible coordinate profile, a non-orthonormal $B_e$, an improper $R_c$, missing context rows, and mismatched digest fields. Packing and unpacking reject any state width other than `d_design`.

### 1.2 Precision by tensor role

The platform profile resolves persistent storage, compute, reduction, and output dtypes. Autocast is a compute context and does not define parameter, optimizer, gradient-reduction, or checkpoint storage.

| Operation | Persistent state | Compute | Reduction and output | TF32 | Autodiff |
|---|---|---|---|---|---|
| Denoiser training | FP32 parameters and AdamW state in the reference profile | BF16 candidate | FP32 loss and norms; collective dtype recorded | qualified profile | VJP; optional non-reentrant block checkpointing |
| Deterministic sampling | qualified weight dtype | BF16 candidate | contract-defined state dtype | qualified profile | `inference_mode` |
| Decoder feature map and $G_\phi$ | frozen FP32 reference | IEEE FP32 | IEEE FP32 | disabled | JVP and VJP through $q$ |
| Conjugate gradient | FP32 warm start and diagonal preconditioner | IEEE FP32 | FP32 residual | disabled | detached solve |
| Unbalanced transport | no trainable state | FP32 | FP32 duals, plan, and objective | disabled | registered cost VJP |
| MGDA quadratic program | no trainable state | FP32 | FP32 weights and checks | disabled | detached solve |
| SMC weights and ESS | checkpointed sampler state | FP32 | FP32 log weights and ESS | n/a | detached arithmetic |
| Fixed-horizon evidence | CPU state | FP64 | FP64 | n/a | detached arithmetic |
| EMA target encoder | FP32 | FP32 update | FP32 | n/a | no grad; checkpointed |

BF16 is the first mixed-precision candidate on A100. FP16 uses `GradScaler`, and its scaler enters the checkpoint. BF16 starts without a scaler. PyTorch documents autocast and gradient scaling in the stored and official AMP references; NVIDIA documents the mixed-precision arithmetic and Tensor Core conditions in the stored guide. ([local PyTorch AMP reference](../../literature/official-docs/pytorch-amp.html); [official PyTorch AMP documentation](https://docs.pytorch.org/docs/stable/amp.html); [local NVIDIA mixed-precision guide](../../literature/official-docs/nvidia-mixed-precision.html); [official NVIDIA mixed-precision guide](https://docs.nvidia.com/deeplearning/performance/mixed-precision-training/index.html))

`omniverso.numerics.precision.ieee_fp32()` records and restores the locked release's matrix-multiplication and convolution precision settings. Process-global precision controls run behind a process-wide barrier or in a separate reference process. [[Hardware/01 NVIDIA Training and Inference Qualification]] §5 owns qualification against eager IEEE FP32. ([local PyTorch CUDA numerical semantics](../../literature/official-docs/pytorch-cuda-semantics.html); [official URL](https://docs.pytorch.org/docs/stable/notes/cuda.html))

### 1.3 State tests and regression vector

- **PT-1, support and round trip.** Both profiles preserve transported latents, masks, context, and padding exactly. Anchored coordinates satisfy $\widehat x_e=x_e$. Unanchored coordinates satisfy $\operatorname{vec}(\widehat x_e)=(B_eB_e^\top\otimes I_3)\operatorname{vec}(x_e)$, the centre-of-mass-free representative. The packed widths equal $11n_e-3$ and $11n_e$. A mutation that packs any $m_{\mathrm{res}}\setminus e_{\mathrm{res}}$ row fails.
- **PT-2, coordinate profiles.** An unanchored reconstruction has centre of mass at most $10^{-10}\ \text{Å}$ in fp64. A joint rigid transform of an anchored antibody and context preserves its context-frame coordinates to $10^{-10}$. Mutations that recenter the anchored state or retain translation in the unanchored state fail.
- **PT-3, padding and order.** Appending padding or permuting padding rows leaves $q$, loss, field, and divergence unchanged. Permuting transported rows without the matching schema permutation fails the digest check.

**RV-1.** Store one synthetic fixture per profile with all masks, $B_e$ or $(R_c,a_c)$, standardisation constants, packed $q$, reconstructed state, and schema digest. Compare FP32 arrays with `(rtol=1e-5, atol=1e-6)` and discrete fields exactly. The smoke test in [[Technical stack/00 Stack Lock]] §5 replays RV-1.

Regression vectors live at `tests/vectors/<id>.npz`. `tests/vectors/index.json` stores every SHA-256, and its digest enters the stack-lock manifest.

## 2. Decoder law and feature map

### 2.1 Hard decoder factorisation

**Module.** `omniverso.model.decoder`.

Let $s_m$ be the assembled active sequence, $s_d$ its designable entries, $s_{m\setminus d}^{c}$ the clamped entries from context, $M_{\mathrm{atom}}(s_m)$ the deterministic Atom37 mask, and $y_e=x_{\neg C\alpha,e}$. The decoder interface implements the exact mixed factorisation

$$
p_{\theta,\phi}(q,s_m,M_{\mathrm{atom}},y_e\mid c)
=p_\theta(q\mid c)\,p_\phi(s_d\mid x_{C\alpha,e},z_e,c)\,
\delta_{s_{m\setminus d}^{c}}(s_{m\setminus d})\,
\delta_{M_{\mathrm{atom}}(s_m)}(M_{\mathrm{atom}})\,
p_\phi(y_e\mid s_m,M_{\mathrm{atom}},x_{C\alpha,e},z_e,c).
$$

The implementation assembles $s_m$ before looking up $M_{\mathrm{atom}}(s_m)$. The coordinate factor is evaluated on present non-$C\alpha$ atom slots of transported rows. Fixed active rows and absent Atom37 slots lie outside that continuous reference measure. This is the factorisation defined in [[Engine/00 Mathematical Foundations]] §5 and [[Engine/01 Generative Substrate]] §2.

The intrinsic-to-physical density correction is

$$
\log p_\theta^{\mathrm{phys}}
=\log p_\theta(q\mid c)-d_x\log \ell_0
-n_e\sum_{r=1}^{8}\log \sigma_{z,r}.
$$

A report states whether it contains an intrinsic state density, a physical-coordinate joint latent density, or a named bound or estimate of the decoded marginal.

### 2.2 Deterministic soft-token feature map

**Module.** `omniverso.model.decoder.soft_features`.

The metric adapter uses deterministic probabilities. At designable positions, $\pi_i=\operatorname{softmax}(\ell_{\phi,i})$; at clamped positions, $\pi_i$ is the one-hot context token. It computes

$$
\overline{M}_{ik}=\sum_{r=1}^{20}\pi_{ir}M_{\neg C\alpha}(r)_k,
\qquad
\widetilde E_i=\sum_{r=1}^{20}\pi_{ir}E_{\mathrm{aa},r},
$$

then performs one joint decoder-mean call with the assembled soft embeddings. Transported means are joined with fixed context coordinates. With every Cartesian channel divided by $\ell_0$ and token channels standardised, the feature vector is

$$
h_\phi(q,c_{\mathrm{gen}})=
\begin{bmatrix}
\operatorname{vec}_m(\bar x_{C\alpha,m}^{(g)})\\
\operatorname{vec}_m(\overline{M}\odot\bar{\widetilde\mu}_{\phi,m}^{(g)})\\
\operatorname{vec}_m(\widetilde\pi_m)
\end{bmatrix}
\in\mathbb R^{131n_m}.
$$

Decoder parameters, embeddings, fixed rows, and clamped tokens are frozen. Gradients pass through $q$, $\pi$, $\overline{M}$, and the joint soft-token evaluation. Hard export uses the factorisation in §2.1.

- **PT-4, hard factor order.** Clamped tokens survive exactly, the Atom37 mask equals the lookup on assembled $s_m$, and only present transported atom slots contribute to the coordinate log density.
- **PT-5, continuous adapter.** JVP/VJP duality and fp64 central differences agree on $h_\phi$. Mutations using `argmax`, independent per-token decoder calls, or a hard Atom37 mask in the differentiable path fail.

## 3. One master clock and intrinsic divergence

### 3.1 Master-time field

**Module.** `omniverso.model.flow`.

One master variable $u\in[0,1]$ drives two absolutely continuous, nondecreasing schedules with shared endpoints. The network returns velocities per unit block clock:

```python
class BlockClockVelocity(Protocol):
    def __call__(
        self,
        q: Tensor,            # [B, d_design]
        u: Tensor,            # [B] in [0, 1]
        context: ContextBatch,
        schema: StateSchema,
    ) -> tuple[Tensor, Tensor]:
        # v_x [B, d_x], v_z [B, 8*n_e]
        ...
```

Sampling forms the master-time field

$$
f_\theta(q,u,c)=
\left(t_x'(u)v_\theta^x(q,t_x(u),t_z(u),c),\;
t_z'(u)v_\theta^z(q,t_x(u),t_z(u),c)\right).
$$

Training compares the two heads with block-clock endpoint differences. Sampling, editing, guidance, and divergence multiply by $t_x'$ and $t_z'$ exactly once. This two-schedule construction follows the stored partially latent source and the derivation in [[Engine/00 Mathematical Foundations]] §4. [La-Proteina, arXiv:2507.09466](../../literature/full-text/la-proteina_2507.09466.md)

The deterministic production solver uses fixed-step Heun over `n_steps` master-time intervals. The unanchored state stays in its intrinsic basis. The anchored state stays in its context frame and retains relative translation. A schedule with singular endpoint coefficients declares an open integration interval and endpoint approximation. A nonfinite schedule value, head, or state aborts before hard decoding.

- **PT-6, schedule chain rule.** Autodiff derivatives of both paired paths agree with $t_x'v_x$ and $t_z'v_z$ at 64 interior master times. A mutation that applies either derivative twice fails.
- **PT-7, profile covariance.** Unanchored expanded coordinate velocities rotate covariantly and have zero mean. Anchored field outputs are invariant in the co-rotated context chart and reconstruct covariant physical velocities.

**RV-5.** Store one fixture per coordinate profile with $u$, $t_x(u)$, $t_z(u)$, both schedule derivatives, both head outputs, the assembled master-time field, and one fixed-step Heun update. Compare floating arrays at `(rtol=1e-6, atol=1e-8)` and profile/schema fields exactly.

### 3.2 Continuous-flow density

**Module.** `omniverso.model.flow.divergence`.

The trace uses exactly the intrinsic axes:

$$
\mathrm{div}_{\mathcal M}f_\theta
=t_x'(u)\operatorname{tr}\!\left(\frac{\partial v_\theta^x}{\partial x^{\mathrm{design}}}\right)
+t_z'(u)\operatorname{tr}\!\left(\frac{\partial v_\theta^z}{\partial z_e}\right).
$$

Along the ODE,

$$
\log p_1(q_1\mid c)=\log p_0(q_0\mid c)
-\int_0^1\operatorname{div}_{\mathcal M}f_\theta(q_u,u,c)\,\mathrm du.
$$

The calculation is the intrinsic continuous-flow change of variables derived in [[Engine/00 Mathematical Foundations]] §15 and supported by the stored flow-matching original. [flow-matching_2210.02747.pdf](../../literature/full-text/flow-matching_2210.02747.md)

```python
class FlowDensity(Protocol):
    def evaluate(
        self,
        q0: Tensor,                     # [D] IEEE FP32
        condition: Conditioning,
        schema: StateSchema,
        trace_mode: Literal["exact", "hutchinson"],
        n_draws: int = 8,
        probe_seed: int | None = None,
    ) -> FlowDensityResult: ...
```

`FlowDensityResult` contains `intrinsic_log_p0`, `divergence_integral`, `intrinsic_log_p1`, `physical_joint_correction`, field and schema digests, coordinate profile, $D$, direction, interval, scheme, step count, expected and realised NFE, step-doubling discrepancy, probe distribution, draw count, seed, and empirical standard error. Hutchinson probes are drawn directly in $\mathbb R^D$ and remain fixed through one ODE solve. Exact mode forms the implemented trace on small fixtures. Fixed-step Heun must realise its scheme-derived NFE. An NFE mismatch, a nonfinite trace, or a failed step-doubling criterion returns `not_converged` and no density value.

- **PT-29, exact trace.** For $D\le64$, compare direct trace and Hutchinson estimates at probe counts $8,32,128$. The largest estimate must lie within three reported standard errors of the direct trace, and the registered discrepancy sequence must decrease.
- **PT-30, seeded probes.** Identical probe seed, draw count, schema, and step count give bit-identical results within the qualified stack. A mutation that ignores the seed fails.
- **PT-31, ODE convergence.** Realised NFE equals the scheme-derived count. On analytic toy fields, the $N$-versus-$2N$ discrepancy decreases at Heun's expected order.

**RV-9.** Store one fixture per coordinate profile with base log density, divergence integral, intrinsic endpoint log density, physical correction, probe record, residual trace, and NFE. Compare floating values at `(rtol=1e-6, atol=1e-8)` and discrete fields exactly.

## 4. Decoder-feature metric and linear solve

**Modules.** `omniverso.model.preconditioner` and `omniverso.numerics.cg`.

Let $J_h=\partial h_\phi(q,c_{\mathrm{gen}})/\partial q$. The metric is

$$
G_\phi(q,c_{\mathrm{gen}},c_{\mathrm{guide}})
=J_h(q,c_{\mathrm{gen}})^\top
W(c_{\mathrm{guide}})J_h(q,c_{\mathrm{gen}})+\tau_GI_D,
\qquad \tau_G>0.
$$

$W(c_{\mathrm{guide}})$ is symmetric positive semidefinite. Its Cartesian blocks use scalar residue or residue-pair weights tensored with $I_3$. For the joint rotation representation $\rho(R)$ on feature space,

$$
W(c_{\mathrm{guide},R})\rho(R)
=\rho(R)W(c_{\mathrm{guide}}).
$$

Sequence blocks use the identity representation. This rule makes the weighted feature norm rotation-compatible. The pullback construction is supported by the stored decoder-geometry original; $h_\phi$, $W$, feature scales, and $\tau_G$ are project definitions. [latent-space-oddity_1710.11379.pdf](../../literature/full-text/latent-space-oddity_1710.11379.md)

$G_\phi$ has shape $D\times D$ and satisfies $v^\top G_\phi v\ge\tau_G\|v\|_2^2$. A matrix-vector product performs one JVP through $h_\phi$, applies $W$, performs one VJP, and adds the ridge. The dense matrix appears only in small regression fixtures.

```python
class DecoderMetric(Protocol):
    def matvec(
        self, q: Tensor, v: Tensor, generation_context: ContextBatch,
        steering_context: SteeringContext,
        schema: StateSchema, feature_weight: FeatureWeight,
    ) -> Tensor: ...                    # [B, D] IEEE FP32

    def solve(
        self, q: Tensor, grad_u: Tensor, generation_context: ContextBatch,
        steering_context: SteeringContext,
        schema: StateSchema, feature_weight: FeatureWeight,
        warm_start: Tensor | None = None,
    ) -> MetricSolve: ...
```

Matrix-free preconditioned conjugate gradient solves $G_\phi\Delta=\nabla_qU$ on all $D$ intrinsic axes. Interface emphasis belongs to $W$ and the utility. The diagonal preconditioner estimates $\operatorname{diag}(G_\phi)$ with registered probes, includes the ridge once, and floors values at $\tau_G$. Its seed, probe count, refresh interval, and dense-fixture error are recorded.

The initial solver profile uses `max_iter = 64` and `rtol = 1e-4`. Convergence requires

$$
\|G_\phi\Delta-\nabla_qU\|_2
\le\texttt{rtol}\|\nabla_qU\|_2.
$$

The increment $\delta q=h\kappa\Delta$ is rescaled when $\left(\delta q^\top G_\phi\delta q\right)^{1/2}>\Delta_G$. JVP, VJP, diagonal estimation, CG, and the residual run in IEEE FP32. A missing forward-mode rule selects the registered double-backward path and records its cost.

A residual miss, nonfinite iterate, symmetry violation, or detected negative curvature selects diagonal metric guidance. Failure of that branch selects the Euclidean gradient with the registered clash penalty. Every branch records its mode, residual, iteration count, probe record, and trust-region result. A fallback frequency above the registered F-Gphi ceiling disables metric guidance.

- **PT-8, metric algebra.** Random probes verify symmetry and $v^\top G_\phi v\ge\tau_G\|v\|^2$ in both profiles.
- **PT-9, rotation compatibility.** Joint rotations of state and context satisfy the registered covariance of $h_\phi$, $W$, $G_\phi$, and $G_\phi^{-1}\nabla U$. An anisotropic Cartesian-weight mutation fails.
- **PT-10, CG residual.** A converged result meets the residual bound and agrees with `torch.linalg.solve` on a dense small-$D$ fixture at `(rtol=1e-4, atol=1e-6)`.
- **PT-11, trust cap.** An increment inside the metric trust region is unchanged bit for bit; an outside increment lies on the boundary within `1e-6` relative error.

**RV-2.** Store a frozen four-layer soft-token decoder with one fixture per profile, rotation-compatible $W$, $\tau_G=10^{-3}$, dense $G_\phi$, a right-hand side, CG result, fallback result, and iteration count.

## 5. Contact plan and common-space Sinkhorn divergence

**Modules.** `omniverso.numerics.transport.contact_plan` and `omniverso.numerics.transport.common_space_divergence`.

For editable-residue masses $\mu_R$, epitope masses $\mu_E$, and dimensionless cost $C=C^{\mathrm{geom}}+\beta_{\mathrm{chem}}C^{\mathrm{chem}}$, the contact plan minimises

$$
\mathcal L_{\mathrm{plan}}(\Gamma)
=\langle\Gamma,C\rangle
+\rho_{\mathrm{OT}}\mathrm{KL}(\Gamma\mathbf{1}\mid\mu_R)
+\rho_{\mathrm{OT}}\mathrm{KL}(\Gamma^\top\mathbf{1}\mid\mu_E)
+\varepsilon_{\mathrm{OT}}\mathrm{KL}(\Gamma\mid\mu_R\otimes\mu_E),
\qquad \Gamma\ge0.
$$

with

$$
\mathrm{KL}(u\mid v)=\sum_i\left[u_i\log\left(\frac{u_i}{v_i}\right)-u_i+v_i\right].
$$

The zero and infinite conventions follow [[Engine/00 Mathematical Foundations]] §11.2. Unbalanced entropic transport and scaling algorithms are given in the complete stored originals. [chizat-unbalanced-transport_1607.05816.pdf](../../literature/full-text/chizat-unbalanced-transport_1607.05816.md) [sejourne-unbalanced-sinkhorn_1910.12958.pdf](../../literature/full-text/sejourne-unbalanced-sinkhorn_1910.12958.md)

The common-space Sinkhorn divergence has another type. It accepts measures $\alpha$ and $\beta$ on one feature space $\mathcal Z$ and builds every self- and cross-cost from one symmetric ground cost:

$$
S_{\varepsilon,\rho}(\alpha,\beta)
=\mathrm{OT}_{\varepsilon,\rho}(\alpha,\beta)
-\frac{1}{2}\mathrm{OT}_{\varepsilon,\rho}(\alpha,\alpha)
-\frac{1}{2}\mathrm{OT}_{\varepsilon,\rho}(\beta,\beta)
+\frac{\varepsilon}{2}\left(\mathfrak m(\alpha)-\mathfrak m(\beta)\right)^2.
$$

The rectangular chemistry-aware contact matrix is accepted only by `contact_plan`. `common_space_divergence` requires a feature-map digest plus $RR$, $RE$, $ER$, and $EE$ cost digests under identical $(\varepsilon,\rho)$ and entropy convention. The formula and its common-space conditions are documented by Séjourné et al. [sejourne-unbalanced-sinkhorn_1910.12958.pdf](../../literature/full-text/sejourne-unbalanced-sinkhorn_1910.12958.md)

```python
class ContactPlan(Protocol):
    def solve(
        self, cost: Tensor, mu_r: Tensor, mu_e: Tensor,
        eps: float, rho: float, mask_r: Tensor, mask_e: Tensor,
    ) -> ContactPlanResult: ...

class CommonSpaceDivergence(Protocol):
    def compare(
        self, alpha: PositiveMeasureBatch, beta: PositiveMeasureBatch,
        ground_cost: SymmetricCommonSpaceCost, eps: float, rho: float,
    ) -> DivergenceResult: ...
```

Both solvers use fp32 log-domain scaling. Costs use one registered scale shared by the compared objects. Per-pair min–max scaling is rejected. Inputs require finite active costs, nonnegative masses, and positive active mass on each side. The initial profile sets `eps = 0.05`, `rho = 1.0`, `max_iter = 500`, `dual_residual_tol = 1e-6`, and `relative_objective_tol = 1e-7`. Every ten iterations, it checks both the log-scaling fixed-point residual and relative objective change. A cap hit, nonfinite dual, negative plan entry, or failed residual-patience rule raises `TransportNonConvergence` and emits no plan.

The cost-only training mode differentiates $\langle\Gamma^\star.\mathrm{detach}(),C\rangle$ while masses, $\varepsilon$, and $\rho$ remain fixed. Its VJP is qualified against fp64 finite differences of the converged optimum over a tightening residual sequence. Trainable masses or hyperparameters require a separate implicit-derivative profile.

- **PT-12, marginal relaxation.** On a positive fixture, increasing $\rho$ reduces deviation from balanced marginals and the largest-$\rho$ plan agrees with a balanced reference to $10^{-4}$.
- **PT-13, interface separation.** Each interface rejects the other's cost schema. A mutation that reuses the rectangular contact matrix in divergence self-terms fails.
- **PT-14, common-space divergence.** Under the source conditions, identity, symmetry, and nonnegativity hold within the registered solver tolerance.
- **PT-15, cost VJP.** The cost-only VJP agrees with fp64 central differences at $h=10^{-4}$ to relative error $10^{-4}$ after the strict residual passes.

**RV-3.** Store one $12\times20$ contact problem and one pair of common-space measures. Record cost scales, duals, plan, objective components, transported mass, the divergence's four terms, residual traces, and iteration counts.

## 6. Min-norm multi-objective guidance

**Module.** `omniverso.numerics.minnorm`.

Write each guided criterion as a differentiable loss $f_i$ to minimise and scale it by a registered positive $r_i$. With $g_i=\nabla_q[(f_i-b_i)/r_i]$ and $a_i=G_\phi^{-1}g_i$, solve

$$
\lambda^\star=\arg\min_{\lambda\in\Delta}
\left\|\sum_i\lambda_i a_i\right\|_{G_\phi}^2,
\qquad
w=\sum_i\lambda_i^\star a_i.
$$

The MGDA Gram matrix is $H^{\mathrm{MGDA}}_{ij}=g_i^\top a_j$. The direction $-w$ satisfies the pointwise inequalities

$$
g_i^\top w\ge\|w\|_{G_\phi}^2,
\qquad
D\widetilde f_i(q)[-w]\le-\|w\|_{G_\phi}^2.
$$

The $G_\phi$-metric projection proof and finite-step Armijo/backtracking contract are derived in [[Engine/00 Mathematical Foundations]] §14. The stored MGDA originals supply the Euclidean minimum-norm construction, Pareto-stationary/common-descent result, and common-decrease step-length precedent. [desideri-mgda.pdf](../../literature/full-text/desideri-mgda.md) [sener-koltun_1810.04650.pdf](../../literature/full-text/sener-koltun_1810.04650.md)

```python
class MinNormDirection(Protocol):
    def solve(
        self,
        scaled_gradients: Tensor,          # [m, D] rows g_i
        preconditioned: Tensor,            # [m, D] rows a_i
        gram: Tensor | None = None,        # [m, m], g_i^T a_j
    ) -> MinNormResult: ...
```

Inputs require $m\ge1$, width $D$, finite values, positive scaling constants, and one metric/schema digest. The solver records Gram asymmetry before symmetrisation and rejects a negative diagonal or an eigenvalue below the registered PSD tolerance. For $m=2$, it uses the closed form with deterministic tie weight $1/2$. For $m>2$, Frank–Wolfe uses `max_iter = 50` and a gap tolerance of $10^{-6}\operatorname{tr}(H^{\mathrm{MGDA}})/m$. Factorisation jitter may assist numerical work and never enters the reported unjittered norm.

The implementation checks $g_i^\top w\ge\|w\|_G^2-\varepsilon_{\mathrm{desc}}$ on the original typed inputs. One miss tightens CG and QP tolerances; a second miss raises. When $\|w\|_G\le10^{-8}\max_i\|a_i\|_G$, the result is `pareto_stationary_within_tolerance` and the guidance contribution is zero. A finite step uses common Armijo backtracking, the same registered decoder-metric radius $\Delta_G$ used by single-objective guidance, and decoded hard constraints; exhaustion returns `no_acceptable_step`.

- **PT-17, typed Gram.** Explicit $g_i^\top G^{-1}g_j$ agrees with the supplied Gram and every returned nonzero direction passes the common-descent inequalities.
- **PT-18, simplex.** Weights are nonnegative and sum to one within $10^{-6}$.
- **PT-19, zero case.** A convex hull containing the origin returns the stationary-within-tolerance status and zero guidance.
- **PT-20, finite step.** Every accepted update passes all Armijo inequalities, the metric trust region, and hard decoded constraints.

**RV-6.** Store an $m=4$, $D=64$ SPD fixture with gradients, preconditioned vectors, Gram matrix, weights, metric norm, descent margins, backtracking trials, and iteration counts.

## 7. Deterministic guidance and stochastic SMC profile

### 7.1 Controlled ODE pushforward

The deterministic guided field is

$$
\widetilde f(q,u,c_{\mathrm{gen}},c_{\mathrm{guide}})
=f_\theta(q,u,c_{\mathrm{gen}})
+\kappa(u;c_{\mathrm{guide}})
G_\phi(q,c_{\mathrm{gen}},c_{\mathrm{guide}})^{-1}
\nabla_qU(q,u,c_{\mathrm{gen}},c_{\mathrm{guide}}).
$$

Its endpoint law is the controlled pushforward $(\widetilde\psi_1)_\#p_0$. Deterministic base and guided solver updates define distinct Dirac kernels and do not supply an importance-density ratio. Matched guided/unguided runs measure endpoint enrichment, hard-decoder change, and solver sensitivity under the controlled-pushforward contract in [[Engine/00 Mathematical Foundations]] §8.

### 7.2 SMC on registered stochastic kernels

**Module.** `omniverso.numerics.smc`.

SMC is feature-conditional on a registered stochastic transition profile, such as the score-enabled SDE in [[Engine/00 Mathematical Foundations]] §7. At checkpoint $j$, let $\mathsf K_j(q_{j-1},\mathrm dq_j)$ be the base kernel, $\mathsf R_j(q_{j-1},\mathrm dq_j)$ the proposal, and $\Psi_j\ge0$ the path potential. Admission requires the support relation

$$
\mathsf K_j(q_{j-1},\cdot)\ll \mathsf R_j(q_{j-1},\cdot).
$$

The incremental weight is

$$
\omega_j(q_{j-1},q_j)=\Psi_j(q_{j-1},q_j)
\frac{\mathrm{d}\mathsf K_j(q_{j-1},\cdot)}{\mathrm{d}\mathsf R_j(q_{j-1},\cdot)}(q_j).
$$

The ratio and asymptotic scope of twisted diffusion sampling are documented in the complete stored original. At finite particle count, the weighted cloud remains a finite empirical approximation. [wu-twisted-diffusion-sampler_2306.17775.pdf](../../literature/full-text/wu-twisted-diffusion-sampler_2306.17775.md)

```python
class StochasticSMC(Protocol):
    def step(
        self,
        particles: Tensor,       # [B, K_particles, D] FP32
        log_weights: Tensor,     # [B, K_particles] FP32
        kernel: RegisteredStochasticKernel,
        proposal: RegisteredStochasticKernel,
        potential: RegisteredPotential,
        rng: Generator,
    ) -> SMCState: ...
```

Without resampling, accumulated weights carry into the next increment. After resampling, ancestor indices are drawn from normalised weights and all carried weights reset to $1/K_{\mathrm{particles}}$. The resampling rule, particle order, seed, ancestors, pre-resampling weights, reset weights, ESS, kernel digest, proposal digest, and potential digest are stored.

Weights are accumulated in log space. `NaN`, positive infinity, a failed support check, zero total weight, or a row with no finite target weight raises `ParticleDegeneracy`; no max-weight continuation is emitted as SMC. With finite positive total weight,

$$
\bar w_k=\frac{w_k}{\sum_r w_r},
\qquad
\mathrm{ESS}=\frac{1}{\sum_k\bar w_k^2}\in[1,K_{\mathrm{particles}}].
$$

Particle count, checkpoint grid, ESS threshold, and resampling rule belong to the stochastic profile. The deterministic production profile has `smc_status: not_applicable_deterministic_pushforward`.

- **PT-21, identity proposal.** With $\mathsf R_j=\mathsf K_j$ and $\Psi_j=1$, incremental weights are one and the particles match independent base-kernel trajectories at the same seeds.
- **PT-22, ancestry and ESS.** ESS stays in $[1,K_{\mathrm{particles}}]$; resampling uses normalised previous weights and resets carried weights exactly.
- **PT-23, finite enumerated law.** On a two-step finite model, weighted terminal probabilities match direct enumeration. Mutations omitting the potential or Radon–Nikodym factor fail.

**RV-7.** Store a fixed stochastic-kernel fixture with log transition ratios, potentials, ESS, resampling decisions, ancestors, terminal weights, and degeneracy status. Compare floating values with `(rtol=1e-6, atol=1e-8)` and discrete fields exactly.

## 8. Condition-matched contrastive diagnostic

**Module.** `omniverso.eval.information`.

Draw a design uniformly, then a transported residue uniformly from that design. For each anchor, candidate slot 1 is the joint antigen memory and the remaining slots are draws matched on the exact framework and residue-position condition. The diagnostic is

$$
\widehat I_{b,r}=\log K+s(z_{b,r},M_{b,r}^{(1)},f_{b,r},r)
-\operatorname{LSE}_{k=1}^{K}s(z_{b,r},M_{b,r}^{(k)},f_{b,r},r),
$$

averaged first over residues within design and then over designs. The endpoint is a condition-matched contrastive score with ceiling $\log K$. [[Engine/02 Antigen Conditioning]] §5.3 owns F-MI. The implementation does not label this project diagnostic as a mutual-information lower bound.

```python
class ConditionalContrast(Protocol):
    def estimate(
        self, z: Tensor, framework: Tensor, memories: Tensor,
        condition_id: Tensor, candidate_condition_id: Tensor,
        e_res: Tensor,
    ) -> ContrastResult: ...
```

Every candidate condition id must equal the anchor condition id. A missing matched-negative set returns `unavailable_matched_negatives`. The candidate count includes the positive. A configured floor at or above the smallest deployed $\log K$ ceiling is rejected. Scores use the guarded log-sum-exp in §10.

- **PT-24, ceiling and matching.** The score is at most $\log K+10^{-6}$ and every negative matches the anchor condition.
- **PT-25, confounding fixture.** Independent $Z$ and $M$ sharing only the condition yield a near-zero matched score; deliberately unmatched negatives produce the expected spurious signal and are rejected by the schema.
- **PT-26, sampling law.** Padding and unequal lengths agree with an explicit design-uniform, residue-uniform calculation.

**RV-8.** Store a condition-matched synthetic fixture with unequal masks, planted dependence, candidate ids, score, and arithmetic ceiling.

## 9. Fixed-horizon evidence contract

**Modules.** `omniverso.eval.evidence` and `omniverso.infer.coverage.fixed_grid`.

Every evaluative consumer has the canonical tuple

$$
(\mathcal P,\mathcal U,n,T,I,\alpha,\tau,\mathcal M_{\mathrm{mult}}),
$$

implemented with the exact record keys `(P, U, n, T, I, alpha, tau, M_mult)`. `P` names the population and sampling rule; `U` names the independent unit; `n` is the committed terminal unit count; `T` is the statistic evaluated once; `I` is the fixed-horizon uncertainty procedure; `alpha` is its predeclared error probability; `tau` contains threshold, comparison, and failure direction; and `M_mult` identifies the consumer's multiplicity rule. [[Engine/00 Mathematical Foundations]] §16 defines the tuple and derives its binomial example.

```python
class EvidenceSpec(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    P: PopulationSpec
    U: IndependentUnitSpec
    n: PositiveInt
    T: StatisticSpec
    I: FixedHorizonIntervalSpec
    alpha: confloat(gt=0.0, lt=1.0)
    tau: ThresholdSpec
    M_mult: MultiplicitySpec
```

The evaluator verifies the population digest, independent-unit ids, exact terminal $n$, statistic orientation, interval method, confidence level, threshold, and multiplicity digest before reading outcomes. A smaller sample returns `underpowered`; a digest or orientation mismatch returns `malformed_evidence_spec`. Neither status yields a pass. The interval is evaluated once when the committed terminal set is complete.

The signed cross-reactivity grid uses the forbidden-hit and required-miss losses of [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] §§3–4. It computes both upper fixed-horizon endpoints on every preregistered $(\lambda_f,\lambda_r)$ cell. The selected cell follows the registered deterministic tie rule. An empty acceptable set returns `empirical_grid_empty` and blocks export. The implementation cannot append a threshold after observing the grid.

Importance-weighted panel estimates verify $q_k>0$ wherever $\nu_k>0$, positive total weight, and one reference measure id. They report raw ratios, normalised weights, maximum weight, and $K_{\mathrm{eff}}=1/\sum_kw_k^2$. A zero total weight or mixed reference measure returns a typed failure before normalisation.

- **PT-32, evidence identity.** Changing any tuple component changes the evidence-spec digest; the evaluator rejects a result computed under the old digest.
- **PT-33, failure-side orientation.** Floors read lower endpoints, ceilings read upper endpoints, and deterministic enumerations carry `bound: null` only when the signed registry permits it.
- **PT-34, grid totality.** Every preregistered cell receives both tier estimates and intervals; an empty set returns the typed empty status.
- **PT-35, panel support.** Duplicating a sampled panel member with proposal-weight correction leaves the reference measure estimate invariant within Monte Carlo tolerance; zero support and zero total weight fail before normalisation.

**RV-4.** Store a two-dimensional signed grid with a known feasible cell, exact tie, and an empty-set companion fixture. Compare cell masks and statuses exactly and FP64 endpoints at `(rtol=1e-10, atol=1e-12)`.

## 10. Global numerical guards and separation

**Module.** `omniverso.numerics.stability`.

`masked_logsumexp(x, mask, dim)` verifies at least one valid entry in every reduced slice, reports invalid slice indices, fills masked entries with $-\infty$, and calls `torch.logsumexp`. An all-masked slice raises before arithmetic. Transport, SMC, contrastive scoring, and any masked attention use this helper.

Training checks the scalar loss before backward, unscaled gradients before clipping, the gradient norm, parameter-update norm, and registered model outputs. A nonfinite value prevents `optimizer.step()`, records the first offending tensor when available, and writes a bounded diagnostic snapshot. The failed in-memory state cannot become a committed checkpoint. FP16 checks occur after `GradScaler.unscale_`.

The Interface-JEPA target encoder uses FP32 EMA state and updates once after each optimizer step. EMA parameters have `requires_grad=False` and enter the Distributed Checkpoint state with model, optimizer, scheduler, RNG, counters, and data cursor. [[Hardware/01 NVIDIA Training and Inference Qualification]] §10 owns round-trip, fault, and world-size tests. ([local PyTorch Distributed Checkpoint reference](../../literature/official-docs/pytorch-distributed-checkpoint.html); [official URL](https://docs.pytorch.org/docs/stable/distributed.checkpoint.html))

The co-folding judge and external predictors execute under `torch.inference_mode()` with frozen parameters. `omniverso.eval.contracts.assert_detached` checks inputs and outputs at the boundary. **PT-27** verifies that backward through a judge output raises. **PT-28** verifies that a complete design step containing a judge call gives no gradient to the denoiser or steering surrogates.

## 11. Contract registry

| Object | Owner | Property tests | Regression vector | Phase |
|---|---|---|---|---|
| State schema | `omniverso.model.state_schema` | PT-1…PT-3 | RV-1 | 2 |
| Hard decoder and soft features | `omniverso.model.decoder` | PT-4, PT-5 | RV-2 | 2 |
| Master-time field | `omniverso.model.flow` | PT-6, PT-7 | RV-5 | 3 |
| Decoder metric and CG | `omniverso.model.preconditioner`, `omniverso.numerics.cg` | PT-8…PT-11 | RV-2 | 2 |
| Contact plan and common-space divergence | `omniverso.numerics.transport` | PT-12…PT-15 | RV-3 | 4 |
| Fixed-horizon evidence and signed grid | `omniverso.eval.evidence`, `omniverso.infer.coverage.fixed_grid` | PT-32…PT-35 | RV-4 | 7 |
| MGDA | `omniverso.numerics.minnorm` | PT-17…PT-20 | RV-6 | 5 |
| Stochastic SMC profile | `omniverso.numerics.smc` | PT-21…PT-23 | RV-7 | 5 |
| Condition-matched contrast | `omniverso.eval.information` | PT-24…PT-26 | RV-8 | 4 |
| Judge autograd separation | `omniverso.eval.contracts` | PT-27, PT-28 | — | 6 |
| Intrinsic flow density | `omniverso.model.flow.divergence` | PT-29…PT-31 | RV-9 | 3 |

Every property test has a stored mutation case that changes one required behaviour and must fail in CI. A phase cannot pass on test count alone; the mutation case and regression-vector digest must match the stack-lock manifest.

## References

1. Numerical and interface contracts (10.5 revision), chapter 24.
   `Omniverso-production-10.5-latex.pdf` pp. 294–313.
