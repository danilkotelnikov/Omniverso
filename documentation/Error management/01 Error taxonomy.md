# Error taxonomy

This taxonomy names the classes of failure the platform detects and routes
automatically. Each class has a stable identifier, a scope, a
detector-owning module, and a default recovery path. Classes below the
horizontal rule terminate in a human gate; classes above the rule may
recover automatically and pass evidence forward.

The taxonomy is exhaustive by construction. A condition that fits none of
these classes is itself a class-8 finding and is reported as
`review_finding` with `severity: warn`.

## 1. Class summary

| Class | Scope | Detector owner | Default response | Escalation |
|---|---|---|---|---|
| E1 Schema and manifest | canonical JSON, SHA-256 manifests, run-card, digest chains | `omniverso.provenance.manifest` | reject write; stop stage | `gate_fail` |
| E2 Numerical property | PT-1…PT-35 in [[Error management/03 Numerical and interface contracts]] | `omniverso.numerics.*` | quarantine artefact; retain failing fixture | `gate_fail` + `review_finding` |
| E3 Regression vector | RV-1…RV-9 divergence beyond registered tolerance | `omniverso.eval.regression` | quarantine checkpoint; block downstream | `gate_fail` |
| E4 Interface contract | mask order, coordinate profile, decoder digest, endpoint calibration map | `omniverso.model.*` | reject input; return typed unavailable | `gate_fail` |
| E5 Execution and resource | non-finite values, OOM, disk full, NCCL timeout, allocator crash | `omniverso.workflow.controller` | write allocator trace; abort stage; keep run crate | `build_error` |
| E6 Data plane | licence, checksum, split leakage, missing reference release | `omniverso.data.*` | quarantine object; freeze downstream shards | `gate_fail` + human gate |
| E7 Judge and evidence | inactive judge, missing sample-size floor, malformed 53-row registry | `omniverso.eval.evidence`, `omniverso.infer.coverage.fixed_grid` | emit `unavailable`; do not score | `gate_fail` |
| E8 Review and citation | unresolved DOI, paraphrase without retrieval, disagreement between reconciler and author | `tooling/reconcile/`, `writing-guard/bin/prose_guard.py` | block commit; require adjudication | `review_finding` |
| — | — | — | — | — |
| E9 Security and identity | signature failure, credential exposure, unauthorised bind path, sandbox escape attempt | `writing-guard`, sandbox settings, `tooling/notify/` | fail closed; halt stage; do not retry | `gate_fail` **critical** |
| E10 Reproducibility | dirty clean replay, digest mutation, image build unrepeatable | `omniverso.workflow.controller`, `tooling/container/` | halt release; preserve superseded record | `gate_fail` **critical** |
| E11 Scientific misconception | assay-outcome claim without evidence, model score relabelled as observation, unbound number in report | reviewer + `writing-guard` | block release; open adjudication | `review_finding` **critical** |

## 2. Class detail

### 2.1 E1 — schema and manifest

Every material record on the platform is canonical JSON signed against a
SHA-256 manifest [1]. The manifest hash and the record's digest are bound
into the run card of the stage that emits it. A stage that receives a record
whose digest, manifest, or field set does not match its declared schema
returns immediately, writes the failing fixture to
`run-crate/gates/<gate>/negative/`, and emits a `gate_fail` event whose
`evidence_ref` is the failing fixture's checksum.

Sub-classes recognised by detector:

- `E1.1` unknown or extra field
- `E1.2` missing required field
- `E1.3` digest chain broken
- `E1.4` mutable identity where an immutable one is required
- `E1.5` credential mutation attempt against a signed artefact

Recovery is deterministic: correct the input schema, rebuild the digest,
resubmit under a new run identifier. A repair never edits the failing
record.

### 2.2 E2 — numerical property

