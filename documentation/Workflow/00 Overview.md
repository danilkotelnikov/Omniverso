# Workflow

This section covers the Omniverso development process end to end. It
breaks the work into tasks and subtasks, lists every action and step so
each can be traced, and sets the timegates and gates that admit or
refuse it. It says what to do when a gate fails, how to debug, and how
to release and distribute. Coding agents follow it as their production
plan, and whoever writes the paper reads it the same way.

Two views of the same programme are merged here. The 10.1 phase graph
(Phase 0..8) breaks the work into tasks and subtasks; the 10.5 gate
graph (G0..G7) sorts the same work into gates that evidence must pass
[1, 2]. Neither view contains the other, so both are kept.
[[Workflow/05 Phase-to-gate crosswalk]] is what binds them, and it
closes the review item left open against binding ruling 2 in Phase 1.

## 1. Reading order

The section is nine documents in fixed order. Read the first three
before you touch anything; the remainder are reference and are read on
demand.

```mermaid
flowchart TB
    D["01 Delivery contract"] --> G["02 Phases G0-G7"]
    G --> L["03 Gate ledger"]
    L --> T["04 Phase decomposition"]
    T --> C["05 Phase-to-gate crosswalk"]
    C --> E["06 Campaign execution"]
    E --> I["07 Inactive lanes"]
    I --> A["08 Agent orchestration"]
    A --> R["09 Requalification and invalidation"]
```

The overview above follows the earlier `v11-workflow-gate-graph` layout skeleton
(split A/B/C/D — four panels covering G0–G7).

## 2. Governing rule

The programme builds Omniverso as an ordered sequence of evidence-
producing stages [2]. A gate is a machine-readable rule that admits,
rejects or holds a stage output. An evidence artefact is a saved file,
measurement or record that lets an independent party re-test the gate's
decision. Later stages consume only artefacts that an earlier gate
admitted [2].

The platform produces computational nominations. A prediction, docking
pose, model score, or simulated trajectory is computational evidence. It
does not establish binding, affinity, specificity, stability,
expression, manufacturability, immunogenicity, or clinical safety.
Those claims require the corresponding physical or clinical
measurements, and the plan keeps the three channels — design condition,
model prediction, and experimental observation — separate at every
stage [2].

## References

1. Omniverso development plan (10.1).
   the predecessor development plan.
2. Development plan (10.5 ch28).
   `Omniverso-production-10.5-latex.pdf` pp. 344–356.
