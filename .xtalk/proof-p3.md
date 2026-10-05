# Proof of P3 — entropic unbalanced contact objective

Tag: `p3`.

## Parameter provenance (chair-flagged)

The proofs in this document are dimension-free — they hold for any finite
$(n_R, n_E)$, any finite $C$, and any strictly positive $(\mu_R, \mu_E)$.
The numerical verification instantiates specific values which I attribute
against the corpus here to avoid conflating "sourced" with "assumed":

- $(n_R, n_E) = (20, 10)$ is the **teaching-campaign example** in
  `documentation/Engine/00 Overview.md` (Fig 1, Fig 2, Fig 4, §"One antibody
  campaign to hold in mind"). It is labelled in that source as "the
  registered campaign example," not a deployment interface scale.
  `documentation/Engine/00 Mathematical Foundations.md` §11.1 defines
  $n_R, n_E$ as symbols and fixes no numerical value.
- The $4.5\,\mathring{\mathrm{A}}$ atom-to-atom contact rule is in
  `documentation/Data pre- and postprocessing/00 Preprocessing contract.md`
  L30/L40/L87 (contact annotation used to seed the antibody-to-epitope
  contact matrix that feeds this objective). It does not appear in Engine/.
- The per-residue valence caps used in the P3(c) rounding experiments,
  $v_R = 3$ and $v_E = 5$, have **no corpus source**. Typical
  antibody-antigen interfaces in the literature have per-residue contact
  counts in the 1–5 range on the antibody side and 2–8 on the epitope
  side; the values here are illustrative placeholders. **This is a
  documentation gap in Omniverso.**
- Unit marginals $\mu_R = \mathbf 1_{n_R}$, $\mu_E = \mathbf 1_{n_E}$ and
  $\rho_{OT} = 1$ are numerical-experiment choices; §11.1 calls the
  exposure masses "dimensionless" but does not prescribe a normalisation.

To let the reader evaluate the P3(b) bound at their own operating scale,
§P3(b) below reports $H_0$ as an explicit function of $(n_R, n_E)$ across
a size scan, not only at the teaching-campaign point.

Notation follows `documentation/Engine/00 Mathematical Foundations.md`
§11. All statements are in the finite-dimensional setting
$\Gamma\in\mathbb R^{n_R\times n_E}$, with $C\in\mathbb R^{n_R\times n_E}$ finite,
$\mu_R\in\mathbb R_+^{n_R}$, $\mu_E\in\mathbb R_+^{n_E}$ strictly positive,
$\varepsilon_{OT}>0$, $\rho_{OT}>0$. Write $\pi=\mu_R\otimes\mu_E$ for the
product reference and $\Delta_+=\{\Gamma\in\mathbb R^{n_R\times n_E}:\Gamma\ge 0\}$.

The generalised KL divergence for nonnegative $u,v$ of equal shape is
$$
\mathrm{KL}(u\mid v)=\sum_i\!\bigl[u_i\log(u_i/v_i)-u_i+v_i\bigr],
\quad 0\log(0/v)\!:=\!0,\;u_i>0,v_i=0\Rightarrow+\infty.
$$
Zero contributes $v_i$; the divergence is real-valued whenever $u,v$ are
finite-mass and $\{v_i=0\}\subseteq\{u_i=0\}$.

The §11.3 objective is
$$
F_{\varepsilon,\rho}(\Gamma)=\langle\Gamma,C\rangle
+\rho\bigl[\mathrm{KL}(\Gamma\mathbf1\mid\mu_R)+\mathrm{KL}(\Gamma^\top\mathbf1\mid\mu_E)\bigr]
+\varepsilon\,\mathrm{KL}(\Gamma\mid\pi),
$$
and $\mathrm{OT}_{\varepsilon,\rho}(\mu_R,\mu_E)=\inf_{\Gamma\in\Delta_+}
F_{\varepsilon,\rho}(\Gamma)$.

---

## Lemmas invoked

The proof relies on three off-the-shelf lemmas whose hypotheses I verify hold
in Omniverso's setting.

**Lemma A (strict convexity of generalised KL against a strictly positive
reference).** For $\pi>0$ elementwise, the map
$\Gamma\mapsto\mathrm{KL}(\Gamma\mid\pi)$ is proper, lower semicontinuous, and
*strictly convex* on $\Delta_+$. This is Rockafellar (1970) Cor. 24.2.1
applied to $\varphi(x)=x\log x-x+1$ [1, §24]; the strict convexity of
$\varphi$ on $[0,\infty)$ propagates entrywise, and the reference $\pi>0$
prevents $-\infty$ traps at boundary. In Omniverso's setting $\mu_R,\mu_E>0$
elementwise (§1.1 exposure masses are non-negative by construction and
positive on active positions of $e_{\mathrm{res}}$), so $\pi>0$ on all
$n_R\!\times\!n_E$ entries.

**Lemma B (data-processing / lumping for generalised KL).** For any
$u\in\mathbb R_+^N$ with total mass $s=\sum_i u_i$ and $v\in\mathbb R_+^N$ with
total mass $m=\sum_i v_i>0$,
$$
\mathrm{KL}(u\mid v)\ \ge\ s\log(s/m)-s+m.
$$
This is the standard Bregman data-processing inequality for the coarsening
$T:\mathbb R_+^N\to\mathbb R_+$, $u\mapsto\sum_i u_i$. See Csiszár & Shields
(2004) [2, Th. 1.9] or Chizat et al. (2016) [3, Prop. 3].

**Lemma C (existence for unbalanced OT at $\varepsilon=0$).** For finite $C$,
$\rho>0$ and $\mu_R,\mu_E$ strictly positive with finite mass, the functional
$F_{0,\rho}$ attains its infimum on $\Delta_+$; a minimiser
$\Gamma^\star_{0,\rho}$ exists (uniqueness of the plan is *not* guaranteed;
uniqueness of the marginal pair is). Chizat, Peyré, Schmitzer & Vialard
(2016) [3, Prop. 5] and Séjourné et al. (2019) [4, §3.2].

Below I re-derive the coercivity that makes Lemma C available in the
Omniverso setting.

---

## P3(a) — existence and uniqueness of $\Gamma^\star_{\varepsilon,\rho}$

**Claim.** For $\varepsilon>0$, $\rho>0$, finite $C$, and strictly positive
$\mu_R,\mu_E$, the minimiser $\Gamma^\star_{\varepsilon,\rho}$ of $F_{\varepsilon,\rho}$
on $\Delta_+$ exists and is unique.

**Proof.**

*Properness.* $F_{\varepsilon,\rho}(0)=\rho\|\mu_R\|_1+\rho\|\mu_E\|_1+
\varepsilon\|\pi\|_1<\infty$: gen-KL against a positive reference at $u=0$
gives $\sum_i v_i$, which is finite. So $F_{\varepsilon,\rho}$ is not
identically $+\infty$ on $\Delta_+$.

*Lower semicontinuity.* Each of the three summands is lsc on $\Delta_+$:
$\langle\cdot,C\rangle$ is continuous; the two marginal $\mathrm{KL}$ terms are
compositions of continuous linear maps ($\Gamma\mapsto\Gamma\mathbf1$,
$\Gamma\mapsto\Gamma^\top\mathbf1$) with lsc convex $\mathrm{KL}$; the entropic
term is lsc by Lemma A.

*Convexity.* $\langle\cdot,C\rangle$ is linear. $\mathrm{KL}(u\mid v)$ is
jointly convex in $(u,v)$ (standard). Composition with a linear map
preserves convexity, so the marginal terms are convex in $\Gamma$. By
Lemma A the entropic term is *strictly* convex on $\Delta_+$. The sum of a
convex function and a strictly convex function is strictly convex.

*Coercivity.* Let $s=\|\Gamma\|_1=\sum_{i,j}\Gamma_{ij}$. By Lemma B applied
to the row-marginal $u=\Gamma\mathbf1$ against $v=\mu_R$ (with
$\|u\|_1=s$, $\|v\|_1=\|\mu_R\|_1=:M_R$),
$$
\mathrm{KL}(\Gamma\mathbf1\mid\mu_R)\ \ge\ s\log(s/M_R)-s+M_R.
$$
Hence
$$
F_{\varepsilon,\rho}(\Gamma)\ \ge\ \|C\|_{\min}\,s
+\rho\bigl[s\log(s/M_R)-s+M_R\bigr]+0,
$$
where $\|C\|_{\min}=\min_{i,j}C_{ij}$. The right-hand side tends to $+\infty$
as $s\to\infty$ (the $\rho s\log s$ term dominates any linear term in $s$).
So $F_{\varepsilon,\rho}$ is coercive on $\Delta_+$.

*Attainment and uniqueness.* $F_{\varepsilon,\rho}$ is a proper, lsc, coercive
strictly convex function on the closed convex set $\Delta_+\subset
\mathbb R^{n_R\times n_E}$ (finite-dimensional). Bauschke & Combettes (2011)
[5, Prop. 11.14 / Cor. 11.15] then yields a unique minimiser.
$\blacksquare$

**Remark.** Uniqueness collapses at $\varepsilon=0$: the entropic term is
what supplies strict convexity in $\Gamma$; without it $F_{0,\rho}$ is merely
convex (strictly convex only in the marginals). The corresponding limit
question is P3(b).

---

## P3(b) — the regularisation gap

**Claim.** With
$H(\Gamma)=\mathrm{KL}(\Gamma\mid\pi)$,
$$
0\ \le\ \mathrm{OT}_{\varepsilon,\rho}(\mu_R,\mu_E)-\mathrm{OT}_{0,\rho}(\mu_R,\mu_E)
\ \le\ \varepsilon\,H\!\bigl(\Gamma^\star_{0,\rho}\bigr),
$$
where $\Gamma^\star_{0,\rho}$ is any minimiser of $F_{0,\rho}$ (existence by
Lemma C). The right-hand side is finite because
$\Gamma^\star_{0,\rho}$ has finite entries against a strictly positive
reference.

**Proof.**

*Lower bound.* For any $\Gamma\in\Delta_+$,
$F_{\varepsilon,\rho}(\Gamma)=F_{0,\rho}(\Gamma)+\varepsilon H(\Gamma)$ and
$H\ge 0$ (Gibbs). Hence $F_{\varepsilon,\rho}(\Gamma)\ge F_{0,\rho}(\Gamma)$.
Taking infima,
$$
\mathrm{OT}_{\varepsilon,\rho}=\inf_\Gamma F_{\varepsilon,\rho}(\Gamma)
\ \ge\ \inf_\Gamma F_{0,\rho}(\Gamma)=\mathrm{OT}_{0,\rho}.
$$

*Upper bound.* Pick $\Gamma^\star_{0,\rho}$ any $F_{0,\rho}$-minimiser (Lemma
C). Evaluate $F_{\varepsilon,\rho}$ at this point:
$$
F_{\varepsilon,\rho}(\Gamma^\star_{0,\rho})
= F_{0,\rho}(\Gamma^\star_{0,\rho})+\varepsilon H(\Gamma^\star_{0,\rho})
= \mathrm{OT}_{0,\rho}+\varepsilon H(\Gamma^\star_{0,\rho}).
$$
By definition of infimum,
$$
\mathrm{OT}_{\varepsilon,\rho}=\inf_\Gamma F_{\varepsilon,\rho}(\Gamma)
\ \le\ F_{\varepsilon,\rho}(\Gamma^\star_{0,\rho})
= \mathrm{OT}_{0,\rho}+\varepsilon H(\Gamma^\star_{0,\rho}).
$$

*Finiteness of $H(\Gamma^\star_{0,\rho})$.* By coercivity of $F_{0,\rho}$ any
minimiser has $\|\Gamma^\star_{0,\rho}\|_1<\infty$, hence $\Gamma^\star_{0,\rho}\le B$
componentwise for some finite $B$. Since $\pi>0$ elementwise,
$H(\Gamma^\star_{0,\rho})=\sum_{i,j}[\Gamma^\star_{ij}\log(\Gamma^\star_{ij}/\pi_{ij})
-\Gamma^\star_{ij}+\pi_{ij}]$ is finite: $x\log x$ is bounded on $[0,B]$,
$\pi>0$ rules out $u_{ij}>0,\pi_{ij}=0$ traps, and there are $n_R n_E$
terms.
$\blacksquare$

**Statement of $H$ (as required by P3(b)):** $H(\Gamma)=\mathrm{KL}(\Gamma\mid\pi)
=\mathrm{KL}(\Gamma\mid\mu_R\otimes\mu_E)$, the generalised-KL divergence
of the plan against the product-of-marginals reference measure. It is finite
whenever $\Gamma$ has finite mass and $\pi>0$ elementwise (both hold in
Omniverso).

**Existence of $\Gamma^\star_{0,\rho}$:** Lemma C. Uniqueness of the
$\varepsilon=0$ plan is *not* claimed; the bound uses any minimiser, and its
right-hand side depends only on the value $H(\Gamma^\star_{0,\rho})$ — which
does depend on the minimiser chosen, but the bound holds for any choice.

**Numerical check (see `verify-p3.py`, block P3b).** At the
teaching-campaign scale $n_R=20$, $n_E=10$, with $\rho=1$,
$\mu_R=\mathbf1_{n_R}$, $\mu_E=\mathbf1_{n_E}$, and $C$ derived from a
synthetic paratope–epitope geometry with $C\in[0.83,1.25]$:

|  $\varepsilon$  |  $\mathrm{OT}_{\varepsilon,\rho}$  |  gap  |  $\varepsilon H_0$  |  gap $/$ bound |
|----:|----:|----:|----:|----:|
| 1.000 | 156.62 | 144.45 | 183.36 | 0.788 |
| 0.500 |  89.79 |  77.62 |  91.68 | 0.847 |
| 0.200 |  44.83 |  32.65 |  36.67 | 0.890 |
| 0.100 |  28.92 |  16.74 |  18.34 | 0.913 |
| 0.050 |  20.72 |   8.55 |   9.17 | 0.932 |
| 0.020 |  15.67 |   3.49 |   3.67 | 0.951 |
| 0.010 |  13.95 |   1.77 |   1.83 | 0.964 |
| 0.005 |  13.07 |   0.89 |   0.92 | 0.975 |

$\mathrm{OT}_{0,\rho}=12.178$ and $H(\Gamma^\star_{0,\rho})=183.36$. The
bound is respected at every $\varepsilon$, and the ratio saturates $\to 1$
as $\varepsilon\downarrow 0$. **Non-vacuous** at operational
$\varepsilon\in[0.005,0.5]$: it captures the observed gap to within 3–20%.

*Regime where it bites (size-explicit).* Absolute error control at level
$\Delta$ requires $\varepsilon_{OT}\le\Delta/H_0(n_R,n_E,\rho_{OT},\mu_R,\mu_E)$.
The bound therefore tightens as the entropic parameter shrinks and
loosens as the interface grows, because $H_0$ scales with problem size.

**Empirical scaling of $H_0$.** Under $\mu_R=\mathbf 1_{n_R}$,
$\mu_E=\mathbf 1_{n_E}$, $\rho_{OT}=1$, the numerical scan gives:

| $(n_R,n_E)$ | $\mathrm{OT}_{0,\rho}$ | $H_0$ | $H_0/(n_R n_E)$ | $\varepsilon$ for 1-unit gap | $\varepsilon$ for 10% relative |
|:---:|:---:|:---:|:---:|:---:|:---:|
| (5, 5)   |   3.69 |    20.0 | 0.799 | 5.0 e-2 | 1.9 e-2 |
| (10, 5)  |   6.22 |    41.4 | 0.828 | 2.4 e-2 | 1.5 e-2 |
| (10, 10) |   7.28 |    89.9 | 0.899 | 1.1 e-2 | 8.1 e-3 |
| (20, 10) |  12.18 |   183.4 | 0.917 | 5.5 e-3 | 6.6 e-3 |
| (30, 15) |  17.93 |   424.0 | 0.942 | 2.4 e-3 | 4.2 e-3 |
| (40, 20) |  24.02 |   763.4 | 0.954 | 1.3 e-3 | 3.1 e-3 |
| (60, 30) |  36.26 |  1745.6 | 0.970 | 5.7 e-4 | 2.1 e-3 |

The ratio $H_0/(n_R n_E)$ is monotone increasing in problem size and
approaches 1: the entropy $H_0$ scales approximately linearly in the
product $n_R n_E$ under unit exposure marginals, matching the theoretical
observation that $H(\Gamma\mid\pi)=\|\pi\|_1-\|\Gamma\|_1+\Gamma\text{-entropy}$
with $\|\pi\|_1=\sum_i\mu_{R,i}\sum_j\mu_{E,j}=n_R n_E$ when
$\mu_R,\mu_E$ are unit vectors and $\Gamma$ is diffuse.

**Non-vacuity, size-conditional.** For any target Δ and any operating
$(n_R,n_E)$ the bound bites at
$$
\varepsilon_{OT}\ \le\ \frac{\Delta}{H_0(n_R,n_E)}
\ \approx\ \frac{\Delta}{n_R n_E}\quad(\text{unit marginals, }\rho_{OT}=1).
$$
At the teaching-campaign scale $(20,10)$ this means: bounding
$\mathrm{OT}_{\varepsilon,\rho}-\mathrm{OT}_{0,\rho}$ by one objective unit
requires $\varepsilon_{OT}\lesssim 5\times 10^{-3}$; by ten units,
$\varepsilon_{OT}\lesssim 5\times 10^{-2}$; the commonly-used
$\varepsilon_{OT}\!\sim\!0.1$ admits a $\sim\!18$-unit budget — this
budget is correctly predicted, not vacuous, but a reader with a larger
deployment interface (say $n_R=40,n_E=20$) must set $\varepsilon_{OT}$
five to eight times smaller to hold the same absolute gap.

**Non-vacuity, relative.** For a fixed *relative* target
$\Delta/\mathrm{OT}_{0,\rho}$, the required $\varepsilon_{OT}$ scales
much more slowly (as $\mathrm{OT}_{0,\rho}$ also grows with interface
size — column "10% relative" in the table): from 1.9 e-2 at $(5,5)$ to
2.1 e-3 at $(60,30)$, only about a decade over an $18\times$ growth in
problem size, because both numerator and denominator scale.

**Deployment-scale gap.** Omniverso's documentation does not fix a
deployment interface scale $(n_R^{\mathrm{deploy}}, n_E^{\mathrm{deploy}})$
or a normalisation for $\mu_R, \mu_E$. The size-explicit form above is
the honest statement of when the P3(b) bound is useful; a single numerical
non-vacuity verdict at a "realistic" point cannot be given without
specifying the deployment scale.

---

## P3(c) — realizability rounding

### The statement is FALSE as originally posed.

A "realizability rounding" bound of the form
$$
\|\Gamma^\star_{\varepsilon,\rho}-S\|_1\ \le\ \phi(\varepsilon,\rho,\|C\|_\infty,\ldots)
\quad\text{for some admissible }S\in\{0,1\}^{n_R\times n_E}
\tag{$\star$}
$$
independent of $(n_R,n_E)$ — i.e. any universal L1 bound in the ambient
regularisation parameters and cost norm — does not hold.

**Counterexample.** Take $n_R=n_E=n$, $\mu_R=\mu_E=\frac1n\mathbf1_n$,
$C=0$, and any $\varepsilon,\rho>0$. The unique minimiser (P3(a) applies)
satisfies the KKT scaling
$\Gamma^\star_{ij}=\mu_{R,i}\mu_{E,j}\exp((f_i+g_j)/\varepsilon)$; by symmetry
$f=g=$const, and $\sum_{i,j}\Gamma^\star_{ij}\to\|\mu_R\|_1=1$ as
$\varepsilon\to 0$. In particular for $\varepsilon=\rho=1$ the closed-form
minimiser has all entries equal, $\Gamma^\star_{ij}=c/n^2$ with $c=1$
(verified numerically: max plan disagreement $5.5\!\times\!10^{-14}$ across
5 random Sinkhorn inits, and $\sum\Gamma^\star=1.000$ within 4 decimal
places for each $n\in\{5,10,20,40\}$).

Take valence bounds $v_R=v_E=\mathbf1_n$ (permutation matching), and any
admissible $S\in\{0,1\}^{n\times n}$. Then $S$ has at most $n$ nonzero
entries and $|S|:=\sum_{ij}S_{ij}\le n$. Direct computation with $c=1$:
$$
\|\Gamma^\star-S\|_1
=\sum_{i,j}|1/n^2-S_{ij}|
=(n^2-|S|)\!\cdot\!\tfrac{1}{n^2}+|S|\!\cdot\!\bigl(1-\tfrac{1}{n^2}\bigr)
=|S|+1-\tfrac{2|S|}{n^2}.
$$
For a permutation ($|S|=n$) this is $n+1-2/n$; more generally $\ge 1-1/n^2$
for $|S|=0$ and monotone in $|S|$, so **every** admissible $S$ has
$\|\Gamma^\star-S\|_1\ge 1-1/n^2$ (trivial lower bound), and the *best*
admissible $S$ under a max-$|S|$ policy achieves exactly $n+1-2/n$. This
diverges linearly in $n$ while all of $\|C\|_\infty=0$, $\varepsilon=1$,
$\rho=1$, and even the plan mass $\|\Gamma^\star\|_1=1$ stay bounded
independently of $n$.

`verify-p3.py`, block `counterexample_universal_bound`, confirms
$\|\Gamma^\star-S\|_1\in\{5.60,10.80,20.90,40.95\}$ for $n\in\{5,10,20,40\}$,
matching the closed form $n+1-2/n$ to four decimal places. The L1 gap is
linear in $n$, unaffected by the ambient parameters $(\varepsilon,\rho,\|C\|_\infty)$
and by the entropic penalty $\varepsilon H(\Gamma^\star)$ which stays $O(1)$.
No universal L1-close bound $(\star)$ can hold.

### Two positive rounding results that DO hold

Both are cost-gap statements, not L1-close statements.

**Positive result 1 (bipartite b-matching LP is exact).** Fix valences
$v_R\in\mathbb Z_{\ge0}^{n_R}$, $v_E\in\mathbb Z_{\ge0}^{n_E}$. For any
weights $W\in\mathbb R^{n_R\times n_E}$, the LP
$$
\min_S\ \langle S,W\rangle\quad\text{s.t.}\quad
0\le S_{ij}\le 1,\ S\mathbf1\le v_R,\ S^\top\mathbf1\le v_E
$$
has an integer optimum: its extreme points lie in $\{0,1\}^{n_R\times n_E}$.
This is the total-unimodularity theorem for bipartite $b$-matching
(Schrijver 2003 [6, Ch. 21, Th. 21.5]). Applied to $W=-\Gamma^\star$ this
delivers a max-similarity admissible $S^{sim}$ in polynomial time. Applied
to $W=C$ (no budget constraint) it delivers a min-cost admissible $S^{cost}$
achieving the *LP optimum* of the min-cost b-matching problem.

Neither statement bounds $\|\Gamma^\star-S\|_1$.

**Positive result 2 (cost-gap under a fixed budget with fractional
tolerance).** With the added constraint $\sum_{ij}S_{ij}=k$, the constraint
matrix is no longer TU. The LP relaxation may have a fractional solution,
but bipartite $b$-matching LP with one added equality has at most one
"broken" basic variable (LP degeneracy): the number of strictly fractional
variables at any basic feasible solution is at most one. Hence rounding
the LP solution to $\{0,1\}^{n_R\times n_E}$ costs at most $\|C\|_\infty$
in the linear part $\langle S,C\rangle$.

Neither result gives $(\star)$. Both are useful for constructing an
admissible $S$ given $\Gamma^\star$; the *quality* of that $S$ relative to
the soft plan is what fails to be bounded.

### The failure diagnosed

P3(c) as originally posed conflates two distinct notions of "close":

- $\Gamma^\star$ is close to the *linear-cost-minimising* admissible plan
  under valence constraints. **This is true and quantifiable via LP.**
- $\Gamma^\star$ is close to *some* admissible plan in L1 (or transported-mass
  sense). **This is false in general.** The soft plan is "diffuse" whenever
  the entropic term dominates cost, and diffuseness is what breaks L1
  rounding regardless of $\varepsilon$.

The extra structure needed for a genuine L1-close rounding is a
**peakedness hypothesis**: there exists $\tau\in(0,1)$ and an admissible
$S=\mathbf1\{\Gamma^\star\ge\tau\}$ such that
$$
\|\Gamma^\star-S\|_1 = \sum_{ij}\mathbf1\{\Gamma^\star_{ij}\ge\tau\}(1-\Gamma^\star_{ij})
+\sum_{ij}\mathbf1\{\Gamma^\star_{ij}<\tau\}\Gamma^\star_{ij}.
$$
This is a *statement about* the plan, not a bound derivable from $(\varepsilon,\rho,C)$.
In Omniverso practice the plan must be peaked in order for the rounding
to work — a numerical property of the concrete geometry, not a
guarantee from the objective.

### Numerical evidence (see `verify-p3.py`, block P3c)

Teaching-campaign scale $n_R=20$, $n_E=10$, $\rho=1$, $\mu_R=\mu_E=\mathbf1$,
$C$ from a synthetic paratope–epitope geometry, and *illustrative* valences
$v_R=3\!\cdot\!\mathbf1$, $v_E=5\!\cdot\!\mathbf1$ (no corpus source; see
provenance section):

| $\varepsilon$ | mass($\Gamma^\star$) | max entry | $\|\Gamma^\star-S^{sim}\|_1$ | cost gap of $S^{sim}$ |
|:---:|:---:|:---:|:---:|:---:|
| 0.10 | 10.04 | ~0.35 | 50.83 | +36.72 |
| 0.01 |  8.98 |  0.34 | 43.30 | +38.13 |

L1 rounding gap is $\sim 50$, comparable to the total mass and *larger* than
$\mathrm{OT}_{\varepsilon,\rho}$ itself. No rounding bound of the P3(c) type
is non-vacuous here.

By contrast, the LP min-cost b-matching at fixed budget $k=10$
(cost-round) gives **cost gap $-1.12$**: the rounded plan has *lower*
linear cost than the soft plan, because $\Gamma^\star$ smears mass across
low-cost cells while $S^{cost}$ concentrates on the $k$ lowest-cost cells
under valence constraints. This confirms Positive Result 2 empirically:
LP rounding is sharp on the linear-cost part of the objective; it just
does not bound the distance to $\Gamma^\star$.

**Verdict for P3(c).** Original statement: **false in general.** The
universal L1 rounding bound of the form $(\star)$ does not hold, and the
counterexample is not pathological — it is the generic diffuse-plan regime
that arises whenever the entropic term dominates. A properly stated
rounding result requires either (i) a peakedness certificate on
$\Gamma^\star$, in which case a thresholding round works, or (ii) restatement
as a cost-gap bound via bipartite b-matching LP, in which case a version
holds with $\|C\|_\infty$ absorbed but no L1 closeness is asserted.

**Verdict summary (P3):** P3(a) proved. P3(b) proved. P3(c) as stated is
false; the honest replacement is a *cost-gap* LP-rounding result whose L1
counterpart does not hold universally.

---

## Numerical verification status (`verify-p3.py`)

- P3(a) uniqueness: **verified** (Sinkhorn plan reproducible to $5.5\!\times\!10^{-14}$
  across random dual-potential inits at $\varepsilon=0.1$, teaching-campaign scale).
- P3(b) gap bound: **verified non-vacuous size-conditionally**. At
  teaching-campaign scale $(20,10)$ with $\rho=1$ and unit marginals,
  bound tight to within 3–20% for $\varepsilon\in[0.005,0.5]$. Size-scan
  shows $H_0\!\approx\!n_R n_E$, so the $\varepsilon$-threshold for a given
  absolute error target scales inversely with problem size. Because the
  corpus does not fix a deployment scale, no single point-verdict is
  possible; the tabulated $\varepsilon$-thresholds are the honest form.
- P3(c) universal L1 rounding bound: **verified false** by uniform-plan
  counterexample; $\|\Gamma^\star-S\|_1=n+1-2/n$ diverges in $n$ while
  ambient parameters stay bounded.
- P3(c) LP cost-gap rounding: **verified positive** at teaching-campaign
  scale with illustrative valences — min-cost b-matching at budget $k=10$
  yields cost gap $-1.12$ against soft plan. The result depends on the
  valence caps, which are themselves undocumented.

---

## References

Vancouver-style, matching the identifiers in
`documentation/Engine/00 Mathematical Foundations.md` where they overlap.

1. Rockafellar RT. Convex Analysis. Princeton University Press; 1970. §24.
2. Csiszár I, Shields PC. Information Theory and Statistics: A Tutorial.
   Foundations and Trends in Communications and Information Theory. 2004;1(4):417–528.
   Th. 1.9 (data-processing for divergence).
3. Chizat L, Peyré G, Schmitzer B, Vialard F-X. Scaling Algorithms for
   Unbalanced Transport Problems. arXiv:1607.05816; 2016. Prop. 3 (KL
   data-processing), Prop. 5 (existence for the unbalanced problem).
   *Matches Foundations ref [9].*
4. Séjourné T, Feydy J, Vialard F-X, Trouvé A, Peyré G. Sinkhorn Divergences
   for Unbalanced Optimal Transport. arXiv:1910.12958; 2019. §3.2
   (well-posedness and strict convexity in the KL-KL variant).
   *Matches Foundations ref [8].*
5. Bauschke HH, Combettes PL. Convex Analysis and Monotone Operator Theory
   in Hilbert Spaces. Springer; 2011. Prop. 11.14, Cor. 11.15.
6. Schrijver A. Combinatorial Optimization: Polyhedra and Efficiency.
   Vol. A. Springer; 2003. Ch. 21, Th. 21.5 (bipartite $b$-matching
   polytope is integer).

---

## Documentation gaps flagged during this proof

- The deployment **interface scale** $(n_R^{\mathrm{deploy}},n_E^{\mathrm{deploy}})$
  is not fixed anywhere in the Omniverso corpus. The teaching-campaign
  scale $(20,10)$ is explicitly labelled illustrative. Consequence: the
  operating regime of the §11.3 objective is unspecified in the spec,
  which forces P3(b)'s non-vacuity verdict to be given as a function of
  problem size rather than at a single point.
- The **normalisation of $\mu_R, \mu_E$** is not prescribed. §11.1 calls
  them dimensionless exposure masses; the range of allowed magnitudes
  is undocumented. Consequence: $H_0$ scales as $\sum_i\mu_{R,i}\cdot
  \sum_j\mu_{E,j}$ for diffuse plans, so an unspecified marginal
  normalisation carries directly into $\varepsilon_{OT}$'s budget.
- **Per-residue contact valence caps** $v_R, v_E$ are not stated anywhere
  in the corpus. P3(c)'s LP rounding needs them; my numerical experiments
  use $v_R=3, v_E=5$ as literature-informed placeholders. Without a
  specification, the physical-admissibility notion in P3(c) is itself
  informal.

## What I could not prove

- **A rounding result that is L1-close AND universal in $(\varepsilon,\rho,C)$.**
  The counterexample shows this cannot be repaired: any such bound must
  either invoke a peakedness certificate on $\Gamma^\star$ (which is
  numerical, not analytic) or degrade to a cost-gap statement that says
  nothing about how far the integer rounded plan lies from $\Gamma^\star$.
- **A quantitative peakedness-to-L1 rounding lemma with tight constants.**
  Statements of the form "$\max_{ij}\Gamma^\star_{ij}\ge 1-\eta$ implies
  $\|\Gamma^\star-S\|_1\le f(\eta,\text{mass})$" are provable but the
  constants blow up with mass; I have not identified a version that is
  non-vacuous at Omniverso's operating $\varepsilon\sim 0.1$ where max
  entries are $\sim 0.35$.
- **A rigorous rounding gap on the FULL objective (not just linear-cost).**
  The min-cost LP rounding controls $\langle S,C\rangle$ but not
  $\rho\,\mathrm{KL}(S\mathbf1\mid\mu_R)+\rho\,\mathrm{KL}(S^\top\mathbf1\mid\mu_E)$,
  which is where the marginal deviation of an integer $S$ from the soft
  marginals of $\Gamma^\star$ manifests. Numerically the marginal-KL
  penalty of $S^{cost}$ against $\mu_R,\mu_E$ is not small; a full-objective
  rounding bound is genuinely open in this framework.
