
# The four propositions — formal statements (pre-proof, for adversarial attack)

Notation follows `documentation/Engine/00 Mathematical Foundations.md` exactly.
Each statement fixes hypotheses BEFORE any proof, so the cross-talk argues against
fixed targets. Each names its own failure mode.

---

## P1. Interface-JEPA non-collapse and predictive sufficiency

**Setting.** Context encoder $E_\theta$, EMA target encoder $E_{\bar\theta}^{tgt}$,
predictor $P_\omega$, embeddings in $\mathbb R^{d}$, batch size $B$. Training loss
$\mathcal L = \mathcal L_{pred} + \lambda_v \mathcal L_{var} + \lambda_c \mathcal L_{cov}$
with $\mathcal L_{var} = \frac1d\sum_{i=1}^d \max(0, \tau - \sqrt{\mathrm{Var}_B(h_i)+\delta})$
(hinge at target s.d. $\tau$) and $\mathcal L_{cov} = \frac1d\sum_{i\ne j} [\mathrm{Cov}_B(h)]_{ij}^2$.

**P1(a) — non-collapse.** At any $\theta$ with $\mathcal L_{var}(\theta) \le \eta$ and
$\mathcal L_{cov}(\theta) \le \kappa$, the batch covariance $\hat\Sigma$ satisfies
$$\lambda_{\min}(\hat\Sigma) \ \ge\ (\tau - \sqrt{d\eta})^2 - \delta - \sqrt{d(d-1)\kappa},$$
so whenever $\eta$ and $\kappa$ are below explicit thresholds the representation cannot
be rank-deficient: $\lambda_{\min}(\hat\Sigma) > 0$.

**P1(b) — sufficiency gap.** Let $Y$ be the interface label and $h = E_\theta(X)$.
For any downstream predictor $g$ measurable w.r.t. $h$,
$$\inf_g \mathbb E[\ell(g(h), Y)] - \inf_f \mathbb E[\ell(f(X), Y)] \ \le\ C_\ell\sqrt{2\,I(X;Y \mid h)},$$
i.e. the excess risk from compressing $X$ to $h$ is controlled by the conditional
mutual information, which the JEPA objective's prediction term upper-bounds.

**Failure mode.** If $\lambda_v = 0$ or the hinge is inactive ($\eta \ge \tau^2/d$) the
bound is vacuous and collapse is not excluded. If the F-J3 rank/variance floors are set
below the thresholds above, passing the gate does not imply non-collapse.

---

## P2. Guided-sampler correctness and finite-particle bias

**Setting.** §9 twisted SMC: checkpoints $0=u_0<\cdots<u_M=1$, base kernels $\mathsf K_j$,
twisted proposals $\mathsf R_j$, potentials $\Psi_j$, incremental weights
$\omega_j = \Psi_j\,\frac{d\mathsf K_j}{d\mathsf R_j}$, $N_p$ particles, target path
measure $\gamma_M$ with normaliser $Z_M$.

**Hypotheses.** (H1) $\mathsf K_j(q,\cdot) \ll \mathsf R_j(q,\cdot)$ for all $q$, $j$
(already stated in §9). (H2) weights are uniformly bounded:
$\omega_j \le \bar\omega < \infty$. (H3) resampling is unbiased:
$\mathbb E[N_i \mid \bar w] = N_p \bar w^{(i)}$ (already stated in §9).

**P2(a) — unbiasedness and consistency.** Under (H1)–(H3) the normalising-constant
estimator is unbiased, $\mathbb E[\hat Z_M] = Z_M$, and for bounded test functions
$\varphi$ the weighted empirical measure is consistent as $N_p\to\infty$ — for
*Omniverso's* path measure, not by citation to another problem's analysis.

**P2(b) — finite-particle bias bound.** There is an explicit constant
$c(\bar\omega, M)$ with
$$\bigl|\mathbb E[\hat\gamma_M(\varphi)] - \gamma_M(\varphi)\bigr|
\ \le\ \frac{c(\bar\omega,M)\,\|\varphi\|_\infty}{N_p},$$
and the realised $\mathrm{ESS}_j$ of §9 furnishes a computable surrogate for
$c(\bar\omega,M)$, so the run reports its own error budget.

