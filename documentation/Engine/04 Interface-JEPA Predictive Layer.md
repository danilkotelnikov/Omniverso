# Interface-JEPA Predictive Layer

Interface-JEPA is a predictive representation layer for antibody-antigen interfaces.
It reconstructs masked interface targets in latent space and exposes four typed
heads: contact, complex pose, comparative maturation, and generic polyspecificity.
Each head carries its own target schema, calibration cohort, and gate.

The layer acts as critic and conditioner. Molecule generation remains in
[[Engine/01 Generative Substrate]], and each predictive head retains its declared
biological endpoint type.

```mermaid
flowchart TB
    V["Visible context"] --> O["Online encoder"]
    O --> P["Latent predictor"]
    P --> Y["Predicted targets"]
    M["Masked native target"] --> E["EMA target encoder"]
    E --> Z["Stop-gradient targets"]
    Y --> L["JEPA loss"]
    Z --> L
    Y --> H["Typed heads and gates"]
```

The complete training branches, boundary, and frozen consumers are shown in [[figures/prompts/fig-13-model-modules|Figure 13A]].

## 1. Context and target tensors

Let $V_B$ and $V_A$ be antibody and antigen residues in one labelled complex. The
context tensor contains visible residue features, chain identifiers, normalised
coordinates, local frames, and a mask. Pair features are stored separately.

### 1.1 Contact target

For each antibody-antigen residue pair $(i,j)$, define

$$
T^{\mathrm{contact}}_{ij}=
\left[
y_{ij},\ d_{ij}/\ell_0,\ b_{ij},\ o_{ij},\ a_i,\ a_j
\right].
$$

The channels are:

| Channel | Shape | Definition |
|---|---:|---|
| $y_{ij}$ | 1 | heavy-atom contact indicator under registered cutoff $d_c$ |
| $d_{ij}/\ell_0$ | 1 | minimum heavy-atom distance, clipped and dimensionless |
| $b_{ij}$ | $B_d$ | one-hot or soft distance bin |
| $o_{ij}$ | $B_o$ | registered relative-orientation features when both residue frames exist |
| $a_i,a_j$ | 2 | antibody and antigen exposure values with provenance masks |

The tensor has shape $|V_B|\times|V_A|\times(4+B_d+B_o)$. Missing atoms, frames, and
accessibility values carry explicit masks. `experimental_contact`,
`computational_pose`, and `predicted_patch` targets from
[[Engine/02 Antigen Conditioning]] remain separate label types.

### 1.2 Complex target

The complex target augments the contact matrix with residue and relative-pose state:

$$
T^{\mathrm{complex}}=
\left[
H_B,\ H_A,\ T^{\mathrm{contact}},\ R_{BA},\tau_{\mathrm{target}}
\right],
$$

where $H_B$ and $H_A$ are residue tensors, $R_{BA}$ is the registered relative pose
of antibody and antigen after antigen-frame anchoring, and $\tau_{\mathrm{target}}$
records experimental versus computational provenance. The target encoder pools this
tensor into one complex latent and optional interface-patch latents. Every merged
target retains $\tau_{\mathrm{target}}$, so predicted and experimental provenance
remain distinguishable.

> [!example] Two targets from one complex
> A complex with 120 antibody residues and 180 antigen residues produces a contact
> tensor over $21{,}600$ residue pairs. The complex target also contains the residue
> representations and one relative-pose record. A model may reconstruct the contact
> matrix while placing the whole antibody in the wrong orientation; the complex head
> is intended to expose that difference.

## 2. Predictive construction

Let $E_\theta^{\mathrm{ctx}}$ be the online context encoder,
$E_{\bar\theta}^{\mathrm{tgt}}$ the target encoder, $P_\omega$ the predictor, and
$\mathcal M$ a sampled mask. This notation keeps the JEPA encoders distinct from
the master flow field $f_\theta$ in [[Engine/01 Generative Substrate]]. The target parameters use
an exponential moving average:

$$
\bar\theta_{k+1}=\mu_k\bar\theta_k+(1-\mu_k)\theta_k,
\qquad 0<\mu_k<1.
$$

With normalised target latents $h_r$ and predictions $\hat h_r$ at masked units
$r\in\mathcal M$, the primary loss is

$$
\mathcal L_{\mathrm{pred}}=
\frac1{|\mathcal M|}\sum_{r\in\mathcal M}
\left\|\operatorname{norm}(\hat h_r)-
\operatorname{stopgrad}(\operatorname{norm}(h_r))\right\|_2^2.
$$

Two anchors protect information needed by downstream heads:

$$
\mathcal L_{\mathrm{anchor}}=
\lambda_c\,\operatorname{BCE}(\hat y,y)
+\lambda_d\,\operatorname{Huber}(\hat d,d)
+\lambda_r\,\mathcal L_{\mathrm{residue}}.
$$

The complete objective is

$$
\mathcal L_{\mathrm{JEPA}}=\mathcal L_{\mathrm{pred}}
+\mathcal L_{\mathrm{anchor}}+\lambda_v\mathcal L_{\mathrm{var}}
+\lambda_{\mathrm{cov}}\mathcal L_{\mathrm{cov}}.
$$

$\mathcal L_{\mathrm{var}}$ imposes a floor on per-dimension batch standard
deviation; $\mathcal L_{\mathrm{cov}}$ penalizes off-diagonal batch covariance. Their
weights and the EMA schedule are selected on $P_{\mathrm{hist}}$ and frozen before
$P_{\mathrm{cal}}$.

### 2.1 Supervised contrastive option

For label $c_i$, the positive set is
$P(i)=\{p\ne i:c_p=c_i\}$. The supervised contrastive term is

$$
\mathcal L_{\mathrm{supcon},i}=
-\frac1{|P(i)|}\sum_{p\in P(i)}
\log\frac{\exp(z_i^\top z_p/\tau)}
{\sum_{a\ne i}\exp(z_i^\top z_a/\tau)}.
$$

If $P(i)=\varnothing$, the supervised-contrastive summand for item $i$ is omitted
before denominator evaluation. Batches are constructed by antigen/epitope clusters
and the achieved positive count and cluster reuse are reported. The option activates
after improving the appropriate head on a frozen validation set while retaining the
registered antigen-shuffle sensitivity.

## 3. Head contracts

### 3.1 Contact head

The contact head predicts $y_{ij}$, distance bins, and optional orientation channels.
It reports pairwise calibration, precision-recall curves, and contact-map quality by
antigen cluster and label provenance. Its output type is `contact_prediction`.

### 3.2 Complex head

The complex head predicts a `pose_score` for a proposed antibody-antigen structure.
Training may draw on native structures and labelled decoys, with decoy source
retained as a covariate. The head is evaluated for ranking within an antigen and for
cognate discrimination. Separately calibrated assay heads own
`pair_binding_probability` and `affinity_value`.

### 3.3 Comparative maturation head

For two variants $a$ and $b$ measured in the same assay context, let $r_\eta$ be a
scalar score. The Bradley-Terry likelihood is

$$
\Pr(a\succ b)=\sigma(r_\eta(a)-r_\eta(b)),
$$

and the loss is binary cross-entropy against the observed ordering. Ties use a
declared tie model or a preregistered resolution threshold. Training comparisons
share antigen, assay modality, temperature, and construct format.

### 3.4 Generic polyspecificity head

The polyspecificity head predicts the assay response to a polyspecificity reagent.
This is a candidate-level `generic_polyspecificity` endpoint. Calibration uses
isotonic regression fitted on $P_{\mathrm{cal}}$ after the representation and head
are frozen:

$$
\widehat m=\operatorname*{arg\,min}_{m\ \mathrm{nondecreasing}}
\sum_{i\in P_{\mathrm{cal}}}(y_i-m(r_i))^2.
$$

