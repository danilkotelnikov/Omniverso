## Evaluation design {#sec_evaluation}

The evaluation design fixes, before any outcome is read, how the data are split, how the system is compared with published work, how evidence is counted and which claims the evidence can carry. {{REF:fig_evidence}} shows it in six panels. Panel a draws the leakage axes, b the temporal holdout against published cut-offs, c the items that a comparison must name, d the six validation levels, e the fixed-horizon record and f the claim boundary. The base model generates no structure, so its logged quantities describe the course of training and do not measure the quality of a design.

{{IMG:fig_evidence}}

### Reporting for the base model {#sec_eval_cycle1}

The training script prints one line on rank 0 after every tenth successful update. The line holds the loss summed over the updates since the previous line, the terms of that loss, the global gradient norm and the mean wall time per update. In the autoencoder stage the terms are the masked coordinate error over present atoms, in nm², the masked residue cross-entropy and the latent penalty, which is 0.01 times the masked mean square of the latent. In the denoiser stage the terms are the coordinate flow loss, in nm², and the latent flow loss. Each is the masked sum of squared residuals divided by the number of present residues and the block width, 3 for coordinates and 8 for the latent. Component means are taken over the successful updates of each logging window.

Shards store coordinates in ångströms. After centring, the code multiplies them by 0.1, so that the networks, the noise and the coordinate losses work in nanometres. The autoencoder reconstruction is reported as a root-mean-square error per coordinate in ångströms. The script averages the coordinate term over the successful updates of each window and converts the mean to a length:

$$
\mathrm{RMSE}_{\text{Å}}=10\sqrt{\mathrm{MSE}_{\mathrm{nm}^2}} .
$$

The square root turns a squared error into a length, and the factor 10 turns nanometres into ångströms. A mean squared error of 0.01 nm² gives 1 Å. The result is an error per coordinate, and the root-mean-square distance over atoms is $\sqrt{3}$ times larger. The mean squared error is averaged over the window before the root is taken, and roots of single complexes are not averaged. The mean runs over all present atoms, including the C-alpha atoms, which the decoder receives as input. Because 1 nm² equals 100 Å², the coordinate term is 100 times smaller than in ångström units for the same structure, and its weight against the cross-entropy depends on the unit.

The minimum population squared-error loss is the expected conditional variance of the target velocity given the noisy state and times [@lipman2022flow]; this term can be zero. Logged losses fluctuate because noise and times are sampled, so each value is a Monte Carlo estimate and the curve is read over windows.

### Comparison with published numbers {#sec_eval_published}

Other systems enter only as published numbers, cited as reported. The design runs no competitor and loads no competitor weight. Published numbers of BoltzGen, for example, can be cited as reported [@stark2025boltzgen].

A published number belongs to one panel, one cut-off, one judge and one success rule, and these differ between papers. {{REF:tab_213_panels}} lists the panels of four published works. {{REF:fig_evidence}}b sets their dates against $T^\ast$ = 2025-01-01, the temporal cut-off of this study ({{SEC:sec_data_leakage}}). A number measured on one of these panels cannot be moved to another. A published panel older than $T^\ast$ is held out of Omniverso training only through the benchmark rule of {{SEC:sec_data_qc}}.

| Source | Panel | Date rule |
|---|---|---|
| Fromm et al. [@fromm2026evaluating] | 110 antibody-antigen complexes | Training cut-off of 30 September 2021, shared by all tested methods |
| FoldBench [@xu2025benchmarking] | 172 antibody-antigen pairs | Entries deposited after 13 January 2023 and before 1 November 2024 |
| SNAC-DB benchmark [@gupta2026mlready] | Public entries | Entries deposited up to 31 March 2025 |
| Origin-1 [@levine2026origin1] | Ten targets, fewer than 100 designs per target | Training on entries released before 1 January 2024 |

::: {custom-style="Table Caption"}
{{TAB:tab_213_panels}} Panels of published works that the design cites: panel size (complexes, pairs or targets) and calendar date rule, as reported by the sources.
:::

Every comparison reports five items beside the published number, once for the source and once for Omniverso. The target set gives the targets, their number and how they were chosen. The cut-off date gives the deposit date after which a test complex counts as unseen, and the training cut-off of each model. The designs per target give the number generated and the number tested or scored. The judge model gives the model that scored the designs, its version and its training cut-off. The success definition gives the metric, its threshold and its unit, and whether it is a computational score or an assay result. A difference in any item is stated next to the comparison. A published number whose protocol cannot be read from its source is not compared.

The base model generates no design, so only size and budget can sit side by side. The denoiser has 153,102,091 parameters, against about 159 M for the published reference denoiser [@didi2026scaling]. That model saw about 374 M training samples, computed from the step counts and batch sizes in its tables ({{REF:tab_103_compute}}). The training budget of the base model follows the rule of {{SEC:sec_training}}. Size and budget say nothing about accuracy.

