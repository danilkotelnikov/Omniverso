# Cross-Reactivity Coverage-Gap Instrument

The instrument is a fixed-horizon measurement of panel-relative cross-
reactivity. The result is a vector of required-target misses, forbidden-target hits,
generic polyspecificity, panel coverage, and generator-shift diagnostics. Every
value binds to one panel manifest, one oracle family, one construct format, and one
assay protocol.

The instrument reports modelled or measured risk relative to the named panel. Its
scientific scope is the panel manifest, reference measure, oracle, construct, and
assay protocol carried by the record.

```mermaid
flowchart TB
    C["Campaign and target"] --> M["Signed panel manifest"]
    X["Candidate X"] --> O["Pair-specific oracle"]
    M --> O
    O --> R["Required misses and forbidden hits"]
    X --> P["Generic PSR channel"]
    P --> G["Generic polyspecificity"]
    R --> H["P_hist · P_cal · P_gen reports"]
    G --> H
```

Signed-panel calibration and its portfolio consumers are shown in [[figures/prompts/fig-11-risk-portfolio|Figure 11D]].

## 1. Objects and types

Let $X$ be a candidate, $A^+$ its intended antigen, and

$$
\Pi=\Pi_{\mathrm{req}}\ \dot\cup\ \Pi_{\mathrm{forbid}}
$$

a signed panel whose two sets are disjoint. Panel construction is candidate-agnostic
and consumes campaign context in addition to the target antigen. Inputs include
campaign indication, route of administration, intended species, target family,
reference proteome, tissue-exposure rules, isoform policy, and available structures.

| Object | Type | Meaning |
|---|---|---|
| $o_{\mathrm{pair}}(X,\pi)$ | `pair_binding_probability` or assay response | pair-specific interaction for candidate $X$ and named panel member $\pi$ |
| $o_{\mathrm{pose}}(X,\pi)$ | `pose_score` | geometric plausibility of a proposed pair |
| $o_{\mathrm{PSR}}(X)$ | `generic_polyspecificity` | candidate-level response to a polyspecificity reagent |
| $R_{\mathrm{panel}}(X)$ | `panel_risk` | weighted summary over a frozen panel and pair oracle |

The generic PSR endpoint has domain $X$ and flags broadly sticky candidates. The
pair oracle has domain $(X,\pi)$ and populates $o_{\mathrm{pair}}(X,\pi)$. The
stored PSR study supports the candidate-level assay interpretation in its reported
setting.
[Harvey et al., full text](../../literature/full-text/harvey-psr-polyreactivity.md)

Pose scores also remain separate. The stored cognate-discrimination study documents
the limited specificity information in co-folder confidence for its evaluated
nanobody-antigen benchmark. [Smorodina et al., full text](../../literature/full-text/smorodina-iptm-cognate-discrimination.md)

## 2. Panel manifest

Each member $\pi_k$ contains:

- sign: `required` or `forbidden`;
- tier and scientific rationale;
- protein/peptide identifier, release, isoform, species, and sequence checksum;
- structure source, model/state identifier, and residue map when a structure is used;
- exposure class and evidence provenance;
- epitope or surface-patch construction rule;
- reference mass $\nu_k$ and sampling probability $q_k$ when sampled; and
- pair oracle compatibility and assay availability.

### 2.1 Campaign profiles

| Profile | Required tiers | Forbidden tiers | Scope note |
|---|---|---|---|
| `SYSTEMIC_HUMAN` | intended target; declared pharmacology-species orthologs | accessible human paralogs, membrane/extracellular and secreted self proteins | intracellular proteins are descriptive unless assay exposure makes them relevant |
| `LOCAL_DELIVERY` | intended target; declared orthologs | tissue-exposed local surfaces and systemic spillover set | tissue and route must be named |
| `REAGENT_ANTIBODY` | intended analyte and desired orthologs | sample-matrix proteins, common homologs, linear peptide controls | assay matrix defines exposure |
| `INTRACELLULAR_DELIVERY` | intended intracellular target | intracellular and extracellular safety panels | delivery vehicle and compartment are part of the profile |
| `PAN_FAMILY` | operator-listed paralogs/orthologs | remaining family members and self panel | required breadth uses the required-miss endpoint |

An undeclared paralog sign is a configuration error. The reference proteome,
subcellular-location source, release date, and filtering code are part of the manifest.
Thus the self panel can be reproduced even when the biological catalogue changes.

### 2.2 Tier construction

The panel may include:

- target orthologs and pharmacology-species proteins;
- paralogs with related local surfaces;
- membrane and extracellular human proteins;
- secreted proteins relevant to systemic exposure;
- isoforms, cleavage products, and registered antigen states; and
- linear peptide windows for assays that measure linear recognition.

Linear peptides, folded proteins, and computational surface patches cover different
interaction modes and retain different tier labels. A peptide-negative result
applies to the registered linear-recognition tier; folded-protein assays cover
conformational recognition.

## 3. Pair-specific losses

Let $p_k=o_{\mathrm{pair}}(X,\pi_k)\in[0,1]$ be a calibrated pair-binding probability
under one assay family. For thresholds $\lambda_f$ and $\lambda_r$, define

$$
\ell_f(X)=\sum_{k\in\Pi_{\mathrm{forbid}}}
w_k^{f}\,\mathbb 1[p_k>\lambda_f],
$$

$$
\ell_r(X)=\sum_{k\in\Pi_{\mathrm{req}}}
w_k^{r}\,\mathbb 1[p_k\le\lambda_r],
$$

