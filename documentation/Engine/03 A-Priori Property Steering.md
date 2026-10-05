# A-Priori Property Steering

Property steering modifies the master-clock velocity during candidate generation.
The steering terms are differentiable model scores with declared endpoint types;
each proposes a direction in model state. Predicted binding, polyspecificity, and
presentation retain model-endpoint provenance until the named assay runs.

For state $q=(x^{\mathrm{design}},z_e)$ packed over the transported mask
$e_{\mathrm{res}}$ in the selected coordinate profile from
[[Engine/01 Generative Substrate]], let
$\Delta_{\mathrm{guide}}=(\Delta_x,\Delta_z)$ be the capped state-space direction
selected in §§2–4. The proposed master-clock field is

$$
\frac{dq}{du}=
\begin{bmatrix}
\dot t_x(u)v_\theta^x(q,t_x,t_z;c_{\mathrm{gen}})\\
\dot t_z(u)v_\theta^z(q,t_x,t_z;c_{\mathrm{gen}})
\end{bmatrix}
+\kappa(u;c_{\mathrm{guide}})
\Delta_{\mathrm{guide}}(q,u;c_{\mathrm{gen}},c_{\mathrm{guide}}),
$$

where $t_x,t_z$ follow [[Engine/01 Generative Substrate]], $c_{\mathrm{gen}}$ carries
the direct model condition, $c_{\mathrm{guide}}$ carries the admitted steering heads,
panel members, gains, feature weights and trust limits, and $\kappa$ is a bounded
master-time gain. The schedule derivatives convert the two learned heads to master-
time velocity exactly once. The gain applies to $\Delta_{\mathrm{guide}}$ directly in
master-time units. Vector field, trust region, and gradient act on packed
$e_{\mathrm{res}}$ axes. Sequence-derived gradients enter through logits at
$d_{\mathrm{res}}$ positions; residues in $e_{\mathrm{res}}\setminus d_{\mathrm{res}}$
keep clamped identities while retaining geometric motion. Every run stores unguided
and guided trajectories under matched base noise.

```mermaid
flowchart TB
    S["Typed surrogate scores"] --> C["Scale and calibrate"]
    C --> P["Pessimistic endpoint losses"]
    P --> M["Metric MGDA direction"]
    M --> T["Trust-region cap"]
    T --> V["Master-clock velocity"]
    V --> G{"Hard gates pass?"}
    G -->|"yes"| A["Admit update"]
    G -->|"no"| R["Reject update"]
```

The metric minimum-norm construction and hard-admission boundary are shown in [[figures/prompts/fig-08-guidance-smc|Figure 8A–B]].

## 1. Endpoint types

Steering begins with a type declaration. Aggregation applies only within a shared
endpoint type, units, assay mapping, and target condition.

| Endpoint type | Symbol | Statistical object | Permitted use |
|---|---|---|---|
| `pose_score` | $U_{\mathrm{pose}}(X,A)$ | geometry-model score for one proposed complex | geometry steering and triage |
| `pair_binding_probability` | $U_{\mathrm{bind}}(X,A)$ | calibrated probability or log-odds for a named antibody-antigen pair and assay family | pair-specific steering after calibration |
| `affinity_value` | $U_{\mathrm{aff}}(X,A)$ | predicted $\log K_D$, $\Delta G$, or assay-specific response with units | steering only within the registered assay mapping |
| `generic_polyspecificity` | $U_{\mathrm{poly}}(X)$ | candidate-level stickiness/polyreactivity proxy | generic developability penalty |
| `pair_off_target` | $U_{\mathrm{off}}(X,A^-)$ | pair-specific score for a named off-target | negative design |
| `predicted_mhcII_presentation_load` | $U_{\mathrm{MHCII}}(X;H)$ | predicted peptide-MHC-II presentation burden for an HLA panel | sequence-level penalty |
| `chemical_liability` | $U_{\mathrm{chem}}(X)$ | deterministic motif or structure-context channel | hard gate or bounded penalty |

