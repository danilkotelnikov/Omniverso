# Scaling Algorithms for Unbalanced Transport Problems

*(published title: "Scaling algorithms for unbalanced optimal transport problems", Math. Comp. 87 (2018) 2563–2609, DOI 10.1090/mcom/3303)*

## Abstract (as posted)

*"This article introduces a new class of fast algorithms to approximate variational problems involving unbalanced optimal transport."* The approach extends entropic-regularisation schemes to problems in which the marginal constraints are relaxed by convex divergence functionals, and solves them by **diagonal scaling** (pointwise multiplications) of the transport coupling — a generalisation of Sinkhorn's algorithm. Applications include shape modification (interpolation) and colour transfer.

## 1. The generic unbalanced formulation: divergences instead of marginal constraints

The paper replaces the hard marginal constraints of Kantorovich OT by two convex functionals $F_1, F_2$ acting on the marginals, and adds an entropic term. In the continuous setting the regularised problem $(\mathrm P_\varepsilon)$ reads

$$
\min_{\gamma}\ \ F_1\big(P^{\mathcal X}_\# \gamma\big) \;+\; F_2\big(P^{\mathcal Y}_\# \gamma\big) \;+\; \varepsilon\,\mathrm{KL}\big(\gamma \,\big|\, K\big),
\qquad K(x,y) = e^{-c(x,y)/\varepsilon}\,dx\,dy ,
$$

with $P^{\mathcal X}_\#,\ P^{\mathcal Y}_\#$ the marginal projections. The multi-marginal / multi-component version (eq. (3.2) in the paper) sums such KL terms over $k = 1,\dots,n$ against kernels $e^{-c_k/\varepsilon}dx\,dy$.

Recovering the classical cases:
- $F_i = \iota_{\{=\mu_i\}}$ (indicator of the hard marginal constraint) $\Rightarrow$ standard entropic OT / Sinkhorn.
- $F_i = \lambda_i \mathrm{KL}(\cdot\,|\,\mu_i)$ $\Rightarrow$ the **KL-relaxed unbalanced** problem (Wasserstein–Fisher–Rao / Hellinger–Kantorovich family).
- $F_i$ any admissible convex integral functional $\Rightarrow$ the generic case handled by the paper.

The discrete counterpart (Section 4.2, eq. (4.1)) optimises over matrices $R \in \mathbb R^{I\times J}$ with the same three terms, with $F_1, F_2$ applied to the row/column projections $R\odot dy$ and $R^{\!\top}\odot dx$.

## 2. The generalised Sinkhorn / scaling iteration in proximal form

This is the algorithmic core. With the **KL-proximal operator**
$$\operatorname{prox}^{\mathrm{KL}}_{F}(x) \;=\; \arg\min_{y}\ F(y) + \mathrm{KL}(y\,|\,x),$$
the scaling iterations, labelled **(S)** in the paper, are

$$
a^{(\ell+1)} \;\stackrel{\text{def.}}{=}\; \frac{\operatorname{prox}^{\mathrm{KL}}_{F_1/\varepsilon}\!\big(K b^{(\ell)}\big)}{K b^{(\ell)}},
\qquad
b^{(\ell+1)} \;\stackrel{\text{def.}}{=}\; \frac{\operatorname{prox}^{\mathrm{KL}}_{F_2/\varepsilon}\!\big(K^{\!\top} a^{(\ell+1)}\big)}{K^{\!\top} a^{(\ell+1)}} ,
$$

with all operations **pointwise**, and the current coupling recovered as $\gamma^{(\ell)}(x,y) = a^{(\ell)}(x)\,K(x,y)\,b^{(\ell)}(y)$.

Reading: this is *exactly* Sinkhorn's alternating diagonal scaling, except that the plain division by the marginal is replaced by division into the **KL-proximal step of the relaxing functional**. When $F_i$ is the hard-constraint indicator, $\operatorname{prox}^{\mathrm{KL}}_{F_i/\varepsilon}(z) = \mu_i$ and (S) collapses to $a \leftarrow \mu_1/(Kb)$, $b \leftarrow \mu_2/(K^{\!\top}a)$ — classical Sinkhorn.

## 3. Well-posedness of the iterates

**Theorem 3.8.** *Let $F_1$ and $F_2$ be admissible integral functionals as in Definition (3.5) associated to the normal integrands $f_1$ and $f_2$. Assume that for all $x \in \mathcal X$ and $y \in \mathcal Y$, there exist points $s_1$ and $s_2$ with strictly positive coordinates such that $f_1(x,s_1) < \infty$ and $f_2(y,s_2) < \infty$ and that $K$ takes positive values. Define $a^{(0)} = 1$ and let $(a^{(\ell)}, b^{(\ell)})$ be the scaling iterates (S). Then, with initialization $v^{(0)} = 0$, the iterates $(u^{(\ell)}, v^{(\ell)})$ in (3.9) are uniquely well-defined and for all $\ell \in \mathbb N$ one has $(a^{(\ell)}, b^{(\ell)}) = (e^{u^{(\ell)}/\varepsilon}, e^{v^{(\ell)}/\varepsilon})$.*

i.e. the scaling iterates always admit an equivalent **log-domain** (dual-potential) representation $a = e^{u/\varepsilon}$, $b = e^{v/\varepsilon}$ — this is what makes the stabilisation of §4 legitimate.

## 4. Linear convergence for the KL-relaxed (unbalanced) case

**Theorem 3.11.** *Let $p$ and $q$ be such that $\log p \in L^\infty(\mathcal X)$ and $\log q \in L^\infty(\mathcal Y)$ and define $F_1 = \lambda_1 \mathrm{KL}(\cdot\,|\,p)$ and $F_2 = \lambda_2 \mathrm{KL}(\cdot\,|\,q)$ for some $\lambda_1, \lambda_2 > 0$. Assume that the kernel $K$ is lower bounded by a positive real number. If $(a^{(\ell)}, b^{(\ell)})$ are the scaling iterates (S) initialized with $b^{(0)} = 1$, then $(x,y) \mapsto a^{(\ell)}(x)K(x,y)b^{(\ell)}(y)$ converges at a linear rate (for the Thompson metric) to a solution of $(\mathrm P_\varepsilon)$.*

**Contraction factor:** $z_1 z_2$ with
$$z_i = \frac{\lambda_i}{\lambda_i + \varepsilon}, \qquad i \in \{1,2\}.$$

Two things to note, and they matter:
1. The metric is the **Thompson (part) metric** on $L^\infty_+$, not the Hilbert projective metric.
2. The rate $z_1 z_2 = \frac{\lambda_1}{\lambda_1+\varepsilon}\cdot\frac{\lambda_2}{\lambda_2+\varepsilon} < 1$ **does not involve the cost at all** — it depends only on the relaxation weights $\lambda_i$ and $\varepsilon$. Marginal relaxation *buys* an $\varepsilon$-robust, cost-independent contraction: as $\varepsilon \to 0$ the factor $\to 1$ (slow), and as $\lambda_i \to \infty$ (approaching balanced OT) the factor $\to 1$ as well. So the unbalanced problem is strictly better conditioned for the scaling loop than the balanced one, and the paper's linear rate is **not** the classical Sinkhorn Hilbert-metric rate.

**Proposition 3.1.** As $\varepsilon_k \to 0$, the regularised solutions converge (in finite dimensions) to the **minimal-entropy** solution of the unregularised problem.

**Theorem 4.1** gives a finite-dimensional convergence statement with an $O(1/\ell)$ primal–dual gap.

## 5. Where the $\exp(\|c\|_\infty/\varepsilon)$ dependence actually comes from

**The contraction ratio $\exp(\|c\|_\infty/\varepsilon)$ is NOT stated in Chizat et al.** Their unbalanced Theorem 3.11 rate is cost-free ($z_1 z_2$ above). The classical **balanced** Sinkhorn result (Franklin–Lorenz, via the Birkhoff–Hopf theorem) is stated in Peyré & Cuturi, *Computational Optimal Transport* (arXiv:1803.00567), and in Peyré's course notes on Computational OT, as follows:

> Sinkhorn's iterates satisfy $(u^{(\ell)}, v^{(\ell)}) \to (u^\star, v^\star)$ and
> $$d_{\mathcal H}\big(u^{(\ell)}, u^\star\big) = O\big(\lambda(K)^{2\ell}\big),$$
> where $d_{\mathcal H}$ is the **Hilbert projective metric** and the contraction ratio is
> $$\lambda(K) = \frac{\sqrt{\eta(K)} - 1}{\sqrt{\eta(K)} + 1} < 1, \qquad
> \eta(K) = \max_{i,j,k,\ell} \frac{K_{i,k} K_{j,\ell}}{K_{j,k} K_{i,\ell}} .$$

With $K = e^{-C/\varepsilon}$, $\eta(K)$ is exponential in $1/\varepsilon$, and $\sqrt{\eta(K)}$ is of order $e^{\|C\|_\infty/\varepsilon}$, giving the commonly quoted form
$$\lambda(K) \;\approx\; \frac{e^{\|C\|_\infty/\varepsilon} - 1}{e^{\|C\|_\infty/\varepsilon} + 1},$$
which $\to 1$ as $\varepsilon \to 0$. Peyré's notes state the consequence directly: *"the rates becomes exponentially bad as $\varepsilon \to 0$, since it scales like $e^{-1/\varepsilon}$."*

**How to cite:** attribute the Hilbert-metric $\lambda(K)$ / $\eta(K)$ result and its $e^{\|C\|_\infty/\varepsilon}$ behaviour to **Peyré & Cuturi, *Computational Optimal Transport*, arXiv:1803.00567 (Sinkhorn convergence section)**, not to Chizat et al. Attribute the **cost-independent Thompson-metric rate $z_1 z_2 = \prod_i \lambda_i/(\lambda_i+\varepsilon)$ for KL-relaxed unbalanced transport** to **Chizat et al., Theorem 3.11**.

## 6. Log-domain stabilisation (absorption)

Small $\varepsilon$ makes $K = e^{-c/\varepsilon}$ and the scalings $a, b$ numerically overflow/underflow. Section 4.4 introduces a **redundant parametrisation** that absorbs the extreme values into log-domain variables (eq. (4.3)):

$$
a^{(\ell)} = \tilde a^{(\ell)} \odot \exp\!\big(\tilde u^{(\ell)}/\varepsilon\big),
\qquad
b^{(\ell)} = \tilde b^{(\ell)} \odot \exp\!\big(\tilde v^{(\ell)}/\varepsilon\big),
$$

with the stabilised kernel $\tilde K^{(\ell)}_{i,j} = \exp\!\big((\tilde u^{(\ell)}_i + \tilde v^{(\ell)}_j - c_{i,j})/\varepsilon\big)$. Periodically ("absorption steps") the accumulated magnitude of $\tilde a, \tilde b$ is folded into $\tilde u, \tilde v$, $\tilde K$ is recomputed, and $\tilde a, \tilde b$ are reset to values near $1$ (Algorithm 2). This is the standard log-domain / $\varepsilon$-scaling machinery that lets the scaling loop reach very small $\varepsilon$.

## 7. What is and is not guaranteed

Guaranteed:
- Iterates of (S) are well-defined and admit log-domain potentials, under the admissibility + positivity conditions of Thm 3.8.
- **Linear** convergence in the Thompson metric with explicit factor $\lambda_1\lambda_2/((\lambda_1+\varepsilon)(\lambda_2+\varepsilon))$ for $F_i = \lambda_i\mathrm{KL}$ and $K$ bounded below (Thm 3.11).
- $\varepsilon \to 0$ selects the minimal-entropy solution (Prop. 3.1); $O(1/\ell)$ gap in finite dimensions (Thm 4.1).

Not guaranteed here:
- No Hilbert-projective-metric / $\exp(\|c\|_\infty/\varepsilon)$ contraction statement is made in this paper (see §5).
- Thm 3.11's linear rate is proved for the **KL-relaxed** case specifically, with $K$ **bounded below by a positive constant** — it is not a statement about arbitrary admissible $F_i$, nor about unbounded costs / non-compact domains.
- Log-domain stabilisation is a numerical device; the paper provides no separate convergence rate for the stabilised algorithm distinct from (S).