where weights are non-negative and sum to one within each sign. $\ell_f$ is a
forbidden-hit mass and decreases as $\lambda_f$ rises. $\ell_r$ is a required-miss
mass and increases as $\lambda_r$ rises. Separate thresholds make the opposing
monotonicities explicit.

For an oracle that returns a continuous assay response, the threshold and direction
use that assay's units. Different assay modalities remain
separate loss channels unless a predeclared measurement model maps them to a common
endpoint.

> [!example] Signed risk
> A forbidden panel has weights $(0.5,0.3,0.2)$ and hit indicators $(0,1,1)$, giving
> $\ell_f=0.5$. A required ortholog panel has weights $(0.7,0.3)$ and miss indicators
> $(0,1)$, giving $\ell_r=0.3$. Reporting both values preserves the distinction between
> off-target binding and missing intended breadth.

### 3.1 Sampled panels and reference weights

If panel members are sampled from proposal $q$ to approximate reference measure
$\nu$, the self-normalised estimate is

$$
\widehat\ell_f(X)=
\frac{\sum_{k=1}^{K_f}(\nu_k/q_k)\,
\mathbb 1[p_k>\lambda_f]}
{\sum_{k=1}^{K_f}\nu_k/q_k}.
$$

The support condition $q_k>0$ wherever $\nu_k>0$ is checked before scoring. The
implementation computes $W=\sum_k\nu_k/q_k$ and returns
`zero_total_importance_weight` when $W=0$, before normalised weights or
$K_{\mathrm{eff}}$ are evaluated. For $W>0$, the report prints raw ratios,
normalised weights, maximum weight, and

$$
K_{\mathrm{eff}}=\frac1{\sum_k w_k^2}.
$$

$K_{\mathrm{eff}}$ describes weight concentration for the realized panel. Precision
is estimated from repeated panel draws and candidate-level resampling; coverage is
reported from the manifest fields in §7.

Finite self-normalised estimates can be biased. The uncertainty report therefore
includes repeated, independently seeded panel draws when the sampling frame permits,
as well as the variation across independent candidates. The two sources of variation
are stored separately.

## 4. Fixed-horizon threshold selection

For calibration candidates $X_1,\ldots,X_n\sim P_{\mathrm{cal}}$, define

$$
\widehat R_f(\lambda_f)=\frac1n\sum_{i=1}^{n}\ell_f(X_i;\lambda_f),
\qquad
\widehat R_r(\lambda_r)=\frac1n\sum_{i=1}^{n}\ell_r(X_i;\lambda_r).
$$

The run card fixes finite grids $\Lambda_f,\Lambda_r$, empirical ceilings
$\alpha_f,\alpha_r$, a cluster-bootstrap construction, and a deterministic tie-break.
The acceptable set is

$$
\widehat\Lambda_{\mathrm{emp}}=
\{(\lambda_f,\lambda_r):
U_f^{\mathrm{boot}}\le\alpha_f,
\ U_r^{\mathrm{boot}}\le\alpha_r\}.
$$

$U^{\mathrm{boot}}$ is a cluster-bootstrap upper interval endpoint. The report states
the resampling unit and number of resamples. The endpoint type is
`fixed_cohort_empirical_risk`; its permitted consumer is threshold selection on
$P_{\mathrm{cal}}$. The stored conformal-risk-control original supplies a distinct
risk-control construction for a future profile with its own assumptions. [3] The
underlying conformal-prediction framework — a distribution-free calibration procedure
that assigns a nonconformity score to each held-out example and inverts the empirical
quantile to obtain a prediction set with finite-sample marginal coverage at level
$1-\alpha$ under exchangeability — is documented in the Angelopoulos and Bates
tutorial and defines the vocabulary this chapter relies on (nonconformity score,
calibration set, marginal coverage, distribution-free guarantee) as well as the
covariate-shift and class-conditional extensions the $P_{\mathrm{cal}}\to P_{\mathrm{gen}}$
report is disciplined against. [7]
[Angelopoulos et al., full text](../../literature/full-text/conformal-risk-control_2208.02814.md)
[Angelopoulos and Bates, full text](../literature/gentle-intro-conformal-prediction_2107.07511.md)

An empty acceptable set returns `empirical_grid_empty` with the conflicting tiers.
$P_{\mathrm{gen}}$ uses the threshold selected from the frozen calibration grid.

### 4.a Conformal risk control for the designable call (Proposition P4)

The §4 rule as stated selects thresholds by an empirical upper interval on
$P_{\mathrm{cal}}$. The distribution-free finite-sample guarantee of Angelopoulos
et al. 2022 [3] is stronger and requires a nested scalar family. This section
records what is proved, its four hypotheses, and the exact form of the threshold.

> [!theorem] Proposition P4(a) (marginal false-designable rate control)
> Let $L_1,\dots,L_{n+1}:\Lambda\to[0,B_L]$ be the exchangeable per-example losses
> $L_i(\lambda)=\mathbb 1[X_i\in\widehat{\mathcal D}_\lambda]\cdot\mathbb 1[Y_i=1]$ under the four hypotheses
> **(H1)** each $\lambda\mapsto L_i(\lambda)$ is right-continuous;
> **(H2)** each is non-increasing in $\lambda$;
> **(H3)** $\sup_\lambda L_i(\lambda)\le B_L$ almost surely and there is $\lambda_{\max}\in\Lambda$ with $L_i(\lambda_{\max})\le\alpha$ almost surely;
> **(H4)** $(L_1,\dots,L_{n+1})$ is exchangeable.
> Set
> $$
> \widehat\lambda=\inf\Bigl\{\lambda\in\Lambda:\ \widehat R_n(\lambda)\le\alpha-\tfrac{B_L-\alpha}{n}\Bigr\},
> \qquad
> \widehat R_n(\lambda)=\tfrac1n\sum_{i=1}^{n}L_i(\lambda).
> $$
> Then $\mathbb E[L_{n+1}(\widehat\lambda)]\le\alpha$.

