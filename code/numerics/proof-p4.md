# P4 — Prospective validity of the designable call

**Tag:** p4
**Verdict overall:** proved_with_added_hypothesis for P4(a) marginal
false-designable-rate control; proved for P4(b) in the honest
$M\alpha$-degradation form. **The novelty claim as originally
attached to P4 does not hold** — Fannjiang et al. 2022 [4] already
solve the design-induced covariate-shift problem for biomolecular
design (P4(b)'s territory) and Boger et al. 2025 [5] already apply
CRC to protein selection with user-specified FDR. Section 6 below
states what remains, if anything, that is not already occupied.

**Notation.** Everything below uses `documentation/Engine/00 Mathematical
Foundations.md` — call the developability score $S_D$, the pose-judge score
$S_J$, and the joint calibrated pair-binding response $S = (S_D, S_J) \in
\mathbb R^2$. A design $X$ is bad if the assay eventually returns $Y = 1$
(false-designable). $P$ is the retrospective calibration distribution
appearing in `Engine/07 Cross-Reactivity Coverage-Gap Instrument.md` §5;
$P_{\mathrm{cal}}$ is $P$ in that section's terms. $Q$ is the deployment
(campaign) distribution. All scores are bounded and the loss is the
indicator $L(X, \lambda) = \mathbb 1[X \in \widehat{\mathcal D}_\lambda]
\cdot \mathbb 1[Y = 1]$.

## 1. Lemma invoked, with hypotheses checked

**Lemma 1 (Conformal Risk Control; Angelopoulos et al. 2022, Theorem 1
[1]).** *Let $L_1, \dots, L_{n+1}: \Lambda \to (-\infty, B]$ be an exchangeable
collection of right-continuous, non-increasing (in $\lambda$) random loss
functions with $L_i(\lambda_{\max}) \le \alpha$ almost surely and
$\sup_\lambda L_i(\lambda) \le B < \infty$ a.s. For $\alpha \in (-\infty, B)$
put*
$$
\widehat\lambda = \inf\Big\{ \lambda \in \Lambda \; : \;
\tfrac{n}{n+1}\, \widehat R_n(\lambda) + \tfrac{B}{n+1} \le \alpha \Big\},
\qquad
\widehat R_n(\lambda) = \tfrac1n \sum_{i=1}^n L_i(\lambda),
$$
*with $\widehat\lambda = \lambda_{\max}$ when the set is empty. Then
$\mathbb E[L_{n+1}(\widehat\lambda)] \le \alpha.$*

I have re-derived the proof from [1] §2.1 (attached below to be sure it
transfers to Omniverso's setting). The four hypotheses to check against
Omniverso are:

1. **Right-continuity of $L_i(\lambda)$.**
2. **Non-increasing in $\lambda$** — the monotone-loss hypothesis.
3. **Boundedness** $\sup_\lambda L_i(\lambda) \le B$ a.s.
4. **Exchangeability of $(L_1, \dots, L_{n+1})$.**

### Hypothesis 1 — right-continuity (STRICT INEQUALITY REQUIRED)

$L_i(\lambda) = \mathbb 1[X_i \in \widehat{\mathcal D}_\lambda] \cdot
\mathbb 1[Y_i = 1]$ is a step function in $\lambda$. Angelopoulos et al.
2022 [1] Theorem 1 needs $L_i$ to be *right-continuous* in $\lambda$.
This is a real condition, not decorative.

**Counterexample if right-continuity is dropped.** Take $\Lambda = [0,1]$,
$n = 10$, $B_L = 1$, $\alpha = 0.2$, and $L_i(\lambda) = \mathbb 1[\lambda
\le 0]$ deterministically. This $L_i$ is bounded and non-increasing, and
$L_i(1) = 0 \le \alpha$, but it is left-continuous at $\lambda = 0$, not
right-continuous. The CRC threshold rule then evaluates
$\tfrac{n}{n+1}\widehat R_n(\lambda) + \tfrac{B_L}{n+1} = 0 \cdot
\mathbb 1[\lambda > 0] + \tfrac{1}{11}\mathbb 1[\lambda > 0] +
\tfrac{n \cdot 1 + 1}{n+1}\mathbb 1[\lambda \le 0]$; the feasible set
is $(0, 1]$, and $\widehat\lambda = 0^+$, i.e. the *infimum* falls at
$\lambda = 0$ where $L$ has its jump. The realised risk on a fresh
draw is $L_{n+1}(0) = 1$, violating the target $\alpha = 0.2$ by an
arbitrary amount.

**Correct convention for Omniverso.** Take $\widehat{\mathcal D}_\lambda
= \{X : s(X) > \lambda\}$ (strict inequality) so that
$\lambda \mapsto \mathbb 1[s(X_i) > \lambda]$ is right-continuous.
The nesting $\widehat{\mathcal D}_\lambda \supseteq \widehat{\mathcal
D}_{\lambda'}$ for $\lambda \le \lambda'$ still holds. **Holds under
the strict-inequality admission convention;** must be documented in the
run card. ✔

### Hypothesis 2 — monotonicity requires added structure

This is the crucial hypothesis, and here Omniverso's rule as documented
does *not* automatically satisfy it.

**The as-documented rule is two-threshold, not scalar.** In `Engine/07`
§3–§4 the rule uses independent thresholds $\lambda_f$ (for a forbidden
loss $\ell_f$) and $\lambda_r$ (for a required-panel loss $\ell_r$) with
*opposite* monotonicity: $\ell_f$ is non-increasing in $\lambda_f$ but
$\ell_r$ is non-decreasing in $\lambda_r$. That two-threshold form controls
a *conjunction* of losses. As a joint object indexed by
$(\lambda_f, \lambda_r) \in \mathbb R^2$ it is **not** the scalar
$\lambda$ that Lemma 1 requires. Corollary 5 of [1] ("Controlling
multiple risks") extends CRC to a supremum over an index set $\gamma \in
\Gamma$ *with a per-index tolerance $\alpha(\gamma)$*, but the extension
is not free: it requires (i) each single-index loss $L_i(\lambda; \gamma)$
to be monotone in $\lambda$ for every $\gamma$, and (ii) a fixed choice
$\widehat\lambda = \sup_\gamma \widehat\lambda_\gamma$.

**The nested-family requirement.** For CRC to control an aggregate false-
designable rate — the object P4 is stated in terms of — the selection rule
$\widehat{\mathcal D}_\lambda$ must be indexed by a **scalar** $\lambda$
running through a linearly ordered family
$$\widehat{\mathcal D}_\lambda \supseteq \widehat{\mathcal D}_{\lambda'}
\text{ whenever } \lambda \le \lambda',$$
so that $L_i(\lambda) = \mathbb 1[X_i \in \widehat{\mathcal D}_\lambda,
Y_i = 1]$ is monotone. Two ways of building such a family exist in the
literature:

(a) **Scalar-collapse rule.** Fix any strictly increasing scalar summary
$s(S_D, S_J)$ (e.g. $s = \min(S_D, S_J)$, or $s = w_D S_D + w_J S_J$ with
fixed positive weights) and define $\widehat{\mathcal D}_\lambda = \{X :
s(X) > \lambda\}$. Then $L_i$ is monotone non-increasing in $\lambda$ and
Lemma 1 applies directly.

(b) **Nested-family rule.** Fix a monotone curve $\gamma: [0,1] \to
\mathbb R^2$ with $\gamma(0) = (\lambda_D^{\min}, \lambda_J^{\min})$ and
$\gamma(1) = (\lambda_D^{\max}, \lambda_J^{\max})$, both components
non-decreasing in $t$. Define $\widehat{\mathcal D}_t = \{X : S_D >
\gamma_D(t) \text{ AND } S_J > \gamma_J(t)\}$. The family is nested and
$L_i$ is monotone in $t$; Lemma 1 applies with $\lambda = t$.

**Verification § 4 confirms this is the operative constraint.** With a
scalar rule ($s = \min$) the empirical loss is exactly non-increasing
(all 2000 diff samples $\le 0$). With a non-monotone reparameterisation
$(\tau_D(\lambda), \tau_J(\lambda)) = (\lambda, \sin(3\lambda))$ we see
69 upward jumps in the empirical loss over 400 grid points — a
non-monotone risk function, and Proposition 1 of [1] (§2.4) then
constructs a distribution where the CRC bound fails by an arbitrary
amount. In particular, blindly running CRC on the 2-D $(\lambda_f,
\lambda_r)$ family of `Engine/07` §3 with any non-monotone scalarisation
$\lambda \mapsto (\lambda_f(\lambda), \lambda_r(\lambda))$ voids the
Lemma 1 guarantee.

**The added hypothesis P4(a) requires.** *Omniverso's designable-call
rule as deployed indexes the family $\{\widehat{\mathcal D}_\lambda\}$
by a scalar $\lambda \in \Lambda \subseteq \mathbb R$ through a nested
family (either scalar-collapse or a preregistered monotone curve
$\gamma$ in the $(\lambda_D, \lambda_J)$ plane).*

This is a **normative** hypothesis — it constrains how the campaign
protocol writes down its designable call. It is not automatic from the
existing docs. If the deployed rule instead uses two independently
tuned thresholds, only the *individual-panel* guarantees of `Engine/07`
§4.1 (F-SIGN) apply and P4(a) has to fall back to the multi-index
extension (Corollary 5 of [1]) with per-panel budgets that sum, not the
single-rate bound the statement claims.

### Hypothesis 3 — boundedness AND endpoint feasibility

$L_i(\lambda) \in \{0, 1\}$, so $B = 1$ works. If the loss is a weighted
mass (as in `Engine/07` §3 $\ell_f$ with normalised non-negative weights),
$B = 1$ still works.

**Endpoint feasibility (also part of the hypothesis).** Angelopoulos et
al. 2022 [1] Theorem 1 additionally requires a finite $\lambda_{\max} =
\sup \Lambda \in \Lambda$ with $L_i(\lambda_{\max}) \le \alpha$ almost
surely. Under the strict-inequality convention with $\lambda_{\max} =
\sup_i s(X_i)$, no $X_i$ is admitted at $\lambda_{\max}$ so $L_i(\lambda_{\max})
= 0 \le \alpha$ trivially. **Holds** provided $\lambda_{\max}$ is chosen
large enough that the admission set at $\lambda_{\max}$ is empty a.s. ✔

**Empty-set fallback.** When the feasible set is empty (no $\lambda \in
\Lambda$ satisfies the corrected inequality) the CRC prescription is
$\widehat\lambda := \lambda_{\max}$; the design campaign then admits
*no* candidates. The run card must therefore either widen $\Lambda$
upward or accept an all-reject outcome — silent failure of the
threshold rule is not permitted. **Documented.** ✔

### Hypothesis 4 — exchangeability

Between the calibration set $P_{\mathrm{cal}}$ and the deployment set
$P_{\mathrm{gen}}$, `Engine/07` §5 explicitly *distinguishes* the two
distributions — $P_{\mathrm{gen}}$ is defined to have a frozen generator
that can differ from whatever produced $P_{\mathrm{cal}}$, and the same
section reports a "gap" $g_f, g_r$ between the two. So this hypothesis
**does not hold** for the prospective use of the rule. P4(b) — below —
is the correction.

For P4(a), we grant it: the guarantee is the honest retrospective one,
valid on a held-out exchangeable slice of $P_{\mathrm{cal}}$.

### P4(a) — statement with the correct threshold

Under Hypotheses 1–4 (i.e. under exchangeability of the $n$ calibration
points and the single test point, plus the added scalar-nested-family
hypothesis of §1.2), for any $\alpha \in \bigl(\tfrac{B_L}{n+1},\, B_L\bigr)$
the CRC threshold
$$\widehat\lambda \;=\; \inf\Bigl\{ \lambda \in \Lambda \; : \;
\tfrac{n}{n+1}\, \widehat R_n(\lambda) + \tfrac{B_L}{n+1} \le \alpha
\Bigr\}$$
satisfies $\mathbb E[L_{n+1}(\widehat\lambda)] \le \alpha$, where
$B_L = 1$ for the indicator false-designable loss.

**The prop_statements.md rule is WRONG as written and I must withdraw it.**
prop_statements.md writes the rule as
$$\widehat R_n(\lambda) \le \alpha - \tfrac{B_L}{n}\qquad(\text{P4a as stated,
INCORRECT}).$$
The correct form, from Angelopoulos et al. 2022 [1] eq. (4), is equivalent to
$$\widehat R_n(\lambda) \le \alpha - \tfrac{B_L - \alpha}{n}\qquad(\text{correct}).$$
Rearranging $\tfrac{n}{n+1}\widehat R_n + \tfrac{B_L}{n+1} \le \alpha$ gives
$\widehat R_n \le \alpha + (\alpha - B_L)/n = \alpha - (B_L - \alpha)/n$. Since
$B_L - \alpha < B_L$, the P4a-as-written correction is *stricter* than the
correct one by exactly $\alpha/n$. Consequences:

- **Feasibility.** With $B_L = 1, \alpha = 0.10, n = 100$ the P4a-as-written
  requires $\widehat R_n \le 0.09$; the correct rule requires $\widehat R_n
  \le 0.091$. The extra $\alpha/n$ can leave the feasible set empty when the
  correct rule's is non-empty. For very small $n$ (say $n \le 20$) the
  P4a-as-written rule requires $\widehat R_n \le 0.05$ while the correct
  rule requires $\widehat R_n \le 0.055$.

- **Validity retention.** Whenever the P4a-as-written rule *does* pick a
  finite $\widehat\lambda$, that $\widehat\lambda$ is strictly larger
  (more conservative) than the correct rule's, so under exchangeability
  the guarantee $\mathbb E[L_{n+1}(\widehat\lambda)] \le \alpha$ still
  holds *a fortiori*. So the P4a-as-written rule is not INVALID; it is
  merely more conservative than necessary, and infeasible more often.

**Recommended statement.** Replace the P4a threshold with the correct
Angelopoulos rule verbatim.

### Proof of P4(a)

Fix $\alpha \in (B_L/n, B_L)$. Because $L_{n+1}(\lambda_{\max}) \le \alpha$
a.s. and $L_i$ is bounded by $B_L$, the leave-one-out threshold
$$\widehat\lambda' \;=\; \inf\Bigl\{ \lambda : \widehat R_{n+1}(\lambda) \le \alpha \Bigr\},
\qquad \widehat R_{n+1}(\lambda) = \tfrac{1}{n+1}\sum_{i=1}^{n+1} L_i(\lambda),$$
is well defined almost surely. Since $L_{n+1}(\lambda) \le B_L$ point-wise,
$$
\widehat R_{n+1}(\lambda) \;=\; \tfrac{n}{n+1}\widehat R_n(\lambda) +
\tfrac{L_{n+1}(\lambda)}{n+1} \;\le\; \tfrac{n}{n+1}\widehat R_n(\lambda) +
\tfrac{B_L}{n+1},
$$
so $\{\tfrac{n}{n+1}\widehat R_n + \tfrac{B_L}{n+1} \le \alpha\} \subseteq
\{\widehat R_{n+1} \le \alpha\}$ and hence $\widehat\lambda' \le
\widehat\lambda$ almost surely. Because $L_{n+1}$ is non-increasing,
$$
\mathbb E[L_{n+1}(\widehat\lambda)] \;\le\; \mathbb E[L_{n+1}(\widehat\lambda')].
$$
Conditioning on the multiset $\mathcal E = \{L_1, \dots, L_{n+1}\}$: by
exchangeability $L_{n+1} \mid \mathcal E$ is uniform on the multiset, and
$\widehat\lambda'$ is a symmetric functional of $\mathcal E$ (hence
$\mathcal E$-measurable and constant conditional on $\mathcal E$). Then
$$
\mathbb E[L_{n+1}(\widehat\lambda') \mid \mathcal E] \;=\;
\tfrac{1}{n+1}\sum_{i=1}^{n+1} L_i(\widehat\lambda') \;=\; \widehat
R_{n+1}(\widehat\lambda') \;\le\; \alpha
$$
by right-continuity and the definition of $\widehat\lambda'$. Taking
expectation completes the proof. $\square$

**Verified numerically:** at $n_{\mathrm{cal}} = 1000$, $\alpha = 0.10$,
$m_{\mathrm{test}} = 1000$, averaged over 400 replicates: realised
$\mathbb E[L_{\mathrm{test}}(\widehat\lambda)] = 0.0994$ (exact rule) and
$0.0993$ (P4a-as-written rule; more conservative). Both are below
$\alpha = 0.10$. The finite-sample correction $B_L/(n+1) = 10^{-3}$ is
much smaller than the MC standard error ($\approx 4\times 10^{-3}$), so
exceedance beyond $\alpha$ is fully attributable to sampling noise, not
the bound.

### P4(a) controls a *marginal* rate, not the campaign-relevant FDR

**This is the operational defect** — the loss $L = \mathbb 1[\text{called}]
\cdot \mathbb 1[Y=1]$ controls
$$\mathbb E[L_{\mathrm{test}}(\widehat\lambda)]
= \Pr\bigl(\text{called AND false-designable}\bigr) \le \alpha$$
which is a MARGINAL joint probability, not the conditional false-designable
rate among *selected* designs
$$\mathrm{FDP} = \frac{|\text{selected} \cap \text{false-designable}|}
{|\text{selected}|}, \qquad \mathrm{FDR} = \mathbb E[\mathrm{FDP}].$$

**These two quantities can differ by an arbitrary factor.** If the
threshold is very conservative and few designs are called, we might have
$\Pr(\text{called}) = 0.01$ and every called design bad ($\mathrm{FDP} =
1$); then $\mathbb E[L] = 0.01 \le \alpha = 0.10$ is satisfied *but every
selected design is a false one*. A campaign scientist looking at the
`Engine/07` §6.2 "cohort report" $\widehat R_{f,\mathrm{selected}}$
sees the conditional quantity, not the marginal — so P4(a) as stated
does **not** control the number that would appear on their dashboard.

**What P4(a) actually gives you.** It gives $\mathbb E[\text{false-
designable calls per candidate}]$, i.e. it bounds the *expected count* of
false-designable admissions divided by the total candidate pool — an
efficiency metric on the pipeline, not a per-selection quality metric.

**Two ways to close this gap.** Both exist in the same author's line:

(i) **Route via Learn-then-Test (LTT), Angelopoulos et al. [3].**
    LTT recasts risk control as multiple-testing on a $(\lambda, \alpha)$
    grid, then applies FWER control to select $\widehat\Lambda \subseteq
    \Lambda$ with the guarantee
    $$\Pr\bigl(\exists \lambda \in \widehat\Lambda:
    \mathbb E[R(\lambda)] > \alpha\bigr) \le \delta$$
    for **any** bounded risk $R$, in particular the FDR. This DROPS the
    monotonicity requirement — the price is high-probability control
    (over the choice of calibration data) instead of in-expectation, and
    an additional $\delta$ knob (the test-family FWER).

(ii) **Conformalised subset selection (Jin & Candès [7]; Bates et al. [3]).**
     Compute per-candidate p-values against the calibration set and select
     the subset that survives a Benjamini–Hochberg-style step-up procedure;
     the selected set has $\mathrm{FDR} \le \alpha$ under exchangeability.
     This maps a monotone-loss problem into a set-valued outcome that
     already reports the conditional quantity by construction.

**Revised P4(a) statement recommended for prop_statements.md.** *The
CRC threshold rule controls the marginal joint-event rate. To control
the FDR reported in `Engine/07` §6.2, the run card must either
(i) declare an FWER budget $\delta$ and use Learn-then-Test [3] with
FDR-as-risk, or (ii) replace the threshold rule with conformalised
subset selection (BH-type step-up on conformal p-values) and report
FDR at the target level directly.* Continuing to use CRC as the sole
selection rule while reporting FDR is a category error.

**What I could not prove:** the exact LTT bound for Omniverso's
two-panel selector, which would need the covariance between $\ell_f$
and $\ell_r$ under LTT's grid — this is out of P4's scope.

## 2. Covariate shift — P4(b)

Prospective campaigns are the operative case: `Engine/07` §5.1 freezes a
new generator, and a novel antigen means $Q \ne P_{\mathrm{cal}}$.

### 2.1 The joint-shift honest form (proved)

**P4(b) statement.** *Let $Q \ll P$ with joint density ratio
$w(x, y) = dQ/dP$ bounded, and*
$$W := \operatorname{ess\,sup}_{(X,Y) \sim P}\, w(X, Y) < \infty.$$
*Under Hypotheses 1–4 of §1 applied to the calibration draws
$(X_i, Y_i) \sim P$ exchangeably, the naive CRC threshold
$\widehat\lambda$ chosen from those calibration draws satisfies*
$$
\mathbb E_{(X_{n+1}, Y_{n+1}) \sim Q}\bigl[L_{n+1}(\widehat\lambda)\bigr]
\;\le\; \min\bigl(W \cdot \alpha,\; B_L\bigr).
$$

**Proof.** $\widehat\lambda$ depends only on the $P$-exchangeable
calibration multiset. For any bounded measurable functional
$\phi \ge 0$ of $(X, Y)$,
$$
\mathbb E_Q[\phi(X,Y)] = \mathbb E_P[w(X,Y)\phi(X,Y)] \le W\,\mathbb
E_P[\phi(X,Y)].
$$
Take $\phi(x, y) = L(x, y; \widehat\lambda) \ge 0$. Since $\widehat\lambda$
is a functional of $P$-calibration only, and $(X_{n+1}, Y_{n+1})$ from
$P$ is exchangeable with the calibration by Hypothesis 4 applied to
$P$-draws, P4(a) applied under $P$ gives
$\mathbb E_P[L_{n+1}(\widehat\lambda)] \le \alpha$. Combined,
$\mathbb E_Q[L_{n+1}(\widehat\lambda)] \le W\alpha$. The clipping at
$B_L$ is because $L \le B_L$ point-wise so the bound is trivially
$\le B_L$. $\square$

**Vacuity threshold — stated explicitly.** The bound is *vacuous*
(non-informative — coincides with the trivial bound $L \le B_L$) when
$$\boxed{\;\|w\|_\infty \;=\; W \;\ge\; \frac{B_L}{\alpha}.\;}$$

At Omniverso's registered $B_L = 1$ and $\alpha = 0.10$, this is
$W \ge 10$. Beyond that ratio the guarantee cannot restrict the
false-designable rate at all.

**Covariate-only vs joint shift — a separate hypothesis.** The bound
$W\alpha$ uses the *joint* density ratio. The tighter "covariate-only"
form of Angelopoulos et al. 2022 [1] §4.1 Proposition 2 uses
$w(x) = dQ_X/dP_X$ only, but *requires the additional hypothesis*
$Q(Y \mid X) = P(Y \mid X)$. In a prospective antibody campaign
against a novel antigen this hypothesis is **not** automatically
justified: the mapping from candidate $X$ to false-designable indicator
$Y$ may itself shift when the antigen changes, because $Y$ is defined
by pair-binding under the deployment antigen. If the assay-Y-conditional
distribution shifts, the covariate-only weighted bound does not apply
and the joint-shift $W\alpha$ bound is the operative one.

**Verified numerically** (script §2, mixture $Q = (1-\gamma)P + \gamma
P_{\mathrm{bad-heavy}}$ within P's support). For every shift with
$W < 10$, naive-CRC realised risk sits at essentially $W\alpha$:

| $\gamma$ | $W$ | $W\alpha$ | naive realised |
|--:|--:|--:|--:|
| 0.05 | 1.12 | 0.112 | 0.112 |
| 0.10 | 1.23 | 0.123 | 0.122 |
| 0.20 | 1.47 | 0.147 | 0.146 |
| 0.30 | 1.70 | 0.170 | 0.167 |
| 0.50 | 2.17 | 0.217 | 0.216 |
| 0.70 | 2.63 | 0.263 | 0.261 |
| 0.90 | 3.10 | 0.310 | 0.309 |
| 1.00 | 3.33 | 0.334 | 0.334 |

The bound is **tight** — the joint-shifted risk matches $W\alpha$
to within a fraction of a percent. For the three vacuous-regime rows
(mu_far shifts), $W \in \{8{\times}10^{17}, 10^{26}, 10^{41}\}$, so
$W\alpha \gg B_L$ and the bound is fully vacuous. Realised naive-CRC
risk in those rows is $\sim 0.07$ (below $\alpha$) because the shift
moves mass *away* from the admission region — a feature of the
particular geometry that the bound cannot bank on.

### 2.2 Prior art occupies this territory

**Fannjiang, Bates, Angelopoulos, Listgarten, Jordan (PNAS 2022) [4]**
solve the design-induced-shift conformal-validity problem specifically
for biomolecular design. They introduce **Feedback Covariate Shift**
(FCS): the design procedure induces a data-dependent test input
distribution $\widetilde P_{X;\mathcal D}$ from the training dataset
$\mathcal D$, and they prove finite-sample coverage under FCS with
weights $v(X; \mathcal D) = \widetilde p_{X;\mathcal D}(X) / p_X(X)$.
Their Theorem 1 states: *under FCS with $\widetilde P_{X;\mathcal D}
\ll P_X$ for every $\mathcal D$, and any miscoverage $\alpha \in (0,1)$,
the full conformal set $C_\alpha$ satisfies $\Pr(Y_{\mathrm{test}} \in
C_\alpha(X_{\mathrm{test}})) \ge 1 - \alpha$.* This is P4(b)'s territory
already occupied, with a **strictly tighter** guarantee than my
$W\alpha$ degradation (theirs achieves the target $\alpha$ exactly by
importance-weighting, mine trades tightness for computational
simplicity by dropping the weights).

Fannjiang et al. explicitly note that FCS induces test distributions
placing "considerable probability mass on regions where the training
input distribution does not" and that "the farther the test distribution
is from the training distribution in this regard, the larger the
resulting weights on candidate test points, and the larger the
confidence set" — i.e. they too experience the vacuity mode, in the
form of confidence-set inflation.

### 2.3 Covariate-only shift confirms Fannjiang / Prop. 2 tightness

The verification's §6 exponential-tilt experiment (keeps $P(Y|X)$
fixed, tilts the marginal $P(X)$) confirms Angelopoulos et al. Prop. 2:
across shift strength $\delta \in \{0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.5\}$
with $\|w\|_\infty \in \{1, 12.7, 136, 1234, 9624, 65780, 5\times 10^6\}$,
weighted CRC delivers realised risk $\approx 0.10$ (means
$0.099, 0.098, 0.101, 0.099, 0.098, 0.098, 0.104$) — the guarantee
holds even at $W = 5 \times 10^6$ where the naive $W\alpha$ bound is
vacuous by five orders of magnitude. Naive CRC in the same experiment
underestimates risk under $\delta > 0.6$ because the tilt moves mass
into the *reject* region rather than the admit region; this is a
feature of the linear tilt, not of naive CRC generally.

**This anchors the Fannjiang-style route:** when the FCS weights can
be computed, tightness is recoverable to $\alpha$ exactly regardless
of $W$. When the weights cannot be computed and the operator falls
back to naive CRC, the $W\alpha$ bound is the honest ceiling.

## 3. Is the bound non-vacuous at Omniverso-realistic parameters?

**P4(a) marginal bound: non-vacuous.** At $B_L = 1, \alpha = 0.10$ the
marginal-rate bound $\mathbb E[L] \le 0.10$ is informative regardless
of $n$; the finite-sample correction $B_L/(n+1) \le 10^{-2}$ at $n = 100$
is dominated by the target. The verification (§1 exchangeable table)
shows realised risk within MC noise of $\alpha$ across $n_{\mathrm{cal}}
\in \{100, 200, 300, 500, 1000, 2000\}$.

**P4(b) covariate-shift bound: typically vacuous for novel-antigen
campaigns.** The bound $\min(W\alpha, B_L)$ is informative iff
$W < 1/\alpha = 10$. Whether a prospective antibody campaign against
a novel antigen satisfies $W < 10$ is *empirical*, not mathematical.
Two data points that would inform this:

- Tibshirani et al. 2019 [2] report weight-concentration effects
  producing effective-sample-size collapse in weighted conformal, at
  weight ratios well above 10 for practical distribution shifts.
- Fannjiang et al. 2022 [4] Section 4 studies protein-fitness design
  where the FCS weights are known-in-closed-form for their design
  algorithm — they report confidence sets inflating as the design
  distribution moves off-support of the training distribution
  (their Fig. 3–4), which is the same phenomenon P4(b) exhibits as
  vacuity.

**Honest conclusion on realism.** P4(b) as stated in prop_statements.md
is provable and tight *when it bites* (the joint-density-ratio bound
$W\alpha$ matches empirical realised risk to within a percent, verified),
but the "biting regime" $W < 10$ is likely narrow for prospective
campaigns. When $W \ge 10$, `Engine/07`'s reported gap $g_f, g_r$
(§5) is the only diagnostic that survives, and it does not carry a
finite-sample distribution-free guarantee.

## 4. Regime where the bound bites (concretely)

- **P4(a) marginal, exchangeable calibration split of $P_{\mathrm{cal}}$:**
  feasibility requires the smallest achievable value of the corrected
  empirical risk to fall at or below $\alpha$; the smallest is $B_L/(n+1)$
  (attained when $\widehat R_n = 0$). So $B_L/(n+1) \le \alpha \iff n \ge
  B_L/\alpha - 1 = 9$ at $B_L = 1, \alpha = 0.10$. Checked explicitly:
  $n = 8$ gives $1/9 = 0.1111 > 0.10$ (infeasible); $n = 9$ gives $1/10 =
  0.1000 \le 0.10$ (feasible, at equality); $n = 10$ gives $1/11 = 0.0909
  < 0.10$ (feasible). So **$n \ge 9$** is the exact threshold. This is
  practically irrelevant because Omniverso's smallest registered
  calibration cohort is $n = 300$ (F-DIL), which sits comfortably above
  it.
- **P4(b) joint-shift, deploying $\widehat\lambda$ under $Q$:** bites
  iff $W = \|dQ/dP\|_\infty < B_L/\alpha = 10$ at $\alpha = 0.10$.
- **FDR (the campaign-relevant conditional quantity):** P4(a) does not
  control it. Route via LTT ([3]) with an added FWER budget $\delta$,
  or via conformalised subset selection ([7]).

## 5. Novelty scoping (this is the priority issue)

The chair asked whether the P4 story adds anything new. Reading:

**Fannjiang et al. 2022 [4] "Conformal prediction under feedback
covariate shift for biomolecular design."** Prior art directly on the
P4(b) territory:
- Introduces Feedback Covariate Shift as the formal name for
  design-induced $\widetilde P_{X;\mathcal D} \ne P_X$.
- Proves finite-sample coverage under FCS with density-ratio weights
  (their Theorem 1).
- Explicitly for **biomolecular design** (fluorescent proteins,
  AAV capsids in their examples).
- Notes the same vacuity mode I identify (confidence-set inflation
  as designs move off-support).

**Boger et al. 2025 [5] "Functional protein mining with conformal
guarantees."** Prior art on the CRC-for-protein-selection territory:
- Applies conformal risk control [1] to protein homology retrieval.
- User-specified FDR and FNR loss levels.
- Prospectively annotates genes in JCVI Syn3.0 with 39.6% hit rate at
  $\alpha = 0.10$.
- Sits in the same "selection with finite-sample guarantee" methodology
  that P4 claims novelty for.

**Boitreaud et al. 2025 [6] "Zero-shot antibody design in a 24-well
plate."** Prospective antibody validation but by empirical ranking,
not a distribution-free guarantee.

**Verdict on novelty.** As a statistical method, P4 is **not novel** —
CRC (Angelopoulos et al. 2022), covariate-shift conformal (Tibshirani
2019, Barber 2023), and FCS for biomolecular design (Fannjiang 2022)
between them cover every mathematical statement P4 makes. The only
*conjunctions* that remain unoccupied, to the best of the reading here,
are combinations of methodology + application scope + preregistration
mode:

1. **CRC applied to antibody design specifically** (Boger et al.
   handled function prediction, not antibody design; Fannjiang et al.
   handled fluorescent proteins and AAV, not antibodies).
2. **CRC applied to the specific two-panel developability × pose-judge
   selection rule of `Engine/07`** (nobody else has this rule).
3. **Prospective preregistered wet-lab validation** of a CRC-thresholded
   antibody call (Boitreaud validates prospectively but uses ranking,
   not CRC).

Even these conjunctions must be phrased as *dated, scoped* claims
("first application of CRC-thresholded selection to a preregistered
antibody design campaign", *not* "novel statistical framework").

**Recommendation to the chair.** Reword the P4 novelty claim in
`prop_statements.md` and everywhere it recurs in the docs to:

> "The Omniverso designable-call rule uses the CRC framework of
> Angelopoulos et al. 2022 [1] with the added structural hypothesis
> that the two-panel $(\ell_f, \ell_r)$ selection is indexed by a
> scalar nested family. For prospective (novel-antigen) campaigns
> where the joint density ratio $W = \|dQ/dP\|_\infty$ may be large,
> the guarantee degrades as in §2 above, and — where the FCS
> weights of Fannjiang et al. 2022 [4] can be computed for the
> Omniverso design algorithm — those weights should be used to
> recover exact $\alpha$-level control. The novelty of this section
> is the *application* to preregistered antibody-campaign selection
> with the specific two-panel rule of `Engine/07`, not the
> statistical framework, which is prior art."

If even this scoped application-level claim conflicts with prior art
I have not read (Fannjiang's follow-ups, or antibody papers I have
missed), withdraw it entirely and phrase P4 as "we adopt the
CRC-under-FCS framework of [1,4] for our selection rule."

## 6. Composition with P1(b) and P2(b) (context only)

The prop_statements.md composition C chains P1(b), P2(b), P4. For the P4
side of the chain, the contribution is:
$$\mathbb E_Q[L_{\mathrm{test}}] \;\le\; W\alpha \;+\;\text{(bias from
P1b)}\;+\;\text{(bias from P2b)}.$$
The composition stays non-vacuous only when $W\alpha +$ other terms
$< B_L$. Given the vacuity threshold $W < 10$ already dominates, the
chain adds nothing to the vacuity regime — if $W \ge 10$ the entire
chain is vacuous regardless of P1/P2.

## 7. What I could not prove

- **Whether $W = \|dQ/dP\|_\infty$ is bounded at all for a novel-antigen
  campaign.** Empirical claim about the design pipeline, not
  mathematical. The bound is conditional on $W < \infty$; positive
  mass of $Q$ outside supp($P$) gives $W = \infty$.
- **An FDR-control (conditional) guarantee via CRC alone.** CRC controls
  the marginal joint-event rate, not FDR. Route via LTT [3] or
  conformalised subset selection [7]; those are separate theorems, not
  corollaries of P4.
- **A weighted-CRC or FCS guarantee with an *estimated* $\widehat w$.**
  Fannjiang et al. [4] assume $v(X; \mathcal D)$ is either known
  in closed form (their exact case) or estimated with its own error
  budget; propagating estimation slack into the P4(b) bound is out of
  scope of P4.
- **The exact LTT bound for Omniverso's two-panel selector**, which
  would need the joint distribution of $(\ell_f, \ell_r)$ under LTT's
  grid — separate open problem.
- **Novelty against literature I have not read.** I have scanned the
  three prior-art references named by the chair plus what is in
  `documentation/literature/full-text/`; there may be additional
  antibody-specific conformal-selection work I missed.

## References

1. Angelopoulos AN, Bates S, Fisch A, Lei L, Schuster T. Conformal Risk
   Control. arXiv:2208.02814, 2022. Local corpus:
   `documentation/literature/full-text/conformal-risk-control_2208.02814.md`.
2. Tibshirani RJ, Foygel Barber R, Candès E, Ramdas A. Conformal
   Prediction Under Covariate Shift. Advances in Neural Information
   Processing Systems, vol. 32, 2019.
3. Angelopoulos AN, Bates S, Candès EJ, Jordan MI, Lei L. Learn Then
   Test: Calibrating Predictive Algorithms to Achieve Risk Control.
   Annals of Applied Statistics 2025 (doi:10.1214/24-aoas1998).
4. Fannjiang C, Bates S, Angelopoulos AN, Listgarten J, Jordan MI.
   Conformal prediction under feedback covariate shift for biomolecular
   design. Proc. Natl. Acad. Sci. USA 119(43):e2204569119, 2022
   (doi:10.1073/pnas.2204569119).
5. Boger RS, Chithrananda S, Angelopoulos AN, Yoon PH, Jordan MI,
   Doudna JA. Functional protein mining with conformal guarantees.
   Nature Communications 2025 (doi:10.1038/s41467-024-55676-y).
   Local corpus: `documentation/literature/full-text/boger-functional-
   protein-mining.md`.
6. Boitreaud J, et al. Zero-shot antibody design in a 24-well plate.
   bioRxiv 2025 (doi:10.1101/2025.07.05.663018).
7. Jin Y, Candès EJ. Selection by prediction with conformal p-values.
   Journal of Machine Learning Research 24(244):1–41, 2023.
8. Barber RF, Candès EJ, Ramdas A, Tibshirani RJ. Conformal Prediction
   Beyond Exchangeability. Annals of Statistics 51(2):816–845, 2023.
   arXiv:2202.13415.

Verification script: `verify-p4.py` in this directory (results in
`verify-p4.json`).
