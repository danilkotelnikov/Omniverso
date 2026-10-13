## Evaluation protocol {#sec_s3}

The evaluation protocol of the full system is a set of gates. A gate is a pass-or-fail test with a fixed population, statistic, threshold and sample size. The registry holds 53 gates. All limits below are design values that are fixed before any evaluation. A change made after an outcome is read counts as exploratory analysis and cannot clear a confirmatory gate. The base model is evaluated only by its training diagnostics (reconstruction error, residue cross-entropy and flow loss), which make no claim about model quality.

Supplementary Figure S6 draws the fixed-horizon record (panel a), one decision taken from it (b) and a sequential trace with the rule for production gates (c and d). The text follows the order of the protocol: the record, the registered gates, the sample-size rules and the validation levels.

**The fixed-horizon record.** A gate is a promise written before the data exist. It says what is counted, what is measured, how uncertainty is handled and which result counts as failure. Writing it first stops a favourable result from choosing its own test. A consumer is one use of evidence. A chirality rate, an antigen-shuffle contrast, a panel-level false-discovery proportion and a co-folding score are four consumers with four records. The record of consumer $k$ has eight fields:

$$
\mathcal E_k=(\mathcal P_k,\mathcal U_k,n_k,T_k,I_k,\alpha_k,\tau_k,\mathcal M_{\mathrm{mult},k}).
$$

- $\mathcal P_k$, the population: the objects tested and the rule that samples them.
- $\mathcal U_k$, the independent unit: what counts as one observation.
- $n_k$, the terminal sample size: the number of units, fixed in advance.
- $T_k$, the statistic: the number computed once, at $n_k$.
- $I_k$, the uncertainty procedure: the fixed-horizon interval or test.
- $\alpha_k$, the error level: the declared error probability, between 0 and 1.
- $\tau_k$, the threshold: the limit, and the direction in which failure lies.
- $\mathcal M_{\mathrm{mult},k}$, the multiplicity rule: the correction across the arms of one gate.

The index $k$ matters because population, unit and loss differ between consumers. The independent unit is what is resampled. Residues of one domain, or designs against one antigen cluster, are not independent, so they enter through a domain-level or cluster-level unit. The statistic is computed once, at the committed $n_k$, with no early look and no optional stopping. The configuration accepts a positive integer for the evaluation horizon and the panel size and rejects the value `auto`.

A worked example shows why the bound decides and the point estimate does not. Suppose a gate commits 200 independent domains and a ceiling of 0.10 on the rate of domains with at least one registered chirality failure. Let $K$ be the number of failing domains. If every domain fails independently with the same probability $p$, then $K$ is binomial with $n=200$. The one-sided upper limit at error level $\alpha$ is a quantile of a beta distribution:

$$
I_\beta(k,n;\alpha)=\operatorname{Beta}^{-1}(1-\alpha;\,k+1,\,n-k)\ \ (k<n),\qquad I_\beta(n,n;\alpha)=1 .
$$

This is the exact Clopper–Pearson limit [@clopper1934use]. For every $p$ it lies above $p$ with probability at least $1-\alpha$. With 18 failures the point estimate is $18/200=0.09$, and the limit at $\alpha=0.05$ is $\operatorname{Beta}^{-1}(0.95;\,19,\,182)\approx0.131$. The limit is above the ceiling, so the gate fails although the point estimate is below it. Twelve failures give a limit of 0.0954 and thirteen give 0.1014. At most twelve failures in 200 therefore clear the ceiling.

Some gates weight their units. For predetermined weights $w_i\ge0$ with $\sum_i w_i>0$ and losses $\ell_i\in[0,1]$, the weighted risk and the effective sample size are

$$
\widehat R_w=\frac{\sum_i w_i\ell_i}{\sum_i w_i},\qquad
n_{\mathrm{eff}}=\frac{\left(\sum_i w_i\right)^2}{\sum_i w_i^2}.
$$