The equivalent form $\tfrac{n}{n+1}\widehat R_n+\tfrac{B_L}{n+1}\le\alpha$ is the
CRC rule of Angelopoulos et al. 2022 [3] Theorem 1. Executable check: `.xtalk/verify-p4.py`
reports realised risk $0.0994$ against $\alpha=0.10$ at $n_{\mathrm{cal}}=1000$, $R=400$
replicates, well within Monte-Carlo standard error.

**Right-continuity (H1) fixes the admission convention.** Take $\widehat{\mathcal D}_\lambda=\{X:s(X)>\lambda\}$
with strict inequality; a left-continuous convention breaks Theorem 1 by an
arbitrary amount (`.xtalk/proof-p4.md` §1 counterexample: at a jump point of $L_i$
the CRC infimum is attained on the wrong side and realised risk is $1$ against
target $0.2$).

> [!warning] The two-threshold rule of §3–§4 is not a scalar nested family
> Monotonicity (H2) is the load-bearing hypothesis. The forbidden loss $\ell_f$
> is non-increasing in $\lambda_f$ but the required-panel loss $\ell_r$ is
> non-decreasing in $\lambda_r$, so the joint object $\widehat{\mathcal D}_{(\lambda_f,\lambda_r)}$
> indexed by two independent thresholds fails (H2). Running CRC on the 2-D
> $(\lambda_f,\lambda_r)$ family with any non-monotone reparameterisation
> $\lambda\mapsto(\lambda_f(\lambda),\lambda_r(\lambda))$ voids the guarantee
> — 69 upward jumps in the empirical loss over 400 grid points on the
> sinusoidal reparameterisation counter-example (`.xtalk/verify-p4.py::run_monotonicity_check`).

Two admissible constructions restore nesting:

- **Preregistered monotone scalar path.** Fix a curve $t\mapsto(\lambda_D(t),\lambda_J(t))$
  with $\lambda_D$ non-decreasing and $\lambda_J$ non-increasing (or another
  preregistered choice such that the joint admission set is nested in $t$).
  Then $L_i$ is monotone in $t$ and Proposition P4(a) applies with $\lambda=t$.
- **Scalar-collapse rule.** Fix a strictly increasing scalar summary $s(S_D,S_J)$
  (for instance $s=\min(S_D,S_J)$ or $s=w_D S_D+w_J S_J$ at fixed positive weights)
  and admit $\widehat{\mathcal D}_\lambda=\{X:s(X)>\lambda\}$.

When the campaign refuses to collapse to a scalar, the multi-index route is
Learn-then-Test (Angelopoulos et al. [8]): a finite $(\lambda,\alpha)$ grid is
tested simultaneously and the accepted subset carries an FWER-controlled
guarantee at an added $\delta$ budget. LTT drops (H2) entirely and applies to
FDR-style risks; it is the route to take when a scalar nesting cannot be
registered.

> [!warning] P4(a) controls a marginal joint-event rate, not the §6.2 conditional FDR
> The loss $L=\mathbb 1[\text{called}]\cdot\mathbb 1[Y=1]$ gives
> $\mathbb E[L_{\mathrm{test}}(\widehat\lambda)]=\Pr(\text{called AND false-designable})\le\alpha$
> — an efficiency metric on the candidate pool. The §6.2 cohort report
> $\widehat R_{f,\mathrm{selected}}=\sum_i S(X_i)\ell_f(X_i)/\sum_i S(X_i)$
> is the *conditional* false-designable rate among selected designs
> ($\mathrm{FDR}$). These quantities can differ by an arbitrary factor: at
> a very conservative threshold every called design might be bad while the
> marginal joint rate stays below $\alpha$. The threshold rule as registered
> cannot simultaneously advertise CRC control and report conditional FDR;
> pick one or route through LTT with FDR-as-risk, or through the conformalised
> subset selection of Jin & Candès [9] which controls FDR under exchangeability
> by construction.

### 4.b Prospective covariate shift (Proposition P4(b))

Prospective campaigns freeze a new generator (§5.1), so the test point does not
share a distribution with $P_{\mathrm{cal}}$. Let $Q$ be the deployment
distribution and $w=\mathrm dQ/\mathrm dP$ the joint density ratio.

> [!theorem] Proposition P4(b) (naive-CRC risk under joint shift)
> Under Hypotheses (H1)–(H4) of P4(a) applied to $P$-calibration draws and
> $Q\ll P$ with $W:=\mathrm{ess\,sup}_P w<\infty$, the CRC threshold $\widehat\lambda$
> chosen on $P_{\mathrm{cal}}$ satisfies
> $$
> \mathbb E_{(X_{n+1},Y_{n+1})\sim Q}[L_{n+1}(\widehat\lambda)]\ \le\ \min(W\cdot\alpha,\ B_L).
> $$

