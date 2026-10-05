# Plate register

The previous visual set contains 62 overview illustrations and 18 documentation diagrams. The publication system consolidates related concepts into sixteen manuscript plates. Compact interface diagrams may remain beside their owning specifications, but they are not exported as duplicate manuscript figures.

## Manuscript plates

| Stable plate | Scientific purpose | Consolidated overview assets |
|---|---|---|
| `fig-01-campaign` | Graphical abstract from registered campaign to fixed-size portfolio | `campaign-storyboard`, selected high-level content from `system-journey` |
| `fig-02-math-language` | Formula anatomy, shapes, probability and density | `formula-anatomy`, `scalar-vector-matrix-tensor`, `probability-density` |
| `fig-03-calculus-metric` | Derivatives, chain rule, optimization language, decoder sensitivity and pullback metric | `function-derivatives`, `chain-rule-jacobian`, `optimization-language`, `decoder-jacobian`, `pullback-metric` |
| `fig-04-state-coordinates` | State schema, residue masks, packing, coordinate profiles and scaling | `context-boundaries`, `campaign-record`, `residue-masks`, `residue-packet`, `pack-scatter`, `coordinate-profiles`, `translation-removal`, `dimension-counting`, `standardization` |
| `fig-05-flow-training` | Deterministic transport, path construction, schedules, loss and sampling | `ode-probability-crowd`, `flow-matching`, `gaussian-path`, `coupling-paths`, `block-loss`, `master-clock`, `flow-training-sampling` |
| `fig-06-decoder` | Causal decoding, discrete dynamics, units and molecular validity | `decoder-factorization`, `decoder-branch-tree`, `decoder-lifecycle`, `change-of-measure`, `sequence-ctmc`, `chirality-torsion` |
| `fig-07-stochastic-density` | Stochastic interpolation, score, divergence and density tracking | `score-sde`, `flow-density-hutchinson` |
| `fig-08-guidance-smc` | Multi-objective guidance, support conditions and particle diagnostics | `mgda-guidance`, `guidance-pipeline`, `smc-support`, `particle-ess` |
| `fig-09-antigen-interface` | Epitope registration, antigen conditioning and interface metrics | `antigen-conditioning`, `epitope-metrics` |
| `fig-10-contact-uot` | Learned contact plans, unbalanced transport and debiased comparison | `contact-uot`, `uot-marginals`, `sinkhorn-debiasing` |
| `fig-11-risk-portfolio` | Surrogate-world ambiguity, calibration and exact-size selection | `ambiguity-models`, `kl-reweighting`, `portfolio-selection`, `portfolio-marginal-gain`, `specificity-portfolio` |
| `fig-12-evidence-capability` | Fixed-horizon evidence, sequential diagnostics and release disposition | `fixed-horizon-evidence`, `sequential-evidence`, `evidence-regimes`, `evidence-to-capability` |
| `fig-13-model-modules` | Predictive interface, maturation, pose judging and biological channels | `jepa-teacher-student`, `maturation-round`, `pose-judging`, `biological-checks` |
| `fig-14-training-lifecycle` | Distributed training step and component ownership over time | `training-step`, `component-lifecycle` |
| `fig-15-data-execution` | Data curation and admission | `data-lineage`, `cluster-artifacts`, `checkpoint-transaction` |
| `fig-16-platform` | NVIDIA platform and inference qualification | `nvidia-qualification` |

## Documentation diagrams

The 18 native diagrams remain close to the formal owner only when they show a different abstraction level.

| Documentation figure | Disposition |
|---|---|
| Dataset registry | Compact source-family and D0 interface; reference `fig-15-data-execution` for full lineage |
| Development phases | Keep as a planning diagram outside the manuscript sequence |
| Generative substrate | Compact module input/output contract; reference `fig-05-flow-training` and `fig-06-decoder` |
| Antigen conditioning | Compact tensor contract; reference `fig-09-antigen-interface` |
| Property steering | Compact interface contract; reference `fig-08-guidance-smc` |
| Interface-JEPA | Compact tensor contract; reference `fig-13-model-modules` |
| Maturation | Compact proposal-kernel contract; reference `fig-13-model-modules` |
| Complex prediction | Compact output contract; reference `fig-13-model-modules` |
| Cross-reactivity instrument | Compact typed-endpoint contract; reference `fig-11-risk-portfolio` |
| Liability, immunogenicity and glycan channels | Compact channel contract; reference `fig-13-model-modules` |
| Stack lock | Keep as the environment-identity contract; reference `fig-16-platform` |
| Compute topology | Compact cluster topology; reference `fig-15-data-execution` |
| Automation controller | Compact controller states; reference `fig-15-data-execution` |
| Data plane and provenance | Compact D0 contract; reference `fig-15-data-execution` |
| Co-folding and physics | Compact narrowing contract; reference `fig-13-model-modules` |
| Numerical and interface contracts | Keep as a technical contract spine |
| NVIDIA qualification | Reference `fig-16-platform`; avoid a second ladder |
| Checkpoint publication sequence | Reference the sequence panel in `fig-15-data-execution` |

## Prototype templates

Eight prototypes establish the visual grammar before full production.

| Template | Prototype |
|---|---|
| Matrix or lifecycle table | `component-lifecycle` |
| Provenance-directed graph | `data-lineage` |
| Platform qualification ladder | `nvidia-qualification` |
| Mathematical algorithm | `guidance-pipeline` |
| Evidence funnel | `pose-judging` |
| Biology-to-model translation | `antigen-conditioning` |
| Mathematics teaching small multiples | `function-derivatives` |
| Event order and recovery | `checkpoint-transaction` |

The full set is rebuilt only after these prototypes pass scientific, typographic, accessibility and final-size review.

## Figure 15 — Data curation and admission

Figure 15A–C shows the D0 admission gate, leakage-controlled split freezing, and the manifest-checked handoff to Cluster B. It is the reference figure for [[File system/01 Data plane and provenance|File system §Data plane and provenance]] and for [[Data curation & availability/00 Dataset Registry|Dataset registry §5]].

## Figure 16 — Platform qualification

Figure 16 shows the NVIDIA platform ladder consumed by [[Hardware/00 Compute Topology and Job Distribution|Hardware §Compute topology]] and [[Technical stack/00 Stack Lock|Technical stack §Training and inference qualification]].