The panels are not matched, so a comparison cannot establish equal accuracy or a competitive win, and the report makes no paired claim of superiority or non-inferiority. Sampling noise adds a second limit. With 30 targets, the normal-approximation 95% margin near a 50% hit rate is about 18 percentage points, and 200 independent units give about 7 points. A gap on targets that are not shared does not identify a cause. A comparison sentence takes one form: "System S reports a rate of r on its own panel of m targets. The panels are not matched to those of this study."

### Splits and statistical rules for the full system {#sec_eval_later}

**Splits.** Leakage control uses the four axes of {{SEC:sec_data_leakage}} (A1 to A4, thresholds set by the design). Records linked on any axis form one component, and a component goes wholly to training, calibration or test ({{REF:fig_evidence}}a). Records deposited on or after $T^\ast$ leave training with their component ({{SEC:sec_data_leakage}}). Three populations keep roles apart. Historical data fit models. Held-out calibration objects set thresholds. Outputs created after the generator, the selector and the compute policy are frozen are the only population on which a claim about the generator is read. Further routes of leakage are shared interface geometry [@bushuiev2024revealing], overlap with the pretraining corpus of a judge [@hermann2024beware] and group-level links such as lineages and assay plates [@joeres2025data]. A claim that a model has not memorised its answer therefore needs a prospective cohort collected after the model is frozen, as blinded challenges with experimental readouts provide for antibodies [@erasmus2026blinded].

**Fixed-horizon record.** Every gate fixes its evidence record before an outcome is read. The record names the target population and sampling rule, the independent unit, the committed number of units, the statistic, the interval procedure, the error level, the threshold with its failure direction and the multiplicity rule ({{REF:fig_evidence}}e):

$$
\mathcal E_k=(\mathcal P_k,\mathcal U_k,n_k,T_k,I_k,\alpha_k,\tau_k,\mathcal M_{\mathrm{mult},k}).
$$

The statistic is computed once, at the committed $n_k$. Early looks and stopping are not allowed, and sequential methods form a separate research interface with other error rules [@ramdas2023gametheoretic]. A floor reads a lower bound and a ceiling reads an upper bound.

A worked example shows why the bound decides and the point estimate does not. A gate commits 200 independent domains and a ceiling of 0.10 on a failure rate. If 18 domains fail, the point estimate is 0.09. The one-sided 95% exact upper bound is the 0.95 quantile of a beta distribution with parameters 19 and 182:

$$
\widehat R_{200}=\frac{18}{200}=0.09,\qquad \operatorname{Beta}^{-1}(0.95;\,19,\,182)\approx 0.131 .
$$

The bound lies above the ceiling, so the gate fails. The registry of the full system lists 53 gates. Each carries one of four dispositions. A required gate withholds its capability when it fails. A feature-conditional gate removes its feature. A diagnostic gate is reported and cannot admit anything. A not-applicable gate is a checked absence. Supplementary Section S3 lists the gates.

**Sample size.** Take a rate with baseline 0.80 and a one-sided exact binomial test at level 0.05. With 200 independent Bernoulli units, the test has 80% power at a true success rate of approximately 0.726, a drop of 7.4 points. Smaller departures from 0.80 have lower power. Failure to reject does not establish equivalence or adequate performance. With 1,000 units, a decrease of approximately 3.3 percentage points gives 80% power, and with 2,400 units a decrease of approximately 2.1 points does. The record marks an arm whose power at the effect of interest is below 80% as underpowered.

**Endpoint statistics.** Two yields per antigen score the top-ranked designs of an arm. For antigen $i$, arm $m$ and design rank $k\le 5$, let $a_{ikm}=1$ if the design passes every frozen on-target criterion and 0 otherwise, and let a missing design score 0. Let $h_{ikm}=1$ if any member of the off-target panel exceeds the frozen alarm threshold or its evaluation is incomplete. The on-target yield of the top five and the yield that also clears the panel are:

$$
Y^{\mathrm{on}}_{im}=\frac15\sum_{k=1}^{5}a_{ikm},\qquad
Y^{\mathrm{clean}}_{im}=\frac15\sum_{k=1}^{5}a_{ikm}\,(1-h_{ikm}).
$$

The second yield is a computational surrogate and measures no specificity. For the full arm and a comparator, let $\Delta^{\mathrm{on}}$ and $\Delta^{\mathrm{clean}}$ be the means over antigens of the paired differences, and let $L(\cdot)$ be the lower one-sided bound. The acceptance bar is $L(\Delta^{\mathrm{on}})>-0.10$ and $L(\Delta^{\mathrm{clean}})>0$, both required. The margin lets the full arm lose half a passing design per portfolio of five on average, in return for a panel-clean selection.