The proof is a single change-of-measure step: $\mathbb E_Q[\phi]\le W\,\mathbb E_P[\phi]$
for any non-negative $\phi$, applied to $\phi=L(x,y;\widehat\lambda)$, then P4(a) on the
$P$-integral. This is the *joint* shift bound; the tighter covariate-only form
of Angelopoulos et al. 2022 [3] Proposition 2 uses $w(x)=\mathrm dQ_X/\mathrm dP_X$
and additionally requires $Q(Y\mid X)=P(Y\mid X)$, which does not hold when the
antigen shifts and $Y$ is defined by pair-binding under the deployment antigen.

**Vacuity threshold.** The bound is vacuous — no better than the trivial $L\le B_L$
— whenever
$$
W\ \ge\ \frac{B_L}{\alpha}.
$$
At $B_L=1$ and $\alpha=0.10$ this is $W\ge 10$. Beyond that ratio the guarantee
cannot restrict false-designable rate at all. The bound is empirically tight
below the vacuity threshold: at $\gamma\in\{0.05,\dots,1.0\}$ mixture shift with
$W\in\{1.12,\dots,3.33\}$, realised naive-CRC risk matches $W\alpha$ within a
fraction of a percent (`.xtalk/verify-p4.py::run_joint_shift`).

**Weighted CRC recovers control under *pure* covariate shift.** When the
Fannjiang et al. 2022 [10] weights $v(X;\mathcal D)$ can be computed for the
Omniverso design procedure and $Q(Y\mid X)=P(Y\mid X)$ holds, the weighted CRC
threshold delivers realised risk at or below $\alpha$ across shift strengths
$\delta\in\{0,\dots,1.5\}$ with $W\in\{1,\dots,5\times 10^{6}\}$
(`.xtalk/verify-p4.py::run_pure_covariate_shift` reports $0.099,0.098,0.101,0.099,0.098,0.098,0.104$).
The claim is recovery of a valid risk bound, not equality at $\alpha$: the
guarantee is $\le\alpha$, not $=\alpha$; the realised value fluctuates within
MC standard error.

### 4.1 F-SIGN: signed-grid feasibility

F-SIGN evaluates every point in the preregistered two-dimensional
$(\lambda_f,\lambda_r)$ grid on 1,000 signed-panel evaluation designs. Acceptance
requires at least one grid point to meet both internal empirical tier ceilings. Its
permitted consumer is the fixed threshold selector. An empty accepted set blocks panel
export and records the tier-wise losses and uncertainty at every tested point.

## 5. Three distributions

The instrument separates model development, calibration, and deployment-like
evaluation:

| Distribution | Contents | Permitted use |
|---|---|---|
| $P_{\mathrm{hist}}$ | historical antibodies and labelled pairs | train or compare oracles; exploratory leave-cluster-out analysis |
| $P_{\mathrm{cal}}$ | frozen candidates independent of final threshold evaluation | fit calibration maps and choose empirical thresholds |
| $P_{\mathrm{gen}}$ | untouched candidates from one frozen generator, guide, selector, and panel profile | measure generator-shift risk and final admission behaviour |

Historical binders describe $P_{\mathrm{hist}}$ transfer among historical clusters.
The deployment gap is measured on $P_{\mathrm{gen}}$:

$$
g_f=\widehat R_f^{\mathrm{gen}}(\widehat\lambda_f)
-\widehat R_f^{\mathrm{cal}}(\widehat\lambda_f),
\qquad
g_r=\widehat R_r^{\mathrm{gen}}(\widehat\lambda_r)
-\widehat R_r^{\mathrm{cal}}(\widehat\lambda_r).
$$

Both gaps have cluster-bootstrap intervals based on the actual campaign sampling
unit. The identity
$\widehat R^{\mathrm{gen}}=\widehat R^{\mathrm{cal}}+g$ is an identity for the two
sampled cohorts. The accompanying interval uses their registered campaign sampling
units.

### 5.1 Frozen-generator cohort

Before $P_{\mathrm{gen}}$ is collected, freeze:

- generator and decoder versions;
- antigen and scaffold profiles;
- steering heads and gains;
- candidate-selection rule and sample budget;
- panel manifest and pair oracle;
- threshold grids and all statistical code; and
- assay protocol and missing-data rule.

The cohort includes every selected candidate, including synthesis, expression, or
assay failures according to the preregistered rule. Outcome-selected removal would
change the estimand.

## 6. Candidate and cohort reports

### 6.1 Candidate report

One candidate report contains:

$$
\mathcal R(X)=
(\ell_f,\ell_r,o_{\mathrm{PSR}},K_{\mathrm{eff}},
\text{panel coverage},\text{oracle status}).
$$

The two panel losses are defined for the named manifest and oracle. Generic PSR is
reported in its adjacent typed field.

### 6.2 Cohort report

For a frozen candidate selector $S(X)$, report:

$$
\widehat y_{\mathrm{select}}=\frac1n\sum_i S(X_i),
$$

$$
\widehat R_{f,\mathrm{selected}}=
\frac{\sum_i S(X_i)\ell_f(X_i)}{\sum_iS(X_i)},
\qquad
\widehat R_{r,\mathrm{selected}}=
\frac{\sum_i S(X_i)\ell_r(X_i)}{\sum_iS(X_i)}.
$$

When $\sum_iS(X_i)=0$, the conditional risks have status
`undefined_zero_selection`. Selection yield is reported alongside every conditional
risk.

## 7. Panel coverage

Panel risk is accompanied by coverage fields:

| Field | Definition |
|---|---|
| `tier_count` | members per tier before and after deduplication |
| `reference_mass_covered` | $\sum_{k\in\mathrm{realized}}\nu_k$ when the sampling frame is finite and normalised |
| `sequence_cluster_coverage` | represented clusters divided by eligible clusters |
| `structure_coverage` | fraction with compatible structural inputs |
| `assay_coverage` | fraction with pair-specific assay or calibrated oracle support |
| `unknown_exposure_fraction` | reference mass with unresolved exposure classification |
| `K_eff` | realized weight concentration diagnostic |

`reference_mass_covered` has status `unavailable_open_frame` for an open-ended or
incompletely enumerated self-proteome frame. A numerical value requires a finite,
normalised sampling frame.

### 7.1 Local-neighbourhood diagnostic

The decoder graph in [[Engine/00 Mathematical Foundations]] may define similarity
weights from candidate $X$ to historical designs:

$$
w_i(X)=\frac{\exp[-d_{\mathcal G}(X,X_i)/h]}
{\sum_j\exp[-d_{\mathcal G}(X,X_j)/h]},
\qquad
n_{\mathrm{eff}}(X)=\frac1{\sum_iw_i(X)^2}.
$$

The local historical risk $\sum_iw_i(X)\ell(X_i)$ is descriptive. Its endpoint type
is `historical_neighbourhood_support`; generator support requires a separately fitted
density-ratio model. The record attaches encoder, graph, bandwidth, and threshold
versions.

## 8. Oracle separation

### 8.1 Admissible pair oracle

A pair oracle must consume both $X$ and $\pi$, predict a named binding endpoint, and
be calibrated on held-out pair labels. Required fields include assay family,
construct format, antigen class, concentration or kinetic protocol, calibration map,
and input-domain limits.

Workflow-separated docking may contribute a `pose_score` channel. It stays separate
from pair binding. Generic PSR stays separate from both.

### 8.2 Multiple oracles

Two oracles may be combined when they measure the same endpoint under compatible
conditions and a measurement model defines the combination. Numerical averaging
requires common units and calibration. Pose and binding oracles remain as two fields
in the report.

### 8.3 F-ORAC: rectified common-scale comparison

F-ORAC compares the assay-trained polyspecificity oracle with workflow-separated
docking only after the registered rectifier maps both outputs to one declared panel-
risk scale. Generic PSR and pair-specific scores retain their source endpoint fields
throughout this calculation. On 200 design-panel pairs, including at least 60 assay-
labelled pairs, acceptance requires the one-sided 95% UCL of the mean absolute
rectified difference to be at most $0.15$ and the lower confidence limit for Spearman
rank correlation to exceed zero. The permitted consumer is a combined rectified risk
summary; pair-specific binding, generic PSR, and pose consumers continue to read their
own typed fields.

The rectified summary is an aggregate comparison endpoint. A qualified pair oracle
continues to supply $o_{\mathrm{pair}}(X,\pi)$, and `pose_score` remains a geometry
endpoint.

### 8.4 Dependence diagnostic (F-DEP)

Agreement between steering and measurement oracles is reported on an assay-labelled
subset through raw agreement, residual correlation after conditioning on observed
outcome, and conditional mutual information
$\widehat I(o_{\mathrm{steer}};o_{\mathrm{meas}}\mid Y)$. F-DEP fixes the estimator,
covariates, bootstrap procedure, and 400-design cohort before evaluation. The one-
sided UCL is reported against diagnostic bands of $0.05$ and $0.15$ nats. Its permitted
consumer is shared-error investigation; the risk bound retains its original value.

## 9. Dilution and finite-panel checks

### 9.1 F-DIL: reference measure resampling

Create a nominal panel and a deliberately diluted panel from the same finite sampling
frame and reference measure. The diluted proposal over-represents the lowest-mass tier
under $\nu$ by the registered factor $\kappa_{\mathrm{dil}}=5$. Over the same 300
calibration designs, compute

$$
\widehat R=\frac1n\sum_{i=1}^{n}\widehat\ell(X_i),
\qquad
\widehat R_{\mathrm{dil}}=\frac1n\sum_{i=1}^{n}
\widehat\ell_{\mathrm{dil}}(X_i),
\qquad
\Delta_{\mathrm{dil}}=|\widehat R_{\mathrm{dil}}-\widehat R|.
$$

F-DIL reads the paired-bootstrap one-sided 95% UCL of
$\Delta_{\mathrm{dil}}$. Acceptance requires the UCL to be at most $0.02$. The report
also includes maximum weight and $K_{\mathrm{eff}}$ for both panels. Its permitted
consumer is the tier-weighted aggregate; a criterion miss leaves per-tier risks and
panel composition in the report.

### 9.2 Panel-support implementation check

The check requires positive proposal probability wherever reference mass is positive,
weight concentration within the registered ceiling, and an admitted pair oracle path
for every numerically scored member. A tier that misses any requirement receives
status `unsupported_panel_tier` and remains outside the aggregate.

## 10. Risk-under-shift acceptance

F-COV evaluates leave-one-cluster-out coverage gaps for the forbidden tier and its
required-tier mirror form on 1,000 calibration designs distributed across at least
eight disjoint held-out antigen clusters. The run card fixes the calibration ceilings
$\alpha_f$ and $\alpha_r$, grids, tie rule, and cluster partition before scoring.
For held-out cluster $c$, fit
$\widehat\lambda_f^{(-c)},\widehat\lambda_r^{(-c)}$ by the §4 fixed-grid rule using
only designs outside $c$. If $n_c$ designs belong to $c$, compute

$$
\bar\ell_{f,c}
=\frac1{n_c}\sum_{i:X_i\in c}
  \ell_f(X_i;\widehat\lambda_f^{(-c)}),
