# NVIDIA Training and Inference Qualification

Omniverso training, co-folding, or optimized inference produces an admissible
artefact only after the accelerator qualification recorded here has been cleared.
The qualification covers the selected candidate profile: Option A's two-GPU A100
node or Option B's separate four-GPU A100 node. Hardware figures in planning
documents become operational facts through the signed inventory and measurements
specified below.

The numerical, distributed-backend, and inference qualification ladder, including the ten-arm signed disposition, is consolidated in the compute-topology figure. This note remains the formal owner of thresholds, evidence fields, and requalification triggers.

## 1. Qualification object

The immutable image and the realised runtime have separate identities:

$$
q_{\mathrm{platform}}
=H\!\left(
h_{\mathrm{image}},
h_{\mathrm{hardware}},
h_{\mathrm{driver}},
h_{\mathrm{topology}},
h_{\mathrm{backend}},
h_{\mathrm{precision}},
h_{\mathrm{compiler}},
h_{\mathrm{checkpoint}}
\right).
$$

Here $H$ is the canonical SHA-256 construction of the automation controller, $h_{\mathrm{image}}$ is the content-lock digest from [[Technical stack/00 Stack Lock]], and the remaining terms are canonical digests of realised configuration and test records. A driver change preserves $h_{\mathrm{image}}$ and invalidates $q_{\mathrm{platform}}$ until the affected tests pass again.

Every accelerator statement has one of four states:

| State | Meaning |
|---|---|
| `planned` | configuration or threshold declared before execution |
| `qualified` | required commands and tests passed on the bound platform |
| `failed` | a required test ran and failed |
| `unsupported` | the profile has no passing qualification record |

Only the signed test record confers `qualified` status. It contains raw observations, derived summaries, thresholds fixed before the comparison, exact commands, exit codes, per-rank logs, and hashes of every trace.

## 2. Hardware, driver, and topology inventory

The Cluster-B admission job records:

- GPU product name, architecture, total memory, UUID, VBIOS, ECC mode and counters, MIG mode, persistence mode, power limit, and application clocks where available;
- CPU model, NUMA layout, host RAM, kernel, container runtime, scheduler allocation, and mounted storage;
- resident NVIDIA driver, image CUDA runtime and toolkit, loaded cuDNN and NCCL libraries, PyTorch build, Python, and glibc;
- `nvidia-smi topo -m`, PCIe link width and generation, NVLink state, CPU affinity, and GPU-to-NIC mapping when a network fabric is present;
- the environment variables that affect CUDA, NCCL, PyTorch compilation, allocation, and deterministic execution.

The inventory captures command output as bytes and stores a parsed JSON representation. The parser never replaces the raw evidence.

CUDA compatibility is evaluated from the resident driver and the image runtime. CUDA 12.6 Update 3 has a corresponding Linux driver version of 560.35.05 in NVIDIA's release table. A different resident driver enters the profile through NVIDIA's minor-version or forward-compatibility conditions and a successful runtime test. The compatibility package is installed when that documented path requires it. The project records the actual driver in every platform profile.

## 3. NCCL and communication qualification

One process owns one GPU. The launcher binds `LOCAL_RANK` to the CUDA device before model construction. The selected full-allocation job — two GPUs for Option A or four for Option B — then performs:

1. a PyTorch process-group smoke-test with a barrier and known-value all-reduce;
2. `nccl-tests` all-reduce, reduce-scatter, and all-gather sweeps over sizes that include training-gradient and FSDP-buffer scales;
3. repeated correctness checks under the exact container, scheduler, CPU affinity, and GPU visibility used by training;
4. a timeout injection that demonstrates per-rank diagnostics and controlled termination are collected.

The result records algorithm bandwidth, bus bandwidth, latency, correctness errors, topology, every explicit NCCL setting, and the digest of the collective-test executable. Environment overrides are introduced to solve an observed topology or transport problem and remain part of the bound profile. Debug settings are removed from steady production unless their measured overhead is accepted. Production timeouts use PyTorch's NCCL monitoring and trace-buffer controls when the pinned release supports them. The run-card records the resolved values.

## 4. Distributed training backend ladder

Backend selection follows measured equivalence and cost:

