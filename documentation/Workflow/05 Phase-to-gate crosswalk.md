# Phase-to-gate crosswalk

This document derives the mapping between the 10.1 phase graph
(Phase 0..Phase 8, plus Phase 0B) and the 10.5 gate graph (G0..G7). The
derivation is required because binding ruling 2 of the Phase 1
adjudication ordered a merge of both structures, and the GPT-5.6
cross-review objected that a merge must not assume each phase nests
under exactly one gate [1]. Phases may span multiple gates, duplicate
gate criteria, or impose an ordering that the 10.5 revision has since
changed.

This crosswalk is derivable, not asserted: the derivation reads each
phase's exit gate against each G0..G7 exit criterion and marks the
matches. The result is one canonical table plus a list of conflicts
that Workflow contracts against.

## 1. Derivation method

For each phase P and each gate G, four questions:

1. **Does P produce an artefact that G reads as a prerequisite?**
   If yes, P feeds G.
2. **Does P's exit gate share a machine-evaluated predicate with G's
   admission predicate?**
   If yes, P asserts G's admission.
3. **Does P's exit gate assert a predicate G's admission does not
   contain?**
   If yes, P asserts *more* than G, and the extra criterion needs a
   downstream home.
4. **Does G's admission contain a predicate no P asserts?**
   If yes, G has a criterion the phase decomposition does not yet
   cover, and the crosswalk marks the gap.

The table below is the union of all matches from questions 1 and 2.
The conflict list in §3 is the union of gaps from questions 3 and 4.

## 2. Derived crosswalk

Rows are 10.1 phases; columns are 10.5 gates. `feeds` means P produces
an artefact G reads. `admits` means P's exit gate shares a predicate
with G's admission. Multiple entries per cell are permitted.

| Phase | G0 | G1 | G2 | G3 | G4 | G5 | G6 | G7 |
|---|---|---|---|---|---|---|---|---|
| Phase 0  · stack lock                        | admits | feeds | — | — | — | — | — | feeds |
| Phase 0B · NVIDIA/PyTorch qualification      | — | admits | feeds | feeds | feeds | feeds | — | feeds |
| Phase 1  · data plane                        | — | — | admits | feeds | feeds | feeds | — | feeds |
| Phase 2  · state, decoder, metric            | — | — | — | admits | feeds | feeds | — | feeds |
| Phase 3  · generative substrate              | — | — | — | — | admits | feeds | — | feeds |
| Phase 4  · antigen conditioning + heads      | — | — | — | feeds | feeds | admits | — | feeds |
| Phase 5  · Interface-JEPA + judge            | — | — | — | — | — | admits | — | feeds |
| Phase 6  · steering + maturation + liability | — | — | — | — | feeds | admits | — | feeds |
| Phase 7  · coverage + immunoglobulin + portfolio | — | — | — | feeds | — | admits | — | feeds |
| Phase 8  · campaign assembly and release     | — | — | — | — | — | admits | admits | admits |

Reading the table: Phase 0 admits G0 (schemas, canonical JSON, manifest
signing) and feeds G1 (the built SIF is a G1 prerequisite) and G7
(clean replay reads the same signed image). Phase 0B admits G1
(Q-PLATFORM digest) and feeds every subsequent computational gate.
Phase 1 admits G2 (data-plane admission tests) and feeds every gate
that consumes a shard. And so on.

## 3. Conflicts, spans and obsolescences

The derivation surfaces five findings that a plain "one phase per
gate" nesting would have hidden. Each is recorded here so the merge in
[[Workflow/02 Phases G0-G7]] and
[[Workflow/04 Phase decomposition]] is defensible.

### 3.1 Phase 0 spans G0 and G1 (span)

**What.** Phase 0 in 10.1 owns both the canonical JSON, manifest
signing and package skeleton (G0) *and* the Apptainer definition,
software bill of materials and initial build (a prerequisite for G1)
[1, 2]. The 10.5 revision splits these across G0 (governance and
identities) and G1 (runtime and hardware qualification).

**Resolution.** The v11 workflow treats Phase 0 as the task list for
G0 admission plus the G1 prerequisite build. Phase 0 does not admit
G1 by itself; Phase 0B does.

### 3.2 Phase 0B is the G1 admitter, not a stand-alone phase (rename)

**What.** 10.1 calls the platform-qualification stage "Phase 0B" as if
it were a sub-phase; 10.5 gives it a first-class gate G1 with the same
admission predicates (SIF digest, image test, hardware inventory,
numerical, collective, resume, allocator and negative-control
checks) [1, 2].