\qquad
\bar\ell_{r,c}
=\frac1{n_c}\sum_{i:X_i\in c}
  \ell_r(X_i;\widehat\lambda_r^{(-c)}).
$$

For $C$ held-out clusters, the empirical LOCO gaps are

$$
\widehat g_{\mathrm{LOCO},f}
=\frac1C\sum_{c=1}^{C}\bar\ell_{f,c}-\alpha_f,
\qquad
\widehat g_{\mathrm{LOCO},r}
=\frac1C\sum_{c=1}^{C}\bar\ell_{r,c}-\alpha_r.
$$

Both losses are weighted sums in $[0,1]$ and can be fractional. For each held-out
cluster, the statistic therefore uses thresholds selected without that cluster and
averages only its held-out losses. A one-sided 95% cluster-bootstrap endpoint then
resamples the $C$ rows
$(\bar\ell_{f,c},\bar\ell_{r,c})$ as whole antigen-cluster units. If
$U_f^{\mathrm{LOCO}}$ and $U_r^{\mathrm{LOCO}}$ are the resulting upper endpoints for
the two mean losses, define

$$
U_{g,f}=U_f^{\mathrm{LOCO}}-\alpha_f,
\qquad
U_{g,r}=U_r^{\mathrm{LOCO}}-\alpha_r.
$$

Acceptance requires $U_{g,f}\le g_{\max}$ and $U_{g,r}\le g_{\max}$ for
$g_{\max}=0.20$. The evidence tuple records one held-out antigen cluster as
$\mathcal U_k$, the number of held-out clusters as $n_k$, and the 1,000 designs as
nested observations rather than independent units. Its permitted consumer is panel
export. The $P_{\mathrm{cal}}$-to-$P_{\mathrm{gen}}$ gaps in §5 remain separately
reported deployment diagnostics.

| Registered gate | Positive endpoint type | Permitted consumer | Implementation acceptance |
|---|---|---|---|
| F-SIGN | signed-grid feasibility | fixed threshold selector | a nonempty acceptable grid on 1,000 designs |
| F-COV | LOCO tier gap | panel export | both signed arms have cluster-bootstrap gap UCL $\le0.20$ |
| F-DIL | diluted-panel risk difference | tier-weighted aggregate | paired UCL $\le0.02$ at $\kappa_{\mathrm{dil}}=5$ on 300 designs |
| F-ORAC | rectified inter-oracle agreement | combined rectified risk summary | MAE UCL $\le0.15$ and Spearman LCL $>0$ |
| F-DEP | conditional-dependence diagnostic | shared-error investigation | estimator and UCL reported against the $0.05/0.15$-nat bands on 400 labelled designs |
| Development yield check | selection and assay yield | campaign reporting | denominators and missingness rule present |
| Panel-support check | reference/proposal support | tier aggregation | positive support, bounded weights, and compatible pair oracle |

## 11. Selected binder sets and epitope bins

The off-target panel $\Pi$ contains antigens or surfaces used to evaluate one
candidate. A selected binder set
$\mathcal B=\{X_1,\ldots,X_m\}$ contains candidates chosen for a portfolio. These are
different axes and use different names in code.

For a competition matrix $B_{ij}$ measured under a fixed assay protocol, the primitive
is the **directed competition graph** $G=(\mathcal X, E)$, where each edge carries the
observed relation — blocks, displaces, or sandwiches — together with the concentration,
orientation, threshold, and replicate handling under which it was measured. The graph is
the stored object. Competition is not an equivalence relation: antibodies at closely
adjacent or minimally overlapping epitopes displace one another, so a measured pattern
$B(X_a,X_b)=B(X_b,X_c)=1$ with $B(X_a,X_c)=0$ is a normal observation and admits no
partition into classes [11]. Taking connected components would assert competition between
$X_a$ and $X_c$ that the assay measured as absent, which can discard a compatible cocktail
member; taking singletons would discard the two competition relations that were observed.

An **epitope bin** is therefore a derived view, never a primitive, and requires a named
partition rule stated in the run card. Two rules are registered: `fingerprint_equality`
places two candidates in one bin only when their full blocking fingerprints over the
delivered panel are identical, and `complete_linkage` applies complete-linkage clustering
to the symmetrized edge weights at a registered cut height. Bin-conditional reporting
names which rule produced the partition. A bin is panel-relative under either rule:
adding binders can split an existing bin. Structural epitope overlap and assay competition
are stored separately, and the graph edges and their uncertainty are retained for cocktail
selection regardless of which partition rule a consumer requests.

### 11.1 F-BIN: concentration-series bin validation

F-BIN reruns every competition-positive ordered pair over at least four concentration
points spanning two orders of magnitude, and records the directed relation for each pair
rather than a symmetrized verdict. Because competition is not transitive, F-BIN also
requires the partition rule — `fingerprint_equality` or `complete_linkage` with its cut
height — to be named in the run card before the panel is binned, and it reports the count
of intransitive triples $(X_a,X_b,X_c)$ with $B(X_a,X_b)=B(X_b,X_c)=1$ and
$B(X_a,X_c)=0$. A non-zero count is an expected observation, not a failure; it is a
failure only if the run card claims a partition the graph does not support, which is any
run reporting bins without a named rule. On at least 40 ordered pairs, acceptance
requires the one-sided 95% UCL for displacement-attributable pairs to be at most
$0.15$ and the UCL for concentration-extreme direction reversals to be at most
$0.10$. Bin-conditional reporting additionally requires at least eight delivered
panel members. The permitted consumer is the competition-bin stratification.

