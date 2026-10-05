# The scientist

You are interpreting Omniverso output. This guide names what the output
is, what it is not, and how to read the evidence a candidate carries.
The vocabulary is the vocabulary of the Research Programme [1] and the
fixed-horizon evidence registry [2].

## 1. What Omniverso produces

Omniverso produces **candidates** with **evidence**. A candidate is one
antibody or nanobody, in one final construct form, against one antigen
record, with one selection score. Its evidence is a manifest of every
judge's output on the candidate, every control the campaign registered,
and every ancestry link back to the frozen model bundle.

The candidate carries no experimental claim on its own. It is a
computational nomination [3]. Any statement about binding, affinity,
specificity, stability, expression, manufacturability, immunogenicity or
clinical safety requires the matching physical measurement, which arrives
through gate G6 and is a separate evidence class.

## 2. How to read a JudgeRecord

Every judge that ran on a candidate emits one JudgeRecord. The record
carries:

- **capability_state** — one of `active`, `inactive`, `unavailable`,
  `unsupported`, `not_applicable`, `blocked`, `budget_exceeded`,
  `unresolved`, or `failed`. The disposition is a field, not a
  computation.
- **score** — present only when the judge is `active`. It is a scalar in
  the judge's declared unit.
- **calibration_ref** — the calibration map that translates the score
  into the endpoint the judge is a predictor of.
- **provenance** — the judge's model digest, data digest, and seed.

If the capability_state is not `active`, the score field is absent. A
missing score records the absence of a claim; it must be handled by the
consumer as the `unavailable` state, not read as a numeric zero. A
downstream selection rule that treats a missing score as zero, or as
`pass`, is a class E7.1 finding in [[Error management/01 Error taxonomy]].

## 3. How to read a fixed-horizon interval

Every scientific claim on the platform is bound to an evidence tuple
$(P, U, n, T, I, \alpha, \tau, M_{\mathrm{mult}})$ [2]. When you read an
interval on a scientific quantity, ask:

1. Was the evaluator's $n$ at least the signed floor for that tuple? A
   floor-unmet result is `unresolved`, not `pass`.
2. Is the interval one-sided or two-sided? The registry names which
   sides are admissible. A floor reads the lower endpoint; a ceiling
   reads the upper endpoint.
3. Was every preregistered grid cell filled? A partial grid returns the
   typed empty status for the missing cells; the report never
   interpolates.

The evidence tuple is the same across every claim. If two figures on
different pages disagree on which tuple they carry, the report is
internally inconsistent and the reviewer must be asked to reconcile them.

## 4. Reading a comparator

Omniverso reports every scientific claim against a comparator. The
unguided baseline is always in the report [4]. A specific search arm's
comparison against the unguided baseline is the platform's honest
assessment of what the arm added; the arm's absolute score is not.

Comparators the platform accepts:

- **Unguided baseline** — the model without guidance, sampling under
  the same seeds, solver and compute budget. Always present.
- **Registered active arms** — every search arm the campaign turned on.
- **Panel-relative baseline** — a fixed, signed panel of comparator
  candidates; used for coverage and portfolio claims [1].
- **Physical measurement** — arrives through gate G6 and is a separate
  evidence class.

## 5. Reading the six pre-registered hypotheses

The Research Programme registers six hypotheses whose outcomes are the
platform's primary scientific reporting surface [1]. Each is a computable
statement against the frozen model bundle and the campaign's antigen
context. Each has one row in the fixed-horizon evidence registry and one
disposition that stays fixed after outcomes are known.

The six are:

1. Partially latent flow matching improves atomistic co-designability on
   antibody-scale constructs at matched training compute [5].
2. Independent block-clock training laws under one master clock produce
   admissible schedule comparisons at inference time [5].
3. Antigen conditioning under the registered contact plan improves
   contact-specific selection over the unguided baseline within the
   panel-relative interval.
4. Interface-JEPA judging improves complex-selection F1 at matched
   compute over the strongest external comparator with an admitted
   licence.
5. MGDA maturation preserves hard construct constraints under a fixed
   edit budget.
6. Well-tempered metadynamics improves conformational coverage for a
   selected candidate at matched physical cost — currently `inactive` in
   the platform for the reason recorded in [[Workflow/07 Inactive lanes]].

The hypotheses are pre-registered; changing one after outcomes are known
is a plan amendment and is recorded through the decision-log path in
[[Guidelines/05 The house rules#3. Decision log]].

## 6. What the report does not say

Explicit exclusions carry through every release [3]:

- No efficacy, potency, or assay-outcome claim.
- No wet-lab protocol for any construct.
- No claim that an unbuilt container, an unsent notification, or an
  unwired hook is working.

If you read one of these in the output, the reviewer path failed. Route
it as a `review_finding` **critical** through
[[Error management/02 Detectors and automatic responses#1. Detector table]].

## References

1. Research Programme and Model Alternatives (10.5 ch12).
   `Omniverso-production-10.5-latex.pdf` pp. 136–142.
2. Model validation and critique (10.5 ch23), §22 fixed-horizon evidence
   registry. `Omniverso-production-10.5-latex.pdf` pp. 275–293.
3. Omniverso task contract OMNI-V11-001 §exclusions.
4. Development plan (10.5 ch28) §28.7 sampling, judging and selection.
   `Omniverso-production-10.5-latex.pdf` p. 353.
5. Geffner et al., La-Proteina: Atomistic Protein Generation via
   Partially Latent Flow Matching, arXiv:2507.09466, ICLR 2026.
   `literature/full-text/la-proteina_2507.09466.md`.