The fitted map, score direction, assay plate normalisation, concentration, and
construct format are stored. Calibration is reported with reliability plots, Brier
score for thresholded outcomes, and absolute error for continuous response. The PSR
original supports the assay's use as a generic developability proxy in its reported
setting.
[Harvey et al., full text](../../literature/full-text/harvey-psr-polyreactivity.md)

## 4. Data partitions and stochastic protocol

The predictive layer follows the distribution split in
[[Engine/03 A-Priori Property Steering]]:

| Split | Use |
|---|---|
| $P_{\mathrm{hist}}$ | representation and head training; hyperparameter selection |
| $P_{\mathrm{cal}}$ | isotonic maps, decision thresholds, frozen empirical intervals |
| $P_{\mathrm{gen}}$ | untouched frozen-generator cohort for shift and admission tests |

Mask draws, decoder samples, and pose seeds are stochastic inputs. Each evaluation
roster binds their counts and seeds. Repeating a candidate under several seeds
produces an `algorithmic_seed_sensitivity` endpoint. Biological replicates are
counted from independent complexes or assay units.

## 5. Fixed-horizon empirical lower score

For a candidate evaluated under $K$ frozen seeds, let scores be
$r_1,\ldots,r_K$. Sort them as $r_{(1)}\le\cdots\le r_{(K)}$ and define

$$
L_{\alpha}^{\mathrm{emp}}=r_{(\lceil \alpha K\rceil)}.
$$

The value is a lower empirical seed quantile for the registered seed roster.
Population coverage uses the independent-complex interval described below. Candidate
ranking may use $L_{\alpha}^{\mathrm{emp}}$ only when every candidate shares the
same seed count and seed-generation rule.

> [!example] Lower empirical seed quantile
> For scores $(0.81,0.62,0.75,0.79,0.55)$ and $\alpha=0.2$, the sorted list is
> $(0.55,0.62,0.75,0.79,0.81)$ and $L_{0.2}^{\mathrm{emp}}=0.55$. This summarizes a
> poor-seed tail. Its endpoint type is `empirical_seed_quantile`; a confidence level
> field is absent.

Biological uncertainty is reported over independent complexes or assay units using a
cluster bootstrap whose resampling unit is stated. The seed quantile and biological
bootstrap answer different questions and occupy separate fields.

## 6. Anti-collapse and antigen-dependence gates

### 6.1 Representation integrity checkpoint

The checkpoint reads per-dimension variance, covariance, target-prediction error,
and anchor reconstruction on held-out clusters. Head evaluation begins once the
representation clears the registered rank and variance floors used by F-J3.

**Variance floor is on the *minimum*, not the median.** [[Engine/00 Mathematical Foundations]]
§5.1 proves that at $\mathcal L_{\mathrm{var}}\le\eta$ and $\mathcal L_{\mathrm{cov}}\le\kappa$
the covariance floor is $\lambda_{\min}(\hat\Sigma)\ge(\tau-d\eta)_+^{\,2}-\delta-\sqrt{(d-1)\kappa}$,
which constrains the minimum per-dimension variance and requires a covariance ceiling. A
half-collapsed representation with $d=256$, $B=4096$ and half the coordinates at variance
$10^{-8}$ carries median diagonal variance $\approx 0.455$ and normalised effective rank
$\approx 0.485$ — both would clear a median-based floor at $v_{\min}\gtrsim 0.1$ and a
rank floor at $r_{\min}\gtrsim 0.25$ — while $\lambda_{\min}(\hat\Sigma)\approx 6.6\times 10^{-9}$
and the rank-collapsed coordinates carry no information (`.xtalk/verify-p1.py::fj3_half_collapse_counterexample`).

F-J3 is tightened accordingly. The variance arm reports the *minimum* per-dimension latent
variance $\min_i[\hat\Sigma]_{ii}$; a covariance ceiling is added on either $\mathcal L_{\mathrm{cov}}\le\kappa_0$
directly or on $\|O\|_F$ where $O$ is the hollow off-diagonal of $\hat\Sigma$. Choosing $(\eta_0,\kappa_0)$
along the [[Engine/00 Mathematical Foundations]] §5.1 feasibility frontier at the target margin $\lambda_0$
is what makes passing F-J3 imply the non-collapse floor of Proposition P1(a)*. The rank arm remains a
diagnostic; the min-variance-plus-covariance conjunction is the load-bearing pair.