Weights 2, 1 and 1 on losses 0, 1 and 1 give $\widehat R_w=0.5$ and $n_{\mathrm{eff}}=16/6\approx2.67$. The effective size measures how concentrated the weights are. An interval may use it in place of the sample size only when the theorem behind that interval allows the substitution.

Three populations keep their roles apart. Historical data fit the model and serve exploration. Held-out calibration objects set thresholds, calibration maps and interval procedures. Generated outputs, made after the generator, the guide, the selector and the compute policy are frozen, are the only population on which a claim about the generator is read.

Sequential evidence is a separate interface (Supplementary Figure S6c and d). It needs a declared family of null distributions, a filtration $\mathcal F_t$ (everything observed up to step $t$) and a stake chosen from $\mathcal F_{t-1}$ before the next observation. Each factor $e_t\ge0$ must satisfy $\mathbb E_P[e_t\mid\mathcal F_{t-1}]\le1$ for every $P$ in the null family. The running product $E_t=\prod_{j\le t}e_j$, with $E_0=1$, is then a nonnegative test supermartingale. Under the null, the chance that it ever reaches $1/\alpha$ is at most $\alpha$ [@ramdas2023gametheoretic].

Factors 1.2, 0.8 and 1.1 give the capital path 1.2, 0.96 and 1.056. The arithmetic is a trace, and the validity comes from the conditional-expectation condition. A family of valid terminal e-values may enter the e-BH procedure under that procedure's conditions [@wang2022false]. The registered gates read fixed-horizon statistics only. F-AV and F-J7 test the sequential code on simulated streams and are diagnostics.

Every claim in a report also sits in an evidence row that binds five fields before any outcome is read. The hypothesis names the claim class and its population. The comparator is the unguided, null, shuffled or baseline arm. The metric is the terminal statistic with its unit. The uncertainty field holds the one-sided bound, the error level and the multiplicity rule. The refuting condition says what would contradict the row.

**The registered gates.** The 53 gates have identifiers that begin with F-. By family they are: foundations 3, substrate 2, conditioning 4, interface-JEPA 10, steering 6, maturation 6, judge 7, coverage 7, immunoglobulin 4, and liability and glycan 4. {{REF:tab_s03_registry}} lists them in registry order. Cohort sizes list the sampled objects; the independent resampling unit is specified separately for each gate. Where the margin of a limit depends on a comparator, it is fixed before evaluation and written as such.