**Failure mode.** Deterministic ODE kernels are mutually singular (§9 says so), which
breaks (H1) and voids both parts. Unbounded $\omega_j$ breaks (H2): the bias bound fails
and the estimator can have infinite variance at any $N_p$.

---

## P3. Entropic unbalanced contact objective: well-posedness, gap, realizability

**Setting.** §11.3 objective $\mathrm{OT}_{\varepsilon,\rho}(\mu_R,\mu_E)$ over
$\Gamma \ge 0$ with cost $C$, marginal relaxation $\rho_{OT}>0$, entropic parameter
$\varepsilon_{OT}>0$.

**P3(a) — existence and uniqueness.** For $\varepsilon_{OT}>0$, $\rho_{OT}>0$ and
$C$ finite, the objective is proper, strictly convex and coercive on the positive cone,
hence admits a unique minimiser $\Gamma^\star_{\varepsilon,\rho}$.

**P3(b) — regularisation gap.** With $H(\Gamma) = \mathrm{KL}(\Gamma \mid \mu_R\otimes\mu_E)$,
$$0 \ \le\ \mathrm{OT}_{\varepsilon,\rho} - \mathrm{OT}_{0,\rho}
\ \le\ \varepsilon_{OT}\,H(\Gamma^\star_{0,\rho}),$$
so the price of entropic smoothing is linear in $\varepsilon_{OT}$ with an explicit constant.

**P3(c) — realizability rounding.** For a target contact budget $k$, rounding
$\Gamma^\star$ to an admissible contact set $S$ (each residue contacting at most its
valence bound) loses at most a stated amount of objective value, so a relaxed optimum
corresponds to a physically constructible interface within a quantified distance.

**Failure mode.** At $\rho_{OT}\to\infty$ the problem returns to hard marginals and
coercivity argument changes; at $\varepsilon_{OT}\to 0$ (b) is tight but the solver's
conditioning degrades. If $C$ has infinite entries the properness hypothesis fails.

---

## P4. Prospective validity of the designable call

**Setting.** Developability and pose-judge scores combine into a selection rule
$\widehat{\mathcal D}_\lambda$ that calls a design "designable" when a score vector
clears threshold $\lambda$. Calibration set $P_{cal}$ of size $n$, drawn exchangeably
with the campaign's candidates. Loss $L(\lambda)$ = false-designable indicator.

**P4(a) — distribution-free risk control.** Choosing
$$\hat\lambda = \inf\Bigl\{\lambda : \widehat R_n(\lambda) \le \alpha - \tfrac{B_L}{n}\Bigr\},
\qquad \widehat R_n(\lambda) = \tfrac1n\sum_{i=1}^n L_i(\lambda),$$
gives $\mathbb E[L_{test}(\hat\lambda)] \le \alpha$ for every distribution, with no
assumption beyond exchangeability and a monotone bounded loss — a finite-sample bound
on the false-designable rate.

**P4(b) — exact form under covariate shift.** If the campaign draws from $Q \ne P$ with
bounded density ratio $w = dQ/dP$, the guarantee degrades to a stated inflated level, and
becomes vacuous once $\|w\|_\infty \ge$ an explicit threshold. A prospective antibody
campaign against a novel antigen is *not* exchangeable with a retrospective calibration
set, so this is the operative case, not (a).

**Failure mode.** (a) is the honest guarantee only for retrospective held-out evaluation.
Reporting (a) for a prospective campaign without (b) would overstate it — which is the
error the whole proposition exists to prevent.

---

## C. Composition

Chaining P1(b), P2(b) and P4 gives a single bound on the selection step's error in which
each stage's contribution is explicit: representation compression (P1b), sampler bias
(P2b), and calibration slack (P4). The composition is only worth stating if it stays
non-vacuous at realistic $(d, N_p, n)$ — which the numerical work must decide, and which
will be reported as vacuous if it is.
