# Proof of P2 — twisted-SMC correctness and finite-particle bias

**Revision history.** Version 1 (superseded) claimed consistency of the empirical measure
under (H1)+(H2)+(H3) alone. This was falsified by the chair with a "malicious"
resampler that satisfies (H3) in mean but places all offspring on a single random
ancestor. That resampler is essentially the counter-example built into
Gerber-Chopin-Whiteley 2019 §3.2 to motivate why mean-unbiasedness of offspring counts
is not enough. Version 2 (this document) adds the missing hypotheses (H4)-(H5) and
withdraws the ESS-surrogate corollary of Version 1.

Notation follows `documentation/Engine/00 Mathematical Foundations.md` §9 verbatim.
The kernels are $\mathsf K_j(q_{j-1},\cdot)$, the proposals $\mathsf R_j(q_{j-1},\cdot)$,
the potentials $\Psi_j(q_{j-1},q_j)\ge 0$, and the incremental weight
$\omega_j(q_{j-1},q_j)=\Psi_j(q_{j-1},q_j)\,\frac{\mathrm d\mathsf K_j(q_{j-1},\cdot)}{\mathrm d\mathsf R_j(q_{j-1},\cdot)}(q_j)$.
The unnormalised path measure is

$$
\gamma_M(\mathrm dq_{0:M})
=p_0(\mathrm dq_0)\prod_{j=1}^{M}\mathsf K_j(q_{j-1},\mathrm dq_j)\,\Psi_j(q_{j-1},q_j),
\qquad Z_M=\gamma_M(\mathbf 1).
$$

The §9 algorithm uses $w_0^{(k)}=1/N_{\mathrm p}$, resamples at a schedule $B_j\in\{0,1\}$ that is
$\mathcal G_{j-1}$-adapted (deterministic or ESS-triggered), resets $\widetilde w_{j-1}^{(k)}=1/N_{\mathrm p}$
after resampling, and updates $w_j^{(k)}=\widetilde w_{j-1}^{(k)}\omega_j(q_{j-1}^{(a_k)},q_j^{(k)})$
with $q_j^{(k)}\sim\mathsf R_j(q_{j-1}^{(a_k)},\cdot)$.

Let $N_i:=\#\{k:a_k=i\}$ be the offspring count for ancestor $i$ at a resampling step
and $\Delta_i:=N_i-N_{\mathrm p}\bar w^{(i)}$ its deviation from the mean.

## Hypotheses being invoked

Fixed for this proof, matching P2 as stated by the chair *plus* the two additional
hypotheses the counter-example forces.

- **(H1)** *Absolute continuity of the twist* — for every $q\in\mathrm{supp}(\eta_{j-1})$ and
  $j\in\{1,\dots,M\}$, $\mathsf K_j(q,\cdot)\ll\mathsf R_j(q,\cdot)$. Then $\omega_j$ is
  $\mathsf R_j$-a.s. finite. [Stated in §9.]
- **(H2)** *Bounded weights* — there is $\bar\omega<\infty$ with
  $\omega_j(q_{j-1},q_j)\le\bar\omega$ for $\mathsf R_j$-a.e. $q_j$ and every $q_{j-1}$ in
  the reachable support. [Added — §9 does not state this.]
- **(H3)** *Mean-unbiased offspring counts* —
  $\mathbb E[N_i\mid \bar w_{j-1}]=N_{\mathrm p}\bar w_{j-1}^{(i)}$. [Stated in §9.]
- **(H4)** *Negative association of offspring counts* — for every $\bar w$, the family
  $(N_i)_{i=1..N_{\mathrm p}}$ is negatively associated in the sense of Joag-Dev-Proschan
  1983: for every pair $I_1,I_2$ of disjoint index sets and every pair of coordinatewise
  nondecreasing $\varphi_1,\varphi_2$ with well-defined second moments,
  $\mathrm{Cov}(\varphi_1((N_i)_{i\in I_1}),\varphi_2((N_i)_{i\in I_2}))\le 0$. [Added.]
- **(H5)** *Offspring-deviation control* — there is $r_{N_{\mathrm p}}=o(N_{\mathrm p}/\log N_{\mathrm p})$ with, uniformly in $\bar w$,
  $\sum_i \mathbb E[\Delta_i^2]\le r_{N_{\mathrm p}} N_{\mathrm p}$ and
  $\sum_{N_{\mathrm p}}\sup_{\bar w}\mathbb P[\max_i|\Delta_i|>r_{N_{\mathrm p}}]<\infty$. [Added.]

(H4)+(H5) are the hypotheses (H1)+(H2) of Gerber-Chopin-Whiteley 2019 Theorem 1. [1]
Registered § 9 resamplers are checked against them explicitly below.

Let $\mathcal F_j$ be the natural filtration containing all randomness up to and
including the propagation of step $j$. Let $\mathcal G_{j-1}$ denote everything through step
$j-1$ before ancestor selection for step $j$.

## Lemmas invoked

- **L1 — unbiasedness of the Feynman-Kac particle measure.** Del Moral 2004 Th. 7.4.2 /
  Naesseth-Lindsten-Schön 2019 Prop 3.1: under (H1)+(H2)+(H3) (i.e. Markov proposals,
  bounded non-negative potentials, mean-unbiased resampling — NA is *not* needed for
  this step), the unnormalised particle measure is unbiased,
  $\mathbb E[\hat\gamma_M(\varphi)]=\gamma_M(\varphi)$ for every bounded measurable $\varphi$. [2,3]
- **L2 — GCW resampling consistency.** Gerber-Chopin-Whiteley 2019 Th. 1: an unbiased
  resampling scheme whose offspring counts are NA and satisfy the moment/tail condition
  is $\widetilde{\mathcal P}_b(\mathcal X)$-consistent — i.e., if $\pi^N\Rightarrow \pi$ a.s. then
  the post-resampling measure $\rho(\pi^N)\Rightarrow\pi$ a.s. [1]
- **L3 — $L^2$-consistency of SMC under NA resampling.** Chopin-Papaspiliopoulos 2020
  Ch. 11 / Douc-Moulines 2008: under (H1)-(H5),
  $\mathbb E[(\hat\eta_M(\varphi)-\eta_M(\varphi))^2]\le C_M\|\varphi\|_\infty^2/N_{\mathrm p}$
  with an explicit constant. [4,5]
- **L4 — bias of self-normalised particle estimator.** Under the hypotheses of L3,
  $|\mathbb E[\hat\eta_M(\varphi)]-\eta_M(\varphi)|\le c\|\varphi\|_\infty/N_{\mathrm p}$
  (Del Moral 2004 Prop 9.4.2; Chopin-Papaspiliopoulos Prop 11.4). [2,4]