The 35 property tests PT-1…PT-35 encode the mathematical invariants the
platform commits to per module [2]. A single failure of any PT test blocks
its owning module and every downstream consumer. The full registry lives in
[[Error management/03 Numerical and interface contracts]]; the important
point for this taxonomy is that PT tests fail before the gate registry
F-KEY…F-AV even runs, so they act as the platform's first admission line.

The regression vectors RV-1…RV-9 sit alongside PT tests and check pinned
numerical outputs against declared tolerances. RV divergence is class E3
because it can arise from a legitimate qualified-stack change rather than a
property violation; PT divergence never can.

### 2.3 E4 — interface contract

Interface contracts are the typed boundaries at which two modules exchange
tensors, digests or configuration. A violation surfaces as a typed rejection
routed through the receiving module's `unavailable` state — the receiver
records the reason, refuses to consume the payload, and lets the caller decide
how to proceed. Typical instances:

- packing an incompatible state profile (`UNANCHORED_MONOMER` where
  `CONTEXT_ANCHORED` is required, or vice versa) [2]
- solver invocation with a state width that is not `d_design`
- attempting a `JVP` or `VJP` through a hard decoder path
- providing a mutable execution identity to a stage that requires a signed
  one

### 2.4 E5 — execution and resource

Non-finite values, allocator faults, distributed timeouts, and disk
exhaustion are the visible face of resource pressure and low-level bugs.
The controller records a full allocator trace and a distributed-collective
log before aborting so that a subsequent human investigation has evidence
rather than a bare exit code [3].

Sub-classes:

- `E5.1` non-finite loss, gradient, coordinate, or decoded probability
- `E5.2` peak-memory exhaustion in forward, backward, optimizer, or
  communication buffer
- `E5.3` NCCL collective timeout or corruption
- `E5.4` disk or checkpoint-store exhaustion
- `E5.5` rank termination during committed-generation transaction

Automatic response for E5.1 is to write the allocator trace, halt the
stage, and mark every downstream target `blocked`. Automatic response for
E5.3 records the topology report from `nvidia-smi topo -m` and the failing
collective's parameters. The controller never retries silently.

### 2.5 E6 — data plane

Data-plane classes cover source and licence provenance, split isolation and
reference-release identity. A leakage failure — a related biological unit
appearing on both sides of a split — is the class that most often
invalidates every downstream training result, so its detector must run
before shard construction begins [4]. Sub-classes:

- `E6.1` unlicensed or unapproved source object
- `E6.2` acquisition digest mismatch
- `E6.3` split-leakage failure (antibody, antigen, epitope, donor, target
  family)
- `E6.4` missing reference release for a required biological screen
- `E6.5` missing interface-corpus manifest row (synthetic-dimer,
  filtered-structural-multimer) before flow pretraining [5]

E6 escalates to a human gate — the human scientific lead approves sensitive
data or consent decisions, and the domain expert approves the biological
population definition before training begins.

### 2.6 E7 — judge and evidence

Every judge on the platform is a computational predictor of a physical
quantity. An E7 failure is a claim that a judge is producing a scientific
observation, or that a required sample-size floor $n$ was not met, or that
the 53-row signed registry is incomplete or reordered [6]. The detector for
the registry is a strict-set check that reads the 53 canonical ids from the
frozen registry digest and refuses to score if any id is absent.

An inactive judge is a first-class state: it emits its typed `unavailable`
value and contributes no selection score. The failure mode is a downstream
consumer that reads that value as `pass`; the taxonomy records this class as
`E7.1 inactive judge` (see [[Error management/02 Detectors and automatic responses]])
and the notification bus routes any silent-pass detection through
`omniverso.eval.contracts`.

### 2.7 E8 — review and citation

The review-and-citation class is what closes the Phase 2 fabrication
finding recorded in the task contract [7]. A DOI or arXiv identifier is
admitted only if a resolver returns a title that matches the citing text;
until it does, the citation carries an `unresolved` marker and its host
document cannot cross a `section_committed` boundary. The bounded number of
adjudicated commits per section is recorded in the CITATIONS.json file
alongside the document.

### 2.8 E9 — security and identity