### 6.1a Excess-risk bound and the severed prediction bridge

> [!theorem] Proposition P1(b)* (excess-risk bound on bounded loss)
> Let $Y$ be the interface label, $h=E_\theta^{\mathrm{ctx}}(X)$ a deterministic
> measurable function of $X$, and $\ell:\mathcal Y\times\mathcal Y\to[0,M]$ a
> bounded loss of range $M$. Then
> $$
> \inf_{g\ \text{meas. in }h}\!\mathbb E[\ell(g(h),Y)]-\inf_{f\ \text{meas. in }X}\!\mathbb E[\ell(f(X),Y)]\ \le\ M\sqrt{2\,I(X;Y\mid h)}.
> $$
> If for every $x$ the loss is $\sigma^{2}$-sub-Gaussian under $P(Y\mid X=x)$, the
> constant becomes $2\sigma\sqrt{2\,I(X;Y\mid h)}$.

The proof uses value-stability under total variation together with Pinsker's
inequality; when $\ell$ is unbounded (e.g. raw binary cross-entropy) no distribution-free
constant $C_\ell$ exists — the excess risk can be inflated arbitrarily by scaling the
label alphabet. The proposition therefore covers the Huber and clipped-BCE components of
$\mathcal L_{\mathrm{anchor}}$ but not raw BCE without an alphabet bound.

> [!warning] The prediction term does not upper-bound $I(X;Y\mid h)$
> An earlier form asserted that $\mathcal L_{\mathrm{pred}}$ — the target-prediction
> mean-squared error against the EMA target — upper-bounds $I(X;Y\mid h)$. This bridge is
> **severed**. Take $X=(U,Y)$ with $U\perp Y$ under $P$, context encoder $E_\theta(X)=U$
> and an EMA target that produces the same first-coordinate map on every mask. Then
> $\mathcal L_{\mathrm{pred}}=0$ while $I(X;Y\mid h)=I((U,Y);Y\mid U)=H(Y)$, which can be
> made arbitrarily large by scaling the label alphabet. A vanishing prediction loss is
> therefore compatible with arbitrarily large conditional information; the bound of P1(b)*
> remains true, but the JEPA prediction term is not what controls it.

The correct empirical handle on $I(X;Y\mid h)$ in the JEPA objective is the anchor term
$\mathcal L_{\mathrm{anchor}}$: for a probabilistic predictor $\hat p(y\mid h)$ trained
against the label $y$, $\mathrm{BCE}(\hat p(h),y)\ge H(Y\mid h)$ with equality at the Bayes
optimum, so anchor-loss reduction bounds $I(X;Y\mid h)$ up to the irreducible label noise
$H(Y\mid X)$. This is what should be credited when the excess-risk bound is invoked, not
the prediction term.

### 6.2 Antigen-shuffle conjunction (F-J1a, F-J1b, F-J1c)

For each of at least 200 independent designs, score one cognate antigen and ten nested
decoys. Let

$$
D_i=s_i^{+}-\frac1{10}\sum_{k=1}^{10}s_{ik}^{-},
\qquad
d_i=\frac{D_i}{\max(s_{\mathrm{cal},h},\varepsilon)}.
$$

F-J1a requires the lower 95% design-cluster-bootstrap endpoint of
$\operatorname{median}_i d_i$ to meet the registered head-specific margin.
F-J1b requires the lower 95% design-cluster-bootstrap endpoint of paired
cognate-versus-decoy AUC to reach $0.80$.

F-J1c uses the same nested score matrix. Under the preregistered within-design
exchangeable null,