Portfolio selection commits the production size $N$ before candidate scores are read,
then optimises target coverage and non-redundancy subject to each candidate's
panel-risk gates:

$$
\max_{\mathcal B\subseteq\mathcal C,\ |\mathcal B|=N}
F_{\mathrm{coverage}}(\mathcal B)
\quad\text{subject to}\quad
\ell_f(X)\le\alpha_f,\quad \ell_r(X)\le\alpha_r
\ \forall X\in\mathcal B.
$$

An empty size-$N$ feasible family returns the typed
`INFEASIBLE_PORTFOLIO` outcome with the failed panel-risk and assembly constraints.

The final assembled mixture is also assayed to measure competition, avidity, and
formulation interactions at product level.

### 11.2 F-SET: delivered set diagnostic

F-SET evaluates 400 designs across at least eight leave-one-cluster-out folds and 20
delivered panels. For a delivered diversified panel $\mathcal B$, define the
candidate-level forbidden-tier assay event. Each
$y_k^{\mathrm{assay}}$ is first mapped to the registered orientation in which a
larger value means stronger binding:

$$
Y_f(X)=\mathbb 1\!\left[
\exists k\in\Pi_{\mathrm{forbid}}:
y_k^{\mathrm{assay}}(X)>\tau_k^{\mathrm{assay}}
\right].
$$

The assay family, response direction, member-specific threshold, replicate rule and
treatment of missing or failed assays are fixed in the panel manifest before panel
selection. The empirical set-level false-discovery proportion is

$$
V(\mathcal B)=\sum_{X\in\mathcal B}Y_f(X),
\qquad
\operatorname{FDP}(\mathcal B)
=\frac{V(\mathcal B)}{1\vee|\mathcal B|}.
$$

Here $1\vee|\mathcal B|$ means the larger of $1$ and the delivered set size, so an
empty delivered set has a defined denominator. The separately reported delivery
yield prevents an empty or undersized set from appearing successful.

For sequence diversity, let $K_{80}(\mathcal B)$ be the number of clusters obtained
from the delivered IMGT-numbered CDR-H3 sequences under the registered 80% identity
clustering rule. Define

$$
D_{80}(\mathcal B)
=\frac{K_{80}(\mathcal B)}{1\vee|\mathcal B|}.
$$

Each diversified panel $\mathcal B_{\mathrm{div}}$ is paired with a deterministic
non-diversifying comparator $\mathcal B_{\mathrm{base}}$ selected from the same
candidate pool at the same committed size under the same hard feasibility rules. The
comparator maximizes the registered coverage objective without the diversity term;
candidate-identifier order resolves ties. The panel-level diversity improvement is

$$
\Delta D_{80}
=D_{80}(\mathcal B_{\mathrm{div}})
-D_{80}(\mathcal B_{\mathrm{base}}).
$$

Within each held-out antigen fold, average the panel-level FDP and paired
$\Delta D_{80}$ values. The fixed-horizon bootstrap resamples whole held-out folds,
keeping all panels and designs from a fold together. Thus
$\mathcal U_k$ is one held-out antigen fold, $n_k$ is the number of folds, and the 20
panels and 400 designs are nested observations. F-SET reads the upper 95% endpoint
$U_{\mathrm{FDP}}$ and lower 95% endpoint $L_{\Delta D}$. Its diagnostic targets are

$$
U_{\mathrm{FDP}}\le\tau_{\mathrm{FDP}}=0.30,
\qquad
L_{\Delta D}\ge0.05.
$$

The evidence tuple stores $\tau_{\mathrm{FDP}}$ directly; it is separate from the
signed-risk ceilings $\alpha_f,\alpha_r$ and the evidence error level $\alpha_k$.
The permitted consumer is the optional diversification step.

## 12. Implementation record

The release artifact stores:

- panel manifest checksum, builder version, reference-proteome release, and profile;
- all member identifiers, signs, tiers, weights, proposal probabilities, and support
  flags;
- pair oracle version, endpoint type, assay mapping, calibration map, and threshold;
- generic PSR result and assay conditions in a separate field;
- $P_{\mathrm{hist}}$, $P_{\mathrm{cal}}$, and $P_{\mathrm{gen}}$ manifests;
- all fixed-horizon grids, seeds, missingness rules, and resampling units;
- candidate losses, cohort risks, yields, panel-coverage fields, and shift gaps; and
- every gate result, including all typed availability and support states.

## 13. Evidence register

| Topic | Stored original | Approved endpoint and consumer | Implementation acceptance |
|---|---|---|---|
| generic PSR endpoint | [1] | candidate-level generic polyspecificity context | pair-specific panel binding |
| co-folder confidence and specificity | [2] | source-scoped cognate-discrimination limitation | validated pair-binding oracle for deployment panels |
| fixed-horizon risk-control theory | [3] | marginal expected-risk control for exchangeable, non-increasing, right-continuous losses satisfying the source bounds and endpoint condition | a frozen generator-selected population and a verified mapping to every theorem assumption |
| non-exchangeable shift model | project definition | descriptive $P_{\mathrm{cal}}$/$P_{\mathrm{gen}}$ gap | admitted density-ratio model, outcome-transport assumptions, and primary method original |
| antibody-antigen benchmark domain shift | [4] | source-specific public/proprietary benchmark context | an assayed Omniverso $P_{\mathrm{gen}}$ cohort |
| proteome and tissue annotations | project definition | versioned project-manifest requirement | official database snapshots and action-specific terms records |
| pair-specific self-proteome assay | project interface | pair oracle record schema | primary experimental panel with matched candidate-antigen pairs |