| Stage | Configuration | Question answered | Admission output |
|---|---|---|---|
| T0 | one GPU, eager, IEEE FP32 reference | does the model and loss execute correctly? | reference loss, gradients, updates, memory, trace |
| T1 | one GPU, eager, production precision | does mixed precision preserve the registered observables? | precision-equivalence record |
| T2 | selected full allocation: two GPUs on Option A or four on Option B, native DDP | what are the unsharded throughput, memory, and communication costs? | option-matched DDP baseline |
| T3 | FSDP2 `fully_shard`, or pinned FSDP1 when the locked release requires it | does sharding enable a required context or improve the admitted objective? | sharding comparison |
| T4 | selected backend plus activation checkpointing | which context buckets fit, and at what cost? | final training profile |

DDP is the first multi-GPU baseline because it synchronizes gradients across model replicas and leaves model-state residency easy to inspect. FSDP is selected when it enables a required context bucket or wins a predeclared memory and throughput objective. `FULL_SHARD` shards parameters, gradients, and optimizer states. `SHARD_GRAD_OP` shards gradients and optimizer states while retaining unsharded parameters after the forward pass. CPU offload is treated as a state-placement policy whose host-memory and throughput effects require measurement.

The project chooses one distributed owner for a locked release:

- `torchrun` plus native PyTorch DDP or FSDP2 and Distributed Checkpoint is the preferred current design;
- Lightning Fabric plus FSDP1 is admissible only as a pinned alternative with its own launch, state-dict, optimizer, and resume tests;
- one run never combines two launchers or two checkpoint owners.

The comparison holds global batch size, sample order, gradient accumulation, optimizer, scheduler, initialization, and logged steps fixed. Each rank processes a disjoint local batch. The test compares loss, gradient norm and direction, parameter-update norm, validation observables, peak memory, samples per second, and collective time.

## 5. Tensor-role precision contract

Precision is specified by tensor role. A phrase such as "bf16 training" is insufficient.

| Tensor role | Baseline dtype | Candidate production dtype | Required check |
|---|---:|---:|---|
| persistent trainable parameters | FP32 | FP32, or backend-declared original dtype | state-dict dtype and byte ledger |
| forward and backward matrix inputs | FP32 | BF16 autocast on A100 | loss and activation parity |
| gradient reduction | FP32 | FP32 for the operational DDP baseline | distributed parity and overflow rate |
| accumulated gradients | FP32 | FP32 unless qualified otherwise | accumulation-order test |
| AdamW first and second moments | FP32 | FP32 | optimizer-state inspection |
| scalar loss and norms | FP32 | FP32 | nonfinite and drift checks |
| log-sum-exp, Sinkhorn and CG residual statistics | FP32 or FP64 by numerical-contracts | unchanged unless separately qualified | numerical-contract tests |
| emitted coordinates and scientific scores | contract-defined | contract-defined | downstream geometry and ranking parity |