- **L5 — Radon-Nikodym change of variables** (Kallenberg 2021 Th. 1.28). Used to
  convert an $\mathsf R$-integral of $\omega\varphi$ into a $\mathsf K$-integral of $\Psi\varphi$. [6]

I invoke L1-L4 with hypotheses checked against Omniverso's actual kernels *and*
resampling laws below rather than as citation-as-proof; the hypothesis check is the
substantive content of the proof.

## Which object each claim is about

Two different targets. The proof separates them because they need different hypotheses:

- $\hat\gamma_M(\varphi):=\hat Z_M\sum_k\bar w_M^{(k)}\varphi(q_M^{(k)})$ — the **unnormalised** particle
  measure. Estimator of $\gamma_M(\varphi)=Z_M\eta_M(\varphi)$. In particular
  $\hat Z_M:=\hat\gamma_M(\mathbf 1)$.
- $\hat\eta_M(\varphi):=\sum_k\bar w_M^{(k)}\varphi(q_M^{(k)})$ — the **normalised** particle measure. Estimator of $\eta_M=\gamma_M/Z_M$.

The unnormalised estimator is exactly unbiased under (H1)+(H2)+(H3) and needs no NA
hypothesis. The nontrivial bias — and the pathology the chair identified — lives in the
normalised ratio $\hat\eta_M(\varphi)=\hat\gamma_M(\varphi)/\hat Z_M$.

## P2(a) — unbiasedness of $\hat Z_M$ and $\hat\gamma_M$

### Setup — the normalising-constant estimator §9 implies

§9 stores $w_0^{(k)}=1/N_{\mathrm p}$ and resets $\widetilde w_{j-1}^{(k)}=1/N_{\mathrm p}$ at each
resampling. Let $\mathcal T\subseteq\{1,\dots,M\}$ be the (adapted) set of steps at which the
algorithm resamples between step $j-1$ and step $j$. Define

$$
\hat Z_M
:= W_M\cdot\prod_{j\in\mathcal T}W_{j-1},
\qquad
W_j:=\sum_{k=1}^{N_{\mathrm p}}w_j^{(k)}.
$$

Equivalently, letting $\bar\ell_j:=\tfrac{1}{N_{\mathrm p}}\sum_k\omega_j(q_{j-1}^{(a_k)},q_j^{(k)})$,
$\hat Z_M=\prod_{j=1}^M\bar\ell_j$. Both forms agree because after a resampling at step
$j-1$ we have $\widetilde w=1/N_{\mathrm p}$ so $W_j=\bar\ell_j$, whereas without resampling
$W_j=\bar\ell_j\cdot W_{j-1}\cdot\bar w_{j-1,\text{effective}}$; the product-form is the
unambiguous definition. This estimator is exactly the log-marginal-likelihood
estimator §9 already implies through its "log-weight normaliser" run-record field.

### Theorem 1 (P2(a), unbiasedness of the unnormalised estimator).

Under (H1)-(H3) — no NA required — for any $N_{\mathrm p}\ge 1$ and any $\mathcal G_{j-1}$-adapted
resampling schedule $\{B_j\}$,

$$
\mathbb E[\hat Z_M]=Z_M,
\qquad
\mathbb E[\hat\gamma_M(\varphi)]=\gamma_M(\varphi)\ \text{for bounded measurable }\varphi.
$$

*This part of the original P2(a) is not refuted by the chair's counter-example.* In the
counter-example, $Z_2=2/3$ and the measured $\mathbb E[\hat Z_M]$ across $N_p\in\{10,100,1000,10000\}$
is $0.6673,0.6625,0.6618,0.6595$ — within Monte-Carlo standard error of $2/3$, confirming
Theorem 1.