**Resolution.** v11 keeps the "Phase 0B" label in the task list under
[[Workflow/04 Phase decomposition#3. Phase 0B: NVIDIA and PyTorch qualification]]
for the operator vocabulary, but its admitting gate is G1. The 10.5
predicate set is authoritative.

### 3.3 Phase 2 admits G3 but seeds G4 (span)

**What.** Phase 2 in 10.1 owns state schema, decoder, metric, and the
frozen decoder itself [2]. 10.5 splits this across G3 (state,
construct and antigen contracts) and G4 (decoder and generative
field): the state schema and the frozen decoder are admitted by G3,
while the training of the joint continuous field is admitted by G4
[1].

**Resolution.** The frozen decoder is a G3 output. The joint field is
a G4 output. Phase 2's task list stays intact in
[[Workflow/04 Phase decomposition]] but the exit gate assertion for
"frozen decoder" is G3, not G4. Any task-list entry that speaks of
training the joint field is a G4 task, not a Phase 2 task.

### 3.4 Phase 6 predicates duplicate G5 predicates (duplication)

**What.** Phase 6 (steering, maturation, liability channels) in 10.1
asserts guidance channel admission, MGDA admission, stochastic-SMC
admission, and liability channel admission [2]. G5 (sampling, judges
and selection) in 10.5 admits the guidance and selection surfaces
[1]. The two describe the same predicates in different vocabulary.

**Resolution.** The v11 workflow treats Phase 6 predicates as G5
predicates and does not re-run them. Phase 6's task list stays in
[[Workflow/04 Phase decomposition]] as the sub-task expansion of the
G5 admission for guidance and maturation. Liability and immunogenicity
predicates (F-LIAB, F-IMM) appear in the G5 admission but are
authored under [[Engine/09 Liability, Immunogenicity and Glycan Channels]].

### 3.5 Phase 8 spans G5, G6 and G7 (span)

**What.** Phase 8 (campaign assembly and release) in 10.1 owns the
complete campaign directory, the signed capability manifest, the
release image and the final Q-PLATFORM check [2]. 10.5 splits release
into G6 (experimental validation) and G7 (clean replay); Phase 8's
task list contains actions that fall under either or both [1].

**Resolution.** Phase 8's computational subtasks (registry digest,
export-profile digest, capability manifest, signed SIF, release
report) admit G7. Its experimental-package subtasks admit G6. The
crosswalk marks Phase 8 as admitting G5, G6 and G7 because it also
carries the final G5 run.

### 3.6 The obsolete predicate: Phase 8's F-AV simulation diagnostic (obsolescence)

**What.** Phase 8 in 10.1 executes F-AV as its fixed-horizon
simulation diagnostic during release [2]. The 10.5 revision keeps
F-AV in the signed 53-row registry but describes it as a diagnostic
that leaves release unchanged [1, 3].

**Resolution.** No conflict of intent — both projections keep F-AV
diagnostic. The v11 workflow records F-AV as a diagnostic row in the
G5 sampling record and re-executes it at G7 replay; the release
predicate is the G7 predicate, not F-AV.

## 4. Gaps discovered by the crosswalk

Two G-admission predicates have no home in the 10.1 phase task lists
and need explicit sub-task authorship:

- **G0's task-contract-and-edition specification** — 10.5 requires an
  edition specification whose 10.1 counterpart is implicit in the
  repository state. The v11 workflow adds this as an explicit Phase 0
  subtask in [[Workflow/04 Phase decomposition#2. Phase 0: stack lock and repository skeleton]].
- **G2's interface-corpus manifest rows** — the two rows for the
  synthetic-dimer and filtered-structural-multimer corpora are a G2
  admission prerequisite in 10.5 [1, 4] with no matching 10.1 phase
  entry. The v11 workflow adds this under
  [[Workflow/04 Phase decomposition#4. Phase 1: data plane]] with a
  cross-link to the source in [[File system/01 Data plane and provenance]].

## 5. What a reviewer checks

The crosswalk is defensible if all four of the following hold. A
reviewer's job is to fail it if any one does not.

1. Every 10.1 phase's exit gate predicate appears in the "admits"
   column of the crosswalk under at least one G gate.
2. Every G gate's admission predicate is covered by at least one
   "admits" cell in its column.
3. Every "feeds" cell names an artefact identifier the downstream
   gate reads.
4. Every conflict in §3 carries a resolution that either changes
   Phase decomposition, changes gate ordering, or restricts the
   scope of the phase's exit predicate.

If a fifth conflict is discovered while running the crosswalk, it is
added to §3 with the same shape and the workflow is updated in the
same commit.

## References

1. Development plan (10.5 ch28) §§28.1–28.9 gate graph and machine-
   evaluated admission predicates.
   `Omniverso-production-10.5-latex.pdf` pp. 344–355.
2. Omniverso development plan (10.1) §§4–13 phase graph.
   the predecessor development plan.
3. Model validation and critique (10.5 ch23), §22 fixed-horizon
   evidence registry.
   `Omniverso-production-10.5-latex.pdf` pp. 275–293.
4. Bose et al., Scaling Atomistic Protein Binder Design with
   Generative Pretraining and Test-Time Compute, arXiv:2603.27950.
   `literature/proteina-complexa_2603.27950.md`.
