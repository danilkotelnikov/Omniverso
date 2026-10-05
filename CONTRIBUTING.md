# Contributing to Omniverso

This repository is a scientific specification, not a codebase in the ordinary
sense. Every commit is expected to carry evidence, and the commit graph itself
is a decision log that a reader must be able to walk without loading any
external tool.

## Scope of one commit

**One section, one commit.** A commit touches exactly one documentation
section (for example, `engine/`, `data/`, `tech/`, `figures/plates/fig-04-x/`),
or one piece of tooling under `tooling/`. Multi-section commits are refused —
split them.

## Commit subject line

    <section>: <what changed>

- `<section>` is the path segment the change lives under, without a trailing
  slash. Examples: `engine`, `data`, `tech`, `figures/plates/fig-04-x`,
  `tooling/notify`, `tooling/reconcile`, `tooling/container`, `meta`.
- `<what changed>` is imperative and specific. "add", "revise", "correct",
  "lock", "regenerate" — never "update", "changes", "misc".
- 72 characters maximum. Wrap the body at 80.

## Commit body

The body records why the change is defensible, in terms a reviewer can check
without asking. Cover:

1. **What moved** — the concrete edits, not the diff.
2. **Why now** — the trigger (a source, a review, a gate, a decision).
3. **What was ruled out** — the alternative you considered and rejected.

## Trailer — evidence

Every commit ends with an `Evidence:` trailer that names the artefacts a
reviewer must inspect to confirm the change. Multiple lines are allowed.

    Evidence: literature/CLAIM_APPROVAL.md#claim-042
    Evidence: data/manifests/uniref90.yaml (sha256 8f4e…)
    Evidence: .omniverso/decisions.jsonl entry 2026-08-27T02:11:03Z
    Evidence: .omniverso/reconciliation/engine-2026-08-27T02-14-00.json

Additional trailers when applicable:

    Reconciled-by: sol-gpt-5.6 (record .omniverso/reconciliation/…)
    Adjudicated-by: chair
    Risk-class: R2
    Gate: quantitative PASS; source PASS; reproducibility R1
    Amends: 3f5a1c2

An empty or generic trailer (`Evidence: n/a`, `Evidence: see PR`) fails
review.

## Decision log

A commit that reflects a design or scientific decision **also** appends one
JSON object to `.omniverso/decisions.jsonl`. That file is append-only and
machine-readable. Never hand-edit it — use `tooling/log_decision.py`, which
writes one line of

```json
{
  "ts": "…",
  "actor": "…",
  "phase": "…",
  "decision": "…",
  "alternatives_considered": [ "…" ],
  "evidence": [ "…" ],
  "reversible": true
}
```

The `Evidence:` trailer of the commit points at the JSONL line (by timestamp)
so the commit and the decision log agree.

## What must not enter the repository

- Secrets, tokens, or private keys of any kind. `.gitignore` catches the
  common shapes; do not disable it.
- Generated PDFs, PNGs, or SVGs that are not versioned figure outputs.
  Rebuild them from the source.
- Editor state, macOS `.DS_Store`, Obsidian workspace files.
- Any file the user did not author or approve. When in doubt, ask.

## What must not be deleted

Files under the granted host paths are never removed with `rm`. Removal goes
through the platform's delete workflow (Trash, recoverable) so the user
retains the ability to undo. `edit_file` handles in-place edits; deletions
require an explicit approval.

## Reproducibility grade

Every computational claim carries an R-grade (R0…R4) per
`scientific-council-protocol`. A number in a section without a bound
`EvidenceLink` cannot pass review; a "clean" reproduction that in fact
reused a cached output is a failure, not a pass.

## When in doubt

Open a discussion under `meta/` with the question and the two most plausible
answers. Do not guess and do not silently pick one.
