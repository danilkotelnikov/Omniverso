# Resource self-identification and scenario profiles

Every Omniverso stage needs to know what it is running on before it decides whether it may run. This chapter specifies the probe that any host executes to describe itself, the five predetermined scenario profiles that the pipeline recognises, and the admission rule that maps a probe record to a profile. The probe under `tooling/hardware/probe.py` implements the specification, and its output enters the platform-qualification chain of [[Hardware/01 NVIDIA Training and Inference Qualification#2. Hardware, driver, and topology inventory]]. Neither the predecessor 10.1 chapters nor the 10.5 chapters contained this contract; the platform inventory previously described what a qualified accelerator profile looked like without saying how a fresh host self-identifies as a candidate for one.

## 1. Why the probe exists

Two consumers require a machine-readable record of the host before any admitted stage runs.

- The **automation controller** ([[Architecture/00 Automation Controller]]) admits stages by role. A qualified Cluster-B stage refuses on a CPU-only host with `profile_unavailable`, and a curate stage that requires 128 GB of host memory refuses on a workstation with 32 GB the same way. Both refusals are typed and follow from the probe record. The pipeline scatters no runtime introspection through stage code.
- The **platform-qualification ladder** ([[Hardware/01 NVIDIA Training and Inference Qualification]]) reads the probe record to fill the `inventory` arm of `Q-PLATFORM`. GPU count, driver version, and NCCL topology come from the probe first and are then refined by the arm's own qualified commands. A driver upgrade invalidates the qualification and the probe is the first record re-taken.

The probe is intentionally minimal. It does not attempt to establish correctness — the qualification arms establish that — but it produces the one record every later stage can read cheaply and deterministically.

## 2. Design rules

The probe follows five design rules:

1. **Standard library only.** The probe runs on the host writing-guard interpreter (Python 3.10) and inside the Apptainer image (Python 3.11 or 3.12); pinning to the standard library avoids a build dependency. Every external call is either a `subprocess` invocation of a discoverable executable or a `/proc` or `os` read.
2. **One shell call per fact.** Interactive prompts, package installs, and `sudo` are refused. A field the probe cannot measure without a privilege the probe does not have is emitted as `null` with a short reason code — never inferred from another field.
3. **Every value carries an explicit `source` string.** `/proc/cpuinfo`, `nvidia-smi --query-gpu=...`, `os.statvfs`, `shutil.which`, `platform.uname`. A reviewer can rebuild the probe decision from the record itself.
4. **Classification is a pure function of the collected record.** The admission rule inspects only fields already in the record; a reviewer can rebuild the profile decision without re-running the probe.
5. **Exit code 0 always, once the record has been written.** Admission decisions belong to the stage that reads the record; the probe's contract is limited to writing an honest description of what it saw.

## 3. The probe record

The probe emits one JSON object matching the schema `omniverso/hardware-probe` (version `1.0.0`). Top-level fields:

| Field | Meaning | Source |
|---|---|---|
| `schema_id`, `probe_version` | schema identity and probe release | constants |
| `started_utc` | ISO-8601 timestamp with `Z` suffix | `datetime.now(timezone.utc)` |
| `hostname` | `socket.gethostname()` | `socket` |
| `kernel` | `system`, `release`, `version`, `machine`, `python` | `platform.uname`, `platform.python_version` |
| `cpu` | `logical_count`, `physical_count`, `model`, `arch`, and each field's `source` | `/proc/cpuinfo`, `lscpu -J`, `platform.machine` |
| `memory` | `total_bytes`, `total_gib` | `/proc/meminfo:MemTotal` |
| `gpu` | `present`, `count`, `devices[]`, `driver`; per-device `index`, `name`, `vram_bytes`, `vram_gib`, `uuid` | `nvidia-smi --query-gpu=...` |
| `disk` | for each requested path: `total_bytes`, `free_bytes`, and their GiB conversions | `os.statvfs` |
| `container_runtime` | for `apptainer`, `singularity`, `docker`, `podman`: `present`, `path`, `version`, and — where relevant — `daemon_reachable`, `config_readable` | `shutil.which`, tool `--version`, `docker info` |
| `network` | for each anchor host: `reachable` (bool), `latency_ms`, `error` (on failure) | `socket.create_connection` on TCP/443 |
| `scheduler` | `present`, `kind` (`slurm`, `pbs-or-lsf`, `lsf`), `binary` | `shutil.which sinfo/qstat/bhosts` |
| `classification` | `profile`, `predicates`, `admission_rule` | pure function of the record |
| `elapsed_ms` | probe wall time | `time.monotonic` |
| `record_sha256` | SHA-256 over the canonically serialised record with sorted keys | `hashlib.sha256` |

Field absence is a first-class result. `nvidia-smi` missing from `PATH` produces `gpu.present = false` with `reason: "nvidia-smi-not-on-path"`, not an exception. A `docker` binary present with an unreachable daemon reports `present: true, daemon_reachable: false`. The record digest lets a downstream stage reference the exact probe result by hash.

## 4. The five scenario profiles

Five predetermined profiles admit or refuse work:

| Profile | Meaning | What it admits |
|---|---|---|
| `cpu_only` | no GPU present, host memory below the workstation floor | small CPU stages (report rendering, packer sanity, decision-log writes) |
| `workstation` | no GPU present, at least 64 GiB host memory and at least 16 logical cores | curate, MSA construction, packer, container-build |
| `single_gpu` | exactly one GPU present, no scheduler | Cluster-B stages under Option A's one-node profile with the single-GPU parity subset of `Q-PLATFORM` |
| `multi_gpu` | two or more GPUs present, no scheduler | Cluster-B stages under Option A or Option B once `Q-PLATFORM` admits the full-allocation arm |
| `cluster` | a batch-scheduler binary (`sinfo`, `qstat`, or `bhosts`) is on `PATH` **and** at least one GPU is present | Cluster-B stages submitted through the scheduler queue; the qualification arms still fire per-node |

The order above is the evaluation order: the first profile whose predicates hold wins. A host that matches no profile is emitted with `profile: "unclassified"` and a fully typed reason; the caller decides whether to refuse or record the unclassified state.

The two floors that define `workstation` — 64 GiB and 16 logical cores — reflect the curate-time roles of Cluster A: MSA construction, packing, and the container build require room for parallel workers and enough memory to hold representative reference indices, and both floors are chosen well below the declared Option A / Option B curate-side memory (512 GB) so a real workstation is a first-class citizen rather than a degraded cluster node.

## 5. Admission rule

The classifier is a small pure function of five predicates read from the record:

```python
gpu_count         = int(record["gpu"]["count"])
ram_gib           = float(record["memory"]["total_gib"])
logical_cores     = int(record["cpu"]["logical_count"])
scheduler_present = bool(record["scheduler"]["present"])

if scheduler_present and gpu_count >= 1:
    profile, rule = "cluster",     "batch-scheduler binary on PATH and at least one GPU present"
elif gpu_count >= 2:
    profile, rule = "multi_gpu",   "two or more GPUs present"
elif gpu_count == 1:
    profile, rule = "single_gpu",  "exactly one GPU present"
elif gpu_count == 0 and ram_gib >= 64.0 and logical_cores >= 16:
    profile, rule = "workstation", "no GPU; at least 64 GiB RAM and 16 logical cores"
elif gpu_count == 0:
    profile, rule = "cpu_only",    "no GPU present"
else:
    profile, rule = "unclassified", "no scenario matched"
```

`cpu_only` is an intentional first-class terminus of the ladder, not an error path. Many hosts a scientist actually owns are laptop-class CPUs; the pipeline admits them for what they can genuinely do (report rendering, decision-log writes, small planning stages) and refuses everything else with a typed `profile_unavailable` result rather than a scripted crash.

## 6. Refusal semantics

A stage that requires a profile the host does not carry emits

```json
{
  "status":       "unavailable",
  "reason_code":  "profile_unavailable",
  "required":     ["single_gpu", "multi_gpu", "cluster"],
  "observed":     "workstation",
  "probe_digest": "<record_sha256>",
  "admission_rule": "<admission_rule from classify>"
}
```

Both the required profile set and the observed profile enter the run-card. `probe_digest` is the same SHA-256 the probe wrote, so a reviewer can find the exact record that drove the refusal. The refusal is defence in depth against the failure mode the writing guard also targets: a gate that silently returns success. A stage that reads no probe record at all fails closed; a stage that reads a probe record with `profile: "unclassified"` fails closed unless its config explicitly opts into the unclassified state.

## 7. Reference probe result on the authoring host

The probe was run on the machine that authored this chapter. The classification block is reproduced verbatim below; the full JSON record is stored under `tooling/hardware/probe-result.json`.

```json
{
  "profile": "workstation",
  "predicates": {
    "gpu_count":         0,
    "logical_cores":     76,
    "ram_gib":           503.3,
    "scheduler_present": false
  },
  "admission_rule": "no GPU but the host has at least 64 GiB RAM and 16 logical cores -> workstation (CPU-heavy curation, MSA, packing, container build)"
}
```

Two observations from the reference run:

- The container-runtime block reports Apptainer 1.4.5, Docker (present but daemon unreachable — the sandbox does not expose the socket), and a `singularity` symlink that resolves to Apptainer. The `docker.daemon_reachable = false` value records, faithfully, what a user account can see: the socket is present but not exposed to this UID. The stage that reads the record decides whether that is admissible; the probe's contract is honest reporting.
- The network block records the two anchor hosts (`api.crossref.org`, `api.openalex.org`) as unreachable via raw sockets, with `gaierror: [Errno -3] Temporary failure in name resolution`. Under the platform's HTTP(S) proxy the same two hosts resolve and answer — Crossref's title lookup succeeded during citation verification for this section. The raw-socket check is honest, though: nothing on the network path is assumed until it is measured, and DNS-through-proxy is a distinct capability from direct DNS.

## 8. Refresh triggers

The probe record is re-taken when any of the following changes:

- driver, kernel, or CUDA runtime version;
- GPU inventory (a device added, removed, or its `nvidia-smi` UUID changed);
- container-runtime binary change;
- scheduler installation or removal;
- filesystem mount change that affects a monitored `disk_path`.

Every re-take produces a new `record_sha256`; every run-card carries that digest so a reviewer can identify the platform record that governed the run.

## 9. Invocation

```bash
# write a machine-readable record to stdout
python3 tooling/hardware/probe.py

# pretty-print to disk
python3 tooling/hardware/probe.py --pretty --out tooling/hardware/probe-result.json

# additional filesystem targets and network anchors
python3 tooling/hardware/probe.py \
    --disk-path / --disk-path /scratch \
    --net-host api.crossref.org --net-host api.openalex.org
```

The probe is standard-library-only, exits 0 whenever it produced a record, and takes 153 ms on the reference workstation described in §7 (`tooling/hardware/probe-result.json` field `elapsed_ms`). The probe is safe to invoke from a scheduler prolog, from a container start-up hook, and from the automation-controller admission step.

## 10. Boundary

The probe describes; it does not qualify. A host classified as `multi_gpu` still requires the platform-qualification ladder of Hardware/01 to run any GPU stage that produces an admissible artefact. A host classified as `workstation` still requires the curate-side gates and licence reviews. The probe's contribution is that these decisions are made against a single machine-readable record, produced by a single tool, with a single admission rule that a reviewer can rebuild from the record itself.
