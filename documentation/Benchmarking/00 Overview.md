# Benchmarking

The Benchmarking section states what a valid campaign is, how the platform measures one, and what the machine underneath must do to produce that measurement. Reviewers open it to decide whether a report is admissible; engineers open it to decide whether a benchmark can be replayed.

The content is drawn primarily from [[Benchmarking/00 Overview]] and secondarily from the 10.5 companion chapter (`.omniverso/extracted-10.5/23-model-validation-and-critique.md`, extracted from ch23 of the 10.5 PDF, pp. 257–293). The 10.1 form carries the canonical schema; the sentences that the 10.5 revision *added* to the falsifier registry (§23.5) and to the primary evidence map (§23.8) are appended to files 03 and 10 under an *Additional refinements* subsection. Two additions in v11 have no explicit predecessor: a hands-on replay stage under a stated hardware profile ([[Benchmarking/08 Benchmark harness]]) and a declared set of *hardware operating modes* under which a benchmark either runs, degrades explicitly, or refuses ([[Benchmarking/09 Hardware operating modes]]). Together they close the gap named by the Phase-3 contract: *complete end-to-end comparison and evaluation metrics, methodology of testing, required hardware and its operational mode considering any possible system resources*.

## 1. Reading order

- Component gates: [[Benchmarking/01 Component gates]].
- Acceptance rule: [[Benchmarking/02 Acceptance rule]].
- Falsifier registry (53 rows): [[Benchmarking/03 Falsifier registry]].
- F-gate artefact — `artifacts/eval/fgate.json`: [[Benchmarking/04 F-gate artefact]].
- External benchmarks: [[Benchmarking/05 External benchmarks]].
- Residual-dependence diagnostics: [[Benchmarking/06 Residual-dependence diagnostics]].
- Gate record schema: [[Benchmarking/07 Gate record schema]].
- Benchmark harness — hands-on replay: [[Benchmarking/08 Benchmark harness]].
- Hardware operating modes: [[Benchmarking/09 Hardware operating modes]].
- Primary evidence map: [[Benchmarking/10 Primary evidence map]].
- Acceptance tests: [[Benchmarking/11 Acceptance tests]].

## 2. What must be present before a campaign is admissible

Section [[Benchmarking/02 Acceptance rule]] holds the definitive list. In one line: an admissible campaign carries a data-profile hash, a stack-lock hash, a passing `Q-PLATFORM` digest for every enabled GPU profile, one component-checkpoint hash per trained component, provenance for antigen and self-panel, and one row of `artifacts/eval/fgate.json` per registered falsifier.

## 3. What is new in this section

Two additions are marked *new*.

- [[Benchmarking/08 Benchmark harness]] specifies the invocation, the input structure, the output layout, and the replay contract for the `benchmark` stage. A reviewer runs it against a completed campaign to reproduce the F-gate result independently.
- [[Benchmarking/09 Hardware operating modes]] declares the CPU-only, single-GPU, and multi-GPU operating modes. Each mode names which falsifier arms it can evaluate, which arms it must set to `blocked_missing_assets` or `de_novo_cross_validation_unavailable`, and what the report says under each degradation.

Together the two files close the *degrade explicitly when the profile is absent* requirement the Phase-3 contract asks for. This host machine has no GPU; the CPU-only path in [[Benchmarking/09 Hardware operating modes]] is what a reviewer runs on it.
