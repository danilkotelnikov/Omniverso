# Fixed-horizon evidence gates

The 53-row signed registry is the platform's terminal admission surface for
every scientific claim. Every row binds an evidence tuple $(P, U, n, T, I,
\alpha, \tau, M_{\mathrm{mult}})$ to one owning stage and one disposition
[1]. A row's failure branch is what Error management contracts with; the
row's mathematical definition lives in
[[Biological analysis/01 Claim-to-source crosswalk]] and is not
duplicated here.

This document is the taxonomy of failure modes across the registry. It
answers three questions Error management is entitled to ask of any F-row:
what does it protect against, what does its failure look like, and what is
the automatic response.

## 1. Registry surface

The signed registry contains 53 rows [1]. Each row is one of

- **required**, where the row must pass for the release class to admit,
- **diagnostic**, where the row's outcome informs interpretation but does
  not enable release,
- **inactive**, where the row's capability is defined but held out of the
  current campaign, and
- **not_applicable**, where the row is outside the campaign's domain.

The typed disposition is a field on the row, not a decision by the
evaluator. Erasing a typed literal into `pass` is class E7.3 in
[[Error management/01 Error taxonomy]] and halts the release.

## 2. Row families and what they protect against

Families are organised by their failure mode, not by their evaluation
pipeline. This is the projection Error management uses.

| Family | Ids | Failure mode | Automatic response | Owning section |
|---|---|---|---|---|
| Field key identity | F-KEY, F-DIV | flow-field key permutation, divergence beyond the registered tolerance | quarantine checkpoint | [[Engine/01 Generative Substrate]] |
| Metric and decoder | F-Gphi, F-CHI | metric algebra violation, chirality inversion | reject checkpoint | [[Engine/00 Mathematical Foundations]] |
| Antigen conditioning | F-CB, F-MI, F-EPI, F-CYC | condition-matched contrast collapse, epitope-mask leakage, cysteine invariants | mark conditioning `unavailable`; do not sample | [[Engine/02 Antigen Conditioning]] |
| JEPA and judge admission | F-J1a–F-J1c, F-J2–F-J8, F-JUDGE, F-BAI, F-IND, F-C1–F-C4 | judge autograd leakage, comparator absent, indication misuse | emit `unavailable` JudgeRecord; no selection score | [[Engine/04 Interface-JEPA Predictive Layer]] |
| Guidance and maturation | F-SPEC, F-UGAP, F-TTS, F-ENT, F-MN, F-Dev, F-MAT, F-M4–F-M8 | specificity gap, threshold-time separation, MGDA regression, edit-budget violation | reject guidance step; do not commit maturation update | [[Engine/05 Maturation and Modification]] |
| Liability and immunogenicity | F-LIAB, F-IMM | chemical-liability screen inactive, MHC-II predictor unavailable | mark screen `unavailable`; do not substitute an unrelated predictor | [[Engine/09 Liability, Immunogenicity and Glycan Channels]] |
| Coverage and portfolio | F-COV, F-DIL, F-ORAC, F-BIN, F-SET, F-SIGN, F-DEP | dilution failure, oracle mixing, signed-grid emptiness | quarantine coverage report | [[Engine/05 Maturation and Modification]] |
| Immunoglobulin contract | F-IMGT, F-VHH, F-CAN, F-PAIR | IMGT round-trip failure, canonical-class mismatch, framework pairing violation | reject construct; do not assemble | [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] |
| Glycan | F-GLY, F-GLY-REF | glycan-scenario absent, reference release unavailable | mark screen `unavailable` | [[Engine/09 Liability, Immunogenicity and Glycan Channels]] |
| Fixed-horizon closure | F-AV | terminal-$n$ simulation diagnostic fails | halt release; retain both registry digests | [[Biological analysis/01 Claim-to-source crosswalk]] |

## 3. Sample-size and signed-grid gates

Four rows in the registry are Property-Test-backed:

- **F-KEY / PT-6** — schedule chain rule and probability-path key
  identity. Failure here means the master clock is not driving
  $t_x$ and $t_z$ as declared, and every downstream generative gate is
  vacated [2].
- **F-DIV / PT-29–31** — intrinsic flow density. A failure means the ODE
  divergence, the exact trace, or the Hutchinson estimator agrees within
  bounds only on one path. The sampler is quarantined until the trace and
  the estimator agree on both paths.
- **F-JUDGE / PT-27–28** — judge autograd separation. A judge whose
  gradient flows into its subject is not evidence; it is a fit. Fail-closed
  automatically.
- **F-AV / PT-32–35** — evidence-spec identity, failure-side orientation,
  grid totality, panel support. A change to any tuple component changes
  the evidence-spec digest; the evaluator rejects a result computed under
  the old digest [3].

## 4. Disposition and downstream propagation

A row's disposition is authored under the signed registry and cannot be
altered by an evaluator. What the evaluator does is emit one JSON gate
record per row into `run-crate/gates/F-<id>.json` with the shape
described in [[Workflow/03 Gate ledger#1. Record shape]]. The record
carries a `capability_state` in the set `{active, failed, inactive,
unavailable}`; a downstream target with `failed` propagates unchanged
through every dependent record.

A failing required row halts release. A failing diagnostic row leaves
release unchanged but stays reportable evidence. An `unavailable`
diagnostic row records the absence of a capability under that literal
value and appears in the capability manifest as such — release proceeds,
the manifest carries the reason, and the row is available for later
scientific analysis.

## 5. Release-class ladder

Two release classes are recognised, in ascending order of what a claim can
say:

1. **computational nomination** — the candidate has passed every active
   computational gate and every disposition-required F-row. It carries no
   experimental statement. This is the class the platform is entitled to
   sign without a wet-lab evidence package [4].
2. **experimental release** — a wet-lab evidence package supports the
   claim class that the campaign's controls, independent units, and
   measurements can carry. Model scores are labelled predictions, not
   observations, and appear in the release only alongside the physical
   endpoint they were used to nominate.

The task-contract exclusions are literal. No efficacy claim, no
assay-outcome claim, no wet-lab protocol, no assertion that an unbuilt
container, unsent notification or unwired hook is working [5]. Every
`section_committed` event is checked against these exclusions by the
reviewer path in [[Error management/02 Detectors and automatic responses#1. Detector table]].

## References

1. Model validation and critique (10.5 revision), §22.
   `Omniverso-production-10.5-latex.pdf` pp. 275–293.
2. Numerical and interface contracts (10.5 revision), §24 property tests
   PT-6 (schedule chain rule) and PT-29–31 (intrinsic flow density).
   `Omniverso-production-10.5-latex.pdf` pp. 294–313.
3. Numerical and interface contracts (10.5 revision), §24 property tests
   PT-32–35 (evidence identity, failure-side orientation, grid totality,
   panel support). `Omniverso-production-10.5-latex.pdf` pp. 294–313.
4. Development plan (10.5 ch28) §28.7 sampling, judging and selection
   (G5). `Omniverso-production-10.5-latex.pdf` p. 353.
5. Omniverso task contract OMNI-V11-001 §exclusions.
