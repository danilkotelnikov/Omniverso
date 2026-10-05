# Benchmark harness

The `benchmark` stage is the hands-on interface between an operator or a reviewer and the F-gate result: one subcommand, one input directory, one output directory, and one deterministic evaluation of the falsifier registry. The design is bounded by two rules from the acceptance contract in [[Benchmarking/02 Acceptance rule]]:

1. The stage never estimates a value it did not measure.
2. The stage never masks a component-gate failure. When an evaluation is not admissible the stage writes `blocked_*` or `*_unavailable` into the per-arm status, and it keeps writing every other measurement it *could* make.

The section is organised as four panels — fixture registry, calibration and reruns, gate scoring surface, reproducibility ledger emit — matching the earlier `v11-benchmarking-harness` skeleton.

## 1. Invocation

The `benchmark` stage is invoked exactly as documented in [[Architecture/02 Campaign Execution#1. The headless campaign]]:

```bash
apptainer run --nv image.sif benchmark \
  --in  artifacts/design/${antigen_id}/portfolio/ \
  --out artifacts/eval/${antigen_id}/benchmark/
```

The `--in` directory carries the finished portfolio and its manifest; the `--out` directory is written by the stage with the F-gate result, per-arm evidence, telemetry, and a reproducibility ledger row. The exact write layout is:

```text
artifacts/eval/<ag>/benchmark/
  manifest.json           # canonical hash-of-hashes, produced last
  run-card.json           # inputs, environment, image digest, platform digest
  fgate.json              # per-falsifier verdict, one row per registered id
  arms/
    F-Gphi/               # per-arm evidence, one directory per falsifier id
    F-CHI/
    ...
  telemetry/
    stage.log             # monotonically appended stage log
    telemetry.parquet     # per-rank fields listed in Hardware/03
  reproducibility/
    ledger.jsonl          # one line per benchmark run; see §7 below
```

## 2. Fixture registry

Every falsifier row from [[Benchmarking/03 Falsifier registry]] resolves to a **fixture set** at benchmark time. A fixture set is a signed set of `(input, oracle, threshold, method, digest)` tuples that the harness reads and then never modifies. Fixtures are stored under `artifacts/curate/fixtures/<falsifier_id>/` on Cluster A and hashed into the `data.lock` file described in [[Data curation & availability/00 Dataset Registry]].

A fixture set carries three required fields and one optional:

| Field | Type | Meaning |
|---|---|---|
| `falsifier_id` | string | matches one row of the registry table |
| `evaluation_set_digest` | sha256 | binds the exact evaluation set used |
| `threshold_value_committed_utc` | ISO 8601 | the timestamp at which `value` in the row was committed, before any evaluation |
| `oracle_digest` | sha256 (optional) | binds the exact oracle checkpoint when the arm consumes an oracle |

A fixture with a missing required field is refused at ingest. The stage exits with a non-zero code and writes `manifest.json` only if every registered falsifier has a resolvable fixture (either evaluated or explicitly `not_evaluated` with a reason).

## 3. Calibration

Calibration is the step by which every one-sided empirical bound becomes admissible. The `benchmark` stage performs calibration once per falsifier arm and stores the calibration output in `arms/<falsifier_id>/calibration.json`. The bound is a fixed-horizon one-sided empirical interval in the failure direction; the acceptance rule in [[Benchmarking/02 Acceptance rule]] restates the same rule for the campaign report.

Two facts about calibration are enforced mechanically:

- Every calibrator names its evaluation set digest, its committed sample-unit count, its bootstrap seed, and the multiplicity correction it applies. A missing field invalidates the arm.
- Every calibrator is *pre-outcome-registered*: the calibration is fitted on a set whose designs are held out from the evaluation set, and the stage refuses to run the arm if the two sets share a design. See [[Data curation & availability/00 Dataset Registry]] for the split-construction rules.

## 4. Reruns

A **rerun** re-executes one arm on a strictly larger sample-unit count. Reruns are supported for every arm whose evaluation set digest is stable across the growth; they are not supported for arms whose evaluation set is fold-based (leave-one-cluster-out or leave-target-out), because in that case the rerun is a new experiment, not a growth.

A rerun writes a *new* line to `arms/<falsifier_id>/history.jsonl` and updates `arms/<falsifier_id>/current.json`; the previous `current.json` becomes an entry in `history.jsonl`. The F-gate result in `fgate.json` is derived from `current.json`, not from any historical value. The rule prevents the tempting mistake of choosing the historical rerun with the friendliest verdict.

## 5. Gate scoring

A gate scoring pass walks the registry, reads `arms/<falsifier_id>/current.json`, and writes one row per falsifier into `fgate.json`. Each row carries the fields defined by the gate-record schema (see [[Benchmarking/07 Gate record schema]]) and additionally a `hardware_profile` field naming the exact operating mode under which the arm was scored — that is, one of the modes documented in [[Benchmarking/09 Hardware operating modes]].

The gate scorer is deterministic. Given the same set of `arms/*/current.json` files and the same registry, it produces byte-for-byte identical `fgate.json`. The determinism is a property of the ordering (the same order as `propertyNames.enum` in [[Benchmarking/07 Gate record schema]]), the JSON serialiser (`ensure_ascii=False`, sorted keys), and the timestamp handling (every embedded timestamp is the arm's `evaluated_utc`, not the scoring wall clock).

## 6. Replay

Replay is the operator's action: take a completed `artifacts/eval/<ag>/benchmark/` directory and produce a byte-for-byte identical `fgate.json` under a fresh working copy of the image and the platform. The `benchmark` stage supports replay explicitly:

```bash
apptainer run --nv image.sif benchmark \
  --replay artifacts/eval/${antigen_id}/benchmark/ \
  --out    artifacts/eval/${antigen_id}/benchmark-replay/
```

Replay reads the input's `run-card.json`, resolves the fixtures by digest, and refuses to run if any fixture cannot be resolved. It writes a fresh `fgate.json` and a fresh `manifest.json`; it then diffs the two `manifest.json` files and exits 0 only if the hash-of-hashes match. A mismatch is a reproducibility defect and the exit code names the arm that differs.

Replay covers the R2 (same-environment rerun) and R3 (clean-environment rerun) reproducibility grades defined in the council protocol. It does not cover R4 (independent re-implementation); an R4 grade requires a separate implementation and is out of scope for the `benchmark` stage.

## 7. Reproducibility ledger

Every benchmark or replay writes one line to `reproducibility/ledger.jsonl` inside its output directory. The line's shape is:

```json
{
  "ts": "2026-08-27T13:11:47Z",
  "campaign_id": "cmp-2a91",
  "antigen_id": "spike-rbd",
  "kind": "benchmark" ,
  "image_digest": "sha256:…",
  "platform_digest": "sha256:…",
  "input_digest": "sha256:…",
  "output_digest": "sha256:…",
  "hardware_profile": "cluster_b_a100_40gb",
  "arms_scored": 53,
  "arms_evaluated": 47,
  "arms_blocked": 4,
  "arms_source_unavailable": 2,
  "elapsed_seconds": 1124
}
```

The ledger is append-only; a run that overwrites `manifest.json` still leaves the previous ledger line as a history entry. The ledger is the file an auditor reads when asked whether a result is reproducible.

## 8. What the stage does not do

- The stage does not choose which falsifiers to evaluate. Every registered falsifier is scored; unavailable arms are recorded, not skipped.
- The stage does not shift a committed threshold. If a threshold looks wrong, the fix is a new fixture set with a new `threshold_value_committed_utc`, not a change to the current fixture.
- The stage does not consume an unfrozen `campaign.yaml`. It reads only the finished portfolio directory and the fixture directory; the campaign config lives above the harness in the automation controller (see [[Architecture/00 Automation Controller]]).
- The stage does not attempt cross-platform reproducibility. The rule is stated in [[Benchmarking/07 Gate record schema#Gate record schema]]: a valid F-gate result names one image digest and one platform digest.

## 9. Ownership

The `benchmark` stage is owned by the platform, not by any tenant. Its source lives under `omniverso/benchmark/`; its container image is `image.sif` from [[Technical stack/00 Stack Lock]]; its fixture registry is a versioned data artefact under [[Data curation & availability/00 Dataset Registry]]. A tenant that wants to run a private benchmark provides an antigen and a signed export profile, not a new implementation.
