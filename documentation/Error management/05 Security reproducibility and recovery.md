# Security reproducibility and recovery

This document names the enforcement order, the fail-closed defaults, and
the recovery contract the platform runs when a session is interrupted,
when a bridge event is untrusted, or when a signed identity fails. It
merges the 10.5 revision §33 with the operator recovery and requalification
rules from the 10.1 development plan [1, 2].

## 1. Enforcement order

Enforcement is a strict ladder. Every operation passes each rung before
the next is consulted [1]:

1. **Managed settings** — the site's persistent configuration.
2. **Permission deny rules**, explicit denies over commands, paths and
   domains.
3. **Sandbox filesystem and network boundaries** — the granted paths and
   the network allowlist.
4. **Deterministic PreToolUse hooks**, the `writing-guard/bin/hook_*.py`
   scripts, parsed as JSON input; never `eval`; unsafe interpolation
   refused; fail-closed on any security invariant.
5. **Human confirmation** — the last rung; nothing below promotes an
   automatic action past this rung.

The order is one-way. A permissive setting at rung 1 does not unlock a
deny at rung 2. Every rung logs its reason and its exit path.

Official settings precedence is `managed → command line → local → project →
user`.

## 2. Fail-closed defaults

The disabled-by-default surface is recorded literally in
[[Guidelines/01 The operator]]: `web`, `browser`, `delegate`, `write` and
any until-clean loop [1]. Admission of any of these requires:

- segment-safe path validation,
- independent patch approval,
- URL scheme, host, size, timeout and digest controls,
- secrets exclusion from snapshots, logs and bridge payloads.

A bridge candidate keeps `dry_run: true` and read-only behaviour until
those controls pass. The bridge quarantine is a security control, not a
convenience preference.

## 3. Run-record contract

Every material run records: task ID, branch or worktree, Claude version
and model, effective settings, plugins, MCP identities and scopes, pins,
sources, commands and results, commits, external actions, rulings,
checkpoint, rollback and next safe action [1]. The run record is signed
against the artefacts it names; a record that names an artefact whose
digest has since mutated is itself invalid and its emitter is treated as
untrusted.

The live bridge is quarantined [1]. Publication and scientific workflows
never invoke the live bridge while any archived local mapping contains
`dry_run: false`; that mapping is non-admitted and unsafe for reproducible
builds.

## 4. Recovery contract

Recovery treats any bridge event as untrusted until read-only defaults,
`dry_run: true`, explicit opt-in for `web`, `browser`, `delegate` and
`write` operations, segment-safe path authorisation, independent patch
approval, URL, size, timeout and digest controls, secret exclusion, and
tests are present and recorded [1].

After an interruption the recovery procedure is deterministic:

1. Read `.scientific-harness/shared/ledgers/progress.md`.
2. Inspect Git and worktrees for uncommitted changes.
3. Verify every external action recorded since the last commit before any
   retry.
4. Confirm commits and tests are consistent with the recorded next-safe
   action.
5. Resume from the next safe action; never delete worktrees with
   uncommitted files; never merge, push or publish without an approved
   decision [1].

The recovery contract does not guess at the intended next action. It reads
the typed literals from the run crate and the capability manifest, and
routes on them. If the typed literals are inconsistent, for example, if a
capability appears `active` in the manifest but its owning gate record is
`failed` — the recovery halts and emits a `gate_fail` **critical** event.

## 5. Requalification triggers

The invalidation map from the development plan [2] is the reproducibility
side of this contract. A change to any identity-bearing input returns
every dependent stage to qualification. The superseded record stays
addressable; the new record is a fresh run identifier, never an edit of
the old one.

| Change | Required response |
|---|---|
| image content, dependency, model asset, or data lock | rebuild the content manifest and rerun affected smoke, regression, and scientific gates |
| driver, CUDA, cuDNN, NCCL, GPU topology, compiler, distributed backend, precision, checkpoint format, or inference engine | reopen affected `Q-PLATFORM` arms |
| state schema, coordinate profile, basis rule, masks, standardisation, or decoder | invalidate dependent checkpoints, vectors, densities, metric results, and downstream gates |
| panel manifest, reference measure, pair oracle, endpoint map, threshold grid, or evidence tuple | create a new registry-bound evaluation; earlier results retain their original scope |
| judge, co-folder, physics protocol, or retention policy | rerun judge qualification, inference profile, storage preflight, and affected scientific rows |

Work is complete only when the final release stage can reconstruct every
released decision from signed inputs and typed evidence without reading
mutable external state [2].

## References

1. Security, reproducibility and recovery (10.5 revision), §33.
   `Omniverso-production-10.5-latex.pdf` p. 366.
2. Omniverso development plan §15 requalification triggers.
   the predecessor development plan.