Docking confidence is a `pose_score`. A generic polyspecificity reagent assay is a
`generic_polyspecificity` endpoint. Pair binding has its own calibrated endpoint and
assay mapping. The PSR study measures interaction with a polyspecificity reagent and
supports a candidate-level developability proxy. Antigen-specific off-target steering
draws on a separately calibrated pair oracle.
[Harvey et al., full text](../../literature/full-text/harvey-psr-polyreactivity.md)

## 2. Clean-state guidance

Property models consume a decoded or approximately clean state. Let

$$
\widehat x^{\mathrm{design}}_1=x^{\mathrm{design}}_u+[1-t_x(u)]v_\theta^x(q_u,t_x,t_z;c_{\mathrm{gen}}),
\qquad
\widehat z_1=z_{e,u}+[1-t_z(u)]v_\theta^z(q_u,t_x,t_z;c_{\mathrm{gen}}).
$$

Set $\widehat q_1=(\widehat x^{\mathrm{design}}_1,\widehat z_1)$. For the linear block paths in
[[Engine/01 Generative Substrate]], this is the
endpoint estimator induced by the schedule-time endpoint-difference heads. A future
flow parameterisation supplies its own registered endpoint map. A differentiable
utility acts on the continuous decoder surface:

$$
U_j(q_u,u;c_{\mathrm{gen}},c_{\mathrm{guide}})=
\widetilde U_j\!\left(h_\phi
(\widehat q_1,c_{\mathrm{gen}}),c_{\mathrm{guide}}\right).
$$

Its raw gradient is $g_j=\nabla_q U_j$. The decoder-Jacobian preconditioner from
[[Engine/01 Generative Substrate]] gives the ascent direction

$$
d_j=G_\phi(q;c_{\mathrm{gen}},c_{\mathrm{guide}})^{-1}g_j.
$$

For a selected or combined ascent direction $d$, the update is capped in the same
metric:

$$
\Delta_{\mathrm{guide}}=\alpha d,\qquad
\alpha=\min\!\left(1,
\frac{r_G}{\sqrt{d^\top
G_\phi(q;c_{\mathrm{gen}},c_{\mathrm{guide}})d}+\epsilon}\right).
$$

$r_G$ is a dimensionless trust-region radius. The cap prevents an ill-conditioned
inverse from turning a small predicted preference into a large decoded movement.

> [!example] One preconditioned step
> Let $G=\operatorname{diag}(4,1)$ and $g=(2,1)$. Then
> $d=G^{-1}g=(0.5,1)$. The first coordinate is four times as expensive in the decoded
> metric, so it moves half as far as the second even though its raw gradient is larger.
> The metric length is $\sqrt{d^\top Gd}=\sqrt2$. With $r_G=1$, the capped step is
> $(0.5,1)/\sqrt2$.

### 2.1 Entropic-world comparison (F-ENT)

F-ENT compares matched $\eta>0$ and $\eta=0$ cohorts for the entropic aggregation in
§5. It reads lower one-sided antigen-cluster-bootstrap endpoints for rank agreement,
hit-rate change, and target/decoy-margin change. Acceptance requires the registered
rank-agreement improvement and non-inferiority margins for hit rate and target/decoy
margin. The accepted configuration uses $\eta>0$; other configurations use $\eta=0$.

## 3. Binding and negative-design utilities

For a registered target antigen $A^+$ and a pair-specific off-target panel
$\mathcal P^- =\{A^-_k\}_{k=1}^{K}$, define

$$
U_+(X)=S_{\mathrm{bind}}(X,A^+),
$$

$$
U_-(X)=-\tau_-\log\sum_{k=1}^{K}
w_k\exp\!\left(\frac{S_{\mathrm{off}}(X,A^-_k)}{\tau_-}\right),
\qquad w_k\ge0,\quad\sum_k w_k=1.
$$

$S_{\mathrm{bind}}$ and $S_{\mathrm{off}}$ share a calibrated pair-binding endpoint
and assay mapping. The log-sum-exp concentrates the penalty on the largest predicted
off-target score while retaining gradients from the rest of the panel. Panel weights
are explicit and shared by the score, sampler record, and report.

Generic polyspecificity is a separate term:

$$
U_{\mathrm{poly}}(X)=-S_{\mathrm{PSR}}(X).
$$

It downweights candidates with elevated generic stickiness. Named panel-member
effects come from $S_{\mathrm{off}}(X,A)$. An absent pair oracle sets pair-specific
negative design to `unavailable_pair_oracle`.

### 3.1 Frozen and seeded panels

Two panel modes are allowed.

- `fixed_panel`: the same registered members and weights are used throughout a run.
- `seeded_resample`: each optimiser step draws from a frozen sampling frame with a
  stored seed, proposal probabilities, and maximum reuse count.

Evaluation always uses a fixed, held-out panel; that separation isolates stochastic
gradient noise from a changing scientific target.

### 3.2 Self-proteome context

A self-proteome panel is defined by organism, reference-proteome release, isoform
policy, extracellular/localisation rule, sequence-clustering rule, structure source,
and epitope-generation procedure. The resulting panel is a dataset object with a
checksum. Its builder consumes campaign and self-proteome context in addition to the
target antigen. Construction and shift evaluation are owned by
[[Engine/07 Cross-Reactivity Coverage-Gap Instrument]].

## 4. Multiple objectives under one convention

Omniverso uses utility ascent throughout. For $m$ commensurably scaled utilities,
let $g_j=\nabla_q U_j$ and define whitened gradients

$$
a_j=G_\phi(q;c_{\mathrm{gen}},c_{\mathrm{guide}})^{-1/2}g_j.
$$

The min-norm weights solve

$$
\lambda^*=\operatorname*{arg\,min}_{\lambda\in\Delta^{m-1}}
\left\|\sum_{j=1}^{m}\lambda_j a_j\right\|_2^2,
\qquad
\Delta^{m-1}=\{\lambda:\lambda_j\ge0,\ \sum_j\lambda_j=1\}.
$$

The combined direction is

$$
d_{\mathrm{MG}}=G_\phi(q;c_{\mathrm{gen}},c_{\mathrm{guide}})^{-1}
\sum_{j=1}^{m}\lambda_j^*g_j.
$$

The convention is consistent: the quadratic programme measures gradient conflict in
the metric induced by $G_\phi(q;c_{\mathrm{gen}},c_{\mathrm{guide}})^{-1}$, and the
final update applies the same preconditioner once. The multi-gradient construction
follows the stored primary multi-task optimisation sources; Omniverso supplies the
decoder metric and biological endpoint types.
[Sener and Koltun, full text](../../literature/full-text/sener-koltun_1810.04650.md)
[Désidéri, full text](../../literature/full-text/desideri-mgda.md)

For two gradients $a$ and $b$, the unconstrained weight on $a$ is

$$
\lambda_0=\frac{\|b\|^2-a^\top b}{\|a-b\|^2},
\qquad \lambda^*=\min(1,\max(0,\lambda_0)).
$$

The closed form applies for $a\ne b$. When $a=b$, every convex weight gives the same
combined vector; the implementation returns the deterministic tie value
$\lambda^*=1/2$.

> [!example] Conflicting binding and off-target gradients
> Let the whitened target-binding gradient be $a=(1,0)$ and the off-target-avoidance
> gradient be $b=(-0.5,1)$. Then
> $\lambda_0=(1.25-(-0.5))/3.25\approx0.538$. The combined vector is approximately
> $(0.308,0.462)$. A fixed equal-weight sum would give $(0.25,0.5)$; the min-norm
> solution changes the balance because the two objectives oppose each other along the
> first coordinate.

Hard chemical, scaffold, and assembly requirements remain projection or rejection
gates outside the soft-utility optimiser.

### 4.1 Min-norm steering gate (F-MN)

F-MN checks every logged correction against the registered common-direction
inequalities, then compares min-norm and fixed-scalarization cohorts at matched seeds
and compute. Acceptance requires exact solver-tolerance compliance, a positive
registered lower bound on held-out hypervolume change, and non-inferiority of every
external objective. The min-norm direction activates after acceptance; the registered
fixed-weight sum supplies the comparison configuration.

### 4.2 Finite-ensemble utility gap (F-UGAP)