The bound has level 97.5% on a final panel and 90% on a go or no-go panel, with Holm adjustment across comparisons. A yield takes only six values, so the bound inverts a conservative test, with a bootstrap-t interval as a check. Coverage is simulated on at least 100,000 data sets per scenario before a protocol is frozen.

Panel size sets the power. With a standard deviation of 0.25 for the paired difference and 25 antigens, the standard error is 0.05. Under a normal approximation, a true gain of 0.10 in the clean yield passes its bound 52% of the time and a gain of 0.15 passes 85% of the time. Any new panel needs its own calculation. The comparators in these tests are the own arms of the ablations below, and other groups enter through published numbers only.

### Hypotheses, ablations and validation levels {#sec_eval_hypotheses}

**Hypotheses.** Six hypotheses give the programme its questions ({{REF:tab_213_hyp}}). Each names an estimand, a population and split, a comparator, metrics, a refuting condition, a compute tier and a promotion gate. H5 requires assay-family data.

| Id | Question | Comparator | Refuting condition |
|---|---|---|---|
| H1 | Does the candidate depend on the true antigen? | Framework-only baseline; ungated antigen embedding. Controls: antigen ablation, shuffle, same-antigen epitope swap | A control has a non-positive lower bound, or the framework-only baseline matches the full conditioner on contact quality |
| H2 | Do predicted contact probabilities match observed contacts? | Direct antigen embedding without a contact plan | Calibration slope or error outside the registered limits on a primary split |
| H3 | Does sequence diversity rise without loss of specificity? | Reference decoder, contact-first arm, discrete-sequence arm | Diversity rises while antigen dependence or pose margins fail |
| H4 | Does frame transport add value over C-alpha plus latent transport? | Partially latent flow at matched candidate count and GPU-hours | No lower-bound gain on pose metrics, or a memory or runtime penalty beyond the hardware profile |
| H5 | Do proxy gates track assay outcomes? | Proxy-only triage against an assay-confirmed endpoint | Proxy success with assay failure above the registered ceiling, or a denominator changed after outcomes |
| H6 | Does quality transfer from VHH to paired Fv? | VHH profile, paired-Fv extension | Paired Fv gains on one proxy by breaking pairing, humanness or polyreactivity gates |

::: {custom-style="Table Caption"}
{{TAB:tab_213_hyp}} Hypotheses H1 to H6 with their comparators and refuting conditions.
:::

**Ablations.** Six axes isolate one cause each, and a missing separation on an axis has a stated meaning, so that no arm is read as a general result.

- *Antigen channel:* true antigen, ablation, shuffle and same-antigen epitope swap. A missing gain means that target conditioning is unavailable.
- *Framework shortcut:* full framework, framework dropout and framework only. A missing gain means that antigen evidence is too weak for admission.
- *Contact object:* none, predicted plan, transport-refined plan and contact first. A missing gain means that a miscalibrated plan cannot drive chemistry.
- *Decoder:* continuous latent, discrete sequence and paired Fv. A decoder-specific gain does not transfer across formats.
- *Geometry:* partially latent flow and frame flow. A geometry gain must beat its cost and numerical risk.
- *Evidence mode:* fixed horizon and sequential preview. A preview cannot serve as release evidence.

A failed hypothesis is reported with the split on which it failed and is not averaged into a larger result.

**Validation levels.** A capability enters the manifest of the full system only through evidence at the level that matches its claim ({{REF:fig_evidence}}d). Six levels are used. At the algebra level, shapes, units, masks, signs and limiting cases are checked by derivations and numerical fixtures. At the component level, one module is checked against its declared contract on cluster-disjoint examples with named gates. At the interface level, cross-module fixtures check that producer and consumer agree on type, scale, mask and provenance. At the system level, a fixed campaign is replayed end to end under one configuration. At the external level, the frozen system is tested on registered benchmark populations of independent complexes, panels or assay units. At the experimental level, selected candidates are tested against measured biological endpoints under predeclared laboratory protocols.

For the base-model code the specified checks lie at the algebra level (shapes, masks, units and parameter counts) and at parts of the interface and system levels (shard reader and resume). Two outcome classes are defined. A computational nomination has passed every active computational gate and carries no experimental statement. An experimental release needs a laboratory evidence package.

**Claim boundary.** The boundary holds at every level ({{REF:fig_evidence}}f). Results are computational. A pose score, contact calibration, humanness score, predicted MHC-II rank and generic polyreactivity prediction may rank or quarantine candidates inside their endpoint scope. Binding, affinity, specificity, immunogenicity, aggregation and developability remain assay-family claims, and this manuscript makes none of them for a designed molecule or for the model.
