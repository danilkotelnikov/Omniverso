# Sinkhorn Divergences for Unbalanced Optimal Transport

## Abstract (as posted)

The paper combines unbalanced optimal transport with entropic regularisation. The stated main contribution is *"a generalization of the Sinkhorn algorithm to unbalanced transport: our method alternates between the standard Sinkhorn updates and the pointwise application of a contractive function."* The resulting unbalanced Sinkhorn divergences are differentiable, convex, and statistically robust, and — crucially — they remove the **entropic bias** that otherwise pushes the regularised transport cost toward measure shrinkage.

## 1. Setting and standing assumptions

- $(\mathcal X, d_{\mathcal X})$ is a **compact metric space**; measures live in $\mathcal M^+(\mathcal X)$ (arbitrary *positive* measures, **not** required to be probability measures).
- The cost $\mathrm C$ is **symmetric, continuous** and $\gamma$-Lipschitz in the sense
  $$\|\mathrm C(x,\cdot) - \mathrm C(y,\cdot)\|_\infty \le \gamma\, d_{\mathcal X}(x,y).$$
- The entropy function $\varphi$ is **convex, positive, lower semicontinuous**, with $\varphi(1)=0$ and $\varphi(x)=+\infty$ for $x<0$. $\mathrm D_\varphi$ denotes the associated Csiszár divergence.
- **Assumption 1:** $\varphi^*$ is strictly convex.
- **Assumption 2:** there exists a sequence $(x_n)_n \subset \operatorname{dom}(\varphi^*)$ and $s_n \in \partial \varphi^*(x_n)$ such that $s_n$ converges either to $0$ or to $+\infty$.

**Proposition 1.** Csiszár divergences are positive, jointly convex, 1-homogeneous and weak\* lower semicontinuous.

## 2. Unbalanced entropic OT: KL-relaxed marginals replace hard constraints

The central object is the **unbalanced, entropy-regularised transport cost**, in which the hard marginal constraints $\pi_1 = \alpha$, $\pi_2 = \beta$ of Kantorovich OT are replaced by two **soft divergence penalties**:

$$
\mathrm{OT}_\varepsilon(\alpha,\beta) \;\stackrel{\text{def.}}{=}\;
\inf_{\pi \in \mathcal M^+(\mathcal X^2)}
\int_{\mathcal X^2} \mathrm C \, d\pi
\;+\; \mathrm D_\varphi(\pi_1 \,|\, \alpha)
\;+\; \mathrm D_\varphi(\pi_2 \,|\, \beta)
\;+\; \varepsilon\, \mathrm{KL}(\pi \,|\, \alpha \otimes \beta).
$$

Note the infimum is over **all** non-negative measures $\pi$ on $\mathcal X^2$ — mass may be created or destroyed.

**The KL instantiation.** Taking $\mathrm D_\varphi = \rho\,\mathrm{KL}$ corresponds to
$$\varphi(p) = \rho\,(p\log p - p + 1), \qquad \varphi^*(q) = \rho\,(e^{q/\rho} - 1),$$
so that the two soft-marginal terms are exactly $\rho\,\mathrm{KL}(\pi_1|\alpha) + \rho\,\mathrm{KL}(\pi_2|\beta)$:

$$
\mathrm{OT}_\varepsilon(\alpha,\beta) = \inf_{\pi \in \mathcal M^+(\mathcal X^2)}
\int_{\mathcal X^2} \mathrm C\, d\pi \;+\; \rho\,\mathrm{KL}(\pi_1|\alpha) \;+\; \rho\,\mathrm{KL}(\pi_2|\beta) \;+\; \varepsilon\, \mathrm{KL}(\pi|\alpha\otimes\beta).
$$

Here $\rho > 0$ is the **marginal-relaxation weight** and $\varepsilon > 0$ the entropic blur.

**Dual problem.** $\mathrm{OT}_\varepsilon(\alpha,\beta) = \sup_{(f,g)\in\mathcal C(\mathcal X)^2} \mathcal F(f,g)$ with

$$
\mathcal F(f,g) = -\langle \alpha, \varphi^*(-f)\rangle - \langle \beta, \varphi^*(-g)\rangle - \varepsilon \big\langle \alpha\otimes\beta,\; e^{\frac{f\oplus g - \mathrm C}{\varepsilon}} - 1 \big\rangle .
$$

### The two limits of $\rho$

- **$\rho \to +\infty$ recovers balanced OT.** Remark 1: *"One retrieves balanced OT when $\rho \to \infty$"*, provided $\varphi^{-1}(\{0\}) = \{1\}$. The soft penalties then diverge unless $\pi_1 = \alpha$, $\pi_2 = \beta$, i.e. the hard constraints are re-imposed.
- **$\rho$ as a characteristic radius.** The paper states that *"$\rho$ acts as a characteristic radius beyond which it is preferable to destroy mass than transport it. This phenomenon is sharp in the case of TV (it is known when $\varepsilon = 0$ that $\operatorname{spt}(\pi) \subset \{(x,y),\ \mathrm C(x,y) \le 2\rho\}$)."* So for TV the support of the optimal plan is confined to pairs with cost $\le 2\rho$.
- **$\rho \to 0$.** **Not established as a limit theorem in the verified text.** The paper illustrates numerically (Fig. 3) that smaller $\rho$ permits progressively more mass destruction, and the "characteristic radius" statement above says transport beyond radius $\sim\rho$ is abandoned in favour of destroying mass — so $\rho \to 0$ makes mass creation/destruction essentially free and the transport term inert. **Do not cite this paper for a formal $\rho\to 0$ limit; only the $\rho\to\infty$ statement (Remark 1) and the TV support bound are formally stated.**

