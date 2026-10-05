# Compute Topology and Job Distribution

This note maps Omniverso stages onto two declared execution roles connected by a manifest-verified handoff. Cluster A owns networked acquisition, build, and curation; Cluster B owns offline qualified training and execution. These names denote trust and execution roles, not an invented hardware topology. Option A can execute the two stages sequentially on one node but supplies no physical separation; its run-card must record the effective network decision. Option B places the Cluster-A role on its Xeon head and the Cluster-B role on its separate GPU node. [[Hardware/01 NVIDIA Training and Inference Qualification]] converts the selected planning hardware description into a signed accelerator profile. Compute gates live in the model-validation contract, and dataset provenance lives in the data-plane contract and the dataset registry.

```mermaid
flowchart TB
    subgraph A["Cluster A · networked"]
        direction LR
        A1["Acquire"]
        A2["Curate"]
        A3["Pack data"]
        A4["Build SIF"]
        A1 --> A2 --> A3
    end
    A3 --> H["Reviewed manifest handoff"]
    A4 --> H
    subgraph B["Cluster B · offline"]
        direction LR
        B1["Verify and qualify"]
        B2["Train and assemble"]
        B3["Sample and judge"]
        B4["Benchmark and report"]
        B1 --> B2 --> B3 --> B4
    end
    H --> B1
    B4 -. "reviewed return" .-> A2
```

The publication-scale cluster handoff is shown in the system-contract figure.

## 1. Cluster roles and subcommand map

`omniverso <stage>` is the single planned entrypoint. The table defines roles and becomes active through signed machine and command-smoke records.

| Cluster | Hardware | Subcommands | Mode |
|---|---|---|---|
| **A — build and curation** | Option A: CPU phase on the same one-node profile with 512 GB host memory; Option B: Xeon 8368 head node with 512 GB host memory. Storage reservations are separate data-estate fields, not inferred hardware facts. | `acquire`, `curate`, `msa`, `pack-shards`, `build-image` | proposed `curate` environment; every external asset remains review-gated |
| **B — training and execution** | Option A: the same node with 2×NVIDIA A100-40 GB and 512 GB host memory; Option B: a separate node with 4×NVIDIA A100-40 GB and 192 GB host memory. | `verify-image`, `qualify-platform`, `train`, `resume`, `test`, `assemble`, `sample`, `judge`, `select`, `benchmark`, `report` | proposed `runtime` environment; qualified offline execution required |

Option A is a two-rank candidate and Option B a four-rank candidate. Each becomes active only after its CPU, storage, GPU, topology, runtime, and command inventory has been signed. The retired Xeon-Gold 128-GB GPU-node description is a historical reference retained for audit; admission decisions select between Option A and Option B alone.

```text
# Illustrative commands only; realised profiles and paths are manifest-bound.
# Cluster A — build the image and prepare data (CPU)
omniverso acquire     --config sources.yaml --out artifacts/receipts/
omniverso build-image --out image.sif                 # rootless Apptainer --fakeroot build
omniverso curate      --config curate.yaml --out artifacts/curate/
omniverso msa         --in  artifacts/curate/ --out artifacts/msa/
omniverso pack-shards --in  artifacts/curate/ --out artifacts/shards/

# Cluster B — everything else, in-container and offline
apptainer run --nv image.sif verify-image --image image.sif
apptainer run --nv image.sif qualify-platform --out artifacts/platform/
apptainer run --nv image.sif train    --shards artifacts/shards/ --out artifacts/ckpt/
apptainer run --nv image.sif test     --ckpt   artifacts/ckpt/   --out artifacts/eval/
apptainer run --nv image.sif assemble --ckpt   artifacts/ckpt/   --out artifacts/weights/
apptainer run --nv image.sif sample   --antigen ANTIGEN.fasta --msa artifacts/msa/ \
                                       --weights artifacts/weights/ --out artifacts/design/proposals/
apptainer run --nv image.sif judge    --in artifacts/design/proposals/ --out artifacts/design/judged/
apptainer run --nv image.sif select   --in artifacts/design/judged/ --out artifacts/design/portfolio/
apptainer run --nv image.sif benchmark --in artifacts/design/portfolio/ --out artifacts/eval/benchmark/
apptainer run --nv image.sif report   --in artifacts/eval/benchmark/ --out artifacts/reports/
```

## 2. The hand-offs

The bridge is one file copy plus a provenance return; neither cluster reaches across to the other.

