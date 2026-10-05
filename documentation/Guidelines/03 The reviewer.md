# The reviewer

You are auditing a claim. This guide names what a claim is, what the
evidence for it must contain, and how to close a review with a machine-
readable record.

## 1. What a claim is

A claim is any sentence in the platform's output that a downstream reader
would act on. Every claim has a type, one of `source_fact`,
`computed_result`, `synthesis`, `interpretation`, `methodological`,
`limitation`, `speculation`, `novelty_candidate`, `policy_or_normative`;
and a state, one of `draft`, `supported`, `partially_supported`,
`contested`, `refuted`, `unverifiable`, or `withdrawn` [1].

The type and the state are the review's vocabulary. A `computed_result`
in state `supported` is a very different object from a `synthesis` in
state `partially_supported`, and the reviewer's ruling is different in
each case.

## 2. Evidence semantics

Every evidence link has a **relation**, one of `supports`,
`contradicts`, `qualifies`, or `contextualizes`, and a **directness**,
one of `direct`, `inferential`, or `background`. A high-impact claim needs either one
direct primary source of adequate quality, or convergent evidence from
independent sources. Citation count and specialist agreement never
substitute for this [1].

**Semantic numeric binding.** A number in a report is not evidence by
itself. It is bound to metric identity, value + unit, aggregation or
statistic, population or cohort or $n$, uncertainty (CI, bootstrap,
etc.), model or method or validation scheme, and the exact machine-
readable location it came from (artefact id + pointer) [1]. Your check
is metric identity and cohort match, not whether the number appears
somewhere in the output.

## 3. Citation-resolution gate

Every DOI or arXiv identifier a document names must be resolved before
the document crosses `section_committed` [2]. Resolution is:

1. The identifier is looked up against `https://api.crossref.org/works/<doi>`
   for DOIs, or `http://export.arxiv.org/api/query?id_list=<id>` for
   arXiv.
2. The returned title is compared against the citing text's paraphrase.
3. If the local corpus contains the source, its header is used as the
   authoritative form.
4. The result is written to the section's `CITATIONS.json` with the
   Vancouver number, identifier, resolved title, resolver, and local
   corpus path if held.

A DOI that has not been resolved by this procedure is a fabricated
citation and blocks the commit [2]. The reference-list gate is not
optional: a `.md` file that names an identifier absent from
`CITATIONS.json` fails prose-guard and cannot be committed.

## 4. The one rule that governs everything

No prose, conclusion, table, or figure becomes release-eligible merely
because a specialist produced it. Every release-eligible claim links to
typed evidence; every computational claim links to a reproducible run
record. Agreement between specialists is not validation [1].

A corollary: the profile that produced an artefact is never the one that
reviews it. Route review to a different specialist [1]. This applies to
Codex/GPT-5.6 reconciliation as well: the reconciler reads the artefact
as an independent reviewer, and the authoring role remains separate.

## 5. Gate authority

The gate a reviewer clears depends on its kind [1]:

| Gate class | Examples | Authority |
|---|---|---|
| Schema / Provenance | parseable, required fields, hashes and lineage present | deterministic, hard |
| Source | identifier resolves, exact fragment exists, no retraction | deterministic + source check, hard for release |
| Quantitative | metric/cohort/unit binding, statistical invariants | deterministic, hard |
| Code | tests pass, static checks, sandbox policy, exit status | deterministic, hard |
| Reproducibility | clean rerun within declared tolerance | deterministic execution, hard where required |
| Figure | data correspondence, labels, units, clipping | deterministic hard checks + visual advisory |
| Scientific plausibility | mechanism, interpretation, alternatives | advisory until human adjudication |
| Novelty | nearest prior art, difference table | scoped advisory; human required for a strong public claim |
| Editorial | clarity, flow, venue style | advisory |

A model-based reviewer can only raise or clear **advisory** findings. A
hard gate that a deterministic check has failed stays failed, regardless
of how many specialists agree the work "looks right" [1].

## 6. Reproducibility grade

Every computational result carries an R-grade before it is treated as
evidence [1]:

- **R0** — narrative only; not release-eligible.
- **R1**, artefact complete (code, inputs, outputs, environment,
  commands).
- **R2** — same-environment rerun within tolerance.
- **R3**, clean-environment rerun by an independently delegated
  specialist.
- **R4** — independent implementation or replication.

Manuscript-ready computational claims must clear R3.

## 7. Closing a review

The reviewer's output is a machine-readable record with the following
fields:

- `finding_id`, a stable hash of the claim's location and content.
- `claim_type`, `claim_state` — see §1.
- `evidence_links`, list of {source_id, relation, directness, quality}.
- `verdict` — `supported`, `rejected`, `unresolved`, or
  `deferred_to_experiment`.
- `what_would_reverse`, the observation that would flip the verdict.
- `human_gate_required` — bool, and the role that satisfies it if true.

The record is committed to `run-crate/review/<section>/<finding_id>.json`
and emits a `review_finding` event whose severity matches the highest
severity in the verdict.

## References

1. Scientific-council protocol §§3–6 evidence vocabulary, gate
   authority, reproducibility grade, failure integrity.
   [Local skill snapshot](../../../home/user2/.claude-science/skills/scientific-council-protocol/).
2. Omniverso task contract OMNI-V11-001 §citation rule; and prior-phase
   fabrication finding in the Phase 2 delta record.