The operational DDP baseline is the exact profile in [[Hardware/00 Compute Topology and Job Distribution#4. Training qualification on the selected hardware profile]]: `gradient_as_bucket_view=true`, FP32 accumulated gradients and reduction, no communication hook, and no communication-precision transform. Its positive bucket cap, resolved bucket order, and `static_graph` setting are lock fields. A BF16 reduction or communication hook is a separate candidate profile, never an implicit range inside the baseline.

Under the common FP32-parameter AdamW baseline, 160 million parameters account for approximately 0.64 GB of parameters, 0.64 GB of gradients, and 1.28 GB of first and second moments in decimal units — the arithmetic is $160\times10^6\text{ params}\times4\text{ B}\times(1+1+2)=2.56\text{ GB}$ and enters the platform record as its own derivation-audit line item. This 2.56 GB ledger excludes activations, gathered parameters, communication buckets, temporary kernels, fragmentation, and framework-specific copies. The runtime state inspection and the allocator trace own the realised number.

PyTorch AMP combines autocast with optional gradient scaling. A100 Tensor Cores support BF16, which is the primary mixed-precision candidate. A `GradScaler` is part of the FP16 fallback and its state enters the checkpoint. BF16 uses its wider exponent range without an automatic scaler; a model-specific numerical study governs any additional scaling.

TF32 has its own field for matrix multiplication and convolution. The implementation uses the API of the locked PyTorch release and records the resolved settings. IEEE-FP32 reference regions run in a separate process or at a process-wide synchronization point because backend precision settings are process-global.

## 6. Numerical equivalence gates

Every performance profile is compared with the eager IEEE-FP32 reference on a fixed fixture set containing short, median, maximum admitted, irregular, empty-mask, and near-degenerate cases. The comparison reports:

- absolute and relative loss error;
- cosine similarity and norm ratio for selected gradients;
- parameter-update error after one step and after ten steps;
- frequency and location of NaN and infinity;
- coordinate RMSD after alignment and contract-specific geometric residuals;
- score error, rank correlation, top-$k$ overlap, and gate-decision agreement;
- end-to-end validation metrics owned by the model-validation contract.

Thresholds are fixed from the reference implementation and scientific sensitivity analysis before the candidate profile is inspected. CUDA floating-point operations may differ because operation order and floating-point addition are not generally associative, so numerical comparisons use scale-aware tolerances rather than a universal bitwise rule.

## 7. Memory and activation checkpointing

Memory qualification runs every admitted length, MSA-depth, and batch bucket. It records the first iteration separately from later steady iterations, because DDP bucket views are established after the first iteration. It reports:

- `torch.cuda.memory_allocated`, `memory_reserved`, maximum allocated and maximum reserved bytes;
- PyTorch allocator snapshots for the first iteration, a later steady iteration, and the peak step;
- device total usage, host peak RSS, pinned-memory use, and checkpoint-staging memory;
- allocations by persistent state, activations, gradients, collectives, compiler workspaces, and temporary kernels where attribution is available;
- forward, backward, optimizer, and recomputation time.

Activation checkpointing starts at transformer-block boundaries with `use_reentrant=False`, passed explicitly, unless the locked implementation has a measured compatibility reason for another mode. PyTorch recommends the non-reentrant variant and documents the behavioral differences.

An admitted bucket has a measured reserve for allocator variation, checkpoint staging, and monitoring. An out-of-memory result marks that exact bucket and profile `unsupported`. Every other sharding, precision, or checkpointing profile has an independent memory record.

## 8. Input pipeline contract

The data loader preserves sample identity across ranks, workers, epochs, and restarts:

- shard assignment is disjoint across ranks and workers;
- shuffle has a declared bounded buffer and a recorded generator state;
- length and MSA-depth bucketing preserves masks, padding semantics, and sample counts;
- `drop_last`, incomplete accumulation windows, and the global-batch denominator are explicit;
- a stateful sampler or data pipe stores the mid-epoch cursor; otherwise resume occurs only at a declared epoch or shard boundary;
- `num_workers`, `prefetch_factor`, `persistent_workers`, pinned memory, and nonblocking transfers are selected from data-wait, host-memory, and H2D measurements.

The qualification compares sample identifiers and augmentation-rule identifiers alongside losses. Worker seeds are derived through the pinned PyTorch procedure and stored with the sampler state. Worker count and pinned-memory loading are selected from workload measurements.

## 9. Compiler and kernel profiles

Eager execution is the semantic reference. Each compiler profile is a named tuple

$$
c=(\text{backend},\text{mode},\text{fullgraph},\text{dynamic policy},\text{shape buckets},\text{cache policy}).
$$

Qualification records:

| Field | Required observation |
|---|---|
| graph capture | captured graphs and graph-break sites |
| guards | shape and value guards for every bucket |
| recompilation | count and cause under a fixed workload replay |
| cold cost | compilation and autotuning wall time |
| warm cost | steady latency and throughput after warm-up |
| memory | peak device and host memory during compile and steady execution |
| equivalence | all checks from §6 |
| cache | key inputs, hit or miss result, and cache digest |

Dynamic shapes are supported by PyTorch compilation and require an observed guard and recompilation record. The warm-up corpus covers every admitted bucket. `TORCH_LOGS` or the pinned release's equivalent produces the graph-break, recompilation, and dynamic-shape report.

PyTorch scaled-dot-product attention is the default attention implementation. FlashAttention or another custom kernel enters as a separate profile with a wheel or build compatibility record, operator-level equivalence, end-to-end equivalence, memory, and throughput results. An explicit Triton package override is excluded unless the PyTorch compatibility closure and the compiled model both pass.

## 10. Distributed checkpoint transaction

The selected distributed backend uses PyTorch Distributed Checkpoint for sharded model and optimizer state. The checkpoint payload contains:

- model, optimizer, scheduler, EMA, and FP16 scaler state when present;
- global optimizer step, epoch, microstep within accumulation, and completed-sample count;
- CPU and every local CUDA RNG state;
- sampler, data-pipe, shard, and augmentation generator state;
- training configuration, data lock, platform qualification, precision, backend, and compiler digests;
- schema and checkpoint-format versions.

PyTorch Distributed Checkpoint coordinates distributed save and load and supplies the state-dict mechanisms required by distributed models.

The project adds a publication transaction. Transactional checkpoint publication — rank-local staging, complete-set verification, load checking, atomic `COMMITTED.json` publication, and rejection of partial generations — is shown in the system-contract figure. The directory name is unique for the optimizer step. Every rank writes to staging. The controller waits for all save futures, verifies the expected files and hashes, performs a load check, synchronizes the storage boundary required by the site filesystem, and then publishes a small `COMMITTED.json` manifest atomically. Loaders accept only a committed generation. A later checkpoint never mutates an earlier generation.

Asynchronous save permits one in-flight generation. CPU and pinned-memory staging are budgeted before enabling it. The controller records staging completion and storage completion separately and waits for both before exit, requeue, or mutation of state that the staging implementation still reads.

Qualification injects rank termination during staging and writing, disk exhaustion, a missing shard, a corrupted shard, a stale commit marker, and process termination after publication. It also tests save and load round trips, resumed-versus-uninterrupted execution, and any supported world-size change. A world-size transition remains `unsupported` until its reshard test passes.

## 11. Profiling and telemetry

Instrumentation follows a hierarchy:

1. PyTorch timers and memory counters run continuously with low overhead.
2. A scheduled PyTorch Profiler trace covers a small number of steady-state steps.
3. NVTX ranges identify input, H2D, forward, backward, collectives, optimizer, checkpoint, cofolder, and post-processing regions.
4. Nsight Systems captures focused end-to-end timelines.
5. Nsight Compute inspects isolated kernels selected from the timeline.

Nsight Systems supports focused collection and NVTX ranges; Nsight Compute collects kernel-level performance and memory metrics with nontrivial profiling overhead.

Each step or inference request reports wall time and, where applicable, data wait, H2D, forward, backward, collective, optimizer, checkpoint, and output-write time. Campaign summaries include p50, p95, and p99 latency; samples, residues, tokens, or candidates per second; peak CUDA allocated and reserved memory; host RSS; collective time and overlap; GPU utilization, clocks, power, temperature, throttling; ECC and Xid events; and PCIe and NVLink counters available from the site. Per-rank raw logs remain available behind a rank-zero summary.

## 12. Inference qualification

The eager upstream implementation is the reference for the flow model, the frozen decoder, the critics, and every external cofolder. Each GPU runs one long-lived worker with one resident model instance. Independent candidate jobs use process- or scheduler-level parallelism and do not create an NCCL process group.

Optimization proceeds through named profiles:

| Profile | Admission condition |
|---|---|
| eager BF16 or FP32 | §6 passes; this is the operational baseline |
| `torch.compile` | §9 passes for every admitted bucket |
| CUDA Graph | shapes, allocations, and control flow are capture-compatible; replay passes §6 |
| Torch-TensorRT or TensorRT | export and operator coverage are complete; min, opt, and max shapes are declared; engine passes §6 |
| quantized or distilled model | new model-profile id and full scientific validation |

TensorRT profiles bind engines and timing caches to the model digest, builder flags, TensorRT and CUDA versions, GPU architecture, precision, and shape ranges. Qualification reports build time, cold start, warm-up policy, p50, p95, and p99 latency, throughput, peak memory, numerical error, rank correlation, top-$k$ overlap, and final gate-decision agreement.

Upstream cofolders receive independent qualification. Boltz, Chai, and IgFold each retain an eager path until their exact version, operators, input modes, and result fields pass the compiler profile.

## 13. Platform admission gate

`Q-PLATFORM` is an engineering precondition for GPU scientific gates. It passes when all required arms below pass for the same platform digest:

| Arm | Required evidence |
|---|---|
| `inventory` | complete hardware, driver, library, topology, and environment record |
| `cuda_runtime` | CUDA allocation, kernel, synchronization, and error-propagation smoke-test |
| `nccl` | selected two- or four-GPU collective correctness and registered bandwidth floor |
| `precision` | BF16 or TF32 candidate passes §6 against IEEE FP32 |
| `distributed` | selected backend passes one-versus-full-allocation parity and performance criteria |
| `memory` | every enabled bucket completes with the registered reserve |
| `checkpoint` | round trip, interruption, corruption, and resume tests pass |
| `compiler` | each enabled compiled profile passes §9; eager may pass with compiler arm `not_enabled` |
| `inference` | each enabled inference profile passes §12 |
| `telemetry` | required metrics and raw per-rank artefacts are present |

The gate record points to raw evidence and contains no fabricated fixture, throughput, tolerance, or memory result. A feature-conditional arm can be `not_enabled` only when the capability manifest excludes that feature. The gate is re-run after a driver, GPU topology, PyTorch, CUDA, cuDNN, NCCL, distributed backend, precision, compiler, checkpoint-format, or inference-engine change.