- **Acquisition boundary into A:** source bytes enter through the Cluster-A acquisition boundary or another authorised staging service, then face D0 receipt, source-approval, checksum, and action-scoped licence review. No physical third host is required by the scientific contract.
- **A to B:** objects may move after the exact use and transfer actions are admitted. Each tranche is immutable under its manifest and re-hashed at receipt. Scientific identity comes from the content-manifests; the run-card also records the transport mechanism.
- **B to A:** `reports/` (campaign summaries and run-cards) would feed the next curation round, and — for the heavy energetics tier — admitted candidate complexes could be returned for batch MM-GBSA or Flex-ddG on the inventory-confirmed Cluster-A CPU profile, with a manifest-bound $\Delta G$ table returned to B. That route is enabled only after the hardware, software, licences, and numerical profile are qualified. In-campaign developability and physics gates are specified for in-container execution on B; the proposed B-to-A offload is reserved for memory-heavy batch energetics.

## 3. Artefact-directory contract

Each stage is required to read and write a **self-describing directory**: every scientific input is referenced from the copied-in manifests, and every output the next stage needs is listed in the copied-out manifest. Containment and socket-blocking tests verify that an implementation does not reach undeclared host paths or network resources. Each output carries `manifest.json` and `run-card.json` so the consumer verifies completeness before running.

```text
curate/   (A)  manifest.json run-card.json data.lock sequences.parquet clusters.tsv splits.json
msa/      (A)  manifest.json run-card.json <antigen_id>/{msa.a3m, paralog_surfaces.npz} index.tsv
shards/   (A)  manifest.json run-card.json data.lock shard-*.tar shards.json   # WebDataset-style
ckpt/     (B)  manifest.json run-card.json config.yaml dcp/ COMMITTED.json metrics.jsonl
eval/     (B)  manifest.json run-card.json fgate.json predictions.parquet
weights/  (B)  manifest.json run-card.json state-schema.json schedules.json flow_denoiser.safetensors decoder.safetensors scorers/
design/   (B)  manifest.json run-card.json proposals/ judged/ portfolio/ state-schema.json
reports/  (B)  manifest.json run-card.json summary.md run-cards/ benchmark.json
```

**Contracts.** A stage directory contains the directory-level scientific payload. Runtime admission also requires its run-card, qualified image, source approvals, action-scoped licence records, and every checkpoint, data, profile, or auxiliary object named by digest. `train` verifies `shards/`; `sample` verifies `weights/` and the per-antigen `msa/` directory. A missing or mismatched object blocks the stage. Cluster A freezes and hashes `curate/splits.json` before image assembly, and every downstream stage verifies that split gate.

## 4. Training qualification on the selected hardware profile