$$
T_{\mathrm{obs}}=\frac1n\sum_iD_i,
\qquad
p_{\mathrm{MC}}=
\frac{1+\#\{T_b\ge T_{\mathrm{obs}}\}}{100{,}000}
$$

from 99,999 seed-fixed joint permutations. Acceptance requires
$p_{\mathrm{MC}}\le10^{-3}$. Restricted permutations encode family, chronology,
repeated-antibody, and batch structure when those variables define the exchangeable
units. Head admission requires all three rows.

### 6.3 Fixed-horizon interval audit (F-J5)

On an untouched exchangeable cluster-disjoint holdout, F-J5 measures the empirical
violation probability of the project lower interval. The one-sided 95% binomial upper
endpoint must be at most $\beta+\epsilon_{\mathrm{cov}}$. The interval remains an
empirical head output; a generator-like stress set receives a separate descriptive
report.

### 6.4 Head-specific calibration checkpoint

Contact calibration, pose ranking, mutation preference, and generic PSR calibration
are four endpoint-specific reports. Each head proceeds to its registered consumer
gate in §7.

### 6.5 Shortcut diagnostic within F-J6

An optional critic estimates antigen-fold recoverability from the predicted antibody
representation after conditioning on contact plan, framework, and gated epitope
chemistry. The report uses critic accuracy or log-loss. Elevated recoverability
triggers a routing ablation, and F-J6 supplies the registered residual-dependence
and recall-leak criteria.

## 7. Engine use and registered gates

| Gate | Endpoint and permitted consumer | Implementation acceptance |
|---|---|---|
| F-J2 | co-fold-hit recall for Complex-JEPA triage | on 1,500 survivors at $\rho_{\mathrm{triage}}=0.15$, recall LCL $\ge0.90$ and improvement LCL $\ge0.10$ over uncertainty-blind and random triage; permitted triage ratio is $0.15$ after acceptance and $1.0$ otherwise |
| F-J3 | representation *minimum-diagonal* variance, covariance ceiling, and task value for the nominated head | on at least 200 untouched complexes, LCL for $\min_i[\hat\Sigma]_{ii}$ meets $v_{\min}$; UCL for $\mathcal L_{\mathrm{cov}}$ (or $\|O\|_F$) meets $\kappa_0$; task-improvement LCL meets $\delta_{\mathrm{task}}$; $(v_{\min},\kappa_0)$ chosen along the [[Engine/00 Mathematical Foundations]] §5.1 feasibility frontier at the target margin. The rank arm remains a diagnostic |
| F-J4 | external target/decoy margin for each production consumer | on 2,000 pairs per head/consumer, the LCL for $\Delta\mathrm{margin}$ is at least zero; accepted head-consumer pairs are enumerated in the run card |
| F-J5 | empirical lower-interval violation | fixed-horizon binomial UCL $\le\beta+\epsilon_{\mathrm{cov}}$ on the untouched holdout |
| F-J6 | triage/steering residual dependence and recall leak | registered UCLs: residual $|\rho|\le0.30$, score $|\rho_{\mathrm{dec}}|\le0.60$, conditional-information diagnostic $\le0.10$ nats, recall leak $\le0.05$ |
| F-J7 | repeated-query recurrence implementation diagnostic | at least 1,000 simulated fixed-regime streams; output is diagnostic and leaves the fixed consultation rule unchanged |
| F-J8 | generic-PSR format transfer from single domain to paired Fv | at least 300 constructs per format, paired-Fv AUROC LCL $\ge0.70$ and paired-Fv/VHH AUROC-ratio LCL $\ge0.85$; the paired-Fv exposure-head weight is active after acceptance and zero otherwise |

- [[Engine/02 Antigen Conditioning]] may consume an admitted contact map or latent
  contact field.
- [[Engine/03 A-Priori Property Steering]] may consume a calibrated, typed head.
- [[Engine/05 Maturation and Modification]] may use the comparative head within the
  same assay context.
- [[Engine/06 Complex Prediction]] may use the complex head as one ranking component
  after oracle-separation checks.
- [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] may use the generic PSR head
  as a candidate-level channel. Pair panels consume a pair-specific oracle.

Every consumer records the representation version, head version, calibration map,
endpoint type, and input domain. A head evaluated outside its admitted target,
antigen, construct, or assay range returns `out_of_scope`.

## 7a. Adaptive selection under a fixed generator

The layer described above scores candidates once. This section specifies the campaign
architecture that reuses it across feedback cycles, and states plainly which part of that
architecture is already published and which part is not.

### 7a.1 What is already published, and the bar it sets

Pairing a generative model with a separately weighted interaction scorer is established
practice, not a contribution of this project. BoltzProt-1 couples "a refined iteration of
BoltzGen's generative model and a novel protein-protein interaction prediction model,
BoltzPPI", and reports that "employing BoltzPPI instead of BoltzGen's standard
structure-prediction confidence metrics to rank nanobody (VHH) designs increases the
confirmed-binder hit rate from 3.3% to 8.0% across 10 novel targets" [5]. The generator is
held fixed across that comparison, so the 2.4-fold change is attributable to ranking alone.

Two consequences follow. First, **8.0% is the operative comparator** for first-binder
discovery on unfamiliar targets, and any claim of improvement is measured against it rather
than against an internal baseline. Second, the two-network topology carries no novelty
budget: what BoltzProt-1 does not do is revise its scorer on measured outcomes, since
BoltzPPI is trained once and frozen. Adaptation across cycles is therefore the only part of
this construction that is open.

The same source reports that 58% of its confirmed binders pass every developability
criterion, against 40% for BoltzGen and 21% for clinical-stage VHH controls [5]. That is a
second comparator on the format this project prioritises, and it is registered separately.

### 7a.2 The comparator that does not apply

A published affinity-ranking result is frequently misread as a discovery-rate comparator and
must not be used as one here. In the AIntibody challenge, "only 9.8-13.8% of all AI
submissions (and 11-50% of the winners) improved upon the cluster control, compared to 39%
for randomly picked clones", and "all but one of the AI prediction strategies were worse than
random picking at identifying high-affinity binders" [6]. That task ranks candidates drawn
from clusters of a selection output, where the control is the most abundant sequence — which,
the same source notes, "despite always being a binder, does not necessarily have the highest
affinity". Every candidate in that pool is already a confirmed binder, so 39% is a rate of
*affinity improvement inside an enriched library*, not a rate of first-binder discovery.

The two quantities have different populations and different denominators. A selection layer
could exceed 39% on affinity ranking and never find a first binder against a novel epitope,
or the reverse. This documentation therefore carries two comparators with separate cohorts
and separate power calculations, and `omniverso-pkg/stages/05_test.py` refuses a run that
conflates them.

### 7a.3 Cycle structure

Five cycles over a fixed generator $G_0$ and an adapting scorer $S_t$, with a per-target,
per-arm budget of 200 candidate assays.

| Cycle | Assays | Selection rule | Scorer state |
|---|---|---|---|
| 1-4 | 40 each | mixture $p_j=\varepsilon u_j+(1-\varepsilon)q_j$ | $S_t$ retrained after each cycle |
| 5 | 40 | uniform without replacement from a frozen 2000-candidate shortlist | $S_4$ frozen |

$G_0$ is frozen for the whole campaign and never receives scorer gradients. Before cycle 1,
4096 distinct anchors are generated, 256 in each of 16 strata fixed by CDR3 length and
contact orientation from template geometry and sequence alone — that is, before any scorer
adaptation. Each cycle adds 1024 fresh proposals, 64 per stratum, for at most 9216
pre-assay proposals. Failure to populate the anchor set is a failed architecture
prerequisite and is reported as such; it is not licence to drop strata silently.

Within a cycle the scorer and its scalar calibrators are frozen, 40 unique candidates are
drawn sequentially with each selected candidate removed, and all outcomes are hidden until
selection completes. On the remaining pool with 16 non-empty strata, $u_j$ is uniform over
strata and $q_j\propto\exp(s_t(x)/0.15)$ in the intended-epitope head probability, with
$\varepsilon=0.25$. Exact $p_j$ and $u_j$ are recorded before every draw. There is no
post-draw filtering or substitution: expression and confirmation failures count as zero.

### 7a.4 Why the loop does not close on the scorer's blind spot

A scorer retrained only on candidates it selected can become confidently wrong about the
region it never proposed. The construction blocks that by arithmetic rather than by
observation.

Because $p_j\ge\varepsilon u_j$, every eligible stratum carries probability at least
$0.25/16=1/64$ on every draw. Over the $4\times 40=160$ feedback draws, a fixed eligible
region of stratum mass $a$ is missed with probability at most $(1-\varepsilon a)^{160}$; for
one stratum, $a=1/16$ gives $(63/64)^{160}=0.0805$. Strata cannot be emptied by
selection, since 256 anchors exceed the 160 possible removals. The same floor bounds the
importance weights, $u_j/p_j\le1/\varepsilon=4$, so the propensity-weighted objective needs
no clipping and recovers the stratum-balanced risk in expectation for predictable predictors.

**The residual is stated rather than hidden.** A per-stratum miss probability of 0.0805
implies roughly 1.3 of the 16 strata are expected to receive no feedback draw at all in a
campaign. That is a support guarantee, not a coverage guarantee, and it certifies neither
learned accuracy nor the absence of generator collapse before the campaign begins. Raising
$\varepsilon$ or the draw count tightens it at the cost of exploiting the scorer less.

Reward hacking is blocked structurally: $G_0$ and $S_t$ hold disjoint tensors with
independently constructed inputs, scorer-gradient generation and score distillation are
prohibited, the scorer trains on assays that include random-policy failures, an immutable
4096-sequence historical panel penalises drift, and an optimizer step is accepted only if
intended-epitope predictions on that panel move by at most 0.10. A candidate scoring highly
and failing its assay remains a training failure. Only the last two scorer blocks, the eight
heads and the final scale are retrained — 18,880,256 parameters — for 200 steps per cycle on
minibatches balanced one-to-one between historical replay and campaign records.

### 7a.5 The final audit, and why it needs no density ratio

Cycle 5 freezes $S_4$ and its calibrators, takes the top 2000 distinct candidates unassayed
in any arm's feedback cycles, and samples 40 of them uniformly without replacement. Its
sampling rule differs deliberately from cycles 1-4 and asserts no mixture-support property.

Exact hypergeometric inversion then bounds the realised success fraction of that shortlist.
This replaces the prospective covariate-shift construction of
[[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] §6, which is informative only while
the density ratio stays below $B_L/\alpha=10$ and is uninformative at the shift magnitudes a
novel-antigen campaign produces. The inversion contains no density ratio, so shift magnitude
does not enter. Worked instances at $N=2000$, $n=40$: zero successes gives a one-sided 95%
upper bound of $142/2000=0.0710$, which refutes a shortlist fraction of 0.08; seven successes
gives a lower bound of $172/2000=0.0860$.

The bound is deliberately narrow in scope. It covers the realised outcome fraction of that
frozen shortlist. It does not certify the next design, the fitted scorer probability, or any
other target. Audit outcomes cannot tune $S_4$, its intercepts, shortlist membership, or the
confirmation thresholds, and all 40 audit assays count against the 200-candidate budget.

### 7a.6 Registered gates

`F-ADAPT-SUPPORT` fails if any logged draw shows $p_j<\varepsilon u_j$ or if any stratum
empties during feedback. `F-ADAPT-DRIFT` fails if a historical-panel prediction moves by
more than 0.10 across an accepted optimizer step. `F-ADAPT-AUDIT` fails if audit outcomes are
found in any scorer or calibrator fit. `F-ADAPT-COMPARATOR` fails if a reported rate is
compared against the wrong denominator of §7a.2. Exceeding 8.0% on its own does not
establish superiority to a contemporaneous reference and is not accepted as such.

## 8. Evidence register

| Topic | Stored original | Approved endpoint and consumer | Implementation acceptance |
|---|---|---|---|
| generic polyspecificity reagent response | [1] | candidate-level assay target and developability context | pair-specific off-target inference |
| cognate-pair structure scoring | [2] | primary comparison context for cognate discrimination | Interface-JEPA head performance |
| JEPA representation design | [3] | context encoder, EMA target encoder, predictor and representation-space target precedent | local antibody-interface targets, collapse controls and F-J1a/b/c plus F-J3 qualification |
| Bradley-Terry assay comparison | project definition | same-assay mutation preference consumed by maturation | matched assay pairs and head-specific calibration |

## Evidence register

This subsection lists the fixed-horizon gate names owned by this chapter that admit or withhold engine capability. Full acceptance criteria are recorded in the corresponding entries under [[Data curation & availability/03 Claim approval]] and their computational endpoints are audited in [[Benchmarking/00 Overview]] and [[Error management/00 Overview]].

- F-J1a/F-J1b/F-J1c antigen-shuffle conjunction
- F-J5 fixed-horizon interval audit
- F-J6 shortcut diagnostic
- Head-specific calibration checkpoint
- Representation integrity checkpoint

## Recent related work — v13 integration

The following primary sources were integrated in the v13 literature reconciliation. Each source is bound to the specific claim class of this chapter above; scope and reservations remain those of the cited paper and are recorded per-entry in `literature/FULL-TEXT-OBSERVATIONS.md`.

Clin-JEPA co-trains an LLM-based encoder and a 92M-parameter latent trajectory predictor under a shared joint-embedding predictive objective, using an EMA target encoder to supply stop-gradient targets during autoregressive rollout. Over a 48-hour latent rollout horizon on MIMIC-IV ICU trajectories, the co-trained predictor registers -15.7% drift while baseline and ablated configurations diverge across a +3% to +4951% range. The resulting online encoder geometry separates deteriorating from stable patient cohorts by a 4.83x displacement ratio, compared with ≤2.62x for baseline encoders lacking joint predictor training. The same co-trained backbone attains mean AUROC 0.851 on the ICareFM Early Event Prediction benchmark (+0.038 vs baseline average) and 0.883 on eight binary risk tasks (+0.041 vs baseline average) without per-task fine-tuning. These findings support the Omniverso claim that a JEPA-style latent predictor with an EMA target encoder, as instantiated in the Interface-JEPA predictive layer's online encoder / latent predictor / EMA target architecture, stabilizes predictive rollout and yields discriminative latent representations for downstream typed heads [4].

## References

1. Author list recorded in local corpus header. Polyreactivity assay reagent for antibody profiling. Local corpus: [harvey-psr-polyreactivity.md](../../literature/full-text/harvey-psr-polyreactivity.md). Note: locally held preprint; external DOI could not be verified in this build.

2. Author list recorded in local corpus header. Discriminating cognate and shuffled antibody-antigen pairs by ipTM. Local corpus: [smorodina-iptm-cognate-discrimination.md](../../literature/full-text/smorodina-iptm-cognate-discrimination.md). Note: locally held preprint; external DOI could not be verified in this build.

3. Assran M, Duval Q, Misra I, Bojanowski P, Vincent P, Rabbat M, et al.. Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture. 2023. arXiv:2301.08243 Local corpus: [i-jepa_2301.08243.md](../../literature/full-text/i-jepa_2301.08243.md).

4. Yang Y, Arora M, Zhang R, Abed B, Kim J, Choudhary T, et al. Clin-JEPA: A Multi-Phase Co-Training Framework for Joint-Embedding Predictive Pretraining on EHR Patient Trajectories. 2026. arXiv:2605.10840 Local corpus: [clin-jepa_2605.10840.md](../../literature/full-text/clin-jepa_2605.10840.md).

5. Author list recorded in the local corpus header. BoltzProt-1: Towards Efficient De Novo Binder Design with Good Developability. bioRxiv. 2026. doi:10.64898/2026.06.23.733997.

6. Erasmus MF, Ferrara F, Teixeira AAR, et al. AIntibody: a blinded, prospective benchmark of in silico antibody discovery anchored to experimental data. Nat Biotechnol. 2026. doi:10.1038/s41587-026-03238-6.
