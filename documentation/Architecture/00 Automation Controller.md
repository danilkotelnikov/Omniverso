# Automation Controller

This note specifies a prospective two-tier workflow. Cluster A owns acquisition, admission, curation, MSA construction, shard packing, and image assembly. Cluster B owns image verification, platform qualification, training, testing, inference assembly, sampling, judging, portfolio selection, benchmarking, and reporting. A single edge crosses the tier boundary: a manifest-bound transfer initiated outside Snakemake. The contract admits no cross-cluster RPC and no shared-filesystem assumption.

```mermaid
flowchart TB
    subgraph A["Cluster A"]
        direction LR
        A1["Admit and curate"] --> A2["Pack data"]
        A3["Build signed SIF"]
    end
    A2 --> M{"Content-manifest valid?"}
    A3 --> M
    M -->|"no"| X["Typed halt"]
    M -->|"yes"| Q["Verify and qualify on B"]
    Q --> T["Train or resume"]
    T --> E["Test and assemble"]
    E --> S["Sample, judge, select"]
    S --> R["Benchmark and report"]
```

The corresponding two-cluster execution topology is shown in the system-contract figure.

Every resource value below is an engineering request. Admission is governed by signed machine inventory and measured qualification records, not by planning targets.

## 1. Reproducible harness, authentication boundary and bridge quarantine

