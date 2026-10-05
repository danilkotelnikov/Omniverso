# Gate ledger

Every gate publishes exactly one JSON record. The record is immutable
after publication; a repair does not edit it but creates a new run
identifier and a new record [1]. This document is the schema and the
lifecycle of that record.

## 1. Record shape

```json
{
  "gate_id": "G2-data",
  "schema_version": "1",
  "prerequisites": [{"artifact_id": "...", "sha256": "..."}],
  "check_commands": ["snakemake ... gate_G2"],
  "started_at": "...",
  "ended_at":   "...",
  "exit_code":  0,
  "log_digest": "sha256:...",
  "output_digests": [{"artifact_id": "...", "sha256": "..."}],
  "controls": {"positive": "pass", "negative": "pass", "failure": "pass"},
  "capability_state": "active",
  "approval_receipt": {
    "role":      "...",
    "artifacts": ["..."],
    "decision":  "...",
    "date":      "..."
  }
}
```

Field semantics [1]:

- `gate_id` — one of `G0-foundation`, `G1-runtime`, `G2-data`,
  `G3-molecular`, `G4-model`, `G5-selection`, `G6-experiment`,
  `G7-replay`.
- `prerequisites`, every artefact the check consumes, by id and
  digest. The workflow verifies every prerequisite digest before it
  runs a check.
- `check_commands` — the exact commands the workflow issued; a
  reviewer replays these to reproduce the record.
- `output_digests`, every artefact the check produced.
- `controls` — the three-way controls that authorised the check
  (positive, negative, failure).
- `capability_state`, the typed literal describing what this gate
  produced. `failed` propagates unchanged through every downstream
  record.
- `approval_receipt` — the R3 approval record when the gate class
  requires one.

## 2. The three-way control contract

Positive controls assert the check passes on a valid fixture. Negative
controls assert it rejects a deliberately malformed, missing-field,
mutable-identity or digest-mismatch fixture. Failure controls assert a
failure state propagates unchanged through every downstream record [1].

A gate whose positive control fails is `failed`. A gate whose negative
control passes (that is, the check accepts a fixture it should have
rejected) is also `failed`. A gate whose failure control does not
propagate is `failed`.

## 3. Machine-evaluated admission predicates

Every gate exposes exactly one Snakemake target, and its admission
predicate is machine-evaluated [1]. An operator substitutes only the
admitted campaign configuration and a writable run directory:

```
snakemake --snakefile /project/workflow/Snakefile \
  --configfile /run/campaign.yaml --directory /run gate_G0
```

The controller advances to the next gate only after the preceding
record reads `capability_state: active` [1]. The predicates per gate
are:

| Gate | Machine-evaluated admission predicate |
|---|---|
| `gate_G0` | schemas and valid fixtures pass; malformed, missing-field, mutable-identity and digest-mismatch fixtures fail as expected |
| `gate_G1` | each requested runtime has a SIF digest and image test; the selected hardware record has passing inventory, numerical, collective, resume, allocator and negative-control checks |
| `gate_G2` | every admitted object has source, permission and transform lineage; split and leakage controls pass; both interface-corpus rows or an approved departure record exist before flow pretraining |
| `gate_G3` | VHH or paired-Fv schema, numbering, final-construct, antigen, glycan-state and coordinate-frame fixtures pass without filling an unresolved field |
| `gate_G4` | frozen bundle has complete lineage; decoder, field, endpoint, resume and schedule-control fixtures pass |
| `gate_G5` | unguided comparator, selected active arms, controls, candidate ancestry, budget accounting and reconstruction test pass; inactive judges are recorded as `unavailable` and remain absent from scoring |
| `gate_G6` | required physical-material, protocol, control and raw-observation records pass, or the gate is explicitly `not_applicable` because the release makes no experimental claim |
| `gate_G7` | clean reconstruction completes from immutable receipts; the registered comparator accepts every output; independent approval receipts bind the same artefact set |

## 4. Lifecycle

The lifecycle rule is one sentence: stop the affected lane when an
identity, permission, schema, digest, control, runtime qualification,
material identity, or analysis prerequisite is absent, ambiguous, or
failed [1].

Every gate record follows this state machine:

```mermaid
stateDiagram-v2
    [*] --> in_progress
    in_progress --> active : all predicates true
    in_progress --> failed : any predicate false
    in_progress --> unresolved : evidence insufficient
    in_progress --> unavailable : capability absent
    in_progress --> not_applicable : outside campaign
    failed --> [*] : preserved as historical evidence
    active --> superseded : identity-bearing input changed
    superseded --> [*] : still addressable
```

A repair creates a new run identifier; it never edits a prior admitted
record or changes an endpoint, dataset, model, threshold, unit,
biological definition, tolerance, or claim class after outcomes are
known [1].

## 5. R3 approval receipt

All R3 approvals share one record shape. The approval binds the exact
artefacts reviewed, the decision, scope, role, date, and digest set. It
authorises only the named boundary, campaign definition, platform
qualification, data population, construct or antigen specification,
frozen model bundle, nomination package, experimental protocol or
interpretation, or archival release [1].

An approval never promotes a computational prediction into an
experimental observation [1].

## 6. Notification bus integration

Every gate record produces one event on the notification bus:

- `capability_state: active` emits `gate_pass`, severity `info`.
- `capability_state: failed` emits `gate_fail`, severity `error` or
  `critical` depending on gate class.
- `capability_state: unavailable` or `blocked` emits `gate_fail`,
  severity `warn`.
- OPEN gates that a sandbox cannot check emit `gate_fail`, severity
  `warn`, with the summary `<gate-id> OPEN — awaits host completion`;
  see [[Error management/07 Open gates worked examples]].

The record write and the event emission are ordered record-then-event
so the event's `evidence_ref` names a file that is already present.

## References

1. Development plan (10.5 ch28) §28.1.1 executable gate ledger and
   §28.1.2 shared lifecycle, rollback and approval policy.
   `Omniverso-production-10.5-latex.pdf` pp. 345–348.