| Gate | What is tested | Acceptance rule |
|---|---|---|
| F-Gphi | Decoder-metric guidance against a Euclidean control: decoded clashes and bond-geometry violations at matched binding enrichment | Lower bound of the paired relative reduction ≥ 0.20; 500 designs |
| F-AV | Sequential-evidence code on simulated null and displaced streams (diagnostic) | Upper 95% limit on the exclusion rate ≤ 0.15; 200 streams per arm, horizon 2,000 |
| F-CHI | Chirality and improper-dihedral statistics of decoded all-atom structures against a PDB reference | Rate limits ≤ 0.5%; KS distance ≤ 0.10; 1,000 plus 500 decodes, reference ≥ 200 structures |
| F-KEY | Partially latent interface against an explicit all-atom baseline: CDR-H3 recovery, decoded-versus-refolded RMSD and contacts | Non-inferiority margin, RMSD ceiling and contact floor fixed before evaluation; ≥ 200 complexes |
| F-DIV | Flow-density arithmetic (traces, step doubling) on synthetic vector fields | Property tests PT-29 to PT-31 pass at registered tolerances; no dataset |
| F-CB | Dependence on the true antigen: substitution, decoy, removal and renumbering controls | Margin for each control fixed before evaluation |
| F-MI | Condition-matched contrastive score per residue (a diagnostic, not a mutual-information bound) | Lower limit ≥ 0.20 nats per residue |
| F-EPI | Epitope precision, coverage and their harmonic mean on predicted complexes | Three floors fixed before evaluation; 1,000 designs |
| F-CYC | Cycle-consistency accuracy on same-antigen, different-epitope pairs, by antigen-fold stratum | Every stratum lower bound ≥ 0.70; 2,000 pairs, ≥ 100 per stratum |
| F-J1a | Size of the cognate-versus-decoy score gap, per head | Per-head margin fixed before evaluation; ≥ 200 designs, 10 decoys each |
| F-J1b | Cognate-versus-decoy AUC, per head | Lower limit ≥ 0.80; as F-J1a |
| F-J1c | Permutation test of the same gap, per head | p ≤ 0.001 with 99,999 permutations; as F-J1a |
| F-J2 | Triage recall of co-folding hits at a fixed judge budget | Recall ≥ 0.90 at triage ratio 0.15; gain ≥ +0.10 over each comparator; 1,500 survivors |
| F-J3 | Latent variance, covariance and task gain against a nominated comparator | Variance floor, covariance ceiling and task margin fixed before evaluation; ≥ 200 complexes |
| F-J4 | Effect of adding a head's score on the external judge's target-versus-decoy margin | Lower limit of the margin change ≥ 0; 2,000 target-decoy pairs |
| F-J5 | Violation rate of the head's lower interval on an exchangeable holdout | Upper limit ≤ β + ε, both fixed before evaluation |
| F-J6 | Residual dependence between head errors and judge errors | Residual correlation ≤ 0.30; score correlation ≤ 0.60; information ≤ 0.10 nats; recall leak ≤ 0.05; ≥ 200 complexes, ≥ 500 survivors, 5% of rejects |
| F-J7 | Crossing frequency and delay of a diagnostic recurrence on simulated streams (diagnostic) | No threshold; ≥ 1,000 streams |
| F-J8 | Polyreactivity transfer from single-domain to paired-Fv format | Paired-Fv AUROC lower limit ≥ 0.70; AUROC ratio lower limit ≥ 0.85; ≥ 300 constructs per format |
| F-SPEC | Negative-design steering: decoy-margin gain without loss on the on-target judge | Decoy-margin floor and on-target tolerance fixed before evaluation; 1,000 paired designs |
| F-UGAP | Agreement of 8-particle and 256-particle steering ensembles on bounded functionals | Upper endpoint ≤ 0.5 reference standard deviations; 100 contexts |
| F-TTS | Offline comparison of an evidence-allocated schedule with the fixed schedule (diagnostic) | Enrichment@50 gain ≥ 0.10; diversity ≥ 0.80 of the fixed schedule; 12 antigens × 200 designs per arm |
| F-ENT | Entropic reweighting (η > 0) against η = 0 | Three margins fixed before evaluation |
| F-MN | Min-norm multi-objective correction against fixed weights | Hypervolume margin and per-objective tolerances fixed before evaluation |
| F-Dev | Fidelity and effect of the soft developability relaxation | Fidelity, error, disagreement and safeguard limits fixed before evaluation; 1,000 paired designs |
| F-MAT | Maturation yield, whole-complex rank correlation, humanness and developability minima | Yield margin and two score floors fixed before evaluation |
| F-M4 | Edit-budget fidelity and monotonicity of the budget map | Deviation ≤ max(1, 0.2k) for budget k; 300 parents per length decile |
| F-M5 | Edit targeting by somatic-hypermutation motifs | Descriptive; no threshold |
| F-M6 | Reversion towards germline: humanness gain and affinity retention | Humanness gain ≥ 0.05; affinity fraction ≥ 0.90; no new liability; ≥ 100 parents |
| F-M7 | New CDR liabilities among accepted variants | Upper limit ≤ 0.02; 500 variants |
| F-M8 | Offline comparison of an evidence-allocated maturation schedule (diagnostic) | Yield gain ≥ 0.08; edit-count deviation ≤ max(1, 0.2k); ≥ 200 parents |
| F-JUDGE | Multi-seed judge with reranker against native co-folder confidence, random order and a physics ranker | Against native confidence: DockQ gain ≥ +0.05 and enrichment@50 gain ≥ +0.10; smaller gains against random order and a physics ranker; ≥ 200 targets |
| F-BAI | Bad-admission incidence of the pose-admission screen | Upper limit ≤ 0.10; 1,000 designs |
| F-IND | Rank association between judge residuals and steering-surrogate residuals | Absolute Spearman correlation ≤ 0.25, failure side 0.35; 500 designs |
| F-C1 | Ranking-trained reranker against a pointwise reranker | DockQ gain ≥ +0.01; enrichment gain ≥ +0.02; 200 targets |
| F-C2 | Epitope-registration test on seeded off-epitope and on-epitope designs | Off-epitope rejection ≥ 0.90; on-epitope rejection ≤ 0.10; ≥ 100 per arm |
| F-C3 | State-discrimination margin for targets with two resolved states | AUC lower limit ≥ 0.70; ≥ 30 target-binder pairs |
| F-C4 | Offline replay of adaptive pose-search scheduling | Admission incidence ≤ 0.10; cost cut ≥ 30%; DockQ within 0.02; enrichment within 0.05; 600 cases |
| F-COV | Leave-one-cluster-out coverage gap of the specificity panel | Gap ≤ 0.20 on both arms; 1,000 designs in ≥ 8 clusters |
| F-DIL | Sensitivity of the reported risk to a deliberately diluted panel | Upper limit ≤ 0.02 on the risk scale; 300 designs, ≥ 3 clusters |
| F-ORAC | Agreement between the assay-trained polyspecificity oracle and docking | Divergence upper limit ≤ 0.15; positive rank-correlation lower limit; 200 pairs, ≥ 60 assay-labelled |
| F-BIN | Displacement and direction reversal among competition-positive pairs over a concentration series | Displacement fraction ≤ 0.15; reversal fraction ≤ 0.10; ≥ 40 pairs |
| F-SET | Diversified panels against a coverage-only comparator | False-discovery proportion limit ≤ 0.30; diversity gain ≥ 0.05; 400 designs, ≥ 20 panels, ≥ 8 folds |
| F-SIGN | Whether any grid point meets both tier ceilings | At least one grid point meets both ceilings; 1,000 designs |
| F-DEP | Conditional dependence between steering and measured oracles | Bands at 0.05 and 0.15 nats; 400 labelled designs |
| F-IMGT | IMGT numbering round trip against independent curated labels | Agreement lower limit ≥ 0.995; zero undocumented disagreements; zero out-of-frame indices; ≥ 600 domains |
| F-VHH | Conformance of candidates to a registered scaffold profile | Conformance 1.000 over the whole panel |
| F-LIAB | Liability channel: adjudicated liability rate, affinity retention and charge shift | Margin and direction fixed before evaluation |
| F-CAN | Canonical-class assignment of CDR loops | Descriptive; no threshold |
| F-PAIR | Heavy-light pairing: cognate-versus-shuffled discrimination | Descriptive; no threshold |
| F-IMM | Predicted MHC-II core-load reduction with safeguards on germline identity, pose and affinity | Relative reduction lower bound ≥ 25%; 300 paired designs |
| F-GLY | Whether glycan accessibility predicts antibody contact (conditioning and epitope admission) | Odds-ratio lower bound ≥ 2.0; 120 complexes |
| F-GLY-REF | Glycan shielding as part of the reference measure | Gap-difference upper bound ≤ 0.02 and odds-ratio lower bound ≥ 2.0; 1,000 plus 400 designs |