## 3. The entropic bias — why raw $\mathrm{OT}_\varepsilon$ is unusable as a loss

This is the load-bearing point for anyone using entropic OT as a training loss:

- **$\mathrm{OT}_\varepsilon$ is not a distance: $\mathrm{OT}_\varepsilon(\alpha,\alpha) > 0$.** The regularised cost does **not** vanish on identical measures, so minimising $\mathrm{OT}_\varepsilon(\cdot,\beta)$ does not have $\beta$ as its minimiser.
- The bias **grows with $\varepsilon$**: the paper states that $\mathrm{OT}_\varepsilon(\alpha,\beta)$ *"suffers from a strong bias as $\varepsilon$ becomes larger"*, and that *"when $\varepsilon \to +\infty$, then $\alpha$ minimizing $\mathrm{OT}_\varepsilon(\alpha,\beta)$ degenerates to a Dirac mass."*
- In the unbalanced setting the bias additionally manifests as **mass shrinkage** — the regulariser pushes the fitted measure to lose mass.

Practical reading: with entropic OT, increasing $\varepsilon$ to make the Sinkhorn solve cheap/stable simultaneously blurs the geometry **and** biases the optimum toward a collapsed (Dirac-like, mass-shrunk) measure. The fix is debiasing, not merely a smaller $\varepsilon$.

## 4. The debiased unbalanced Sinkhorn divergence

$$
\boxed{\;
\mathrm S_\varepsilon(\alpha,\beta) \;=\; \mathrm{OT}_\varepsilon(\alpha,\beta)
\;-\; \tfrac12 \mathrm{OT}_\varepsilon(\alpha,\alpha)
\;-\; \tfrac12 \mathrm{OT}_\varepsilon(\beta,\beta)
\;+\; \tfrac{\varepsilon}{2}\,\big(m(\alpha) - m(\beta)\big)^2 \;}
$$

where $m(\alpha) = \int_{\mathcal X} d\alpha$ is the **total mass**.

The first three terms are the usual **debiasing correction** — subtract the self-transport costs so that $\mathrm S_\varepsilon(\alpha,\alpha) = 0$. The fourth term, $\tfrac{\varepsilon}{2}(m(\alpha)-m(\beta))^2$, is the **extra correction required in the unbalanced case**, where $\alpha$ and $\beta$ need not carry equal mass; it does not appear in the balanced Sinkhorn divergence.

### Guaranteed properties

**Theorem 5 (positivity / definiteness / convexity).** *Assume $\mathrm C$ is symmetric, $\gamma$-Lipschitz, and that $k_\varepsilon = e^{-\mathrm C/\varepsilon}$ is a positive universal kernel. For any $\varepsilon > 0$, for any entropy $\varphi$, the Sinkhorn divergence $\mathrm S_\varepsilon(\alpha,\beta)$ is positive, definite and convex in $\alpha$ and in $\beta$ (but **not jointly**).*

Read precisely: $\mathrm S_\varepsilon \ge 0$ with $\mathrm S_\varepsilon(\alpha,\beta) = 0 \iff \alpha = \beta$ (definiteness), and convexity holds **separately in each argument** — the paper explicitly denies joint convexity. It is **not** claimed to be a metric (no triangle inequality is asserted).

**Theorem 6 (metrisation of weak\* convergence).** *When $\mathrm D_\varphi = \rho\,\mathrm{KL}$ or $\rho\,\mathrm{TV}$, $\mathrm S_\varepsilon$ metrizes the convergence in law: for any sequence $(\alpha_n)_n$ in $\mathcal M^+_*(\mathcal X)$,*
$$\alpha_n \xrightarrow{\ *\ } \alpha \iff \mathrm S_\varepsilon(\alpha_n,\alpha) \to 0.$$

This is the property that licenses $\mathrm S_\varepsilon$ as a training loss: convergence of the loss to zero is equivalent to weak\* convergence of the measures, for every fixed $\varepsilon > 0$ — no $\varepsilon \to 0$ limit is needed.

**Proposition 17 ($\varepsilon\to\infty$ asymptotics).**
$$\mathrm S_\varepsilon(\alpha,\beta) = \|\alpha-\beta\|^2_{-\mathrm C} + (m(\alpha)-m(\beta))\big(\varphi(m(\beta)) - \varphi(m(\alpha))\big) + \tfrac{\varepsilon}{2}(m(\alpha)-m(\beta))^2 + o(1).$$
So at large blur $\mathrm S_\varepsilon$ degenerates toward a kernel/energy-distance-like quantity $\|\alpha-\beta\|^2_{-\mathrm C}$ plus mass-mismatch terms. **Caveat:** the paper does *not* itself frame this as an "interpolation between OT and MMD"; that reading is an extrapolation. Cite Prop. 17 for the asymptotic form only.