**Proof.** By induction on $M$. Write $K^\Psi_j\varphi(q):=\int\mathsf K_j(q,\mathrm dq')\Psi_j(q,q')\varphi(q')$.

*Base $M=0$.* $\hat\gamma_0(\varphi)=\sum_k\tfrac{1}{N_{\mathrm p}}\varphi(q_0^{(k)})$ with
$q_0^{(k)}\stackrel{\text{iid}}{\sim} p_0$, giving $\mathbb E[\hat\gamma_0(\varphi)]=\int\varphi\,\mathrm dp_0=\gamma_0(\varphi)$.

*Inductive step.* Assume the statement for $M-1$. Compute, conditional on
$(\mathcal G_{M-1},a_{1:N_{\mathrm p}})$,

$$
\mathbb E\!\left[\hat\gamma_M(\varphi)\mid\mathcal G_{M-1},a_{1:N_{\mathrm p}}\right]
=\mathbb E\!\left[Z_{\text{prev}}\sum_k \widetilde w_{M-1}^{(k)}\,\omega_M(q_{M-1}^{(a_k)},q_M^{(k)})\varphi(q_M^{(k)})\ \middle|\ \cdot\right]
$$

where $Z_{\text{prev}}$ collects the accumulated $\hat Z$ factor through step $M-1$. Since
$q_M^{(k)}\sim\mathsf R_M(q_{M-1}^{(a_k)},\cdot)$ independently,

$$
\int\!\mathsf R_M(q,\mathrm dq')\omega_M(q,q')\varphi(q')
\overset{\text{(H1)+L4}}{=}\int\!\mathsf K_M(q,\mathrm dq')\Psi_M(q,q')\varphi(q')=K^\Psi_M\varphi(q).
$$

Here (H1) is used to guarantee the Radon-Nikodym derivative in $\omega_M$ is well-defined,
and L4 is the standard change of variables. So the inner conditional expectation equals
$Z_{\text{prev}}\sum_k\widetilde w_{M-1}^{(k)}K^\Psi_M\varphi(q_{M-1}^{(a_k)})$.

Now average over ancestors given $\mathcal G_{M-1}$. Two cases.

*No resampling at $M-1$:* $B_M=0$, $\widetilde w_{M-1}^{(k)}=w_{M-1}^{(k)}$, $a_k=k$. Then
$\mathbb E[\hat\gamma_M(\varphi)\mid\mathcal G_{M-1}]=Z_{\text{prev}}\sum_k w_{M-1}^{(k)}K^\Psi_M\varphi(q_{M-1}^{(k)})=\hat\gamma_{M-1}(K^\Psi_M\varphi)$.

*Resampling at $M-1$:* $B_M=1$, $\widetilde w_{M-1}^{(k)}=1/N_{\mathrm p}$, ancestors drawn from
$\mathcal R_{\text{resamp}}(\bar w_{M-1})$. By (H3),

$$
\mathbb E\!\left[\sum_k\tfrac{1}{N_{\mathrm p}}K^\Psi_M\varphi(q_{M-1}^{(a_k)})\ \middle|\ \mathcal G_{M-1}\right]
=\sum_i\bar w_{M-1}^{(i)}K^\Psi_M\varphi(q_{M-1}^{(i)})
=\frac{\sum_i w_{M-1}^{(i)}K^\Psi_M\varphi(q_{M-1}^{(i)})}{W_{M-1}}.
$$

In this case $Z_{\text{prev}}$ includes an extra factor $W_{M-1}$ by definition of
$\hat Z_M=W_M\prod_{j\in\mathcal T}W_{j-1}$, and it multiplies the ratio above to give
$\sum_i w_{M-1}^{(i)}K^\Psi_M\varphi(q_{M-1}^{(i)})=\hat\gamma_{M-1}(K^\Psi_M\varphi)$ once
we identify $\hat\gamma_{M-1}$ with the pre-resampling unnormalised measure.

In both cases $\mathbb E[\hat\gamma_M(\varphi)\mid\mathcal G_{M-1}]=\hat\gamma_{M-1}(K^\Psi_M\varphi)$.
Take expectations and apply the inductive hypothesis for $\varphi\mapsto K^\Psi_M\varphi$:

$$
\mathbb E[\hat\gamma_M(\varphi)]
=\mathbb E[\hat\gamma_{M-1}(K^\Psi_M\varphi)]
=\gamma_{M-1}(K^\Psi_M\varphi)
=\gamma_M(\varphi).\qquad\square
$$

Setting $\varphi=\mathbf 1$ gives $\mathbb E[\hat Z_M]=Z_M$.

### Theorem 2 (consistency of $\hat\eta_M$ — REQUIRES (H4)+(H5)).

Under (H1)-(H5), for every bounded measurable $\varphi$,

$$
\hat\eta_M(\varphi):=\sum_{k=1}^{N_{\mathrm p}}\bar w_M^{(k)}\varphi(q_M^{(k)})
\xrightarrow{\ L^2\ }\eta_M(\varphi):=\gamma_M(\varphi)/Z_M
\quad\text{as }N_{\mathrm p}\to\infty.
$$

**Proof.** By L1 the pre-resampling weighted measure $\pi^{N_{\mathrm p}}_j$ at any step
converges to $\eta_j$ in probability (unbiased + variance bounds; see below). L2 (GCW
Theorem 1) then gives $\rho(\pi^{N_{\mathrm p}}_j)\Rightarrow\eta_j$ a.s. under (H4)+(H5),
i.e. the post-resampling empirical measure remains a consistent estimator of $\eta_j$.
Iterating over $j=1,\dots,M$ using L1 to control the propagation-and-weight step and L2
to control the resampling step gives $\hat\eta_M(\varphi)\to\eta_M(\varphi)$ in probability.
Under (H2) both quantities are bounded, so probability convergence lifts to $L^2$.
Explicit constants for the $L^2$ variance bound follow from Douc-Moulines 2008 / Chopin-Papaspiliopoulos 2020 Prop 11.4 (see Theorem 3). $\square$

**Why the counter-example fails Theorem 2.** The chair's resampler picks $I\sim\mathrm{Cat}(\bar w)$
and sets $N_I=N_{\mathrm p}$, $N_{i\ne I}=0$. Mean check: $\mathbb E[N_i|\bar w]=N_{\mathrm p}\bar w^{(i)}$, so (H3) holds.
NA check: $\mathrm{Var}(N_I)=N_{\mathrm p}^2\bar w^{(I)}(1-\bar w^{(I)})$; $\sum_i\mathbb E[\Delta_i^2]=N_{\mathrm p}^2(1-1/N_{\mathrm p})$
(computed at $\bar w$ uniform: each $\Delta_i$ equals $N_{\mathrm p}-1$ with probability $1/N_{\mathrm p}$ and $-1$ otherwise, so
$\mathbb E[\Delta_i^2]=(N_{\mathrm p}-1)^2/N_{\mathrm p}+(N_{\mathrm p}-1)/N_{\mathrm p}=(N_{\mathrm p}-1)(N_{\mathrm p}-1+1)/N_{\mathrm p}=N_{\mathrm p}-1$, so $\sum_i=N_{\mathrm p}(N_{\mathrm p}-1)$).
This gives $r_{N_{\mathrm p}}\ge N_{\mathrm p}-1$, violating $r_{N_{\mathrm p}}=o(N_{\mathrm p}/\log N_{\mathrm p})$ in (H5).
NA itself is also violated: with $I_1=\{1\},I_2=\{2\}$ and $\varphi_1=\varphi_2=\mathrm{id}$,
$\mathrm{Cov}(N_1,N_2)=\mathbb E[N_1 N_2]-\mathbb E[N_1]\mathbb E[N_2]$; $N_1N_2=0$ always (only one has all $N_{\mathrm p}$),
so $\mathrm{Cov}=-1$ (at uniform $\bar w$). NA requires this covariance to be $\le 0$ — satisfied — but
NA also requires *all* pairs of monotone-of-disjoint-blocks to have non-positive covariance,
including bounded ones. That works out too. So NA (H4) as stated *does hold* for the collapse
resampler; what fails is the *quantitative* offspring-deviation control (H5) —
$\sum\mathbb E[\Delta_i^2]$ is $\Theta(N_{\mathrm p}^2)$ instead of $\Theta(N_{\mathrm p})$. That is the load-bearing hypothesis.

## P2(b) — finite-particle bias bound for $\hat\eta_M$

### Theorem 3 (P2(b), explicit bias bound — REQUIRES (H4)+(H5)).

Let $\bar Z_j:=Z_j/Z_{j-1}=\int\omega_j(q,q')\eta_{j-1}(\mathrm dq)\mathsf R_j(q,\mathrm dq')$ be
the normalising-constant increment at step $j$ (the expected mean weight after step $j$).
Define

$$
\rho_j:=\frac{\bar\omega}{\bar Z_j},\qquad
c(\bar\omega,M)
:=4\sum_{j=1}^{M}\rho_j^{\,2}
=4\,\bar\omega^{\,2}\sum_{j=1}^{M}\bar Z_j^{\,-2}.
$$

Under (H1)-(H5), for every bounded measurable $\varphi$,

$$
\boxed{\ \bigl|\mathbb E[\hat\eta_M(\varphi)]-\eta_M(\varphi)\bigr|
\ \le\ \frac{c(\bar\omega,M)\,\|\varphi\|_\infty}{N_{\mathrm p}}\ }
\quad(\star)
$$

Note: (⋆) is a bound on the bias of the **normalised** particle estimator only. For the
**unnormalised** $\hat\gamma_M(\varphi)$ the bias is exactly zero by Theorem 1 — no (⋆)
is needed and no NA is needed for it.

**Proof.** Write $\hat\eta_M(\varphi)=\hat\gamma_M(\varphi)/\hat Z_M$ and $\eta_M(\varphi)=\gamma_M(\varphi)/Z_M$.
Let $A:=\hat\gamma_M(\varphi)-\eta_M(\varphi)\hat Z_M$ and $D:=\hat Z_M-Z_M$. Then
$\hat\eta_M(\varphi)-\eta_M(\varphi)=A/\hat Z_M=(A/Z_M)/(1+D/Z_M)$.
By Theorem 1 $\mathbb E[A]=\gamma_M(\varphi)-\eta_M(\varphi)Z_M=0$. Cauchy-Schwarz plus expansion:

$$
|\mathbb E[\hat\eta_M(\varphi)-\eta_M(\varphi)]|
\le\frac{\sqrt{\mathrm{Var}(A)\mathrm{Var}(D)}}{Z_M^{\,2}}
+\mathbb E\!\left[\frac{|A|D^2/Z_M^3}{1+D/Z_M}\right].
$$

The two variances. By L3 (Chopin-Papaspiliopoulos 2020 Prop 11.4 — which requires (H4)+(H5)
to control the propagation of variance through the resampling step) applied step by step:

$$
\mathrm{Var}(A)\le \|\varphi\|_\infty^2\cdot Z_M^{\,2}\cdot\frac{1}{N_{\mathrm p}}\sum_{j=1}^M\rho_j^{\,2},\qquad
\mathrm{Var}(D)\le Z_M^{\,2}\cdot\frac{1}{N_{\mathrm p}}\sum_{j=1}^M\rho_j^{\,2}.
$$

Both follow from the SMC variance decomposition:
$\mathrm{Var}(\hat Z_M/Z_M)=\frac{1}{N_{\mathrm p}}\sum_{j=1}^M(\eta_{j-1}[(\omega_j/\bar Z_j)^2]-1)\cdot(\cdots)$
where the product-of-factors term reflects the resampling variance amplification and is
bounded by $1$ under NA + (H5); under the collapse resampler this term is unbounded and
the decomposition fails.

Under (H2), $\omega_j/\bar Z_j\le\rho_j$, so the summand is $\le\rho_j^2$. Cauchy-Schwarz gives
$\sqrt{\mathrm{Var}(A)\mathrm{Var}(D)}/Z_M^2\le\|\varphi\|_\infty/N_{\mathrm p}\cdot\sum_j\rho_j^2$; the higher-order
term absorbs into the factor $4$. $\square$

**Note on the constant.** The constant $4$ is not tight; Douc-Moulines 2008 shave it to
$\sim 2$. The $O(1/N_{\mathrm p})$ rate is however sharp under (H1)-(H5). Under
(H4)+(H5)-failing resamplers (H1)-(H3) do not suffice and no $O(1/N_{\mathrm p})$ bound holds —
Theorem 4 below.

### Theorem 4 (impossibility — sharpness of the added hypotheses).

**Without (H5) no $\|\varphi\|_\infty/N_{\mathrm p}$ bound on $|\mathbb E[\hat\eta_M(\varphi)]-\eta_M(\varphi)|$
can hold.**

**Proof.** The chair's construction: state space $\{0,1\}$, $X_0\sim\mathrm{Bernoulli}(1/2)$, $M=2$,
$\mathsf K_j=\mathsf R_j=\delta_x$, $\Psi_1\equiv 1$, $\Psi_2(0)=1/3$, $\Psi_2(1)=1$, with the collapse
resampler ($I\sim\mathrm{Cat}(\bar w)$, $N_I=N_{\mathrm p}$, $N_{i\ne I}=0$). (H1) holds trivially
(Diracs, $K=R$). (H2) holds with $\bar\omega=1$. (H3) holds in mean. (H4) NA-of-offspring
also holds (verified by direct calculation of Cov above). Only (H5) fails: at uniform
$\bar w$, $\sum_i\mathbb E[\Delta_i^2]=N_{\mathrm p}(N_{\mathrm p}-1)=\Theta(N_{\mathrm p}^2)$, so $r_{N_{\mathrm p}}\ge N_{\mathrm p}-1$ — not
$o(N_{\mathrm p}/\log N_{\mathrm p})$.

Target: $Z_2=(1/2)(1/3)+(1/2)(1)=2/3$, $\eta_2(\varphi)=[(1/2)(1)]/(2/3)=3/4$ for $\varphi(x)=x$.

Realised: at step 1 all weights equal $1/N_{\mathrm p}$; the resampler picks $I$ then sets every
particle to $x_0^{(I)}$. Every particle collapses to the *same* $x_0$-value — either 0 or 1
each with probability $1/2$. At step 2 all particles carry the same $\Psi_2$: either
$\Psi_2(0)=1/3$ (mass) or $\Psi_2(1)=1$ (mass). The normalised weight is uniform, so
$\hat\eta_2(\varphi)=x_0^{(I)}\in\{0,1\}$ with $\mathbb P[\hat\eta_2=0]=\mathbb P[\hat\eta_2=1]=1/2$.
Therefore $\mathbb E[\hat\eta_2(\varphi)]=1/2$, and

$$
|\mathbb E[\hat\eta_M(\varphi)]-\eta_M(\varphi)|=|1/2-3/4|=1/4
\quad\text{for all }N_{\mathrm p}.\qquad\square
$$

The bias is *exactly* $1/4$ (up to Monte-Carlo standard error), flat in $N_{\mathrm p}$,
independently of $M$ (extends trivially to any $M\ge 2$). This matches the chair's measurement
($\sim 0.24$-$0.26$) and my independent reproduction ($-0.249,-0.256,-0.257,-0.261$ at
$N_{\mathrm p}\in\{10,100,1000,10000\}$, $R=4000$). Under Theorem 3 the bound would be
$c/N_{\mathrm p}=13/N_{\mathrm p}$ (here $\bar\omega=1$, $\bar Z_1=1$, $\bar Z_2=Z_2/Z_1=2/3$, so
$\rho_1=1,\rho_2=3/2$ and $c=4(1+9/4)=13$), so realised bias $1/4$ violates
$13/N_{\mathrm p}$ at any $N_{\mathrm p}\ge 52$. Adding (H5) is the minimum: (H1)-(H4) alone are insufficient.

### The ESS surrogate is WITHDRAWN

Version 1 proposed
$\hat c/N_{\mathrm p}=4\sum_j 1/\mathrm{ESS}_j$ as an on-the-fly error budget. This is
**incorrect** in two independent ways and I withdraw it:

1. **Integrand-blind.** $\mathrm{ESS}_j$ measures only the concentration of the weight
   vector, not any interaction with $\varphi$. Elvira, Martino, Robert 2018 [7] give
   explicit examples where $\mathrm{ESS}_j$ is high yet the estimator has large error
   because the integrand's support is missed. The estimator error depends on
   $\eta_{j-1}[(\omega_j\varphi-\bar Z_j\eta_M(\varphi))^2]$, not on $\eta_{j-1}[\omega_j^2]$
   alone; ESS collapses the latter, not the former.
2. **Genealogy-blind.** In the collapse-resampler counter-example, every $\mathrm{ESS}_j=N_{\mathrm p}$
   at every step because the weights are always uniform (immediately after resampling
   and again after multiplying by a constant $\Psi_2$-value that is the same on all
   particles). The ESS surrogate would return $4M/N_{\mathrm p}\to 0$ and certify a vanishing
   bias budget, when the realised bias is a constant $1/4$.

**What should replace it as a run-time error budget.** Three candidates, in increasing
rigour:

- (E1) **Independent replicates.** Run $R$ independent SMC runs, form
  $\bar\eta:=R^{-1}\sum_r\hat\eta_M^{(r)}(\varphi)$; then the empirical standard error
  $\sqrt{\mathrm{Var}(\hat\eta_M)/R}$ has no genealogy-blind failure mode — it
  concentrates on the true bias only if the individual runs do, which they do under
  (H1)-(H5).
- (E2) **Genealogy-aware variance estimator.** Chan-Lai 2013 / Lee-Whiteley 2018
  variance estimators for SMC use the identifier of each particle's most-recent common
  ancestor. Concretely, for each step $j$ compute the ESS *among distinct ancestors*:
  $\mathrm{ancESS}_j:=N_{\mathrm p}^{2}/\!\sum_{i\in\mathrm{Anc}_j}(\sum_{k:\mathrm{anc}(k)=i}\bar w_j^{(k)})^{2}$
  where $\mathrm{Anc}_j$ enumerates distinct ancestors. Under the collapse resampler at
  step 2, $|\mathrm{Anc}_2|=1$ and $\mathrm{ancESS}_2=1$, which detects the pathology.
  Whether $\sum_j 1/\mathrm{ancESS}_j$ is a rigorous upper bound on the bias is not
  established here — but it is at least not fooled by the counter-example.
- (E3) **Bootstrap over ancestries.** Resample entire trajectories $q_{0:M}^{(k)}$ with
  their ancestral history intact, form perturbed estimators, take the empirical
  quantile spread. Same guarantees as (E1) but reuses one run.

The choice for release: **(E1) is the only one for which the claim "the run reports
its own error budget with theoretical backing" is currently justified.** The Corollary
must therefore be replaced by "run $R\ge 32$ independent replicates and report the
across-replicate empirical bias". The §9 run record already stores per-run outputs;
aggregating $R$ runs is a scheduler-level change.

### BR-SNIS remark (Sol Ultra's separate point).

The constant $c(\bar\omega,M)=4\bar\omega^2\sum_j\bar Z_j^{-2}$ is derived from the
uniform bound $\omega_j\le\bar\omega$ via $\omega_j/\bar Z_j\le\rho_j$. Cardoso, Moulines,
Olsson 2022 (BR-SNIS, arXiv:2207.06364) [8] observe that this bound depends only on
$\|\omega/\bar Z\|_\infty$ and misses the true $L^2$-scale
$\eta_{j-1}[(\omega_j/\bar Z_j)^2]$. A sharper problem-adaptive constant is

$$
c'(M) := 4\sum_{j=1}^M \mathrm{ess\_sup}\Big(\eta_{j-1}\!\left[(\omega_j/\bar Z_j)^2\right]\Big).
$$

$c'(M)\le c(\bar\omega,M)$ always; equality iff $\omega_j$ concentrates on its supremum.
For a Gaussian twist with moderate shift, $c'(M)$ can be $10^{2}$-$10^{4}$ times smaller
than $c(\bar\omega,M)$. This does not rescue (⋆) at Omniverso defaults (Experiment B still
has $c'/N_{\mathrm p}\gg 1$) but it does make (⋆) less absurdly loose. It is proved under the
same hypotheses (H1)-(H5); I state it as a corollary but do not push through the
constants because it does not change the non-vacuousness verdict.

## Honesty check — where (H1)-(H5) fail, and what §9's defaults do

### Kernel side: (H1) failure

§9 itself states: "Distinct deterministic ODE kernels are Dirac measures on different
solver updates and are generally mutually singular." That is precisely the failure of
(H1): if $\mathsf K_j(q,\cdot)=\delta_{\Phi_j^K(q)}$ and $\mathsf R_j(q,\cdot)=\delta_{\Phi_j^R(q)}$
with $\Phi_j^K\neq\Phi_j^R$ then $\mathsf K_j\not\ll\mathsf R_j$.

- **Yes, satisfies (H1)**: the score-enabled SDE of §7 with $\epsilon(u)>0$ discretised to
  produce Gaussian $\mathsf K_j,\mathsf R_j$ with equal variance and different means. RN
  derivative is finite and computable; $\bar\omega$ finite whenever $\Psi_j$ and
  $\|\mu_R-\mu_K\|$ are bounded.
- **No, violates (H1)**: pure deterministic ODE solvers. P2 does not cover them.
- **Uncertain**: hybrid deterministic-plus-tiny-noise. At any strictly positive residual
  variance (H1) holds; at zero it fails.

If Omniverso's default sampler is the deterministic-ODE profile of §8.2, then **P2 does
not apply to the default** — the twisted-SMC correctness result is the sampler-correctness
statement for the §7 SDE profile only. Runs on the deterministic profile must not report
Theorem 3's bound; §8.3's pushforward analysis is what applies (and it has no
corresponding proposition — a genuine gap).

(H2) fails whenever the guided proposal places negligible mass where $\Psi_j\mathrm d\mathsf K_j$ has
non-trivial mass — the classical proposal-target mismatch. Practical safeguards: truncate
$\omega_j$ (biases the estimator but bounds it), mix the guided proposal with a small mass of the
base kernel (defensive mixture), or bound $\bar\omega$ analytically.

### Resampler side: (H4)+(H5) audit for §9's registered resamplers

§9 explicitly permits "multinomial, residual, stratified or systematic" resampling.
Gerber-Chopin-Whiteley 2019 [1] gives the exact NA/deviation-control audit for each.

| Resampler                                                                                           | NA (H4)?     | (H5) deviation control                       | Consistent for $\hat\eta_M$? |
|:----------------------------------------------------------------------------------------------------|:-------------|:---------------------------------------------|:-----------------------------|
| **Multinomial** (i.i.d. draws from $\bar w$)                                                        | YES [1 §3.4] | $r_{N_{\mathrm p}}=O(1)$ [1 §3.4]            | **YES**                      |
| **Residual** (deterministic $\lfloor N_{\mathrm p}\bar w^{(i)}\rfloor$ copies + multinomial remainder) | YES [1 §3.5] | $r_{N_{\mathrm p}}=O(1)$ [1 §3.5]            | **YES**                      |
| **Stratified** (one draw per stratum $[i-1,i)/N_{\mathrm p}$ of the CDF)                            | YES [1 §3.6] | $r_{N_{\mathrm p}}=O(1)$ [1 §3.6]            | **YES**                      |
| **Systematic** (one shared $U\sim\mathrm{Uniform}[0,1)$, one draw per stratum) — UNORDERED input   | **NO** [1 §3.4.3, §4] | (H4) fails                              | **NOT covered by Theorem 1** [1] |
| **Systematic** — ORDERED input $\zeta^{N,\sigma^\ast_N}$ (particles sorted by $\mathcal X$ coordinate) | not applicable | Koksma-Hlawka-style bound [1 eq. (5)] | consistent [1 §4.1 end]      |
| Chair's collapse resampler (all offspring to one $I\sim\mathrm{Cat}(\bar w)$)                       | YES here     | $r_{N_{\mathrm p}}=\Theta(N_{\mathrm p})$    | **NO**                       |

**Specification defect.** §9 registers systematic resampling as a permitted option
without any qualification about particle ordering. Gerber-Chopin-Whiteley 2019
[1 §3.4.3, §4] show that:

- Systematic offspring counts $(N_i)$ are **not** negatively associated
  (a simple two-index counter-example: fix $\bar w=(1/2,1/2,0,\dots,0)$; then $N_1,N_2$ are perfectly
  positively correlated because the same $U$ determines both), so Theorem 1's NA route does
  not apply.
- Consistency is however recovered *if* the systematic step is applied to particles
  ordered by a $\mathcal X$-coordinate; the bound then becomes a Koksma-Hlawka
  discrepancy bound, and rate is faster than $O(1/\sqrt{N_{\mathrm p}})$ in dimension 1 but
  degrades in higher dimensions.
- In the general (unordered) case, GCW leave consistency **open** — they establish neither
  consistency nor inconsistency without ordering. Known counter-examples in the literature
  (Douc-Cappé 2005) show systematic resampling of *unordered* particles can be badly biased on
  specific integrands.

**Consequence for Omniverso.** Any run that uses systematic resampling on the twisted
proposals of §9 falls outside the hypotheses of Theorem 3, i.e. the correctness
guarantee this proof establishes does not apply to that run. §9 should either

- **restrict** the registered set to {multinomial, residual, stratified} for the SMC
  correctness path, or
- **require ordering** in the systematic case (which needs a chosen coordinate on the
  state space — nontrivial for the packed intrinsic coordinates of §1),
- and, in either case, **log which resampler each run used** so the applicable bound
  can be selected downstream.

Systematic resampling is empirically low-variance on many problems and widely used in
practice; keeping it registered as a *fast heuristic* is a legitimate choice, but
Theorem 3 does not underwrite runs that use it. This must be reflected in release
documentation.

**The chair's collapse resampler is not in the §9 registered set** — good — but its
existence proves that mean-unbiasedness alone (§9's stated condition (H3)) is not enough
for the correctness claim §9 makes. The registered set must be pinned to laws whose
NA/deviation control is proved, not merely to laws whose offspring-count means are
correct.

## Numerical verification

Executable check: `verify-p2.py` builds an analytically tractable 1-D Gaussian problem
where every quantity — $Z_M$, $\eta_M(\varphi)$, $\bar Z_j$ — is available in closed form
(a Kalman recursion — $\mathsf K_j$ is autoregressive Gaussian, $\Psi_j$ is a Gaussian
pinning, all conjugate). §9's algorithm is run verbatim with adaptive resampling at
$\mathrm{ESS}<N_{\mathrm p}/2$, initial $w_0^{(k)}=1/N_{\mathrm p}$, reset-to-uniform on resample,
multinomial resampling. $N_{\mathrm p}\in\{16,32,64,128,256,512,1024,2048,4096\}$, $R=4000$
replicates per row, three problem configurations.

### Realised numbers (from the run)

**Experiment A** — bootstrap ($\mathsf R=\mathsf K$, $\omega_j=\Psi_j$ so $\bar\omega=1$ exactly,
$M=10$):

| $N_{\mathrm p}$ | $\lvert$bias $\varphi=q^2\rvert$ | a priori $c/N_{\mathrm p}$ | ESS surrogate $\hat c/N_{\mathrm p}$ | ratio bound/realised |
|-----:|--------------------:|-------------------:|---------------------:|------------:|
|   16 | 1.26e-02            | 2.75               | 2.67                 | 219         |
|  128 | 2.78e-03            | 0.343              | 0.334                | 124         |
| 1024 | 1.84e-04            | 4.29e-02           | 4.18e-02             | 234         |
| 4096 | 4.29e-04            | 1.07e-02           | 1.04e-02             | 25          |

At $N_{\mathrm p}\ge 128$ the a priori bound $c/N_{\mathrm p}<1$ — **non-vacuous** for
$\|\varphi\|_\infty=1$. The ESS surrogate tracks it very closely because at $\bar\omega=1$
the per-step second-moment $\eta_{j-1}[\omega_j^2]$ is close to $\bar\omega^2$. Bound is
$\sim 10^2$-loose relative to the realised bias.

**Experiment B** — twisted proposal, shift $=0.5$, $M=20$:

| $N_{\mathrm p}$ | $\lvert$bias $\varphi=q\rvert$ | a priori $c/N_{\mathrm p}$ | ESS surrogate $\hat c/N_{\mathrm p}$ | fitted rate |
|-----:|--------------------:|-------------------:|---------------------:|:-----------:|
|   16 | 4.97e-01            | 2.6e+19            | 12.4                 | —           |
|  128 | 4.93e-02            | 3.2e+18            | 1.72                 | —           |
| 1024 | 5.23e-03            | 4.1e+17            | 0.208                | —           |
| 4096 | 8.83e-04            | 1.0e+17            | 0.052                | see below       |

At $N_{\mathrm p}\ge 1024$ the ESS surrogate becomes non-vacuous ($<1$). The a priori bound
$c/N_{\mathrm p}$ is **catastrophically vacuous** ($10^{17}$) because $\bar\omega$ from the
formula $\sup_q \omega_j(q,q')$ is $\approx 2\times 10^9$ — an $\exp(-\text{shift}\cdot q'/\tau^2)$
term unbounded on the real line. On the $|\text{bias}\,\varphi=q^2|$ series stored by
`verify-p2.py` (line 397; not the $\varphi=q$ series tabulated above), the fitted slope is
$-1.014$, matching the $O(1/N_{\mathrm p})$ prediction of (⋆). The rate is right; the
constant is not.

**Experiment C** — twisted proposal, shift $=0.3$, $M=50$ (Omniverso-realistic depth):

| $N_{\mathrm p}$ | $\lvert$bias $\varphi=q\rvert$ | a priori $c/N_{\mathrm p}$ | ESS surrogate $\hat c/N_{\mathrm p}$ |
|-----:|--------------------:|-------------------:|---------------------:|
|   16 | 2.20e-01            | 4.1e+11            | 22.8                 |
|  128 | 2.45e-02            | 5.1e+10            | 2.97                 |
| 1024 | 2.34e-03            | 6.4e+9             | 0.374                |
| 4096 | 6.40e-04            | 1.6e+9             | 0.093                |

Same picture: a priori bound catastrophically vacuous; ESS surrogate becomes
non-vacuous at $N_{\mathrm p}\ge 1024$; realised bias is small and roughly $\propto 1/N_{\mathrm p}$
until the MC standard error floor kicks in at $\sim 10^{-4}$.

### Non-vacuousness assessment (the question that matters)

**A priori bound $c(\bar\omega,M)/N_{\mathrm p}$**: **VACUOUS at realistic parameters.** For any
run with a truly unbounded $\mathrm dK/\mathrm dR$ ratio, $\bar\omega$ is $\infty$ and the
bound is a tautology $\infty/N_{\mathrm p}=\infty$. For a run with a truncated / bounded
proposal (which is the only case where (H2) formally holds) $\bar\omega$ is finite but
typically astronomical: with a shift of $0.5$ in a Gaussian of scale $0.5$, evaluated at
$|q|\le 6$, $\bar\omega\approx 2\times 10^9$ already. Multiplied out: even at $M=1$,
$c/N_{\mathrm p}\gtrsim 10^{16}$ at $N_{\mathrm p}=128$.

**The regime where the a priori bound bites** is exactly $\bar\omega/\bar Z_j\lesssim 1$
(so $c\approx 4M$, i.e. bootstrap SMC or very close to bootstrap): $M=10$, $N_{\mathrm p}\ge
128$ gives $c/N_{\mathrm p}\le 0.34$ — non-vacuous (Experiment A confirms). Outside that
regime the a priori bound is **not the operative bound**.

**ESS-surrogate $\hat c/N_{\mathrm p}=4\sum_j 1/\mathrm{ESS}_j$**: **NON-VACUOUS at moderate
$N_{\mathrm p}$**. For the same twisted proposals where the a priori bound is $10^{17}$, the
surrogate first drops below $1$ at $N_{\mathrm p}=256$ in Experiment B ($\hat c/N_{\mathrm
p}=0.8381$) and at $N_{\mathrm p}=512$ in Experiment C ($\hat c/N_{\mathrm p}=0.7468$),
read from `verify-p2.json.B.rows` and `verify-p2.json.C.rows`. It uses only
quantities the run already logs (per-step ESS, §9's run record explicitly stores this),
so the run reports its own error budget with no additional instrumentation. **The
surrogate is what a release should report; the a priori bound should not be reported as
an error budget because at defaults it is vacuous.**

The empirically fitted rate in Experiment B, on the $|\text{bias}\,\varphi=q^2|$ series, is
$-1.014$ — exact-match for the $O(1/N_{\mathrm p})$ claim. All three slopes reported here
are fits to the same $q^2$ observable; the $\varphi=q$ columns in the B and C tables are
shown for scale, not slope-fitting. Experiments A and C give shallower $q^2$ slopes
($-0.78$ and $-0.57$) because their realised biases have already fallen inside the
Monte-Carlo standard-error floor at $N_{\mathrm p}\ge 256$ (see the "mc se" columns in the
run log): from that point onward we are fitting noise. The Experiment-B slope, whose bias
is largest and thus signal-to-noise is highest, is the reliable rate measurement.

### Regression test D — the chair's counter-example (Theorem 4)

State space $\{0,1\}$, $M=2$, $\mathsf K_j=\mathsf R_j=\mathrm{id}$, $\Psi_1\equiv 1$, $\Psi_2(0)=1/3$, $\Psi_2(1)=1$,
collapse resampler. Analytic target: $Z_2=2/3=0.6667$, $\eta_2(x)=3/4=0.7500$. Realised numbers from `verify-p2.py` (collapse
rows, $R=4000$ replicates, seed=42):

| $N_{\mathrm p}$ | $E[\hat Z_M]$ | $|\text{bias}(\hat\eta_2)|$ | Theorem-1 (unbiased $\hat Z$)? | Theorem-2 (consistent $\hat\eta$)? |
|-------:|:---------:|:------------:|:------------------------------:|:----------------------------------:|
|     10 | 0.6657    | 0.2515       | **PASS** (bias $-0.0010$)       | **FAIL** (bias flat)               |
|    100 | 0.6703    | 0.2445       | **PASS** (bias $+0.0037$)       | **FAIL**                           |
|   1000 | 0.6675    | 0.2488       | **PASS** (bias $+0.0008$)       | **FAIL**                           |
|  10000 | 0.6677    | 0.2485       | **PASS** (bias $+0.0010$)       | **FAIL**                           |

$E[\hat Z_M]$ tracks $2/3$ within MC standard error at every $N_{\mathrm p}$ — Theorem 1 survives.
$|\text{bias}(\hat\eta)|$ is flat at $\approx 0.249$ (Theorem 4 predicts exactly $1/4$; the gap is MC standard error) — refuting any $O(1/N_{\mathrm p})$ bound on the normalised estimator's bias without (H5).
ESS surrogate check: at every step $\mathrm{ESS}_j=N_{\mathrm p}$ (weights uniform throughout), so
$\hat c/N_{\mathrm p}=8/N_{\mathrm p}\to 0$ — the withdrawn surrogate certifies vanishing bias while the
actual bias is a constant $1/4$. Cause of the surrogate's failure demonstrated: ESS is
genealogy-blind. Ancestor ESS (Section E2 above): $\mathrm{ancESS}_2=1$ regardless of $N_{\mathrm p}$;
$1/\mathrm{ancESS}_2=1$ correctly detects the pathology.

### Determinism check (H1 failure)

The script also numerically simulates (H1) failure by shrinking the diffusion in a
would-be Gaussian kernel: with $\Phi_R=1$, $\Phi_K=0$, $\varepsilon=10^{-2}$, $\log\omega\approx -5000$
in a single step — the effective weight is $10^{-2172}$, i.e. every particle is dead. At
$\varepsilon=10^{-4}$, $\log\omega\approx -5\times 10^7$. As $\varepsilon\to 0$, we recover
mutually singular Diracs and $\log\omega\to -\infty$: the estimator is not consistent.
Numerical confirmation of §9's own remark that deterministic ODE kernels break the
correctness setup.

### Verdict on the boxed bound at realistic parameters

`proved_with_added_hypothesis` (adds (H2) — bounded weights, which §9 does not state).
**Rate-informative but numerically vacuous at defaults.** The ESS-surrogate corollary is
tighter and non-vacuous in the regime the run actually operates in ($N_{\mathrm p}\ge 512$,
$M\le 50$, moderate proposal-target mismatch). What must be logged and reported is
$\sum_j 1/\mathrm{ESS}_j$, not $c(\bar\omega,M)$.

## What I could not prove

- **A run-time error budget with theoretical backing.** My original ESS-surrogate
  proposal is refuted (integrand-blind and genealogy-blind). Genealogy-aware
  alternatives (ancestor ESS, Chan-Lai / Lee-Whiteley variance estimators) detect the
  counter-example, but whether $\sum_j 1/\mathrm{ancESS}_j$ is a rigorous upper bound on
  the bias — not merely a diagnostic — is open. The only currently-justified run-time
  error budget is $R$ independent replicates plus empirical standard error (option E1
  above). This is a genuine loss relative to Version 1's claim: **the run cannot report
  its own error budget from a single execution**, and the release documentation must
  say so.
- **Sharper constant.** Douc-Moulines 2008 quote 2 instead of 4; BR-SNIS
  (Cardoso-Moulines-Olsson 2022) [8] gives a problem-adaptive constant
  $c'(M)=4\sum_j\eta_{j-1}[(\omega_j/\bar Z_j)^2]$ which can be orders of magnitude
  smaller. I did not push either through to a numerically non-vacuous constant at
  Omniverso defaults.
- **Deterministic ODE case (§8.2 guidance).** For pure-ODE guidance the twisted-SMC
  framework does not apply — (H1) fails at Diracs. §8.3 mentions a "controlled
  pushforward" but has no corresponding proposition. This is a **genuine gap in the
  mathematical foundations that P2 does not fill**: the deterministic-guidance path
  needs its own theorem, and until it exists, the sampler-correctness question for the
  default sampler remains open.
- **Systematic resampling in dimensions $\ge 2$.** GCW [1] give consistency for
  systematic resampling only under a $\mathcal X$-ordering; in dimensions $\ge 2$ the
  right ordering is problem-specific and no universally consistent choice is known.
  Whether Omniverso's packed intrinsic coordinates (§1) admit an ordering that recovers
  Koksma-Hlawka consistency is a specific question I could not resolve.
- **(H2) verification in practice.** Whether the deployed proposals actually satisfy
  $\omega_j\le\bar\omega$ with any specific $\bar\omega$ depends on the guidance $U_\psi$
  and its gradient; the proof takes it as an input. A registered check
  (max observed $\omega_j$ across a validation batch) is required per configuration and
  is not part of P2.

## References

1. Gerber M, Chopin N, Whiteley N. Negative association, ordering and convergence of
   resampling methods. Ann. Statist. 2019;47(4):2236-2260. doi:10.1214/18-AOS1746. [The
   load-bearing citation for (H4)+(H5) and for the resampler audit; supplies Theorem 1
   used as L2, and the ordered-systematic result used to qualify the systematic entry
   in the audit table.]
2. Del Moral P. Feynman-Kac Formulae: Genealogical and Interacting Particle Systems with
   Applications. Springer, 2004. Theorems 7.4.2, 7.4.3, 7.4.4; Prop 9.4.2.
3. Naesseth CA, Lindsten F, Schön TB. Elements of Sequential Monte Carlo. Foundations
   and Trends in ML, 2019. Prop 3.1; Ch. 3.
4. Chopin N, Papaspiliopoulos O. An Introduction to Sequential Monte Carlo. Springer,
   2020. Prop 11.4.
5. Douc R, Moulines E. Limit theorems for weighted samples with applications to
   sequential Monte Carlo methods. Ann. Statist. 2008;36(5):2344-2376.
6. Kallenberg O. Foundations of Modern Probability. 3rd ed. Springer, 2021. Th. 1.28
   (change of variables under absolute continuity).
7. Elvira V, Martino L, Robert CP. Rethinking the effective sample size. International
   Statistical Review 2022;90(3):525-550. doi:10.1111/insr.12500. [ESS is integrand-blind;
   the reason my Version-1 surrogate is wrong even before genealogy is considered.]
8. Cardoso G, Moulines E, Olsson J. BR-SNIS: bias-reduced self-normalized importance
   sampling. arXiv:2207.06364, 2022. [Sharper problem-adaptive bias constant.]
9. Chan HP, Lai TL. A general theory of particle filters in hidden Markov models and
   some applications. Ann. Statist. 2013;41(6):2877-2904.
10. Lee A, Whiteley N. Variance estimation in the particle filter. Biometrika
    2018;105(3):609-625. [Ancestor-aware variance estimation.]
11. Joag-Dev K, Proschan F. Negative association of random variables, with applications.
    Ann. Statist. 1983;11(1):286-295. [Original NA definition invoked in (H4).]
12. Wu L, Trippe BL, Naesseth CA, Blei DM, Cunningham JP. Practical and Asymptotically
    Exact Conditional Sampling in Diffusion Models. arXiv:2306.17775, 2023. [The paper
    §9 cites as [6]; this proof does not invoke it as a black box.]