::: {custom-style="Table Caption"}
{{TAB:tab_s03_registry}} The 53 registered gates with their acceptance rules. Rates, correlations and gains are dimensionless; counts identify the stated designs, targets, panels or folds and are not uniformly independent units. Most bounds are one-sided at the 95% level; F-C1 and the random-order arm of F-JUDGE use higher levels. Abbreviations: AUC and AUROC, area under the receiver operating characteristic curve; KS, Kolmogorov–Smirnov; DockQ, docking model quality score; CDR, complementarity-determining region; MHC-II, major histocompatibility complex class II; PDB, Protein Data Bank.
:::

A gate may have several arms, and each arm has its own statistic, limit and bound. A gate passes only if every one of its arms passes. An arm below its required sample size fails the gate, and the gate is marked underpowered. A gate with no evaluated arm has neither a pass nor a fail. The registry is the only source of limits. Before evaluation, fix each arm's threshold, sample unit, terminal sample size, uncertainty procedure and multiplicity correction.

Each numerical limit is an engineering operating point or a refutation target. For F-IMM, F-GLY, F-GLY-REF and F-IMGT the cited sources fix the method and the inputs and not the acceptance value. A limit is re-examined on a fresh prospective set. F-J1a, F-J1b and F-J1c form one conjunction on one head: they share at least 200 designs with ten nested decoys each, and a head is admitted only if all three pass. F-GLY certifies the glycan shielding score for conditioning and epitope admission. F-GLY-REF certifies its use in the reference measure, and a record that cites F-GLY for that use is invalid.