F-UGAP pairs a production controlled-pushforward ensemble of size
$N_{\mathrm{prod}}=8$ with a finite controlled-pushforward reference ensemble of size
$N_{\mathrm{ref}}=256$ on 100 held-out conditioning contexts. For the registered bounded terminal
functionals $f$, it reports

$$
\max_f\frac{\left|\widehat{\mathbb E}_{N_{\mathrm{prod}}}[f]-
\widehat{\mathbb E}_{N_{\mathrm{ref}}}[f]\right|}
{\max(\operatorname{sd}_{N_{\mathrm{ref}}}(f),\epsilon_{\mathrm{sd}})}.
$$

Acceptance requires the upper fixed-horizon paired-cluster-bootstrap endpoint to be
at most $0.5$ reference standard deviations. The tested target class uses the
negative-guidance gain after acceptance and gain zero otherwise; the fixed ensemble
size remains unchanged. These ensembles comprise independent controlled-ODE
pushforwards. They are separate from the stochastic-kernel SMC interface.

## 5. Pessimistic aggregation over surrogate worlds

A surrogate world $\omega$ names a checkpoint, assay mapping, calibration split, and
input preprocessing version. Worlds may be combined only when they predict the same
endpoint type, units, direction, and target condition. For such a set, define the
entropic utility

$$
U_{j,\mathrm{ent}}(X)=
-\frac1{\eta_j}\log\sum_{\omega\in\Omega_j}
\pi_{j\omega}\exp[-\eta_j U_{j\omega}(X)],
\qquad \eta_j>0,
\qquad \sum_\omega\pi_{j\omega}=1.
$$

The production utility transform makes $U_{j\omega}$ dimensionless, so $\eta_j$ is
dimensionless. The comparison value at $\eta_j=0$ is defined by the continuous limit

$$
U_{j,\mathrm{ent}}^{(0)}(X)
=\sum_{\omega\in\Omega_j}\pi_{j\omega}U_{j\omega}(X).
$$

The weights $\pi_{j\omega}$ are declared reference weights. A Bayesian
interpretation requires a separately declared likelihood and posterior construction.

> [!example] Pessimistic aggregation
> Two calibrated pair-binding models give utilities $0.8$ and $0.2$, with equal
> weights and $\eta=5$. Then
> $U_{\mathrm{ent}}=-\log[(e^{-4}+e^{-1})/2]/5\approx0.334$. The aggregate lies closer
> to the weaker model because large $\eta$ gives more weight to adverse worlds.

An affinity model in $\log K_D$, a pose score, and a generic PSR score retain
separate objectives and biological endpoint types after numerical rescaling.

An offline distributional sensitivity study may also report

$$
U_{\mathrm{DRO}}=\inf_{Q:W_c(Q,\widehat P)\le\rho}
\mathbb E_Q[U],
$$

with support space, ground cost, radius, solver, and residual declared. It remains an
offline stress test until its assumptions and optimisation error are established.
The stored Wasserstein-DRO original provides the mathematical reference.
[Kuhn et al., full text](../../literature/full-text/wasserstein-dro_1908.08729.md)

## 6. Relation to conditioned stochastic processes

For a diffusion

$$
dX_t=b_t(X_t)dt+\sigma_t(X_t)dW_t,
\qquad a_t=\sigma_t\sigma_t^\top,
$$

conditioning on a terminal event $B$ uses
$h(t,x)=\Pr(X_1\in B\mid X_t=x)$ and, under the required regularity conditions, the
Doob-transformed drift has the form

$$
b_t^h(x)=b_t(x)+a_t(x)\nabla_x\log h(t,x).
$$

Omniverso's deterministic utility gradient is recorded as a controlled ODE drift.
A distance-to-Doob endpoint becomes available once a terminal event probability
$h$, stochastic covariance $a_t$, and conditioned process are specified. Particle
correction is a future sampler branch with its own target density, proposal kernel,
weights, and particle-count study.

### 6.1 Prospective SMC weight contract

