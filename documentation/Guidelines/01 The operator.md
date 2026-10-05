# The operator

You are running a campaign. This guide covers pre-flight, kickoff,
in-flight monitoring, and completion. The tooling paths reference the
repository root at `documentation/`.

## 1. Pre-flight

Do these in order and stop at the first failure. Never continue on a
package that fails validation [1].

1. **Validate the package.** From the repository root:

   ```
   python tooling/validate_harness.py .
   python -m unittest discover -s tooling/tests -p 'test_*.py' -v
   python tooling/notify/selftest.py
   ```

2. **Confirm the writing-guard is installed.** Run the host verification
   script; do not begin without it (see
   [[Error management/07 Open gates worked examples#3. Claude Code hook wiring]]):

   ```
   /home/user2/.writing-guard/bin/verify_install.sh
   ```

3. **Check the notification adapters.** The console adapter must be
   available in every session. The Telegram adapter is host-executed
   only; see [[Error management/07 Open gates worked examples#2. Telegram delivery]].

4. **Confirm the platform qualification.** The last admitted
   `Q-PLATFORM` digest must be a match against the host inventory. If
   the driver, CUDA, cuDNN, NCCL, GPU topology, compiler, distributed
   backend, precision, checkpoint format, or inference engine has
   changed since the last qualification, halt and reopen the affected
   arms per [[Error management/05 Security reproducibility and recovery#5. Requalification triggers]].

## 2. Kickoff

1. **Create the task contract.** Save the objective, deliverables,
   domain scope, evidence classes accepted, data sensitivity, compute
   budget, external actions requiring approval, claim-strength target,
   stopping rules and exclusions as one JSON artefact. Every delegated
   specialist reads the same immutable version.
2. **Classify risk.** Use the lowest class the real consequence
   justifies, not the length of the request [2]. R0 for mechanical
   transformations. R1 for standard analysis. R2 for novel or reusable
   scientific or architectural decisions. R3 for clinical, regulatory,
   safety, sensitive-data, high-value-IP, or irreversible decisions.
3. **Start the two primary sessions.** Claude Code / Opus handles
   authoring and delegation; Codex / GPT-5.6 Sol handles cross-review.
   Each session runs under its own environment; the Codex session's
   `CODEX_HOME` must be the host's `/home/user2/.codex` [3].

## 3. In-flight monitoring

The notification bus is the operational surface. Watch four things:

- `gate_fail` events — the failing gate's `evidence_ref` names the
  failing fixture in the run crate. Do not clear the event; act on it.
- `build_error` events, resource pressure. Preserve the allocator trace
  and the topology report; do not retry until root cause is understood.
- `review_finding` events — the reviewer or reconciler has flagged a
  claim. Route to the chair for adjudication if the finding survives one
  bounded debate round.
- `reconciliation_done` events, Codex has finished a cross-review.
  Confirm that any disagreement it recorded produced a `review_finding`
  before the audit is closed.

The bus is append-only. Read it with `tail -f run-crate/notify/bus.jsonl`
or through the operator dashboard the site maintains.

## 4. Human gates

The following actions never proceed automatically. The operator's role at
each is to check that the required evidence and approval receipt are
present before advancing.

- **G0 governance** — campaign boundary and intended use approved by the
  scientific lead [4].
- **G1 runtime**, Option A (2×A100) or Option B (4×A100) qualification
  approved by the platform owner [4].
- **G2 data** — sensitive-data or consent decisions approved by the
  scientific lead; biological population definition approved by the
  domain expert [4].
- **G3 molecular**, antibody engineer approves construct; structural
  biologist approves antigen assembly; scientific lead approves generator
  condition [4].
- **G4 decoder** — model owner and independent scientific-method assessor
  approve the frozen bundle [4].
- **G5 sampling**, scientific lead and relevant domain expert approve
  the selection rule, comparator set, controls and nomination boundary
  [4].
- **G6 experimental** — scientific lead and relevant domain expert
  approve the experimental protocol before execution and the scope of any
  biological conclusion after the evidence package is complete [4].
- **G7 release**, scientific lead, relevant domain expert, and
  independent software/provenance assessor approve the release package
  and its evidence boundary [4].

## 5. Completion

At campaign completion the operator publishes exactly one release
record. The record names the campaign specification digest, the model
bundle digest, the frozen registry digest, the export-profile digest,
the run crate, and the capability manifest. It reports inactive features,
failures and limitations as well as active results [4].

The completion notification is a `run_complete` event on the bus. If any
required gate is `unavailable`, `blocked` or `failed`, the release is not
`run_complete`; it is `gate_fail` **critical**, and the operator does not
publish.

## References

1. Operator runbook (10.5 ch29) §A validate the package.
   `Omniverso-production-10.5-latex.pdf` p. 357.
2. Scientific-council protocol §1 risk classification.
3. Operator runbook (10.5 ch29) §F start the two primary sessions.
   `Omniverso-production-10.5-latex.pdf` pp. 358–359.
4. Development plan (10.5 ch28) §§28.2–28.9 gate-specific R3 deltas.
   `Omniverso-production-10.5-latex.pdf` pp. 348–355.