## 5. Algorithm — Sinkhorn plus a pointwise contraction

**Softmin (Eq. 4):** $\ \operatorname{Smin}^\varepsilon_\alpha(f) := -\varepsilon \log \langle \alpha, \exp(-f/\varepsilon)\rangle$.

**Symmetrised maps (Eq. 5):** $\ \mathcal S_\alpha(f)(y) := \operatorname{Smin}^\varepsilon_\alpha\big(\mathrm C(\cdot,y) - f\big)$, $\ \mathcal S_\beta(g)(x) := \operatorname{Smin}^\varepsilon_\beta\big(\mathrm C(x,\cdot) - g\big)$.

**Anisotropic proximity operator (Eq. 6):** $\ \operatorname{Aprox}^\varepsilon_h(p) := \arg\min_{q\in\mathbb R}\ \varepsilon\exp\!\big(\tfrac{p-q}{\varepsilon}\big) + h(q)$.

**Unbalanced Sinkhorn iterations (Eq. 11):**
$$f^{(t+1)} := -\operatorname{Aprox}^\varepsilon_{\varphi^*}\big(-\mathcal S_\beta(g^{(t)})\big), \qquad
g^{(t+1)} := -\operatorname{Aprox}^\varepsilon_{\varphi^*}\big(-\mathcal S_\alpha(f^{(t+1)})\big).$$

i.e. **exactly the standard Sinkhorn softmin update followed by a pointwise application of $\operatorname{Aprox}$** — that pointwise map is the "contractive function" of the abstract.

**Closed form for the KL entropy:** $\ \operatorname{Aprox}^\varepsilon_{\varphi^*}(p) = \big(1 + \varepsilon/\rho\big)^{-1} p$ — a simple pointwise **shrinkage by the factor $\rho/(\rho+\varepsilon)$**. Balanced OT is $\rho \to \infty$, where the factor $\to 1$ and the update reduces to plain Sinkhorn.

### Convergence

**Proposition 3 / Lemma 1.** Softmin is order-preserving, translation-equivariant and **1-Lipschitz (non-expansive)** for $\|\cdot\|_\infty$; it interpolates between a minimum and a sum:
$$\langle \alpha, f\rangle \ \xleftarrow{\ \varepsilon\to+\infty\ }\ -\operatorname{Smin}^\varepsilon_\alpha(f)\ \xrightarrow{\ \varepsilon\to 0\ }\ \min_{x \in \operatorname{Supp}(\alpha)} f(x).$$

**Propositions 4–5.** $\operatorname{Aprox}$ is 1-Lipschitz and non-decreasing.

**Theorem 1 (existence + convergence).** *If the cost $\mathrm C$ is $\gamma$-Lipschitz, and if the dual program (7) can be restricted to a compact subset of $\mathcal C(\mathcal X)^2$, then there exists an optimal pair of dual potentials and the Sinkhorn algorithm converges towards a pair of optimal potentials.*

**Proposition 9 (linear rate).** *If $\operatorname{Aprox}^\varepsilon_{\varphi^*}$ is a contraction on compact sets w.r.t. $\|\cdot\|_\infty$ and if $\mathrm C$ is $\gamma$-Lipschitz, then the Sinkhorn algorithm converges linearly towards a unique fixed point w.r.t. $\|\cdot\|_\infty$.*

**Propositions 6–7.** Optimality conditions for the dual, and: the fixed points of the Sinkhorn map are exactly the optimal dual potentials.

## 6. What is and is not guaranteed

Guaranteed (under the stated assumptions):
- $\mathrm S_\varepsilon(\alpha,\alpha) = 0$ by construction; $\mathrm S_\varepsilon \ge 0$ and definite (Thm 5) — the entropic bias is removed at every fixed $\varepsilon > 0$.
- Convexity **in each argument separately** (Thm 5).
- $\mathrm S_\varepsilon$ metrises weak\* convergence for $\mathrm D_\varphi \in \{\rho\mathrm{KL}, \rho\mathrm{TV}\}$ (Thm 6).
- Existence of optimal potentials and convergence of the modified Sinkhorn loop (Thm 1); linear rate when $\operatorname{Aprox}$ contracts (Prop. 9).
- $\rho \to \infty$ recovers balanced OT (Remark 1).

Not guaranteed / not claimed:
- **Joint** convexity in $(\alpha,\beta)$ — explicitly excluded.
- A **triangle inequality** / true metric structure for $\mathrm S_\varepsilon$.
- $\mathrm{OT}_\varepsilon$ itself being a divergence — it is not; $\mathrm{OT}_\varepsilon(\alpha,\alpha) > 0$.
- A formal $\rho \to 0$ limit theorem (see §2 caveat).
- Any rate of approximation of unregularised unbalanced OT as $\varepsilon \to 0$ is not among the results verified here.