Security-class failures are fail-closed. The order of enforcement follows
[[Error management/05 Security reproducibility and recovery#1. Enforcement order]]:
managed settings, then permission deny rules, then sandbox filesystem
and network boundaries, then deterministic PreToolUse hooks, then human
confirmation [8].
Nothing under this class retries. A signature failure, a credential
exposure, or a bind-path escape halts the affected stage and writes a
`gate_fail` event with severity `critical`. The bridge quarantine is a
security control, not a preference — it stays enforced whether or not
downstream steps would otherwise succeed.

### 2.9 E10 — reproducibility

An E10 failure is a clean replay that does not reproduce, a digest that
mutates across builds, or an image that a second builder cannot regenerate
from the pinned definition. The gate that catches this is G7 clean replay
[9]. The prior release stays addressable; the failing build produces no
admitted successor until root cause is fixed.

### 2.10 E11 — scientific misconception

The one failure class that neither a detector nor a hook can catch alone is
the class of misconceptions about what the platform is entitled to claim.
The exclusions in the task contract are literal: no efficacy claim, no
assay-outcome claim, no wet-lab protocol, no assertion that an unbuilt
container, unsent notification or unwired hook is working [10]. The
detector for this class is the union of the prose guard's `academic`
register and the reviewer's checklist against those exclusions. When the
reviewer disagrees with the writer, the class becomes E8 (review-and-
citation) and follows that path.

## 3. Severity ladder

Severity is a property of the event, not of the class, and takes one of the
four values already accepted by `tooling/notify/events.py`:

| Severity | Meaning | Where it routes |
|---|---|---|
| `info` | recovery completed inside its budget; no action required | bus log only |
| `warn` | recovery required (retry, degrade, or annotate); the stage completed | bus log + console adapter |
| `error` | the stage produced no admitted output; downstream is blocked | bus log + console + human notification |
| `critical` | fail-closed; the platform is holding for human authorisation | bus log + console + Telegram (host-side, subject to gate 07.2) |

A `warn` never masks an `error`. Two `warn` events on the same evidence
digest raise the second to `error`; the escalation is recorded in the run
crate.

## 4. Cross-references

- [[Error management/02 Detectors and automatic responses]]
- [[Error management/03 Numerical and interface contracts]]
- [[Error management/04 Fixed-horizon evidence gates]]
- [[Error management/05 Security reproducibility and recovery]]
- [[Error management/06 Notification bus wiring]]
- [[Guidelines/03 The reviewer]]
- [[Workflow/03 Gate ledger]]

## References

1. Omniverso development plan §4 (Phase 0 canonical JSON and manifest
   signing). the predecessor development plan.
2. Numerical and interface contracts (10.5 revision), §24.
   `Omniverso-production-10.5-latex.pdf` pp. 294–313.
3. PyTorch Distributed Checkpoint reference.
   [Local snapshot](../../literature/official-docs/pytorch-distributed-checkpoint.html);
   [source](https://docs.pytorch.org/docs/stable/distributed.checkpoint.html).
4. Omniverso development plan §6 (Phase 1 data plane).
   the predecessor development plan.
5. Geffner et al., La-Proteina: Atomistic Protein Generation via Partially
   Latent Flow Matching, arXiv:2507.09466, ICLR 2026.
   `literature/full-text/la-proteina_2507.09466.md`.
6. Model validation and critique (10.5 ch23), §22 fixed-horizon evidence
   registry. `Omniverso-production-10.5-latex.pdf` pp. 275–293.
7. Omniverso task contract OMNI-V11-001 §deliverables and §corrections.
8. Security, reproducibility and recovery (10.5 ch34).
   `Omniverso-production-10.5-latex.pdf` p. 366.
9. Development plan (10.5 ch28) §28.9 clean replay and archival release
   (G7). `Omniverso-production-10.5-latex.pdf` pp. 354–355.
10. Omniverso task contract OMNI-V11-001 §exclusions.
