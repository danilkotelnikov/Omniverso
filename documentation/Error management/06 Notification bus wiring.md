# Notification bus wiring

Every detector in [[Error management/02 Detectors and automatic responses]]
emits its event through one function call:

```python
from tooling.notify.notify import emit
emit(event, adapters=(...))
```

`event` is a dict built by `build_event()` in `tooling/notify/events.py`.
`adapters` is the tuple of adapters the emitter wants; console is always
in the tuple. The bus is append-only JSONL and is the source of truth [1].

## 1. Event schema

The bus enforces the schema in `tooling/notify/events.py`. Every event has
the same shape [1]:

| Field | Type | Meaning |
|---|---|---|
| `ts` | ISO-8601 UTC with `Z` suffix | wall-clock time of emission |
| `event_type` | one of `EVENT_TYPES` | see §2 |
| `phase` | `phase-0` … `phase-8` or `meta` | which development phase |
| `section` | path segment | which documentation section |
| `severity` | `info` \| `warn` \| `error` \| `critical` | see [[Error management/01 Error taxonomy#3. Severity ladder]] |
| `summary` | ≤200 characters | subject line |
| `detail` | ≤4000 characters | short body |
| `evidence_ref` | string or dict | pointer at the artefact that proves the event |

Fields that do not apply carry an empty string or an empty dict; `None`
is refused so downstream consumers can group and filter without special
cases [1].

## 2. Event types

The bus accepts seven event types, and only seven [1]. Every detector
maps to exactly one:

| `event_type` | Emitted by | Severity floor | Terminates on |
|---|---|---|---|
| `gate_pass` | any gate whose deterministic check passed | `info` | write to bus |
| `gate_fail` | any gate whose deterministic check failed | `warn` | write to bus + escalate per severity |
| `section_committed` | Git post-commit hook after prose-guard passes | `info` | write to bus |
| `build_error` | `omniverso.workflow.controller` on E5.* | `error` | write to bus + halt lane |
| `run_complete` | `omniverso.workflow.controller` at stage exit | `info` | write to bus |
| `review_finding` | `tooling/reconcile/`, prose guard `academic` register | `warn` | write to bus + block commit if `error` |
| `reconciliation_done` | `tooling/reconcile/codex_review.py` | `info` | write to bus + emit `review_finding` if disagreement |

Every other outcome fits inside these seven. A detector that wants an
eighth type is a `review_finding` warn against the detector itself.

## 3. Detector-to-event mapping

The table below is the strict mapping. A detector never emits under a
different `event_type` than the one listed here.

| Error class | Detector | `event_type` | Severity |
|---|---|---|---|
| E1.1–E1.2 | `omniverso.provenance.manifest.validate` | `gate_fail` | `warn` |
| E1.3–E1.4 | `omniverso.provenance.canonical.verify`, `omniverso.provenance.run_card.verify` | `gate_fail` | `error` |
| E1.5, E9.* | `omniverso.provenance.signing.verify`, secrets scanner | `gate_fail` | `critical` |
| E2 PT-* | numerics/model owners | `gate_fail` | `error` |
| E3 RV-* | `omniverso.eval.regression` | `gate_fail` | `error` |
| E4 interface | model owners | `gate_fail` | `warn` |
| E5.* | `omniverso.workflow.controller` | `build_error` | `error` |
| E6.* | `omniverso.data.*` | `gate_fail` | `warn`/`error` |
| E7.1 inactive judge | `omniverso.eval.contracts` | *(no event)* | — |
| E7.2 sample floor | `omniverso.eval.evidence.fixed_horizon` | `review_finding` | `warn` |
| E7.3 registry mutation | `omniverso.eval.evidence.registry_check` | `gate_fail` | `critical` |
| E8.* | `tooling/reconcile/`, prose guard | `review_finding` | `error` |
| E10.* | G7 gate, `tooling/container/` | `gate_fail` | `critical` |
| E11.* | reviewer + prose guard | `review_finding` | `warn`/`error`/`critical` |

The one `event_type` that has no detector is `section_committed`. It is
emitted by the Git post-commit hook when a section's markdown crosses the
commit boundary and its prose guard exit code is 0.

## 4. Adapter surface

The bus has two adapters at v11 [1]:

- **console** — always on. Writes formatted events to stderr for the
  running session.
- **telegram** — off by default in the sandbox. Delivery is
  host-executed; see [[Error management/07 Open gates worked examples#2. Telegram delivery]].
  The Telegram adapter is a one-way notifier and does not read replies.

New adapters follow the interface in
`tooling/notify/adapters/console.py`. Every adapter reads the event dict
and writes; no adapter mutates events, and no adapter opens a network
connection to a domain not on the sandbox allowlist without a matching
`request_network_access` grant. The exfiltration denylist covers
`api.telegram.org`, so the Telegram adapter runs host-side per the
disposition recorded in the task contract [2].

## 5. Emitter API

An emitter is any code that produces an event. There are two rules and no
others:

1. Build the event with `build_event()`; never construct the dict by
   hand. `build_event()` refuses unknown event types, unknown severities,
   over-length summaries, non-string sections, and null `evidence_ref`
   [1].
2. Call `emit()` once per event. Retries are the caller's responsibility;
   the bus is append-only and deduplicates by `event_id()` (a truncated
   SHA-256 of the event with `ts` removed) [1].

The self-test at `tooling/notify/selftest.py` exercises both rules and
returns a non-zero exit code if either is violated.

## 6. Integration points

The bus is a filesystem contract with helpers: JSONL files under a
declared path, appended by producers and tailed by consumers. Every
integration point either imports the helpers or writes JSONL by hand
to that path.

- **Gate ledger.** Every gate record at `run-crate/gates/<gate>.json`
  also produces a `gate_pass` or `gate_fail` event on the bus. The two
  writes are one filesystem action ordered as record-then-event so the
  event's `evidence_ref` names a file that is already present [3].
- **Post-commit.** The Git post-commit hook emits `section_committed`
  after `prose_guard.py` exits 0 and the CITATIONS.json digest is
  reproducible.
- **Reconciler.** `tooling/reconcile/codex_review.py` emits one
  `reconciliation_done` event per audit and follows it with
  `review_finding` events for each disagreement it recorded.
- **Runbook.** The operator runbook in [[Guidelines/01 The operator]]
  keeps `tooling/notify/selftest.py` in the pre-campaign checklist so a
  session that cannot emit is caught before a gate runs.

## References

1. `tooling/notify/events.py` and `tooling/notify/notify.py`.
2. Omniverso task contract OMNI-V11-001 §gates_that_cannot_close_in_sandbox
   (Telegram disposition).
3. Development plan (10.5 ch28) §28.1.1 executable gate ledger.
   `Omniverso-production-10.5-latex.pdf` p. 345.
