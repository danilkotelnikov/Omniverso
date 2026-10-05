# Data curation and availability

This section states how Omniverso acquires, receives, reviews, curates, splits, admits, hashes, and hands off every dataset and vendored asset a downstream consumer resolves. Cluster A holds the scientific-curation stack. An object may cross to Cluster B once its source, receipt, curation record, and action-specific licence record all pass D0 admission — see [[File system/01 Data plane and provenance|File system/01 Data plane and provenance]].

## Files

- [[Data curation & availability/00 Dataset Registry|00 Dataset Registry]] assigns each proposed dataset or vendored asset a role, consumer, planning reservation, curation rule, and admission requirement. It owns every leakage threshold, temporal cutoff, and clustering command in the corpus, and covers §§0–8 of the roster.
- [[Data curation & availability/01 Source approval|01 Source approval]] maps dataset propositions to complete local originals and exact locators. It records the two approval chains: scientific claim approval and object-and-action licence review.
- [[Data curation & availability/02 Literature index|02 Literature index]] restores the reader-facing literature index and reading path. It cross-indexes 160 explanatory source notes, 43 scientific full-text objects, and 47 official implementation snapshots against the claim register.
- [[Data curation & availability/03 Claim approval|03 Claim approval]] is the project-wide scientific ledger. It states each proposition admitted into the design, its scope, the exact source locator, and its evidence class.
- [[Data curation & availability/04 Original source objects|04 Original source objects]] records each stored original and its SHA-256 digest.
- `data/manifests/_schema.yaml` (in [[File system/00 Repository layout|File system/00 Repository layout]]) defines the YAML contracts for source, MSA, competition, derived-reference, artefact, run-card, and gate records.

## Evidence classes

| Class | Meaning |
|---|---|
| `source-reported` | A proposition preserved from a complete primary or official source with an exact locator. |
| `planning` | A requested snapshot, capacity estimate, or workload reservation. |
| `realised` | A value computed from acquired bytes and bound to a manifest digest and reproducible query. |
| `engineering` | A project-owned role, threshold, command, policy, placement, or derivation rule. |
| `blocked` | A required source, receipt, measurement, primary licence record, or review record is still pending. |

The present corpus contains no `realised` values because acquisition and receipt run at D0. Future manifests preserve source-reported and realised quantities in separate fields, and any difference records both values with the reproducing query.

## Two approval chains

Scientific approval records the proposition, population and method, complete local original, exact locator, and content digest. Legal review records the governed object, the governing terms, the requested action, the terms digest, the reviewer, and the scoped decision. The review decision is `allow`, `restrict`, or `blocked`. Derived objects enumerate their parents and carry their own review. Quarantine is the engineering state used while a requested action awaits that review.

## Provenance and splits

Every registry row names its consumer. A realised receipt adds the retrieved object, file checksums, byte counts, source approvals, count query, curation transformations, deduplication key, overlap counts, and action-specific review. `data.lock` selects an admitted manifest set. `run-card.json` binds a stage to that data-lock profile, its implementation, inputs, outputs, hardware profile, and evidence records. Splits are frozen and hashed on Cluster A before training. See [[Data curation & availability/00 Dataset Registry#5. Splits, leakage control, and the temporal holdout|00 Dataset Registry §5]] for the four leakage axes and the temporal cutoff.

