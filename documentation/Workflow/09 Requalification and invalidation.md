# Requalification and invalidation

A change to any identity-bearing input returns every dependent stage
to qualification [1]. The superseded record stays addressable; the new
record is a fresh run identifier, never an edit of the old one [2].

This document is the closed form of that rule. It names which changes
trigger which requalification actions, and it names the invalidation
propagation that Follows from each.

## 1. Requalification triggers

The invalidation map from the 10.1 development plan [1]:

| Change | Required response |
|---|---|
| image content, dependency, model asset, or data lock | rebuild the content manifest and rerun affected smoke, regression, and scientific gates |
| driver, CUDA, cuDNN, NCCL, GPU topology, compiler, distributed backend, precision, checkpoint format, or inference engine | reopen affected `Q-PLATFORM` arms |
| state schema, coordinate profile, basis rule, masks, standardisation, or decoder | invalidate dependent checkpoints, vectors, densities, metric results, and downstream gates |
| panel manifest, reference measure, pair oracle, endpoint map, threshold grid, or evidence tuple | create a new registry-bound evaluation; earlier results retain their original scope |
| judge, co-folder, physics protocol, or retention policy | rerun judge qualification, inference profile, storage preflight, and affected scientific rows |

## 2. Invalidation propagation

The rule of thumb: **every requalification returns every downstream
gate to qualification, but does not blank the historical evidence**.
The historical record is preserved so a reviewer can compare the old
and new outputs.

Propagation by trigger class:

- **Image or lock change.** Every SIF-consuming gate (G1..G7) reopens.
  Data-plane records at G2 are unaffected unless the lock touches
  their transformation dependencies; check the DVC lock.
- **Runtime or topology change.** Every training and sampling record
  reopens. Data-plane records at G2 are unaffected. The `Q-PLATFORM`
  digest is the primary artefact.
- **State schema or decoder change.** Every checkpoint reads under the
  old schema is historical only; new checkpoints require a new
  schema-and-decoder pair. G3..G7 reopen.
- **Panel or evidence-tuple change.** The registry digest changes,
  which changes every downstream gate that reads it. G5..G7 reopen.
- **Judge or co-folder change.** The judge's own gate reopens. G5
  reopens. G7 reopens if the judge participated in the release.

## 3. Machine-readable trigger record

Every requalification writes one record at
`run-crate/requalification/<utc-timestamp>.json`:

```json
{
  "trigger":       "image | runtime | schema | panel | judge | mixed",
  "identity_delta": {"before_digest": "...", "after_digest": "..."},
  "downstream_reopened": ["gate_G2", "gate_G4", ...],
  "operator":      "...",
  "approval_receipt": {...}
}
```

The record is a prerequisite of the first reopened gate's admission.
The reopened gate refuses to run without it.

## 4. What requalification is not

Requalification is the platform's mechanism for saying, faithfully,
that the world changed and the evidence must catch up. The prior
admitted record stays addressable; requalification stands alongside it
as a new admitted state rather than replacing the earlier row, and it
is filed as a scheduled evidence event rather than a defect.

Requalification is also not a way to change the claim class after
outcomes are known. A repair that changes an endpoint, dataset, model,
threshold, unit, biological definition, tolerance, or claim class
after outcomes are known is refused by the shared lifecycle rule [2],
and its `capability_state` is `failed`.

## 5. Completion criterion

Work is complete when Phase 8 can reconstruct every released decision
from signed inputs and typed evidence without reading mutable external
state [1]. Any downstream reader that would rely on a mutable name
instead of a signed digest is the deferred defect for a follow-up
requalification, not a release blocker in the current commit.

## References

1. Omniverso development plan §15 requalification triggers.
   the predecessor development plan.
2. Development plan (10.5 ch28) §28.10 invalidation map.
   `Omniverso-production-10.5-latex.pdf` p. 355.
