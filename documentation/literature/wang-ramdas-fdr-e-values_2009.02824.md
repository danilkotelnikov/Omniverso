# False discovery rate control with e-values (Wang & Ramdas) — the e-BH procedure

## E-variable and validity definition

Verbatim, Section 1:

> "an e-variable E is a [0, ∞]-valued random variable satisfying E[E] ≤ 1. E-variables are often obtained from stopping an e-process (E_t)_{t≥0}, which is a nonnegative stochastic process adapted to a pre-specified filtration such that E[E_τ] ≤ 1 for any stopping time τ (an example would be a supermartingale with initial value 1)."

The definition has two structural consequences:

1. Validity of an e-variable requires a **first-moment bound**. A p-variable is instead defined by `P(P ≤ α) ≤ α` for every α, which constrains its full null distribution.
2. Stopping an e-process at an **arbitrary stopping time τ** yields a valid e-value. Fixed-$n$ p-values do not carry this stopping-time property.

The paper's own inventory of when to prefer e-values (Section 2) names six reasons; three are directly relevant to a design engine: **sequential inference** (item 3 — "e-values arise very naturally in sequential inference as stopped e-processes"), **accumulation of information and evidence** (item 4 — a moderate e-value "is useful and can be easily merged into the next experiment … by simply multiplying the two e-values (this is valid if E[E_2|E_1 = e_1] ≤ 1 under the null) or averaging them (always valid)"), and **robustness to dependence** (item 6 — "we can often construct an e-value quite easily in settings where the observations are dependent … because we are requiring less of an e-value (just bounded in expectation) than of a p-value (knowledge of its whole distribution)").

## The base e-BH procedure (Section 4.1)

Let $e'_1, \dots, e'_K$ be the (raw or boosted) e-values and $e'_{[k]}$ the $k$-th order statistic sorted from **largest to smallest**. Section 4.1, verbatim:

> "The base e-BH procedure is applying the BH procedure to $1/e'_1, \dots, 1/e'_K$."

The procedure rejects the hypotheses carrying the $k^*$ largest boosted e-values, where $k^*$ is the largest $k$ for which $k e'_{[k]} \ge K/\alpha$.

**Proposition 1** gives the threshold form, which is the more useful one for implementation:

> "For each $k$, the base e-BH procedure applied to $e'_1, \dots, e'_K$ and level $\alpha$ rejects $H_k$ if and only if $e'_k \ge t_\alpha$. Moreover, $t_\alpha R(t_\alpha) = K/\alpha$."

## Theorem 2: FDR control under arbitrary dependence

Section 5, verbatim:

> "**Theorem 2.** The e-BH procedure at level α has FDR at most K_0α/K. In particular, the base e-BH procedure applied to arbitrarily dependent raw e-values has FDR at most K_0α/K."

with $K_0$ the number of true nulls, so the bound is $\le \alpha$ unconditionally. The paper states the contrast explicitly in Section 1: "the base e-BH procedure controls FDR at level α **even under unknown arbitrary dependence** between the e-values," and immediately adds: "It is well known that such a statement is not true for general arbitrarily dependent p-values."

Theorem 2 imposes no dependence assumption and uses no dependence correction factor. The BY procedure for arbitrarily dependent p-values instead applies a level penalty proportional to $\log K$.

## Self-consistency — the route by which a *set* inherits the guarantee

An e-testing procedure $\mathcal{G}$ is **self-consistent at level $\alpha$** if, with $R_\mathcal{G}$ the number of rejections, every rejected $e_k$ satisfies $e_k \ge K/(\alpha R_\mathcal{G})$.

> "**Proposition 2.** Any self-consistent e-testing procedure at level α has FDR at most αK_0/K for arbitrary configurations of e-values."

Proposition 2 supports a panel-level certificate through the **self-consistency of the selected set**. A downstream optimizer may choose among self-consistent sets using diversity, cost, or coverage objectives while retaining the proposition's FDR bound. [[literature/nair-jin-yang-candes-diversifying-conformal-selections_2506.16229]] uses this construction.

The full proof of Theorem 2 is assembled from **Theorem 3** (arbitrary e-values) and **Theorem 4** (PRDS e-values, §6.3); §6.4 contains an optimality result (**Theorem 5**): for any increasing transform $\varphi$, if $\mathcal{G}(\varphi)$ controls FDR for arbitrary configurations of e-values, then $\mathcal{G}(\varphi) \subseteq \mathcal{G}(\alpha)$ — e-BH is the most powerful such procedure.

## Boosting (Section 4.2)

If the null distribution of $E_k$ is partly known, raw e-values may be multiplied by a factor $b_k \ge 1$ before entering the base procedure, with $b_k$ chosen so that inequalities (8)/(9) hold. **Proposition 3** gives a closed-form best $b_k$ under an extra assumption in the PRDS case. Boosting is optional; **Remark 2** notes the practical route is to "simply try a few choices of $b_k \ge 1$". PRDS is invariant under monotone transforms, so boosted e-values inherit PRDS.

## Scope and qualifications

The certified endpoint is the expected false-discovery proportion of the selected set. Individual rejected hypotheses receive no separate guarantee, and the realized FDP may exceed $\alpha$ on a particular run. The paper assumes valid e-values as inputs; construction for a specific null is a separate task. [[literature/waudby-smith-ramdas-betting-bounded-means_2010.09686]] covers bounded means, and [[literature/grunwald-de-heide-koolen-safe-testing_qkae011]] covers composite nulls.

§6 and Appendix A quantify the conservatism of e-BH. Under perfect model specification, the paper reports that a p-value procedure is typically more powerful and describes e-values as "typically more robust than p-values to misspecification (but less powerful under perfect specification)". This is a robustness–power trade-off rather than a power guarantee under arbitrary dependence.

The e-BH procedure is applied once to a vector of e-values. Anytime validity enters when those inputs are stopped e-processes, with the martingale requirement documented in [[literature/ramdas-ruf-larsson-koolen-admissible-anytime-valid_2009.03167]]. The resulting FDR guarantee is distinct from calibration or coverage of per-candidate prediction intervals.

## Recommended citations

Use **Theorem 2** for FDR control at level $\alpha$ under arbitrary unknown dependence, through the base e-BH procedure in §4.1. **Proposition 1** gives the equivalent threshold form. **Proposition 2** establishes FDR control for any self-consistent selected set and therefore permits a set-level objective to be optimized within the certified region.