## Evidence register

This subsection lists the fixed-horizon gate names owned by this chapter that admit or withhold engine capability. Full acceptance criteria are recorded in the corresponding entries under [[Data curation & availability/03 Claim approval]] and their computational endpoints are audited in [[Benchmarking/00 Overview]] and [[Error management/00 Overview]].

- F-SIGN signed-grid feasibility
- F-ORAC rectified common-scale comparison
- F-DIL reference measure resampling
- F-DEP dependence diagnostic
- F-BIN concentration-series bin validation
- F-SET delivered set diagnostic

## Recent related work — v13 integration

The following primary sources were integrated in the v13 literature reconciliation. Each source is bound to the specific claim class of this chapter above; scope and reservations remain those of the cited paper and are recorded per-entry in `literature/FULL-TEXT-OBSERVATIONS.md`.

SurfDiff derives residue-level uniqueness and similarity scores from target-only structural and physicochemical comparison, aggregating these into a surface selectivity score that requires no information about the binder's structure, affinity, or chemistry. Across the SARS-CoV-2 receptor-binding domain, surface selectivity scores computed for the COVOX-40 epitope correlate with experimentally measured IC50 fold-changes across viral variants at Pearson R = 0.96, and the approach generalises with a median R = 0.88 across eight additional monoclonal antibodies. This bears on the Cross-Reactivity Coverage-Gap Instrument because it supports the Omniverso claim that panel-relative required-target misses and forbidden-target hits can be estimated from candidate-agnostic, structure/sequence-derived target scoring prior to any binder-specific oracle evaluation [5].

The paper reports that false discovery rate control at α = 0.1 yields hits for 39.6% of un-annotated genes in JCVI Syn3.0 Mycoplasma mycoides, using conformal risk control combined with isotonic regression and Venn-Abers predictors to convert raw similarity scores into calibrated probabilities. The same FDR control at α = .1 retrieves roughly 25% of true positives, while raw Protein-Vec similarity scores for UniProt cluster between .9995 and 1, motivating calibrated thresholds over raw score magnitudes. This bears on the Cross-Reactivity Coverage-Gap Instrument's P_hist, P_cal, and P_gen reports because it demonstrates that a user-specified risk tolerance can be applied post hoc to convert raw pairwise similarity scores from any retrieval model into statistically valid, calibration-set-bound confidence sets [6].

## References

1. Author list recorded in local corpus header. Polyreactivity assay reagent for antibody profiling. Local corpus: [harvey-psr-polyreactivity.md](../../literature/full-text/harvey-psr-polyreactivity.md). Note: locally held preprint; external DOI could not be verified in this build.

2. Author list recorded in local corpus header. Discriminating cognate and shuffled antibody-antigen pairs by ipTM. Local corpus: [smorodina-iptm-cognate-discrimination.md](../../literature/full-text/smorodina-iptm-cognate-discrimination.md). Note: locally held preprint; external DOI could not be verified in this build.

3. Angelopoulos AN, Bates S, Fisch A, Lei L, Schuster T. Conformal Risk Control. 2022. arXiv:2208.02814 Local corpus: [conformal-risk-control_2208.02814.md](../../literature/full-text/conformal-risk-control_2208.02814.md).

4. Author list recorded in local corpus header. SNAC-DB: A structural nanobody and antibody complex database. doi:10.5281/zenodo.15870002 Local corpus: [snac-db.md](../../literature/full-text/snac-db.md). Note: locally held preprint; external DOI could not be verified in this build.

5. Jedlitzke B, Wissett O, Nguyen TH, Ghedin E, Sormanni P. SurfDiff: protein surface profiling for selective or broadly reactive epitope prioritisation in binder and immunogen design. 2025. doi:10.64898/2025.12.23.696170 Local corpus: [surfdiff.md](../../literature/full-text/surfdiff.md).

6. Boger RS, Chithrananda S, Angelopoulos AN, Yoon PH, Jordan MI, Doudna JA. Functional protein mining with conformal guarantees. 2025. doi:10.1038/s41467-024-55676-y Local corpus: [boger-functional-protein-mining.md](../../literature/full-text/boger-functional-protein-mining.md).

7. Angelopoulos AN, Bates S. A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification. arXiv preprint. 2022. arXiv:2107.07511 Local corpus: [gentle-intro-conformal-prediction_2107.07511.md](../literature/gentle-intro-conformal-prediction_2107.07511.md).

8. Angelopoulos AN, Bates S, Candès EJ, Jordan MI, Lei L. Learn Then Test: Calibrating Predictive Algorithms to Achieve Risk Control. 2021. arXiv:2110.01052. Note: not held in local corpus; external identifier only.

9. Jin Y, Candès EJ. Selection by prediction with conformal p-values. Journal of Machine Learning Research. 2023;24(244):1-41. Note: not held in local corpus.

10. Fannjiang C, Bates S, Angelopoulos AN, Listgarten J, Jordan MI. Conformal prediction under feedback covariate shift for biomolecular design. Proceedings of the National Academy of Sciences. 2022;119(43):e2204569119. doi:10.1073/pnas.2204569119. Note: not held in local corpus; external identifier only.
11. Abdiche YN, Yeung AY, Ni I, Stone D, Miles A, Morishige W, et al. Antibodies Targeting Closely Adjacent or Minimally Overlapping Epitopes Can Displace One Another. PLOS ONE. 2017;12(1):e0169535. doi:10.1371/journal.pone.0169535.
