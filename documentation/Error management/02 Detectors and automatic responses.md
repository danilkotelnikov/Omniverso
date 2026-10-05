# Detectors and automatic responses

Every class in [[Error management/01 Error taxonomy]] resolves through one
detector, one trigger, one automatic response, one escalation path, and, if
applicable, one human gate. This document names them. The detector is the
module that fires; the trigger is the input state at which it fires; the
response is what the platform does before any human sees the event; the
escalation is the notification event that reaches the bus at
`tooling/notify/`; and the human gate is present only where the class cannot
recover autonomously.

## 1. Detector table

Column meanings match the fields in the notification schema
(`tooling/notify/events.py`). `evidence_ref` is always the digest of the
failing fixture or the log-record path in the run crate.

| Class | Detector module | Trigger | Automatic response | Escalation | Human gate |
|---|---|---|---|---|---|
| E1.1 unknown field | `omniverso.provenance.manifest.validate` | field not in schema and not in registered supersession | reject record; write to `run-crate/gates/<gate>/negative/` | `gate_fail` warn | none |
| E1.2 missing required field | `omniverso.provenance.manifest.validate` | required key absent | reject record | `gate_fail` warn | none |
| E1.3 digest chain broken | `omniverso.provenance.canonical.verify` | recomputed SHA-256 differs from manifest | quarantine artefact; block downstream target | `gate_fail` error | domain expert on affected stage |
| E1.4 mutable execution identity | `omniverso.provenance.run_card.verify` | run card contains a mutable name where a signed digest is required | reject record | `gate_fail` error | platform owner |
| E1.5 credential mutation | `omniverso.provenance.signing.verify` | signature verifies but signer identity is not in the admitted list | halt stage; retain artefact for audit | `gate_fail` critical | scientific lead |
| E2 PT-* violation | `omniverso.numerics.*` and `omniverso.model.*` per PT owner | PT-N fixture rejected; see PT-1…PT-35 in [[Error management/03 Numerical and interface contracts]] | quarantine artefact; preserve failing fixture; record PT-N id in run card | `gate_fail` error | domain expert |
| E3 RV divergence | `omniverso.eval.regression` | RV-k output exceeds registered relative tolerance vs. RV vector | quarantine checkpoint; block downstream | `gate_fail` error | platform owner |
| E4 interface contract | `omniverso.model.state_schema`, `omniverso.model.decoder` | mask order violation, `d_design` mismatch, ineligible coordinate profile, non-orthonormal $B_e$, improper $R_c$, missing context rows, mismatched digest fields [1] | return typed unavailable; stage produces no admitted downstream target | `gate_fail` warn | none if class is unavailable; scientific lead if the contract was expected |
| E5.1 non-finite | `omniverso.workflow.controller.finite_check` | any of loss, grad, coordinate, decoded probability is NaN/Inf | write allocator trace; abort stage | `build_error` error | platform owner |
| E5.2 OOM | allocator trace | forward, backward, optimizer or communication buffer exceeds registered ceiling | write allocator trace; abort stage; retain partial trace | `build_error` error | platform owner |
| E5.3 NCCL timeout | `torch.distributed` reporter | collective exceeded timeout, correctness check fails, or bus bandwidth drops below registered floor | write NCCL log and `nvidia-smi topo -m` output; abort stage [2] | `build_error` error | platform owner |
| E5.4 disk exhausted | controller preflight and post-write check | remaining free space below registered floor at commit | halt commit; do not release checkpoint transaction | `build_error` error | operator |
| E5.5 rank termination | Distributed Checkpoint transaction | commit marker absent after publication window | roll back to last committed generation; do not resume until sane | `build_error` error | platform owner |
| E6.1 unlicensed source | `omniverso.data.acquire.licence_check` | source object without an admitted licence record | quarantine object; do not include in shard | `gate_fail` error | scientific lead |
| E6.2 acquisition digest mismatch | `omniverso.data.acquire.verify` | download digest differs from admitted digest | quarantine artefact; retain both hashes | `gate_fail` warn | none if acquisition retries succeed; scientific lead if root cause is the source |
| E6.3 split leakage | `omniverso.data.split.leakage` | related biological unit on both sides of a split at the required boundary | quarantine split; freeze downstream shards | `gate_fail` error | domain expert |
| E6.4 missing reference release | `omniverso.data.acquire.registry` | biological screen requires a reference release with no admitted asset | mark related screen `unavailable`; do not substitute | `gate_fail` warn | domain expert if the screen was required |
| E6.5 missing interface-corpus row | `omniverso.data.acquire.interface_corpus` | either synthetic-dimer or filtered-structural-multimer manifest row is absent before flow pretraining | either fail G2 or admit a matched source-departure ablation record [3] | `gate_fail` warn if ablation is admitted; error otherwise | scientific lead |
| E7.1 inactive judge | `omniverso.eval.contracts` | judge capability `active=false` | emit `unavailable` JudgeRecord; no selection score | none (routine) | none |
| E7.2 sample floor unmet | `omniverso.eval.evidence.fixed_horizon` | evaluator's $n$ falls below the signed floor | do not open the interval; return `unresolved` | `review_finding` warn | domain expert |
| E7.3 registry mutation | `omniverso.eval.evidence.registry_check` | id set at terminal differs from the signed 53-id set | halt release; retain both digests | `gate_fail` critical | scientific lead |
| E8.1 unresolved citation | `tooling/reconcile/` + reviewer | DOI or arXiv id fails to resolve, or resolved title does not match | block `section_committed` for that document | `review_finding` error | reviewer |
| E8.2 paraphrase without retrieval | reviewer | paragraph cites a source but no full-text or matched excerpt exists in the local corpus | block commit; require adjudication | `review_finding` error | reviewer |
| E8.3 reconciler disagreement | `tooling/reconcile/codex_review.py` | Codex/GPT-5.6 audit records disagree with author on a scientific claim | open two-round debate per [[Guidelines/06 The agent#5. The council debate rule]] | `reconciliation_done` warn | chair adjudication after round two |
| E9.1 signature failure | `omniverso.provenance.signing.verify` | public key rejects the signature | fail closed; halt stage; do not retry | `gate_fail` critical | scientific lead + platform owner |
| E9.2 credential exposure | `writing-guard/bin/hook_post_tool.py` + secrets scanner | secret token detected in a write path | reject the write; do not persist the fixture in a public artefact | `gate_fail` critical | scientific lead |
| E9.3 bind-path escape | sandbox settings + `omniverso.workflow.controller.bind_check` | write requested outside the grant allow-list | refuse the operation; log the requested path | `gate_fail` critical | scientific lead |
| E10.1 dirty clean replay | G7 gate | replay from immutable receipts fails to match the release digest | block release; preserve superseded record | `gate_fail` critical | scientific lead + provenance assessor |
| E10.2 digest mutation across builds | `tooling/container/` diff | two builds from the pinned definition produce different content-manifest digests | block release; open root-cause | `gate_fail` critical | platform owner |
| E11.1 unbound number | prose guard `academic` register (`ACD*` rules) | number appears in a claim without metric, cohort, unit, or evidence reference | block commit | `review_finding` warn | reviewer |
| E11.2 assay-outcome claim | reviewer against task-contract exclusions | text asserts an efficacy, potency, binding, immunogenicity or clinical outcome | block commit; require rewrite as computational nomination or evidence-linked claim | `review_finding` error | reviewer + scientific lead |
| E11.3 relabelled model score | reviewer + prose guard | model score presented as an experimental observation | block commit | `review_finding` critical | scientific lead |

## 2. Non-error typed states

These are not errors. They are the typed states that a detector emits when
its operation is defined but its prerequisites are not present. They
carry no severity because they are not events on the bus; they are fields
in the capability manifest, and the manifest is where a downstream consumer
reads them [4].

- `unavailable` — the capability is in the schema but has no admitted
  implementation
- `inactive`, the capability is registered but held out of the current
  configuration
- `unsupported` — the operation is defined but its prerequisites are
  unregistered
- `not_applicable`, the capability is outside the current campaign's
  domain
- `blocked` — an object-level or action-level review is incomplete
- `budget_exceeded`, a stage exhausted its declared compute or wall-time
  ceiling and produced no admitted output
- `unresolved` — the check cannot admit or reject on the evidence at hand
- `timed_out`, the check did not complete within its declared timeout

The one rule that binds these together: a downstream consumer reads the
typed literal. A downstream consumer never reads the absence of a check as
`pass`.

## 3. Detector timing

Detectors run in a fixed order to keep the platform's failure surface
predictable. The order matches the enforcement order in
[[Error management/05 Security reproducibility and recovery#1. Enforcement order]]
and the gate order in [[Workflow/03 Gate ledger]].

```mermaid
flowchart LR
    S["settings, sandbox, hooks"] --> M["E1 manifest and schema"]
    M --> R["E9 security and identity"]
    R --> D["E6 data plane"]
    D --> P["E2 PT and E4 interface"]
    P --> X["E5 execution and resource"]
    X --> V["E3 RV regression"]
    V --> J["E7 judge and evidence"]
    J --> C["E10 reproducibility"]
    C --> W["E8 review and E11 misconception"]
```

Two properties follow from this ordering. First, an E9 signature failure
short-circuits every downstream detector — the platform never runs E2 on an
artefact whose signature does not verify. Second, E8 and E11 are the last
detectors that fire because they operate on the assembled documentation, not
on the run-crate artefacts.

## 4. Response contract

Every automatic response satisfies four invariants:

1. It preserves the failing evidence. The response never deletes the
   failing fixture, log, or checkpoint. Repair creates a new run
   identifier.
2. It writes a typed literal to the capability manifest. No response
   silently promotes an inactive or unavailable feature to active.
3. It emits one notification event whose `evidence_ref` names the failing
   fixture by content hash.
4. It leaves downstream targets in a state that a controller re-run can
   read without ambiguity, `blocked` if a prerequisite is missing, or the
   typed unavailable state of the failing detector otherwise.

These invariants are what the recovery contract in
[[Error management/05 Security reproducibility and recovery]] depends on
when a session is interrupted and resumed. The recovery script does not
guess; it reads the typed literals.

## 5. Testing the detectors

Every detector is itself tested against a negative fixture that must trigger
it, a positive fixture that must not, and a failure fixture that must
propagate the failure state unchanged through every downstream record [5].
The three-way controls are registered per gate under
`run-crate/gates/<gate>/{positive,negative,failure}/`. A detector without
all three fixtures is inactive; a detector whose negative fixture stops
triggering it is a `gate_fail` warn against the detector itself.

## References

1. Numerical and interface contracts (10.5 revision), §24.1.1 packed
   state, §24.1.2 precision by tensor role.
   `Omniverso-production-10.5-latex.pdf` pp. 294–296.
2. NCCL User Guide.
   [Local snapshot](../../literature/official-docs/nvidia-nccl-overview.html);
   [source](https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/overview.html).
3. Bose et al., Scaling Atomistic Protein Binder Design with Generative
   Pretraining and Test-Time Compute, arXiv:2603.27950.
   `literature/proteina-complexa_2603.27950.md`.
4. Development plan (10.5 ch28) §28.1 operating contract.
   `Omniverso-production-10.5-latex.pdf` pp. 344–348.
5. Development plan (10.5 ch28) §28.1.1 executable gate ledger.
   `Omniverso-production-10.5-latex.pdf` p. 345.
