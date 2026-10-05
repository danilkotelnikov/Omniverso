# Error management

Omniverso curates, fixes, reports, debugs and scientifically analyses every class
of risk, insufficiency, error, disadvantage, misconception and low-quality result
that can arise in development or in production through the methodology set out in
this section. Every class named here carries a detector, a trigger, an automatic
response and an escalation path. A class that cannot resolve without judgement
also carries a named human gate. A missing or unreachable check emits its typed `unavailable` state, and
the system fails closed until the check reports. Model agreement is recorded
as a signal, never as evidence in place of an assay or a source.

The section builds on the two sources of numerical discipline in the
platform: the property-test registry PT-1…PT-35 in
[[Error management/03 Numerical and interface contracts]], which binds
mathematical objects to typed interfaces and their failure fixtures, and the
fixed-horizon evidence registry F-KEY…F-AV in
[[Error management/04 Fixed-horizon evidence gates]], which binds every
scientific admission to a signed 53-row registry. It then adds the layers
that reach beyond those two registries. Those layers are a user-facing error
taxonomy, a detector table wired to the notification bus at
$\text{tooling/notify}$, and the recovery contract from
[[Error management/05 Security reproducibility and recovery]].

## 1. Reading order

```mermaid
flowchart TB
    T["01 Error taxonomy"] --> D["02 Detectors and responses"]
    D --> N["03 Numerical contracts"]
    D --> F["04 Fixed-horizon gates"]
    D --> S["05 Security and recovery"]
    N --> B["06 Notification bus wiring"]
    F --> B
    S --> B
    B --> O["07 Open gates: worked examples"]
```

The overview panel — split A/B — follows the earlier `v11-error-decision-tree` layout skeleton (superseded by the mermaid diagram above). Panel A is the error class root and top-level branches. Panel B is the recovery paths and fail-closed terminals.

## 2. Governing rule

No stage, judge, evaluator, gate, hook, adapter or notifier ever defaults an
unreachable, timed-out, unimplemented or unverified check to `pass`. The
authoritative disposition of a missing check is the typed literal that names
its condition, `unavailable`, `unsupported`, `inactive`, `not_applicable`,
`blocked`, `budget_exceeded`, `unresolved`, `timed_out`, or `failed` — and
every downstream consumer that reads that manifest is required to route on
the typed literal. Erasing a typed literal into `pass`, or paraphrasing it,
is itself a `gate_fail` event and is escalated as such.

## 3. What lives where

| Concern | Owner | Predecessor |
|---|---|---|
| Mathematical property tests (PT-1…PT-35) | [[Error management/03 Numerical and interface contracts]] | 10.1 tech/08 + 10.5 ch23 |
| Regression vectors RV-1…RV-9 | [[Error management/03 Numerical and interface contracts#1.3 State tests and regression vector]] | 10.1 tech/08 §7 |
| Fixed-horizon evidence gates (F-KEY…F-AV, 53 rows) | [[Error management/04 Fixed-horizon evidence gates]] | 10.5 ch22 registry |
| User-facing error taxonomy | [[Error management/01 Error taxonomy]] | new for v11 (gap filled) |
| Detector-response-escalation table | [[Error management/02 Detectors and automatic responses]] | new for v11 (gap filled) |
| Security, reproducibility and recovery contract | [[Error management/05 Security reproducibility and recovery]] | 10.5 ch33 |
| Notification bus wiring | [[Error management/06 Notification bus wiring]] | `tooling/notify/` |
| Container-build, Telegram-delivery, hook-wiring | [[Error management/07 Open gates worked examples]] | task contract §gates_that_cannot_close_in_sandbox |

## References

1. Omniverso task contract OMNI-V11-001 §gates_that_cannot_close_in_sandbox.
   `.claude-science/orgs/…/OMNI-V11-task-contract.json`.