Interactive tooling fronts the controller, but no chat runtime, browser session, connector, or debate mode executes a project step. Execution belongs to `snakemake` on the qualified image; every other surface is advisory. Authentication is per-service and non-interchangeable. An OpenAI API key belongs to server-side workloads and never enters a prompt. A Claude Code login is a browser session with its own scope and cannot invoke a Codex-authenticated command. A service-account token is a workload identity for one named service. The controller refuses to run when a credential appears in the campaign manifest, in a log stream, or in the environment of an inference process. The credential scan of [[Technical stack/00 Stack Lock#9. Credentials]] enforces the boundary at image-build time; §8 extends the same rule to execution.

Bridge quarantine. An experimental cross-agent bridge (Claude/Codex debate, MCP-mediated fan-out, cross-session ledger) is admitted only after a read-only profile with `dry_run: true` passes the MCP policy and security-recovery contracts of [[Architecture/02 Campaign Execution]] §4. The archived live mapping is retained as a historical record; execution routing bypasses it entirely.

## 2. Per-cluster workflows

Two Snakemake workflows are owned by this chapter. `workflow/A.smk` runs the Cluster-A stages `acquire`, `curate`, `msa`, `pack-shards`, and `build-image`. `workflow/B.smk` runs the Cluster-B stages `verify-image`, `qualify-platform`, `train`, `test`, `assemble`, `sample`, `judge`, `select`, `benchmark`, and `report`. Each rule declares its inputs, outputs, resources (`mem_mb`, `cpus_per_task`, optional `gpus`, `time_min`), and a `run-card` hook invoked by the controller after every successful call. The rule graph is content-addressed: an input-digest change re-fires the downstream rules, and no rule edits an existing output in place.

**Executor and entry points.** Cluster A uses the default local executor with `workflow/A.smk` as its entry point. Cluster B uses `snakemake-executor-plugin-slurm` 1.2.0 with `workflow/B.smk`, and falls back to the local executor for the single-node profile of Option A. The two `.smk` files are the sole authorised Snakemake surfaces; neither cluster loads the other's file. The site profile lives at `workflow/site.yaml` and pins `sbatch`, `scontrol`, and workflow-executor command templates, executable digests, captured version output, expected output grammar, signal timing, requeue rule, and resource-field mapping. A changed executable or template invalidates the site qualification.

**Version control and data.** The project uses git 2.51.2 for code and DVC 3.67.1 for the immutable data plane. DVC binds every artefact by digest and never overwrites; a data change produces a new lineage and a new pinned commit. `git status` on a run root must be clean before an admissible artefact is produced. The run-card records the git commit and the SHA-256 of the on-disk `dvc.lock` file (see `dvc_lock_sha256` in §3). The lock file lives at the repository root and is the reader-facing artefact that the digest identifies.

## 3. The run-card.json contract

Every stage output directory carries `run-card.json` and `manifest.json`. Together they form the reproducibility contract:

| Field | Contents |
|---|---|
| `stage` | one of the workflow rules, e.g. `train`, `sample`, `judge` |
| `command` | the exact `apptainer run ... omniverso <stage> ...` invocation |
| `image` | the `sif_sha256` transport digest and the content-lock digest of [[Technical stack/00 Stack Lock]] |
| `platform_digest` | `q_platform` (see [[Hardware/01 NVIDIA Training and Inference Qualification#1. Qualification object]]) |
| `probe_digest` | `record_sha256` from the resource self-identification probe of [[Hardware/02 Resource Self-Identification and Scenario Profiles#3. The probe record]] |
| `git_commit`, `dvc_lock_sha256`, `data.lock` | source and data locks |
| `inputs`, `outputs` | ordered list of `(name, path, sha256, size_bytes, class)` records |
| `rng` | the seed vector, the seeding-adapter digest, and the initial RNG-state digest for CPU and every local CUDA device |
| `resources` | requested and realised CPU-h, GPU-h, peak host memory, peak device memory per device, disk write bytes, and network egress bytes when applicable |
| `duration` | started-at, finished-at, wall-clock seconds |
| `env` | environment variables that affect numerics or reproducibility, redacted |
| `retry_lineage` | list of `(attempt, exit_code, terminal_status)` records; a retry never mutates its predecessor |
| `resume_parent_run_card_sha256` | on a resume, the `card_sha256` of the parent run-card whose checkpoint this run resumed from; a fresh run leaves the field null |
| `terminal_status` | one of `completed`, `failed`, `interrupted`, `rejected`, `blocked`, `unsupported`, `budget_exceeded` |
| `card_sha256` | SHA-256 of the canonically serialised run-card, computed after every other field |

The card digest is a self-hash and is written into the manifest that names it. A downstream consumer verifies both the input-record digests and the run-card digest before acting on the record.

## 4. Gate before run

Before any rule fires, the controller runs the following admission chain in order. A failure returns a typed disposition and halts the affected node without degrading it.

1. **Git and DVC** clean; commit and lock digests captured.
2. **Content-manifest** for every declared input matches its stored digest.
3. **Image verification.** `apptainer verify image.sif` exits zero, and the extracted-root content-lock digest matches [[Technical stack/00 Stack Lock#4. Locks, hashes, and signing]].
4. **Resource probe.** `tooling/hardware/probe.py` runs; the classified profile matches the rule's declared required-profile set. A `profile_unavailable` disposition halts here (see [[Hardware/02 Resource Self-Identification and Scenario Profiles#6. Refusal semantics]]).
5. **Platform qualification.** For GPU-bearing rules on Cluster B, `Q-PLATFORM` has a passing signed disposition for the current platform digest.
6. **Licence review.** Every referenced object has an admitted `licence_review_contract` for the requested action, per [[Technical stack/00 Stack Lock#8. Licence compliance]].
7. **Capability manifest.** For a rule that consumes a gated lane, the lane is `active` in the current release's `CapabilityManifest` ([[Architecture/01 Platform Architecture#5. Active and gated lanes]]).

The gate report enters the run-card as `admission_checks` with one line per predicate, its status, and the digest of the evidence that passed it.

## 5. Long-job policy

Training and heavy sampling are long jobs. The controller assumes preemption is possible and treats every checkpoint as the durable state.

- **Signals.** The launcher registers `SIGTERM` and `SIGUSR1` handlers that finalize a distributed checkpoint before termination. Slurm site profiles set `--signal=B:USR1@120` where the site permits. The realised advance-warning window enters the run-card.
- **Requeue.** A Slurm requeue re-runs the same rule with `--rerun-incomplete`. The launcher resumes from the last committed checkpoint generation and writes `resume_parent_run_card_sha256` (§3) with the `card_sha256` of the parent run-card. The resume chain is therefore explicit and machine-readable. A partial generation is rejected by the loader (see [[Hardware/01 NVIDIA Training and Inference Qualification#10. Distributed checkpoint transaction]]).
- **Idempotency.** Every rule computes an idempotency key from `(input-record digests, config digest, output role)`. The controller reuses an existing completed output only after verifying the same key and the same output digest.
- **Retries.** A retry produces a new run-card with a new `card_sha256` and its retry lineage names its predecessor. Retries never share a random seed unless the profile explicitly requires it.
- **Interrupted stage.** An interrupted stage stays visible as a `terminal_status: interrupted` run-card; the controller commits no output pointer for that attempt.

## 6. Canonical serialisation

Every hash-bearing project object is serialised through `omniverso.provenance.canonical_json_v1` before its digest is taken. The fully qualified identifier is load-bearing: the digest is reproducible only against exactly this serialiser, and a fork or shim carrying the same short name but different rules produces a different hash and therefore a different identity. The rules are:

- UTF-8 without a byte-order mark.
- object keys sorted lexicographically by their unescaped code points.
- no insignificant whitespace between tokens.
- integers written without a decimal point.
- non-integer numbers written as `repr(float(x))` under CPython 3.12, so that a value hashes to one identity on every host.
- `NaN`, `+inf`, `-inf` rejected before serialisation.
- lists preserve their input order.
- Unicode escaped only when the code point is a control character.
- terminating `\n`.

The `omniverso.provenance.canonical` module owns the reference implementation of `omniverso.provenance.canonical_json_v1`. A run-card, manifest, `CampaignSpec`, `StateSchema`, `SamplingProfile`, or platform record enters the identity chain only after passing the round-trip test that canonical bytes, once parsed and re-serialised, reproduce the same bytes.

YAML source and MSA manifests follow the data-manifest field contract. Their parsers reject aliases, custom tags, duplicate keys, invalid Unicode, and non-finite numbers. The resulting semantic object passes through `omniverso.provenance.canonical_json_v1` before hashing.

## 7. Execution authority and provenance ledger

`omniverso` is the single authorised entrypoint, invoked as `apptainer run --nv image.sif omniverso <stage> ...`. The Snakemake rule wraps that invocation and adds only the site-specific mount, resource, and scheduler decoration. `snakemake --dry-run --profile workflow/B` reproduces the exact rule graph, command digests, and dependency edges from a clean environment; a mismatch fails the site qualification of §8.

The **decision log** is `$OMNI/.omniverso/decisions.jsonl`. Every design or scientific decision that a later reader would need to understand appears there exactly once, as one JSON line. The schema is fixed: `ts`, `actor`, `phase`, `decision`, `alternatives_considered`, `evidence`, `reversible`. The only supported writer is `tooling/log_decision.py`. Each write is `O_APPEND`, so concurrent appenders are safe. The log is never edited in place; a superseded decision is recorded as a new line whose `evidence` cites the earlier entry.

The **event bus** is `$OMNI/.omniverso/events.jsonl`. Every stage `start`, `progress`, `gate_pass`, `gate_fail`, and `terminal_status` transition writes one event through `tooling/notify/notify.py`. Adapters (console, telegram) are readers of the bus, never peers of the controller. An adapter failure never blocks the bus write.

## 8. Operational qualification

The site profile stores the exact `sbatch`, `scontrol`, and workflow-executor command templates, executable digests, captured version output, accepted output grammar, signal timing, requeue rule, and resource-field mapping. A sandbox job exercises submission, environment propagation, rank launch, signal receipt, checkpoint completion, requeue, terminal failure, and dependency cancellation. The workflow dry-run must reproduce the registered dependency graph and command hashes. Any changed executable, template, output grammar, or scheduler policy invalidates the qualification.

**Pre-data commitment.** Every release-bearing object in `evidence_contracts` must be immutable before outcomes are read. The controller reads the config digest and every referenced evidence-tuple digest at admission time and writes them into the campaign run-card. A configuration that references a mutable evidence tuple fails admission.

**Credential scan at execution time.** In addition to the image-build credential scan of [[Technical stack/00 Stack Lock#9. Credentials]], the controller re-scans the environment of every stage subprocess for secrets before the process begins. A hit is a hard fail that writes a `terminal_status: rejected` run-card with `reason_code: "credential_leak_at_execution"`; no output pointer is committed. The scan set is the one used by the build.
