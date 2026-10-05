# Wasserstein Distributionally Robust Optimization: Theory and Applications in Machine Learning

Full text retrieved from the arXiv PDF (v1, 36 pages). This note supersedes an earlier
abstract-only record of 272 words, which licensed the corpus's strong-duality claim without being
able to state the theorem it rests on or the conditions under which the resulting program is
tractable. Theorem, assumption and equation numbers below are the source's own.

## What the source actually establishes, at theorem level

**A standing regularity condition, not a free lunch.** *Assumption 1 (Regularity)*, borrowed by the
tutorial from its reference [12] and assumed tacitly throughout, requires every admissible loss
$\ell \in \mathcal L$ to be **upper semicontinuous and integrable with respect to the nominal
distribution** $\hat P_N$, i.e. $\int_{\mathbb R^m} |\ell(\xi)|\,\hat P_N(\mathrm d\xi) < \infty$.
Every result below inherits it.

**Theorem 7 (Strong duality).** For any fixed $\ell \in \mathcal L$ the worst-case risk satisfies

$$
R_{\varepsilon,p}(\hat P_N, \ell) \;=\; \inf_{\gamma \ge 0}\ \mathbb E_{\hat P_N}[\ell_\gamma(\xi)] + \gamma\varepsilon^p,
\qquad
\ell_\gamma(\xi) = \sup_{z\in\Xi} \ \ell(z) - \gamma\lVert z - \xi\rVert^p ,
$$

where $\ell_\gamma$ is a **Moreau–Yosida regularization** of $\ell$ and $\gamma \ge 0$ is the
Lagrange multiplier of the Wasserstein constraint $W_p(Q,\hat P_N)\le\varepsilon$. This is the
result the corpus cites: the infimum over the space of measures $Q$ is replaced by a program in a
**single scalar multiplier**. The tutorial notes that $\ell_\gamma(\xi)$ is jointly convex in
$\gamma$ and $\ell$ for every fixed $\xi$, so the dual (10) is a convex minimization problem *in
$\gamma$* whose optimal value is convex **in $\ell$**; and that (10) is solvable for any
$\varepsilon>0$ under the mild growth condition $|\ell(\xi)|\le C(1+\lVert\xi\rVert^p)$.

**What duality does *not* deliver, in the source's own words.** Strong duality is one thing;
a tractable finite convex reformulation is another, and the tutorial separates them explicitly.

- *Theorem 8 (Piecewise concave loss I)* gives the finite **convex** reformulation, and it is
  conditional: $\Xi$ convex and closed, and $\ell(\xi) = \max_{j\in[J]}\ell_j(\xi)$ with $-\ell_j$
  proper, convex and lower semicontinuous for every $j$ — i.e. $\ell$ **piecewise concave**. The
  resulting program (11) is "manifestly convex" because the loss and the support set enter only
  through the conjugates of the negative constituents $-\ell_j$ and the support function
  $\sigma_\Xi$, all convex, with $\gamma\lVert u_{ij}/\gamma\rVert_*^q$ a perspective function and
  hence jointly convex. The tutorial calls these assumptions "unrestrictive" on the grounds that any
  continuous function on a compact set can be uniformly approximated by a pointwise maximum of
  finitely many concave functions — an approximation argument in $J$, not a statement that an
  arbitrary learned loss *is* piecewise concave.
- *Theorem 9 (Piecewise concave loss II)* dualizes (11) back to a maximization and constructs the
  extremal distribution; for $p>1$ the supremum in the worst-case risk is always **attained** by an
  explicit discrete distribution, while for $p=1$ an asymptotically optimal sequence may push
  vanishing mass to infinity.
- **Intractability is proved, not merely feared.** The tutorial shows the worst-case risk evaluation
  problem is **NP-hard** — "intractable even for polyhedral norms and for simple classes of (convex)
  conic quadratic loss functions" — by reducing the required Lipschitz modulus to maximizing a
  1-norm over an arbitrary ellipsoid, itself NP-hard (its reference [47, Lemma 4.1]). A *convex*
  loss is therefore not sufficient for tractability.
- *Theorem 12 (Indefinite quadratic loss, $p=2$)* yields a QCQP that is "generally nonconvex"
  because $Q$ need not be negative semidefinite; it is rescued only by the S-procedure, single
  constraint and all, and that rescue is specific to the quadratic case.
- The two bounds that hold without the piecewise-concave structure are one-sided:
  *Theorem 5 (Lipschitz regularization)* gives the upper bound
  $R_{\varepsilon,p}(\hat P_N,\ell) \le R(\hat P_N,\ell) + \varepsilon\cdot\mathrm{Lip}(\ell)$,
  trivial when $\ell$ is not Lipschitz; *Theorem 6 (Robust lower bound)* gives a finite lower bound
  over sample perturbations that "constitutes a finite convex optimization problem" **only if
  $\ell$ is concave**.