**Sample size and power.** A pass says little if the test could not have failed. {{REF:tab_s03_power}} shows, for the most common design in the registry, how small a fall each cohort size can detect. The design is a Bernoulli endpoint with a baseline success rate of 0.80, a one-sided exact binomial test at level 0.05 and 80% power.

| Independent units | Smallest detectable rate | Smallest detectable fall |
|---:|---:|---:|
| 50 | 0.632 | 0.168 |
| 100 | 0.686 | 0.114 |
| 200 | 0.726 | 0.074 |
| 300 | 0.737 | 0.063 |
| 500 | 0.753 | 0.047 |
| 1,000 | 0.767 | 0.033 |
| 2,400 | 0.779 | 0.021 |

::: {custom-style="Table Caption"}
{{TAB:tab_s03_power}} Smallest fall in a success rate, from a baseline of 0.80, that a one-sided exact binomial test at level 0.05 detects with 80% power on independent Bernoulli units. Rates are proportions.
:::

With 200 independent Bernoulli units, the test has 80% power at a success rate of approximately 0.726. Smaller departures from 0.80 have lower power. Failure to reject does not establish equivalence or adequate performance. With 1,000 units, a decrease of approximately 3.3 percentage points gives 80% power. The smallest detectable effect is recorded beside each estimated gate. The table covers rates only, and a correlation, an AUC or a quantile needs its own calculation. The sizes count independent units and not designs. F-TTS lists 2,400 designs, but its test resamples 12 antigens, so its independent units are the 12 antigens.

**Validation levels.** Six validation levels order the evidence from arithmetic to biology, and a claim needs evidence at the level that matches it. A derivation shows that units agree and cannot show that a design binds.

1. **Algebra** asks whether shapes, units, masks, signs and limiting cases agree. The evidence is derivations and numerical fixtures.
2. **Component** asks whether one module meets its declared contract. The evidence is cluster-disjoint examples and named gates.
3. **Interface** asks whether producer and consumer agree on type, scale, mask and provenance. The evidence is cross-module fixtures.
4. **System** asks whether a fixed campaign replays from its run record and artefacts.
5. **External** asks whether the frozen system transfers to registered benchmark populations. The evidence is independent complexes, panels or assay units.
6. **Experimental** asks whether selected candidates meet measured biological endpoints. The evidence is predeclared laboratory protocols, which this computational work does not contain.

An arm whose required model or data are missing is recorded as not evaluated, and a value that was not measured is never estimated.
