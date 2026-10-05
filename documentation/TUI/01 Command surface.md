# TUI command surface

The interface owns no scientific behaviour. Every action a screen offers resolves to a subcommand of `omniverso` or a call into the local monitoring endpoint at `127.0.0.1:8717`, both of which are defined outside the interface. This document names the exact command surface the interface drives and the artefact classes it reads.

The subcommand map originates in [[Hardware/00 Compute Topology and Job Distribution#1. Cluster roles and subcommand map]]. Cluster A owns `acquire`, `curate`, `msa`, `pack-shards`, and `build-image`. Cluster B owns `verify-image`, `qualify-platform`, `train`, `resume`, `test`, `assemble`, `sample`, `judge`, `select`, `benchmark`, and `report`. The interface is a client of the operator plane and therefore drives only the Cluster-B campaign stages plus the two Cluster-A preparation steps that a campaign consumes.

## 1. Stages the interface drives

| Screen | Command | Artefacts read | Artefacts written |
|---|---|---|---|
| Campaign definition | none — file editor and validator | `config/antigens/<ag>.fasta`, `config/epitope-masks/<mask>.json`, `campaign.yaml` | `campaign.yaml` (local, not manifest-bound) |
| Target and epitope registration | `omniverso msa`, `omniverso curate` (dry-run) | `sequences.parquet`, `manifest.json` under `curate/` and `msa/` | none — the campaign consumes the existing outputs |
| Generation | `apptainer run --nv image.sif sample` | `artifacts/msa/<ag>/`, `artifacts/weights/`, `campaign.yaml` | `artifacts/design/<ag>/proposals/` |
| Channel evaluation | `apptainer run --nv image.sif judge` | `proposals/` | `artifacts/design/<ag>/judged/` |
| Portfolio selection | `apptainer run --nv image.sif select` | `judged/` | `artifacts/design/<ag>/portfolio/` |
| Benchmark | `apptainer run --nv image.sif benchmark` | `portfolio/` | `artifacts/eval/<ag>/benchmark/` |
| Export | `apptainer run --nv image.sif report` | `benchmark/` | `artifacts/reports/<ag>/` |

The exact command strings are canonical in [[Architecture/02 Campaign Execution#1. The headless campaign]]. The interface never rewrites them; it composes the same string with values collected from the operator and shows the string in a modal before invoking it.

## 2. What the interface never does

- Change `--output-count` after `select` has been dispatched. The size is fixed before scores are inspected; that constraint is a mathematical requirement inherited from [[Engine/00 Mathematical Foundations]] §13 and the interface enforces it with a modal transition, not with a warning banner.
- Retry a stage on the operator's behalf when the stage returned `INFEASIBLE_PORTFOLIO`. That outcome is a scientific verdict on the campaign configuration, not a transient error, and it is displayed as a terminal state in [[TUI/05 Progress and errors#2.4 Terminal state]].
- Merge two campaign directories. The artefact-directory contract requires one campaign per directory; the interface's session picker in [[TUI/02 Screen wireframes#1. Home]] enumerates directories but never combines them.
- Open a socket outside `127.0.0.1:8717`. The monitor connection is loopback-only; the interface's networking module refuses to construct any other endpoint. This matches the site fixture in [[Architecture/02 Campaign Execution#2. The report artefact and the live surfaces]], which rejects every non-loopback listener.

## 3. Read-only monitor endpoints

The monitor exposes an HTTP surface bound to `127.0.0.1:8717`. The interface polls three endpoints and never issues writes to any of them.

| Endpoint | Payload | Poll interval |
|---|---|---|
| `GET /health` | `{"stage": …, "epoch": …, "pid": …, "started_utc": …, "phase": …}` | 500 ms while a stage is running |
| `GET /telemetry?since=<ns>` | per-rank chunk of the telemetry table (work rate, latency, phase time, memory, communication, device, compiler, storage), as documented in [[Architecture/02 Campaign Execution#2.1 Accelerator telemetry and profiling]] | 1000 ms while a stage is running |
| `GET /log?tail=<n>` | last *n* lines of the stage log, monotonically appended | on operator scroll only |

Polling stops the instant a stage exits. Cold start delay before the first `/health` reply counts against `--startup-timeout`, not against the stage.

## 4. Environment invariants the interface checks

Before the interface offers the operator any generative or evaluative action, it re-checks four facts. Each fact has an explicit source in the corpus and each check is a purely local file read.

1. **Container image present and verified.** `apptainer run --nv image.sif verify-image --image image.sif` returned exit code 0 on this host at least once since the image manifest was last stamped. The manifest hash is checked byte-for-byte against `artifacts/platform/image.digest`.
2. **Platform qualified.** `artifacts/platform/qualified.json` exists and its `qualified_utc` field is not older than the site-signed `platform.max_age_seconds` value. The rule is stated in [[Hardware/01 NVIDIA Training and Inference Qualification]]; the interface's check is a filesystem stat, not a rerun of `qualify-platform`.
3. **Weights present.** `artifacts/weights/COMMITTED.json` exists and the weights manifest is present and readable.
4. **MSA present.** `artifacts/msa/<antigen_id>/manifest.yaml` exists and its `antigen_id` matches the campaign configuration.

Each fact is reported in the health strip at the top of the home screen ([[TUI/02 Screen wireframes#1. Home]]) with one glyph per fact; a red glyph blocks the corresponding screen transition and names the exact fact that failed.

## 5. Non-interactive fallback

Every screen offers a `.export-command` action bound to `:x`. Instead of dispatching, it copies the fully composed `omniverso …` or `apptainer run …` string to the terminal's clipboard integration when one exists, and otherwise writes it to `./last-command.sh` under the campaign directory. Operators who prefer to run stages by hand — either because the site's SSH forward is a two-hop tunnel, or because they are recording a session for a reviewer — take the exported command out of the interface and run it under whatever wrapper they already trust. The interface then rejoins the campaign the next time it is started in that directory, and the state machine's *Resume* transition (see [[TUI/03 State machine]]) picks up wherever the operator left it.
