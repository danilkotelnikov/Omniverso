# P1 — Interface-JEPA non-collapse and predictive sufficiency

**Tag:** p1

**Verdict.** P1(a) as originally stated in `prop_statements.md` is FALSE (chair
confirmed; Sol's counterexample verified in `verify-p1.py::sol_p1a_counterexample`).
P1(a) is TRUE with corrected constants (§2). P1(b) as originally stated conflated
two independent claims. Its *inequality* is TRUE for bounded (or conditional
sub-Gaussian) losses (§4). Its *bridge* — "the JEPA prediction term
upper-bounds $I(X;Y\mid h)$" — is FALSE and severed (§5, Sol's counterexample).

**Proved bound (P1(a)*).** Under the hypotheses in §1,

$$
\boxed{\;\;\lambda_{\min}(\hat\Sigma)\ \ge\ (\tau-d\eta)_+^{\,2}\ -\ \delta\ -\ \sqrt{d\,\kappa}\;\;}
\tag{P1(a)*}
$$

**Proved bound (P1(b)*).** For any bounded loss $\ell:\mathcal Y\times\mathcal Y\to[0,M]$,

$$
\boxed{\;\;\inf_{g\ \text{measurable in }h}\!\mathbb E[\ell(g(h),Y)]\ -\ \inf_{f\ \text{measurable in }X}\!\mathbb E[\ell(f(X),Y)]\ \le\ M\sqrt{2\,I(X;Y\mid h)}\;\;}
\tag{P1(b)*}
$$

(Alternative loss class: if $y\mapsto\ell(y,Y)$ is $\sigma^{2}$-sub-Gaussian under
$P(Y\mid x)$ for every $x$, the constant becomes $2\sigma\sqrt{2\,I(X;Y\mid h)}$;
see §4.3.)

**Both bounds are numerically verified** in `verify-p1.py`. The variance factor
$(\tau-d\eta)_+^{\,2}$ is *tight* (adversary attains it, §2.4). The chair's
original $\sqrt{d\eta}$ constant fails at $d=2,\tau=3,\eta=2.99$ with fully
collapsed $h_b=0$: it predicts $\lambda_{\min}\ge 0.3075$ while the true
$\lambda_{\min}=0$.

**Gate finding (§6).** F-J3 as registered tests **median** per-dimension
variance and a rank proxy. P1(a)* constrains **minimum** diagonal variance and
requires a covariance-loss ceiling. Passing F-J3 does *not* imply
non-collapse in the sense of P1(a)*; a corrected F-J3 must add a min-diagonal
floor and a direct $\mathcal L_{\mathrm{cov}}$ ceiling.

---

## 1. Setting and hypotheses

Notation from `04 Interface-JEPA Predictive Layer.md` §2 and `prop_statements.md`.
Context encoder $E_\theta$, EMA target encoder $E_{\bar\theta}^{\mathrm{tgt}}$,
predictor $P_\omega$; latent width $d\ge 2$; batch size $B$. For a batch
$\{h^{(b)}\}_{b=1}^{B}\subset\mathbb R^{d}$ with sample mean $\bar h$, define
the (unbiased) sample covariance

$$
\hat\Sigma\ =\ \frac{1}{B-1}\sum_{b=1}^{B}(h^{(b)}-\bar h)(h^{(b)}-\bar h)^{\top},
\qquad
s_i:=\sqrt{[\hat\Sigma]_{ii}+\delta}\ \ (\delta>0).
$$

Losses:

$$
\mathcal L_{\mathrm{var}}=\frac1d\sum_{i=1}^{d}\max(0,\ \tau-s_i),
\qquad
\mathcal L_{\mathrm{cov}}=\frac1d\sum_{i\ne j}[\hat\Sigma]_{ij}^{2}.
$$

**Hypotheses.**

* (H0)  $\tau>0$, $\delta>0$, $\eta\ge 0$, $\kappa\ge 0$.
* (H1)  $\mathcal L_{\mathrm{var}}(\theta)\le\eta$ (linear hinge, verbatim).
* (H2)  $\mathcal L_{\mathrm{cov}}(\theta)\le\kappa$.
* (H3, new — chair-required)  $B\ge d+1$.

**Necessity of (H3).** $\hat\Sigma$ has rank at most $B-1$; if $B\le d$ then
$\lambda_{\min}(\hat\Sigma)=0$ *identically*, regardless of the diagonal.
Under (H3) $\hat\Sigma$ is generically of full rank $d$. (H3) is thus a
necessary hypothesis for any bound of the form
$\lambda_{\min}(\hat\Sigma)>0$; without it any positive RHS is trivially
violated.

---

## 2. Proof of P1(a)*

Decompose $\hat\Sigma=D+O$ with $D=\operatorname{diag}([\hat\Sigma]_{ii})$
and $O$ hollow. Weyl's inequality (`Bhatia 1997 §III.2.6` [1]) gives

$$
\lambda_{\min}(\hat\Sigma)\ \ge\ \lambda_{\min}(D)-\|O\|_{2}.
\tag{Weyl}
$$

Bound $\lambda_{\min}(D)$ by Lemma A, $\|O\|_{2}$ by Lemma B.

### 2.1 Lemma A (linear-hinge concentration)

**Lemma A.** *If $\frac1d\sum_{i=1}^{d}\max(0,\tau-x_i)\le\eta$, then
$\min_i x_i\ge \tau-d\eta$.*

**Proof.** Set $h_i=\max(0,\tau-x_i)\ge 0$. Then $\sum_i h_i\le d\eta$, so for
any $j$, $h_j\le\sum_i h_i\le d\eta$. Hence $x_j\ge\tau-h_j\ge\tau-d\eta$.
$\blacksquare$

**Corollary.** $\min_i s_i\ge(\tau-d\eta)_+$, hence

$$
\lambda_{\min}(D)=\min_i[\hat\Sigma]_{ii}\ge(\tau-d\eta)_+^{\,2}-\delta.
\tag{2.1}
$$

**Tightness.** The mass-concentration adversary in `verify-p1.py::adversary_diag`
(one coord absorbing hinge budget $d\eta$, all others hinge-free) achieves
equality in (2.1). Verified in `verify-p1.py::P1(a).2`. So the linear factor
$d\eta$ cannot be improved without strengthening the loss (e.g. to a
quadratic hinge).

### 2.2 Lemma B (off-diagonal spectral norm)

**Lemma B.** *Under (H2), $\|O\|_{2}\le\sqrt{d\,\kappa}$.*

**Proof.** By definition
$\|O\|_{F}^{2}=\sum_{i\ne j}[\hat\Sigma]_{ij}^{2}=d\,\mathcal L_{\mathrm{cov}}\le d\kappa$.
For any real matrix $\|O\|_{2}\le\|O\|_{F}$ (`Horn & Johnson 2013 §5.6.4` [2]),
so $\|O\|_{2}\le\sqrt{d\kappa}$. $\blacksquare$

**Why Frobenius, not Gershgorin.** For a symmetric $O$ with zero diagonal, the
Gershgorin bound gives
$\lambda_{\min}(D+O)\ge\min_i([\hat\Sigma]_{ii}-R_i)$ with
$R_i=\sum_{j\ne i}|[\hat\Sigma]_{ij}|$. Applying Cauchy–Schwarz per row,
$R_i\le\sqrt{(d-1)\sum_{j\ne i}[\hat\Sigma]_{ij}^{2}}$. The worst row concentrates
the entire off-diagonal mass (up to $\sum_{j\ne i}[\hat\Sigma]_{ij}^{2}\le d\kappa$),
so Gershgorin yields the weaker bound $\|O\|_{2}\le\sqrt{d(d-1)\kappa}$ — the
chair's original constant. Frobenius is tighter by a factor $\sqrt{d-1}$
(at $d=256$ that is $\approx 16\times$).

**Sharpness of Lemma B.** For an arbitrary hollow symmetric matrix
$\|O\|_{2}=\|O\|_{F}$ is *unreachable* (equality requires rank one, which is
inconsistent with zero diagonal for a non-zero matrix). So Lemma B is not
tight in the worst case; a sharper bound may exist, but it would require
structural assumptions beyond (H2) alone.

### 2.3 Combining

Weyl + (2.1) + Lemma B ⇒

$$
\lambda_{\min}(\hat\Sigma)\ \ge\ (\tau-d\eta)_+^{\,2}-\delta-\sqrt{d\,\kappa}.
$$

$\blacksquare$

**Non-vacuity locus.** For a target margin $\lambda_{0}\ge 0$, the pairs
$(\eta,\kappa)$ that certify $\lambda_{\min}(\hat\Sigma)\ge\lambda_{0}$ form
a *curve*, not a rectangle. Solving $(\tau-d\eta)_+^{\,2}-\delta-\sqrt{d\kappa}\ge\lambda_{0}$
gives the equivalent one-sided statements

$$
\kappa\ \le\ \frac{\bigl((\tau-d\eta)_+^{\,2}-\delta-\lambda_{0}\bigr)_+^{\,2}}{d}\ ,\qquad
\eta\ \le\ \frac{\bigl(\tau-\sqrt{\delta+\sqrt{d\kappa}+\lambda_{0}}\bigr)_+}{d}.
$$

*Each is a ceiling on one variable at a fixed value of the other; the two
ceilings are not simultaneously attainable at their respective single-variable
maxima.* In particular the boundary endpoints
$\eta^{\max}(\kappa\!=\!0)$ and $\kappa^{\max}(\eta\!=\!0)$ define the two
ends of the feasibility curve; the *corner* $(\eta^{\max},\kappa^{\max})$ is
*outside* the feasible set.

**Numerics** ($\tau=1$, $\delta=10^{-4}$, $d=256$, $\lambda_{0}=0.1$;
`verify-p1.py::envelope_at_margin`):

| $\eta$      | $\kappa^{\max}(\eta)$ | check: bound at $(\eta,\kappa^{\max})$ |
|-------------|:---:|:---:|
| $0$         | $3.16\times 10^{-3}$ | $0.1000$ |
| $5\times 10^{-4}$ | $1.70\times 10^{-3}$ | $0.1000$ |
| $1\times 10^{-3}$ | $8.03\times 10^{-4}$ | $0.1000$ |
| $1.5\times 10^{-3}$ | $3.05\times 10^{-4}$ | $0.1000$ |
| $2\times 10^{-3}$ | $7.44\times 10^{-5}$ | $0.1000$ |
| $2.5\times 10^{-3}$ | $3.40\times 10^{-6}$ | $0.1000$ |
| $\eta^{\max}(\kappa\!=\!0)=2.67\times 10^{-3}$ | $0$ | $0.1000$ |

The corner $(\eta,\kappa)=(2.67\times 10^{-3},3.16\times 10^{-3})$ gives
bound $=-0.80$: *inside* both single-variable ceilings but *outside* the
feasibility curve. Certifying $\lambda_{0}=0.1$ requires a *joint* choice
along the curve above.

### 2.4 Refutation of the chair's original constants

**Sol's counterexample (verified).** $d=2$, $\tau=3$, $\delta=10^{-4}$;
$h_b=(0,0)$ for every $b$. Then $[\hat\Sigma]_{ii}=0$, $s_i=\sqrt{\delta}\approx 0.01$,
$\mathcal L_{\mathrm{var}}=\tau-\sqrt{\delta}\approx 2.99$; $\mathcal L_{\mathrm{cov}}=0$.
$\lambda_{\min}(\hat\Sigma)=0$.

* Chair's original RHS:
  $(\tau-\sqrt{d\eta})^{2}-\delta-\sqrt{d(d-1)\kappa}=(3-\sqrt{5.98})^{2}-10^{-4}
  =0.3075$. **Violated** ($0.3075>0$).
* Chair's stated failure-mode escape ($\eta\ge\tau^{2}/d=4.5$) does *not*
  apply: $\eta=2.99<4.5$. So the failure is not covered by the stated
  exclusion.
* (P1(a)*): $(3-2\cdot 2.99)_+^{\,2}-10^{-4}-0=0-10^{-4}=-10^{-4}$.
  **Holds** ($0\ge -10^{-4}$).

Reproducing: `verify-p1.py::sol_p1a_counterexample`.

---

## 3. Where the corrected bound sits in Omniverso parameter space

Full sweep: `verify-p1.py::bound_sweep`, saved to `verify-p1-sweep.csv`.
At $\tau=1$, $\delta=10^{-4}$:

| $d$   | largest $\eta$ with (P1(a)*) $>0$, $\kappa=10^{-4}$ |
|-------|:---:|
| 128   | $5\times 10^{-3}$ |
| 256   | $10^{-3}$ |
| 512   | $10^{-3}$ |
| 1024  | $10^{-4}$ |

Across the $(d,\eta,\kappa)\in\{128,256,512,1024\}\times\{10^{-5},\ldots,10^{-2}\}
\times\{10^{-6},\ldots,10^{-2}\}$ grid, the bound is positive in 57/120 cells.
The bound goes vacuous whenever $d\eta\gtrsim\tau$ or $\sqrt{d\kappa}\gtrsim\tau^{2}$.

**Regime where it bites.** For $d\le 256$ and both losses $\lesssim 10^{-3}$
(a well-optimised VICReg-style objective at moderate embedding width), the
bound is non-vacuous and constrains something real. For $d\ge 1024$ it
demands losses $\lesssim 10^{-4}$, which is at or beyond typical training
precision — the bound goes vacuous first with respect to $\eta$.

---

## 4. Proof of P1(b)*

**Proposition P1(b)*.** *Let $X$ be an input, $Y$ a label, $h=E_\theta(X)$
a deterministic measurable function of $X$. Let $\ell:\mathcal Y\times\mathcal Y\to[0,M]$
be a bounded loss. Then*

$$
\inf_{g\ \text{measurable in }h}\!\mathbb E[\ell(g(h),Y)]\ -\ \inf_{f\ \text{measurable in }X}\!\mathbb E[\ell(f(X),Y)]\ \le\ M\sqrt{2\,I(X;Y\mid h)}.
$$

**Lemmas.**
* **Pinsker** [3, Csiszár 1967]: for probability measures $P,Q$,
  $\mathrm{TV}(P,Q)\le\sqrt{\tfrac12\mathrm{KL}(P\Vert Q)}$.
* **Value stability under TV** [4, Devroye-Györfi-Lugosi 1996 Ch. 5]: for
  $f:\mathcal Y\to\mathbb R$ with $\operatorname{osc}(f)\le M$,
  $|\!\int f\,\mathrm dP-\!\int f\,\mathrm dQ|\le M\,\mathrm{TV}(P,Q)$.

### 4.1 Proof

Let $r(y;X):=\mathbb E[\ell(y,Y)\mid X]$, $r(y;h):=\mathbb E[\ell(y,Y)\mid h]$.
By the tower property $r(y;h)=\mathbb E[r(y;X)\mid h]$. Let
$g^{*}(h)\in\arg\min_y r(y;h)$ and $f^{*}(X)\in\arg\min_y r(y;X)$.

$$
\mathrm{Excess}
= \mathbb E[r(g^{*}(h);X)-r(f^{*}(X);X)]
\ \le\ T_{1}+T_{2}
$$

where
$T_{1}=\mathbb E[r(g^{*}(h);X)-r(g^{*}(h);h)]$ and
$T_{2}=\mathbb E[r(g^{*}(h);h)-r(f^{*}(X);X)]$. Rewrite

$$
T_{2}=\underbrace{\mathbb E[r(g^{*}(h);h)-r(f^{*}(X);h)]}_{\le 0\ (\text{def of }g^{*})}
+\mathbb E[r(f^{*}(X);h)-r(f^{*}(X);X)]
\ \le\ \mathbb E[r(f^{*}(X);h)-r(f^{*}(X);X)].
$$

For each $T_{i}$ the integrand is of the form $r(\varphi;h)-r(\varphi;X)$ with
$\varphi$ a random function of $(X,h)$. At every fixed $(X,h)$ and fixed
$\varphi$, value-stability gives
$|r(\varphi;X)-r(\varphi;h)|\le M\cdot\mathrm{TV}(P(Y\mid X),P(Y\mid h))$.
Taking expectations, applying Jensen and Pinsker:

$$
\mathbb E[\mathrm{TV}(P(Y\!\mid\!X),P(Y\!\mid\!h))]
\ \le\ \sqrt{\tfrac12\mathbb E\,\mathrm{KL}(P(Y\!\mid\!X)\Vert P(Y\!\mid\!h))}.
$$

The final expectation equals $I(X;Y\mid h)$: since $h$ is a deterministic
function of $X$, $\sigma(h)\subset\sigma(X)$, so $P(Y\mid X,h)=P(Y\mid X)$,
and $I(X;Y\mid h)=\mathbb E\,\mathrm{KL}(P(Y\mid X)\Vert P(Y\mid h))$.
Summing $T_{1}+T_{2}$:

$$
\mathrm{Excess}\ \le\ 2M\sqrt{\tfrac12 I(X;Y\mid h)}\ =\ M\sqrt{2\,I(X;Y\mid h)}.\qquad\blacksquare
$$

### 4.2 On the constant

For 0-1 loss $M=1$; for MSE with $Y\in[0,c]$, $M=c^{2}$; for Huber capped at
$H$, $M=H$. **The bound does not apply to unbounded losses** such as raw BCE
$\ell(p,y)=-y\log p-(1-y)\log(1-p)$. This is a real restriction: the
Omniverso `L_anchor` uses BCE and Huber; P1(b)* covers the Huber term, and
covers a *clipped* BCE, but not the raw BCE anchor.

### 4.3 Sub-Gaussian alternative (loss class extension)

**Corollary (Xu–Raginsky-type).** *If for every $x$ the map $y\mapsto\ell(y,Y)$ is
$\sigma^{2}$-sub-Gaussian under $P(Y\mid X=x)$, then*

$$
\mathrm{Excess}\ \le\ 2\sigma\sqrt{2\,I(X;Y\mid h)}.
$$

**Proof sketch.** Replace value-stability under TV by the sub-Gaussian
variational bound: for a $\sigma^{2}$-sub-Gaussian $f$ under $Q$,
$|E_{P}[f]-E_{Q}[f]|\le\sigma\sqrt{2\,\mathrm{KL}(P\Vert Q)}$ (see
[5, van Erven & Harremoës 2014] and the Donsker–Varadhan derivation in
[6, Xu & Raginsky 2017]). Apply per outer term, sum, and use Jensen and
$\mathbb E\,\mathrm{KL}=I(X;Y\mid h)$.

**Contrast with the chair's original P1(b).** The chair wrote "for any
downstream predictor" with a generic $C_\ell$. The correct statement pins
the loss class: bounded ($C_\ell=M$) or conditional sub-Gaussian
($C_\ell=2\sigma$). No distribution-free finite $C_\ell$ exists for
unbounded losses without such a hypothesis — Sol's second construction
below is explicit.

---

## 5. The severed bridge: $\mathcal L_{\mathrm{pred}}$ does **not** upper-bound $I(X;Y\mid h)$

The chair's original P1(b) contained the ancillary sentence "the JEPA
objective's prediction term upper-bounds $I(X;Y\mid h)$". This is FALSE.
Two Sol counterexamples make the point.

### 5.1 Counterexample 1: memorisation of an irrelevant coordinate

Let $X=(U,Y)\in\mathcal U\times\mathcal Y$ with $U\perp Y$ under $P$. Take the
context encoder $E_\theta(X)=U$ (i.e., $h=U$) and the EMA target encoder
producing the same first-coordinate map on any mask. Then for every mask,
the predictor's output equals the EMA target's output, so
$\mathcal L_{\mathrm{pred}}=0$; $\mathcal L_{\mathrm{var}},\mathcal L_{\mathrm{cov}}$
take whatever finite values $U$'s distribution supplies. Meanwhile

$$
I(X;Y\mid h)=I((U,Y);Y\mid U)=H(Y\mid U)-H(Y\mid U,X)=H(Y)-0=\log|\mathcal Y|,
$$

which can be made arbitrarily large by scaling $|\mathcal Y|$. So
$\mathcal L_{\mathrm{pred}}=0$ *does not* imply $I(X;Y\mid h)$ is small.

### 5.2 Counterexample 2: unbounded-loss failure of "any" constant

Take $\mathcal Y=\{-A,+A\}$ uniform, $X=Y$, $h\equiv 0$, squared loss
$\ell(\hat y,y)=(\hat y-y)^{2}$. Bayes-from-$X$ risk is $0$; Bayes-from-$h$
risk is $A^{2}$ (best constant predictor is $\bar y=0$). Excess $=A^{2}$.
$I(X;Y\mid h)=I(Y;Y\mid 0)=H(Y)=\log 2$. Any distribution-free constant $C_\ell$
in $C_\ell\sqrt{2\log 2}$ would need to grow with $A$; but $A$ can be scaled
freely, so no finite $C_\ell$ works. This is the loss-class restriction of
§4.2 in concrete form.

### 5.3 Consequence for the proposition statement

The two clauses of chair's original P1(b) — "excess risk ≤ $C_\ell\sqrt{2I}$"
and "$L_{\mathrm{pred}}$ upper-bounds $I$" — must be reported separately:

* Excess risk bound: **proved** as (P1(b)*), with loss class stated.
* $\mathcal L_{\mathrm{pred}}\to I(X;Y\mid h)$ bridge: **severed**.

In Omniverso the true handle on $I(X;Y\mid h)$ is the *anchor* term
$\mathcal L_{\mathrm{anchor}}=\lambda_c\,\mathrm{BCE}(\hat y,y)+\lambda_d\,\mathrm{Huber}(\hat d,d)+\lambda_r\,\mathcal L_{\mathrm{residue}}$
(`04 Interface-JEPA Predictive Layer.md` §2), because it involves the actual
label $y$. If $\hat y=\hat p(h)$ is a probabilistic predictor from $h$, then
$\mathrm{BCE}(\hat p(h),y)=\mathbb E[-\log\hat p(y\mid h)]\ge H(Y\mid h)$ with
equality when $\hat p$ is the Bayes probabilistic predictor. Hence

$$
H(Y\mid h)\ \le\ \min_{\hat p}\,\mathrm{BCE}(\hat p(h),y),
$$

and $I(X;Y\mid h)=H(Y\mid h)-H(Y\mid X)$ is controlled by anchor loss up to
$H(Y\mid X)$ (the irreducible label noise given the full input). This is the
correct empirical handle; documentation should credit the anchor term, not
the prediction term.

---

## 6. F-J3 gate adequacy under the corrected bound

`04 Interface-JEPA Predictive Layer.md` §6.1, §7 and `Benchmarking/03
Falsifier registry.md` register F-J3 as three LCLs on: candidate normalised
effective rank, **median** per-dimension latent variance, and a
task-improvement metric. Floors $r_{\min}, v_{\min}, \delta_{\mathrm{task}}$
are placeholders.

**Finding.** (P1(a)*) requires:

(N1) $\min_i[\hat\Sigma]_{ii}\ge (\tau-d\eta)_+^{\,2}-\delta$
     (equivalently $\mathcal L_{\mathrm{var}}\le\eta$), and

(N2) $\sqrt{d\,\kappa}\le\text{margin}$
     (equivalently $\mathcal L_{\mathrm{cov}}\le\kappa$).

F-J3 tests **median** diagonal variance and **rank**, neither of which
implies (N1) *or* (N2). Concretely (`verify-p1.py::fj3_half_collapse_counterexample`):
$d=256$, $B=4096$, half the coordinates at variance $10^{-8}$, half at $1$.
Median diagonal variance $\approx 0.455$; normalised effective rank
(participation ratio $/d$) $\approx 0.485$. Both would clear any reasonable
placeholder floor ($v_{\min}\gtrsim 0.1$, $r_{\min}\gtrsim 0.25$). Yet
$\lambda_{\min}(\hat\Sigma)\approx 6.6\times 10^{-9}$. Half the coordinates
are collapsed; F-J3 passes.

**Corrected F-J3.** To make F-J3 imply (P1(a)*) at margin $\lambda_{0}$, at
least one of the following must be added:

* **Option A (direct).** Report $\mathcal L_{\mathrm{var}}$ and $\mathcal L_{\mathrm{cov}}$ on
  the untouched roster and impose $\eta\le\eta_{0}$ and $\kappa\le\kappa_{0}$
  with $\eta_{0},\kappa_{0}$ satisfying $(\tau-d\eta_{0})_+^{\,2}-\delta-\sqrt{d\kappa_{0}}\ge\lambda_{0}$.
* **Option B (spectral).** Report $\min_i[\hat\Sigma]_{ii}$ (not median) and
  $\|O\|_{F}$; impose $\min_i[\hat\Sigma]_{ii}-\sqrt{\|O\|_{F}^{2}}\ge\lambda_{0}$.

Either would make passing F-J3 imply non-collapse *in the sense of P1(a)**.
As currently registered, F-J3 does not.

---

## 7. Summary

**Proved.**

* (P1(a)*)  $\lambda_{\min}(\hat\Sigma)\ge(\tau-d\eta)_+^{\,2}-\delta-\sqrt{d\,\kappa}$
  under (H0)–(H3). Variance factor tight; covariance factor is the best
  elementary bound (Frobenius; Gershgorin loses $\sqrt{d-1}$).
* (P1(b)*)  Excess-risk bound $M\sqrt{2\,I(X;Y\mid h)}$ for bounded losses
  (Corollary 4.3 extends to conditional sub-Gaussian with constant $2\sigma$).

**Refuted, verified numerically.**

* Chair's original P1(a) constants (Sol's $d=2,\tau=3,\eta=2.99,h_b=0$ collapse).
* Chair's "$\mathcal L_{\mathrm{pred}}$ upper-bounds $I(X;Y\mid h)$" claim
  (Sol's $X=(U,Y)$ construction).

**Concrete gate finding.** F-J3 as registered does not imply (P1(a)*); a
min-diagonal or direct-loss test is required.

**Non-vacuity envelope.** (P1(a)*) bites at $d\le 256$ with $\eta,\kappa\lesssim 10^{-3}$
(comfortable for a well-optimised VICReg-style objective). At $d\ge 1024$
it demands $\eta\lesssim 10^{-4}$ — near the edge of feasibility.

**Not proved.** Whether Omniverso's registered Interface-JEPA training in
practice attains the $(\eta,\kappa)$ envelope required. Requires logged
training-loss values.

---

## References

1. Bhatia R. Matrix Analysis. Graduate Texts in Mathematics 169. Springer; 1997.
2. Horn RA, Johnson CR. Matrix Analysis. 2nd ed. Cambridge University Press; 2013.
3. Csiszár I. Information-type measures of difference of probability distributions and indirect observations. Studia Sci Math Hungar. 1967;2:299–318.
4. Devroye L, Györfi L, Lugosi G. A Probabilistic Theory of Pattern Recognition. Applications of Mathematics 31. Springer; 1996.
5. van Erven T, Harremoës P. Rényi divergence and Kullback–Leibler divergence. IEEE Trans Inf Theory. 2014;60(7):3797–3820.
6. Xu A, Raginsky M. Information-theoretic analysis of generalization capability of learning algorithms. Advances in Neural Information Processing Systems 30. 2017:2524–2533.