For particles $k=1,\ldots,K$ at stage $r$, let
$\widetilde w_r^{(k)}\ge0$ be the unnormalized weights. The implementation first
computes $W_r=\sum_k\widetilde w_r^{(k)}$. The state
`zero_total_weight` is returned when $W_r=0$, before normalisation or effective sample
size is evaluated. For $W_r>0$,

$$
w_r^{(k)}=\frac{\widetilde w_r^{(k)}}{W_r},
\qquad
\operatorname{ESS}_r=\frac{1}{\sum_k(w_r^{(k)})^2}.
$$

A `no_resampling` stage carries $w_r^{(k)}$ into the next incremental-weight
update. A resampling stage draws ancestor indices from the normalised weights and
resets every surviving particle weight to $1/K$. The run record stores the branch,
ancestor indices, pre-resampling weights, reset weights, ESS, and seed.

### 6.2 Pair-specific margin (F-SPEC)

F-SPEC compares matched target-only and negative-design cohorts under a fixed panel.
For each pair it reads the decoy-margin change and the paired on-target external-judge
change. On 1,000 paired designs, acceptance requires the antigen-cluster-bootstrap
lower endpoint for the median decoy-margin change to exceed $\delta_{\min}>0$ and the
on-target lower endpoint to meet $-\delta_{\mathrm{on}}$. The negative-guidance gain
activates after acceptance; external triage remains the specificity consumer for
other results.

## 7. Steering boundary

The following channels may enter the ODE after their local gate passes:

- pair-binding or pose utility for the declared target;
- pair-specific off-target penalties for qualified panel oracles;
- generic polyspecificity as its own candidate-level term;
- differentiable epitope-registration terms from
  [[Engine/02 Antigen Conditioning]];
- sequence-level MHC-II presentation load and differentiable chemical penalties from
  [[Engine/09 Liability, Immunogenicity and Glycan Channels]]; and
- decoder-geometry penalties measured on $h_\phi$.

The hard decoded molecule is checked after every accepted edit and at registered
sampling checkpoints. Assay-dependent aggregation, pharmacokinetics, expression,
viscosity, and assembled-format behaviour remain post-decode evaluation targets
unless a time-conditioned, externally validated surrogate is admitted.

### 7.1 Offline allocation comparison (F-TTS)

F-TTS replays an experimental evidence-allocated schedule against the fixed production
controlled-ODE schedule at matched GPU-hours on 12 held-out antigens. Its arm sample
count is $M_{\mathrm{TTS}}=200$ designs per antigen per arm. It reports enrichment@50
and CDR-H3 cluster count per 100 designs. The symbols $N_{\mathrm{prod}}$ and
$N_{\mathrm{ref}}$ retain their F-UGAP ensemble meanings from §4.2. The registered
research targets are an enrichment difference of at least $0.10$ and diversity of at
least $0.80$ times the fixed schedule. The result is diagnostic; production retains
the fixed controlled-ODE schedule and gain. The stochastic-kernel SMC interface lies
outside this comparison.

## 8. Evaluation

### 8.1 Matched guidance comparison

Generate matched guided and unguided candidates from the same base states. Evaluate
them with an independent model or assay reserved from steering. The primary endpoint is
the paired change in the named endpoint type, with a cluster-bootstrap interval and a
registered practical margin. Chemical validity, diversity, and decoding success are
co-primary safety endpoints. Guide activation requires the enrichment margin and all
hard gates.

### 8.2 Entropic-world schema check

Before the F-ENT comparison, the schema check verifies endpoint type, units, direction,
condition, assay family, calibration cohort, and preprocessing schema across all
members. Leave-one-world-out sensitivity is reported. Any mismatch splits the set
into separate objectives.

### 8.3 Soft-to-hard developability gate (F-Dev)

F-Dev compares the continuous utility used for gradients with the same utility
recomputed on hard decoded samples. It reports rank correlation, calibration error,
and the frequency with which a guided improvement reverses after hard decoding.
Acceptance requires the registered correlation floor, median-error ceiling,
threshold-neighborhood disagreement ceiling, liability/core-load effect floors, and
binding/diversity/germline non-inferiority bounds. The velocity consumes accepted
descriptors; finished-design triage consumes the remaining descriptors.

## 9. Fixed-budget production and offline allocation study

