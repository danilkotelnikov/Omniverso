# Computational Optimal Transport (Peyré & Cuturi) — the balanced Sinkhorn contraction rate

## Role in the corpus

[[engine/00 Mathematical Foundations]] §11 uses the *balanced* Sinkhorn convergence analysis to set a practical floor on the entropic regularisation parameter $\varepsilon$. The unbalanced solver's linear rate in the Thompson metric is documented separately in [[literature/chizat-scaling-unbalanced-ot_1607.05816]]. That source assigns the $\varepsilon$-dependence of the balanced rate to this monograph, whose full text supports the claim recorded here.

## Source type and coverage

A 209-page monograph, published as *Foundations and Trends in Machine Learning* 11(5-6):355-607 (2019). It is a synthesis: the results relevant here are the classical Hilbert-projective-metric analysis, and the authors attribute them. **Theorem 4.1** is credited to Birkhoff (1957) and Samelson et al. (1957) — "They proved the following fundamental theorem, which shows that a positive matrix is a strict contraction on the cone of positive vectors" — and **Theorem 4.2** to Franklin & Lorenz (1989) — "The following theorem, proved by [Franklin and Lorenz, 1989], makes use of Theorem 4.1 to show the linear convergence of Sinkhorn's iterations." Neither is an original contribution of this monograph; claims based on them retain those original attributions.

## The Hilbert projective metric (Remark 4.12)

Verbatim:

> "As initially explained by [Franklin and Lorenz, 1989], the global convergence analysis of Sinkhorn is greatly simplified using the **Hilbert projective metric** on $\mathbb R^n_{+,*}$ (positive vectors), defined as
> $$\forall\,(u,u')\in(\mathbb R^n_{+,*})^2,\quad d_{\mathcal H}(u,u')\stackrel{\text{def.}}{=}\log\max_{i,j}\frac{u_iu'_j}{u_ju'_i}.$$"

It is a distance on the projective cone $\mathbb R^n_{+,*}/\!\sim$ (equality up to positive rescaling), the cone is a complete metric space for it, and by a logarithmic change of variables it is isometric to the variation seminorm, $d_{\mathcal H}(u,u')=\lVert\log(u)-\log(u')\rVert_{\mathrm{var}}$ with $\lVert f\rVert_{\mathrm{var}}=\max_if_i-\min_if_i$ (Eq. 4.21).

## The contraction — Theorem 4.1

Verbatim:

> "**Theorem 4.1.** Let $K\in\mathbb R^{n\times m}_{+,*}$; then for $(v,v')\in(\mathbb R^m_{+,*})^2$
> $$d_{\mathcal H}(Kv,Kv')\le\lambda(K)\,d_{\mathcal H}(v,v'),\quad\text{where}\quad\lambda(K)\stackrel{\text{def.}}{=}\frac{\sqrt{\eta(K)}-1}{\sqrt{\eta(K)}+1}<1,\qquad \eta(K)\stackrel{\text{def.}}{=}\max_{i,j,k,\ell}\frac{K_{i,k}K_{j,\ell}}{K_{j,k}K_{i,\ell}}.$$"

A strictly positive matrix is a strict contraction on the cone of positive vectors, with an explicit factor built from the matrix's worst $2\times2$ cross-ratio.

## The linear convergence — Theorem 4.2, and the $\varepsilon\to0$ blow-up (Remarks 4.14, 4.15)

**Theorem 4.2** (Franklin & Lorenz): the Sinkhorn scalings converge, with $d_{\mathcal H}(u^{(\ell)},u^\star)=O(\lambda(K)^{2\ell})$ and $d_{\mathcal H}(v^{(\ell)},v^\star)=O(\lambda(K)^{2\ell})$ (Eq. 4.22); bounds 4.23 control the distance to the fixed point by the realised marginal violation divided by $1-\lambda(K)^2$, and Eq. 4.24 transfers the rate to the coupling, $\lVert\log P^{(\ell)}-\log P^\star\rVert_\infty\le d_{\mathcal H}(u^{(\ell)},u^\star)+d_{\mathcal H}(v^{(\ell)},v^\star)$. Because of Eq. 4.21 "these Hilbert metric rates on the scaling variable … give a **linear rate on the dual variables** $(f^{(\ell)},g^{(\ell)})=(\varepsilon\log u^{(\ell)},\varepsilon\log v^{(\ell)})$ for the variation norm".

The $\varepsilon$-dependence — the statement the corpus's practical floor on $\varepsilon$ rests on — is in **Remark 4.15**, verbatim:

> "The global linear rate (4.24) is often quite pessimistic, typically in $\mathcal X=\mathcal Y=\mathbb R^d$ for cases where there exists a Monge map when $\varepsilon=0$ … The global rate is in contrast rather sharp for more difficult situations where the cost matrix $C$ is close to being random, and in these cases, **the rate scales exponentially bad with $\varepsilon$, $1-\lambda(K)\sim e^{-1/\varepsilon}$**."

Remark 4.15 describes a **global** rate, calls it "often quite pessimistic", and places the exponential scaling in the regime "where the cost matrix $C$ is close to being random". Remark 4.14 adds that Figure 4.5's bottom row "highlights this linear rate on the constraint violation and shows how this rate degrades as $\varepsilon\to0$".

Remark 4.7 identifies floating-point underflow as a practical small-$\varepsilon$ constraint that may occur before the asymptotic slowdown dominates: "Sinkhorn's algorithm will often fail to terminate as soon as some of the elements of the kernel $K$ become too negligible to be stored in memory as positive numbers, and become instead null", causing division by zero. **Remark 4.23 (log-domain Sinkhorn)** gives the remedy and its cost: the log-domain iterations (4.43)-(4.44) "are stable for arbitrary $\varepsilon>0$, because the quantity $S(f,g)$ stays bounded during the iterations", but "it requires $nm$ computations of $\exp$ at each step" and soft-min evaluation "is typically substantially slower than matrix multiplications", with "no efficient way to parallelize the application of Sinkhorn maps for several marginals simultaneously".

## Two further results the corpus's contact-plan construction touches

**Proposition 4.1 (convergence with $\varepsilon$).** The unique solution $P_\varepsilon$ of the entropic problem converges as $\varepsilon\to0$ to the **maximum-entropy element among the optimal solutions** of the unregularised Kantorovich problem, so $L^\varepsilon_C(a,b)\to L_C(a,b)$; and as $\varepsilon\to\infty$, $P_\varepsilon\to a\otimes b$, the independent coupling. The large-$\varepsilon$ limit is the degeneracy an entropic contact plan must be kept away from.

**Remark 4.6 (overall complexity),** attributed to Altschuler et al. (2017): setting $\varepsilon=4\log(n)/\tau$, $O(\lVert C\rVert^3_\infty\log(n)\tau^{-3})$ Sinkhorn iterations plus a rounding step suffice for a $\tau$-approximate solution of the unregularised problem, i.e. $O(n^2\log(n)\tau^{-3})$ operations.

## Scope and qualifications

The convergence analysis here concerns the **balanced** problem with hard marginals $\mathcal U(a,b)$. The divergence-relaxed-marginal rate is covered by [[literature/chizat-scaling-unbalanced-ot_1607.05816]], while [[literature/sejourne-unbalanced-sinkhorn-divergences_1910.12958]] covers the debiased Sinkhorn divergence and its positivity, convexity, and metrisation properties. The scaling $1-\lambda(K)\sim e^{-1/\varepsilon}$ therefore belongs to the balanced analysis in Remark 4.15.

Theorem 4.1 is due to Birkhoff (1957) and Samelson et al. (1957), and Theorem 4.2 is due to Franklin and Lorenz (1989), as reported by Peyré and Cuturi. Remark 4.15 gives a scaling relation without numerical constants and under the near-random-cost qualifier, so it supports qualitative degradation as $\varepsilon\to0$ rather than iteration-count predictions at a specified $\varepsilon$.

This source is a computational monograph. Its statistical discussion of entropic OT sample complexity appears separately in §§8.4–8.5; the results summarized here concern algorithmic convergence and numerical stability. The cost matrix $C$ is fixed throughout. A geometric-plus-chemical cost with trainable components requires a separate analysis, and an untrained learned cost may resemble the near-random-cost regime in which the global bound is sharp.

## Recommended citations

Use **Remark 4.12** for the Hilbert projective metric. **Theorem 4.1** (Birkhoff; Samelson et al., as reported here) establishes strict contraction of a positive kernel with $\lambda(K)=(\sqrt{\eta(K)}-1)/(\sqrt{\eta(K)}+1)<1$, and **Theorem 4.2** (Franklin and Lorenz, as reported here) gives linear convergence of the Sinkhorn scalings in that metric. **Remark 4.15** states $1-\lambda(K)\sim e^{-1/\varepsilon}$ for the global rate in the near-random-cost regime and also calls that rate "often quite pessimistic". **Remarks 4.7 and 4.23** cover small-$\varepsilon$ underflow and log-domain stabilization, including the cost of $nm$ exponentials per step and the loss of batched parallelism. **Proposition 4.1** gives the entropic limits: the maximum-entropy optimal coupling as $\varepsilon\to0$, and the independent coupling $a\otimes b$ as $\varepsilon\to\infty$.