**Historical note the tutorial makes itself.** Wasserstein-ambiguity DRO models were introduced in
its reference [84] and first reformulated as **nonconvex** optimization problems attacked by global
optimization; the convex reformulations came later. Non-convexity is the general case, and convexity
the special one.

## How this grounds Omniverso, and where the corpus was under-grounded

The retrieval **confirmed one of the corpus's two claims and corrected the other**, which is the
substantive result of closing this defect.

**Confirmed.** Strong duality replaces the measure-space infimum by a finite-dimensional program in
one scalar multiplier: Theorem 7, now citable at theorem level.

**Corrected.** The corpus previously asserted that the resulting dual program is "**not convex** when
the utility is a neural network." That is **wrong, and the source says so explicitly**: the tutorial
emphasises that $\ell_\gamma(\xi)$ is jointly convex in $\gamma$ and $\ell$ for every fixed $\xi$, so
the dual problem (10) *is* a convex minimization problem whose optimal value is convex in $\ell$ —
and that holds under Assumption 1 alone, with no piecewise-concavity requirement and no dependence on
what parametrises the loss. Convexity of the dual in $\gamma$ was never the obstruction.

**What the actual obstruction is.** The dual is convex in $\gamma$ but its objective is not
*evaluable*: each evaluation of $\mathbb E_{\hat P_N}[\ell_\gamma(\xi)]$ requires the inner
supremum $\ell_\gamma(\xi)=\sup_{z\in\Xi}\ell(z)-\gamma\lVert z-\xi\rVert^p$, a global maximisation of
the loss that is non-concave when $\ell$ is a neural network, so the convex outer program is a convex
program over an oracle nobody can call exactly. Theorem 8 is what converts the dual into a *finite*
convex program (11) — a reformulation, not a statement about (10)'s convexity — and its hypotheses
(convex closed $\Xi$; $\ell=\max_j\ell_j$ with each $-\ell_j$ proper convex lower semicontinuous, i.e.
$\ell$ piecewise concave) are what a neural-network utility fails. And the NP-hardness result settles
that this is not repairable by convexity of the loss: worst-case risk evaluation is NP-hard even for
simple classes of convex conic-quadratic losses.

So the defect in the deployed construction is **intractability of the inner problem, not
non-convexity of the dual**, and the honest consequence is unchanged in operational terms — the
solver returns a stationary point with diagnostics and no certified worst case, because outside
Theorem 8's class the source supplies neither an exact evaluation nor a suboptimality bound. The
engine notes were corrected to state it that way; the DRO form remains the **offline audit** object
rather than the in-flow one.

Three things this source does **not** license, recorded so no later editor reaches for them:

- It supplies **no guarantee for a non-convex solver**. Where the deployed utility is outside
  Theorem 8's class, the tutorial offers no bound on a stationary point's suboptimality — which is
  why `engine/03` reports a stationary point with diagnostics and claims no certified optimum.
- It says nothing about **which radius $\varepsilon$** is correct for a design campaign; the
  radius's units are those of the declared ground metric, and the tutorial's finite-sample
  guarantees on $\varepsilon$ are stated for its own estimation setting, not for a generative one.
- Its Danskin-type differentiability, used in `engine/03`, holds where the inner argmin is unique;
  the source's own construction of extremal distributions makes the non-unique case concrete rather
  than hypothetical.

## Original abstract-level summary, retained

Distributionally robust optimization (DRO) hedges a decision against distributional uncertainty by minimising the worst-case expected loss over an **ambiguity set** of plausible data distributions. When the ambiguity set is a **Wasserstein ball** centred on the empirical distribution,

$$
\min_{\theta}\ \sup_{Q:\,W(Q,\hat P_n)\le \varepsilon}\ \mathbb{E}_{Q}[\ell(\theta; \xi)],
$$

the inner worst-case problem admits, by **strong duality**, an exact reformulation as a single finite-dimensional convex program — so the robust problem is no harder to solve than its non-robust counterpart for a broad class of losses. The tutorial develops this duality, the resulting tractable reformulations, finite-sample and asymptotic guarantees on the radius $\varepsilon$, and the equivalence between Wasserstein-DRO and various **regularisation** schemes (the robustness radius plays the role of a regulariser).

## How it grounds Omniverso

This is the decision-theoretic basis for the **distributionally robust utility** $U_{\mathrm{DRO}}$ in [[engine/00 Mathematical Foundations]] §11 and the robust-steering rationale in [[engine/03 A-Priori Property Steering]]: under finite, high-dimensional, scarce biological samples, Omniverso optimises a Wasserstein-robust objective so that selection does not overfit the empirical surrogate distribution. Strong duality is what lets the worst-case program be "solved as a single convex program," and the regularisation equivalence is why the robust radius is treated as a tunable conservatism knob rather than an intractable inner maximisation.