Production uses a fixed sample budget, solver grid, and selection rule. Every
completed trace is retained, including rejected candidates. An offline pool-and-prune
replay may compare depth versus width by revealing progressively more stored solver
steps and samples. The replay is an engineering cost study over completed traces.

For a budget $B$ measured in denoiser evaluations, a configuration with $n$ samples
and $s$ steps satisfies approximately $ns\le B$. The report gives endpoint quality,
diversity, hard-gate yield, and wall time over the $(n,s)$ grid. An allocation policy
is adopted after a fresh frozen evaluation separated from the replay used to choose it.

## 10. Distribution split contract

Property-head work uses three disjoint distributions:

| Symbol | Role | May tune models or thresholds? | May support final reporting? |
|---|---|---|---|
| $P_{\mathrm{hist}}$ | historical training and exploratory model selection | yes | descriptive only |
| $P_{\mathrm{cal}}$ | frozen calibration and threshold selection | threshold procedures only | calibration diagnostics |
| $P_{\mathrm{gen}}$ | candidates from a frozen generator version under deployment settings | frozen evaluation only | generator-shift and admission evaluation |

$P_{\mathrm{gen}}$ is collected after the generator, guide, panel, and selection
rule are frozen. Historical binders remain in $P_{\mathrm{hist}}$.

## 11. Evidence register

| Topic | Stored original | Approved endpoint and consumer | Implementation acceptance |
|---|---|---|---|
| multi-gradient optimisation | [1], [2] | min-norm convex combination as an optimisation construction | antibody-specific benefit of the decoder metric |
| generic PSR assay | [3] | candidate-level polyspecificity/developability proxy | retain a separate pair oracle for named off-targets |
| Wasserstein sensitivity | [4] | mathematical reference for transport-ball objectives | calibrated campaign radius and solver guarantee |
| flow and guidance base | [5] | continuous-flow training context | validate the conditioned antibody sampler through the registered engine gates |
| pair-specific biological binding oracle | project interface | `pair_binding_probability` consumed by F-SPEC | primary assay-trained oracle with held-out target-family validation |

## Evidence register

This subsection lists the fixed-horizon gate names owned by this chapter that admit or withhold engine capability. Full acceptance criteria are recorded in the corresponding entries under [[Data curation & availability/03 Claim approval]] and their computational endpoints are audited in [[Benchmarking/00 Overview]] and [[Error management/00 Overview]].

- F-ENT entropic-world comparison
- F-MN min-norm steering gate
- F-UGAP finite-ensemble utility gap
- F-SPEC pair-specific margin
- F-TTS offline allocation comparison
- F-Dev soft-to-hard developability gate

## References

1. Sener O, Koltun V. Multi-Task Learning as Multi-Objective Optimisation. 2018. arXiv:1810.04650 Local corpus: [sener-koltun_1810.04650.md](../../literature/full-text/sener-koltun_1810.04650.md).

2. Désidéri J. Multiple-gradient descent algorithm (MGDA) for multiobjective optimisation. Comptes Rendus. Mathématique. 2012. doi:10.1016/j.crma.2012.03.014 Local corpus: [desideri-mgda.md](../../literature/full-text/desideri-mgda.md).

3. Author list recorded in local corpus header. Polyreactivity assay reagent for antibody profiling. Local corpus: [harvey-psr-polyreactivity.md](../../literature/full-text/harvey-psr-polyreactivity.md). Note: locally held preprint; external DOI could not be verified in this build.

4. Kuhn D, Esfahani PM, Nguyen VA, Shafieezadeh-Abadeh S. Wasserstein Distributionally Robust Optimisation: Theory and Applications in Machine Learning. 2019. arXiv:1908.08729 Local corpus: [wasserstein-dro_1908.08729.md](../../literature/full-text/wasserstein-dro_1908.08729.md).

5. Lipman Y, Chen RTQ, Ben-Hamu H, Nickel M, Le M. Flow Matching for Generative Modeling. 2022. arXiv:2210.02747 Local corpus: [flow-matching_2210.02747.md](../../literature/full-text/flow-matching_2210.02747.md).