The training owner is native PyTorch under `torchrun`. One process owns one GPU. The qualification ladder executes single-GPU eager IEEE FP32, single-GPU production precision, then full-allocation DDP on the selected profile: two GPUs for Option A or four GPUs for Option B. A measured FSDP candidate follows that option-matched DDP baseline. DDP remains selected when the required context buckets fit and its registered throughput and memory objective wins. FSDP2 `fully_shard` is the preferred sharded design for a PyTorch release that supports the required API; a pinned FSDP1 profile is permitted when the locked release and compatibility suite require it. Lightning Fabric is an alternate owner and cannot share a run with the native launcher or checkpoint owner. [[Hardware/01 NVIDIA Training and Inference Qualification#4. Distributed training backend ladder]] contains the comparison protocol.

The locked training profile has the following schema:

```yaml
distributed:
  owner: native_pytorch
  launcher: torchrun
  backend: ddp | fsdp2 | fsdp1
  world_size: integer                  # selected option: exactly 2 or 4
  sharding_strategy: null | full_shard | shard_grad_op
  wrap_policy_digest: null | sha256
  gradient_as_bucket_view: true
  bucket_cap_mb: positive_number
  static_graph: boolean
  communication_hook: none
  communication_precision_transform: none
precision:
  parameter_dtype: float32
  compute_dtype: bfloat16
  accumulated_gradient_dtype: float32
  reduction_dtype: float32
  optimizer_state_dtype: float32
  tf32_matmul: explicit
  tf32_cudnn: explicit
batch:
  global_size: integer
  microbatch_per_rank: integer
  accumulation_steps: integer
  partial_final_accumulation: false
  partial_accumulation_policy_sha256: null
  drop_last: boolean
checkpoint:
  owner: torch_distributed_checkpoint
  schema_version: string
```

The baseline validator requires `global_size == world_size * microbatch_per_rank * accumulation_steps` for every optimizer update. A profile that supports a partial final accumulation sets `partial_final_accumulation: true`, binds a non-null policy digest, and records the realised effective batch and loss-normalisation weight for that update; it is a separate comparison profile and cannot enter the fixed-global-batch parity arm by implication.

For the nominal 160 M parameter model, a common FP32-parameter AdamW ledger contains approximately 0.64 GB parameters, 0.64 GB gradients, and 1.28 GB first and second moments. The 2.56 GB subtotal excludes activations, unsharded compute buffers, communication buckets, compiler workspaces, temporary kernels, and allocator fragmentation. Under the exact DDP baseline above, gradients accumulate and reduce in FP32, no communication hook or precision transform is installed, and `gradient_as_bucket_view: true` aliases steady-state buckets to gradient storage after the first iteration. The additional steady-state bucket allocation is therefore 0 bytes per parameter — a steady-state figure only; the first iteration is described separately. The train lock records the positive `bucket_cap_mb`, the resolved bucket order and `static_graph` value, and qualification stores allocator traces for the first iteration and later steady iterations. Any `gradient_as_bucket_view: false`, reduced-precision, or communication-hook configuration is a separate measured profile. A stored BF16 pair tensor with shape $[800,800,256]$ contains 327 680 000 payload bytes. Real peak memory, throughput, and context limits come from the bucketed measurements in Hardware/01 §7.

Length and MSA-depth buckets have separate batch, accumulation, activation-checkpoint, and crop settings. Activation checkpointing passes `use_reentrant=False` explicitly unless the pinned implementation has a qualified exception. A CPU-offload profile records every offloaded tensor class, host-memory high-water mark, and throughput result.

Every training checkpoint uses the transaction in the automation-controller contract and [[Hardware/01 NVIDIA Training and Inference Qualification#10. Distributed checkpoint transaction]]. It includes model, optimizer, scheduler, EMA, optional FP16 scaler, step counters, all RNG state, and the data cursor. The selected backend, precision profile, buckets, measured limits, platform digest, state-schema digest, coordinate profile, intrinsic basis or context-frame rule, and master-clock schedule digests enter the train lock. Statistical comparisons group only records with identical state and transport contracts.

## 5. Assembly, inference, and benchmarking on Cluster B

After `test` passes its gates, `assemble` consolidates a committed distributed checkpoint into manifest-bound inference weights. The assembly includes the exact `state_schema` from the generative substrate and both master-clock schedules. `sample` packs only `e_res` rows, applies the profile dimension $11n_e-3$ or $11n_e$, and runs the registered field and critics. `judge` evaluates the retained proposals through the co-folding and physics stack, and `select` applies the exact-size portfolio rule. Eager inference is the semantic baseline. Compilation, CUDA Graph, Torch-TensorRT, TensorRT, quantized, and distilled profiles require the separate admission records in Hardware/01 §12.

`select` accepts `output-count` as a positive integer only. Automatic sizing is rejected. Realised marginal coverage gain may be reported after the fixed panel is complete. Memory levers are part of the qualified runtime profile.

**Judging uses a rectangular fixed schedule.** Before outcomes are read, the qualification stage selects one fixed positive integer $S_{\mathrm{profile}}$ from measured memory, throughput, and fixed-horizon judge behaviour. Every survivor then receives exactly that many registered seeds, so the Slurm array extent is known before submission and the worst-case artefact footprint is the actual reservation basis. $S=15$ remains the F-C4 planning comparator. The signed qualification record supplies the production value. The candidate adaptive schedule runs as an offline replay with read-only access to completed traces; array extent, purchased compute, and retained candidates remain fixed.

## 6. Artefact retention and per-campaign size caps

The planning Cluster-B storage profile is shared by checkpoints, design output, and benchmark artefacts, and judge output is expected to be the fastest-growing term. A dense $800\times800$ float32 PAE matrix contains $640{,}000$ values, or $2{,}560{,}000$ payload bytes before format overhead. Multiplication by the planning fold count yields the preflight reservation. Machine measurements and artefact manifests supply realised free space and per-class bytes, which drive the tiered retention policy.

| Class | Retained | Rationale |
|---|---|---|
| Co-fold summary record | every model: ipTM, pTM, per-chain pLDDT, interface-PAE mean or min over the interface block, seed, diffusion-sample index | the reranker consumes only these; ~1 kB per model, so 30 000 models cost tens of MB |
| Full PAE matrix | top `pae_retain_n = 200` candidates by reranker score, and every candidate entering a physics tier | `--write_full_pae` is selected per invocation for records consumed by interface diagnostics |
| Coordinate files | the best model per candidate per seed for admitted candidates; the single best model for triaged-out candidates | replay is possible only within the qualified upstream profile and its registered tolerance |
| MD trajectories | frames at 10 ps stride for the gated candidates; full-resolution trajectories deleted after the interface-RMSD statistic is computed | the interface-RMSD statistic and the retained frames satisfy the gate's replay contract |
| Checkpoint generations | the last three plus every generation whose hash appears in an accepted run-card | a checkpoint referenced by a valid run-card is never collectable |

The campaign controller takes `artefact_budget_gb` from the campaign config and computes the projected footprint from `panel_size`, `seeds`, `triage_ratio`, and the retention tiers before `sample` starts. A projection above the budget or free-space measurement fails configuration. The campaign run-card records realised bytes per class for the next capacity estimate.
