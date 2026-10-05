# Phase decomposition

The 10.1 development plan decomposes the programme into nine phases
(Phase 0, Phase 0B, Phase 1..Phase 8) whose task lists name the concrete
subtasks and executable actions required at each stage [1]. This
document preserves those task lists as the sub-task decomposition that
sits under the G0..G7 gate graph in [[Workflow/02 Phases G0-G7]]. The
merge is one-way: each phase's task list is the sub-task expansion of
one or more gate criteria, and the phase-to-gate binding is derived —
not assumed — in [[Workflow/05 Phase-to-gate crosswalk]].

## 1. Phase graph

```mermaid
flowchart TB
    P0["Phase 0 · stack lock"] --> P0B["Phase 0B · platform qualification"]
    P0 --> P1["Phase 1 · data plane"]
    P0B --> P2["Phase 2 · state and decoder"]
    P1 --> P2
    P2 --> P3["Phase 3 · generative substrate"]
    P3 --> P4["Phase 4 · conditioning and heads"]
    P4 --> P5["Phase 5 · JEPA and judge"]
    P5 --> P6["Phase 6 · steering and maturation"]
    P6 --> P7["Phase 7 · coverage and portfolio"]
    P7 --> P8["Phase 8 · campaign release"]
```

The graph above is a *phase* graph; the gate graph is a separate object with its own topology, defined in [[Error management/04 Fixed-horizon evidence gates]]. Phase 0 and Phase 0B share a G0
prerequisite but split across G0 and G1. Phase 1 sits under G2. Phase 2
sits under G3 with hooks into G4. Phase 3 sits under G4. Phases 4 and 5
sit under G5. Phases 6 and 7 sit under G5 with hooks into G4. Phase 8
sits under G7 and consumes G6 evidence. The precise crosswalk lives in
[[Workflow/05 Phase-to-gate crosswalk]].

## 2. Phase 0: stack lock and repository skeleton

**Runs on:** Cluster A.

**Entry:** approved build host, storage allocation, and signing procedure.

**Tasks**

- Implement canonical JSON, SHA-256 manifests, signature verification, run-card emission, and credential scanning.
- Build the Apptainer definition from admitted wheels, executables, model assets, and reference data.
- Record Python, PyTorch, CUDA runtime/toolkit, cuDNN, NCCL, compiler, glibc, and every binary dependency in the content manifest.
- Create the package, test, workflow, and artefact directories.
- Implement the resource validator and refuse unverified inputs, unbounded memory requests, network access on Cluster B, and unknown configuration fields.

**Artefacts:** candidate SIF, content manifest, stack-lock digest, signature, software bill of materials, package skeleton, and Phase-0 run card.

**Exit gate:** two clean builds have the same canonical content-manifest digest; both signatures verify; the credential mutation is rejected; the minimal CPU test suite passes.

## 3. Phase 0B: NVIDIA and PyTorch qualification

**Runs on:** Cluster B.

**Entry:** verified Phase-0 SIF and a scheduler allocation containing the intended four A100 GPUs.

**Tasks**

1. Capture raw and parsed GPU, CPU, NUMA, driver, CUDA, cuDNN, NCCL, PyTorch, topology, storage, and environment evidence.
2. Run CUDA allocation, kernel, synchronization, and error-propagation tests.
3. Bind one process per GPU and run PyTorch collectives plus `nccl-tests` all-reduce, reduce-scatter, and all-gather sweeps. Store correctness, latency, algorithm bandwidth, bus bandwidth, affinity, topology, and per-rank logs. NVIDIA documents the collective and diagnostic interfaces in the stored NCCL snapshots and official guide. ([local NCCL overview](../../literature/official-docs/nvidia-nccl-overview.html); [official URL](https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/overview.html); [local NCCL troubleshooting guide](../../literature/official-docs/nvidia-nccl-troubleshooting.html); [official URL](https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/troubleshooting.html))
4. Establish a one-GPU eager IEEE-FP32 fixture and qualify the BF16/TF32 candidate against it.
5. Establish the four-GPU native DDP baseline. Compare eligible FSDP2/FSDP1 profiles only after DDP passes. Select FSDP when it enables a required bucket or wins the preregistered memory-throughput objective. PyTorch documents DDP and both FSDP APIs in the stored snapshots and official references. ([local DDP reference](../../literature/official-docs/pytorch-ddp.html); [official URL](https://docs.pytorch.org/docs/stable/generated/torch.nn.parallel.DistributedDataParallel.html); [local FSDP1 reference](../../literature/official-docs/pytorch-fsdp.html); [official URL](https://docs.pytorch.org/docs/stable/fsdp.html); [local FSDP2 reference](../../literature/official-docs/pytorch-fsdp2.html); [official URL](https://docs.pytorch.org/docs/stable/distributed.fsdp.fully_shard.html))
6. Implement the Distributed Checkpoint payload and committed-generation transaction. Inject rank termination, missing and corrupted shards, disk exhaustion, stale commit markers, and termination after publication. Compare resumed and uninterrupted execution. ([local Distributed Checkpoint reference](../../literature/official-docs/pytorch-distributed-checkpoint.html); [official URL](https://docs.pytorch.org/docs/stable/distributed.checkpoint.html))
7. Build the compiler matrix: eager, `torch.compile` per admitted bucket, optional CUDA Graph profile, and any custom kernel. Record graph breaks, guards, recompilations, cold cost, warm cost, memory, cache keys, and numerical equivalence. ([local PyTorch compiler reference](../../literature/official-docs/pytorch-compile.html); [official URL](https://docs.pytorch.org/docs/stable/torch.compiler.html))
8. Add NVTX ranges, low-overhead timers and counters, scheduled PyTorch Profiler traces, Nsight Systems timelines, and selected Nsight Compute kernel studies. ([local Nsight Systems guide](../../literature/official-docs/nvidia-nsight-systems.html); [official URL](https://docs.nvidia.com/nsight-systems/UserGuide/index.html); [local Nsight Compute guide](../../literature/official-docs/nvidia-nsight-compute.html); [official URL](https://docs.nvidia.com/nsight-compute/ProfilingGuide/index.html))
9. Establish eager inference for each owned model. Define optional `torch.compile`, CUDA Graph, Torch-TensorRT, and TensorRT profiles with min/opt/max shapes, export coverage, accuracy, rank, top-$k$, decision, latency, throughput, and memory criteria.

**Artefacts:** signed topology inventory, CUDA and NCCL reports, IEEE-FP32 fixture, tensor-role precision profile, DDP baseline, sharding comparison, bucket memory report, DCP fault report, compiler matrix, profiler traces, eager inference baseline, optional inference-profile records, and `Q-PLATFORM` digest.

**Exit gate:** all required `Q-PLATFORM` arms in [[Hardware/01 NVIDIA Training and Inference Qualification]] §13 pass for one digest. Optional compiler and inference arms use `not_enabled` only when absent from the capability manifest.

## 4. Phase 1: data plane

**Runs on:** Cluster A.

**Entry:** Phase-0 acquisition and provenance tools.

**Tasks**

- Acquire only registry-listed objects and record URL or access route, licence decision, checksum, extraction recipe, and object/action approval.
- Normalize structures, sequences, assay labels, IMGT numbering, antigen states, glycans, and chain layouts without overwriting the raw object.
- Build cluster-disjoint train, calibration, and evaluation partitions at every antibody, antigen, epitope, and target-family boundary required by the engines.
- Materialize $m_{\mathrm{res}}$, $e_{\mathrm{res}}$, $d_{\mathrm{res}}$, chain identifiers, context frames, Atom37 ground truth, endpoint types, panel manifests, and missingness fields.
- Produce length/MSA buckets and rank/worker-disjoint model-ready shards.

**Artefacts:** acquisition manifests, curated tables, split proofs, data lock, model-ready shards, panel manifests, and data-quality report.

**Exit gate:** every shard traces to a complete admitted original; checksums and counts reconcile; split-leakage tests and schema tests pass; each required evaluation asset has an availability state.

## 5. Phase 2: state schema, decoder, and metric

**Runs on:** Cluster B.

**Entry:** Phase-1 shards and passing `Q-PLATFORM`.

**Tasks**

- Implement the two coordinate profiles and digest-bound packing over $e_{\mathrm{res}}$.
- Train the encoder/decoder under the exact clamped-token and Atom37 factorisation.
- Implement the hard export decoder and deterministic soft-token feature map as separate interfaces.
- Freeze a decoder only after sequence, all-atom, bond, angle, rotamer, clash, chirality, locality, and latent-prior checks pass.
- Implement rotation-compatible $W$, matrix-free $G_\phi$, JVP/VJP, diagonal preconditioner, CG, trust region, and the Euclidean failure branch.
- Measure every supported length/profile bucket under eager IEEE FP32 and the qualified production precision.

**Artefacts:** state-schema fixtures, frozen decoder, soft-feature adapter, metric/CG module, RV-1 and RV-2, property and mutation tests, bucket profiles.

**Exit gate:** PT-1…PT-11 in [[Error management/03 Numerical and interface contracts]] pass; F-Gphi and F-CHI reach their registered disposition; decoder and schema digests are frozen.

## 6. Phase 3: generative substrate

**Runs on:** Cluster B.

**Entry:** frozen Phase-2 decoder and schema.

**Tasks**

- Implement the paired probability path, block-clock CFM targets, one master clock, and $f_\theta=(t_x'v_x,t_z'v_z)$.
- Train the equal-clock baseline and the registered two-schedule candidate under identical sample order, global batch, initialization, and optimizer settings.
- Run one-GPU eager, four-GPU DDP, and eligible FSDP profiles on the complete bucket roster. Keep DDP unless the measured selection rule chooses sharding.
- Integrate tensor-role precision, non-reentrant activation checkpointing, input-cursor replay, DCP commits, fault injection, compiler diagnostics, and telemetry.
- Implement fixed-step Heun sampling and intrinsic continuous-flow density with direct and Hutchinson trace modes.
- Run F-KEY, F-DIV, schedule, and parameter-sharing comparisons on frozen manifests.

**Artefacts:** denoiser checkpoints, selected distributed profile, precision and parity report, memory/throughput report, committed DCP generations, sampler, flow-density report, RV-5 and RV-9, F-KEY and F-DIV records.

**Exit gate:** the selected training profile passes every enabled platform arm and bucket; resumed execution meets the registered parity; F-KEY and F-DIV satisfy their signed registry dispositions.

## 7. Phase 4: antigen conditioning and property heads

**Runs on:** Cluster B.

**Entry:** frozen Phase-3 substrate.

**Tasks**

- Implement context frames, antigen residue encoding, epitope masks, cross-attention, frame fallbacks, and format-aware framework dropout.
- Implement the rectangular unbalanced contact-plan solver and the separate common-space Sinkhorn-divergence interface.
- Build pair-binding, pose, generic-polyspecificity, pair-off-target, chemical-liability, presentation-load, and glycan-accessibility endpoint adapters with explicit units and calibration maps.
- Implement the condition-matched contrastive diagnostic and fixed negative-sampling schema.
- Execute antigen shuffle, antigen removal, epitope placement, patch retrieval, renumbering, transport residual, and cost-gradient tests.

**Artefacts:** conditioning checkpoint, contact-plan module, endpoint registry, property-head candidates, RV-3 and RV-8, F-CB/F-MI/F-EPI/F-CYC evidence.

**Exit gate:** the conditioning channel passes its required conjunction; unavailable endpoint types remain absent from the capability manifest.

## 8. Phase 5: Interface-JEPA, complex judge, and inference

**Runs on:** Cluster B.

**Entry:** Phase-4 conditioning tensors and Phase-2 frozen decoder.

**Tasks**

- Implement the context and target encoders, EMA update, contact head, complex head, comparative maturation head, and generic-polyspecificity head.
- Freeze training, calibration, and final evaluation distributions before head admission.
- Implement the parameter-separated fixed-seed complex judge, pose clustering, epitope registration, state-resolved judging, reranking, and bad-admission/yield report.
- Bind every judge call to `inference_mode`, detached tensors, frozen parameters, and its own model/data provenance.
- Establish one long-lived eager worker per GPU. Qualify each optional compiler, CUDA Graph, Torch-TensorRT, or TensorRT profile against eager output fields, ranking, decisions, latency, throughput, and memory.
- Integrate the co-folding and physics tiers from [[Technical stack/01 Co-Folding and Physics Stack]] with fixed seed counts and retention rules.

**Artefacts:** JEPA/head checkpoints, EMA checkpoint tests, eager judge profile, optional optimised profiles, co-fold and physics records, F-J1a…F-J8, F-JUDGE, F-BAI, F-IND, and F-C1…F-C4 evidence.

**Exit gate:** every enabled head and judge profile passes its scientific gates and `Q-PLATFORM`; offline schedule diagnostics remain outside production decisions.

## 9. Phase 6: steering, maturation, and liability channels

**Runs on:** Cluster B.

**Entry:** admitted Phase-4 property heads and Phase-5 judge.

**Tasks**

- Implement clean-state endpoint maps, typed utilities, entropic aggregation over compatible surrogate worlds, metric-preconditioned gradients, MGDA, Armijo backtracking, and hard-decoder checks.
- Evaluate deterministic guidance as a controlled pushforward with matched base noise.
- Implement a stochastic-interpolant score profile only when its SDE, base kernel $\mathsf K_j$, proposal $\mathsf R_j$, potential, and support test are registered. Attach SMC exclusively to that profile.
- Implement fixed-budget editing, partial corruption, mutation-budget control, reference reversion, liability-aware edits, and fixed-schedule replay.
- Add deterministic chemical-liability, predicted MHC-II presentation, glycan, scaffold, cysteine, pairing, and assembled-construct fields with their typed availability states.

**Artefacts:** guidance and MGDA modules, optional stochastic/SMC profile, maturation engine, liability records, RV-6 and RV-7, F-SPEC/F-UGAP/F-TTS/F-ENT/F-MN/F-Dev, F-MAT/F-M4…F-M8, F-LIAB, and F-IMM evidence.

**Exit gate:** each enabled guidance channel passes its soft-to-hard and independent-judge tests; stochastic SMC is absent from deterministic profiles; every edit preserves masks, budget, and hard construct constraints.

## 10. Phase 7: cross-reactivity, immunoglobulin contract, and portfolio

**Runs on:** Cluster B.

**Entry:** frozen generator, guide, judge, panel manifest, pair oracle, and final evaluation distributions.

**Tasks**

- Implement forbidden-hit and required-miss losses, importance weights, $K_{\mathrm{eff}}$, panel coverage, fixed signed grids, distribution-shift reports, dilution tests, oracle separation, and delivered-set diagnostics.
- Bind every evidence consumer to `(P, U, n, T, I, alpha, tau, M_mult)` and evaluate it once at terminal $n$.
- Implement exact IMGT record round trips, region masks, scaffold profiles, CDR3 prior, cysteine ledger, canonical-class availability, and paired-format availability.
- Implement fixed-size portfolio selection with typed infeasibility, deterministic tie rules, and exact/heuristic labels.
- Produce panel-relative reports with reference-measure, assay, construct, and oracle provenance.

**Artefacts:** fixed-grid evaluator, evidence-spec validator, immunoglobulin validator, portfolio module, panel reports, RV-4, F-COV/F-DIL/F-ORAC/F-BIN/F-SET/F-SIGN/F-DEP, F-IMGT/F-VHH/F-CAN/F-PAIR, and F-GLY/F-GLY-REF evidence.

**Exit gate:** the signed-grid set is nonempty where required; reference/proposal support passes; the fixed portfolio is feasible or returns the registered infeasible status; all enabled format fields have qualified implementations.

## 11. Phase 8: campaign assembly and release

**Runs on:** Cluster B.

**Entry:** committed artefacts from Phases 0–7 and an operator-supplied positive `panel_size`.

**Tasks**

- Connect generation, conditioning, guidance, maturation, judge, physics, coverage, developability, portfolio, reporting, and retention stages through typed files.
- Preflight GPU memory, host memory, storage, retained co-fold artefacts, checkpoint staging, and expected campaign cost against the signed resource profile.
- Run a complete synthetic campaign, interrupt it at registered boundaries, resume from the latest committed checkpoint, and compare candidate ids, counters, sample cursor, scores, and decisions.
- Freeze one scientific registry digest and one export-profile digest. Produce all 53 gate keys, compare their set and registry sequence with the canonical 53-id list, then run the semantic validator and canonical serializer.
- Execute the fixed-horizon F-AV simulation diagnostic, regression vectors, mutation suite, benchmark snapshots, and final `Q-PLATFORM` checks.
- Build the signed capability manifest, run card, static report, and release image.

**Artefacts:** complete campaign directory, `omniverso/gate-record`, registry and export-profile objects, master run card, capability manifest, signed SIF, benchmark report, telemetry summary, and raw evidence index.

**Exit gate:** every required platform and scientific arm passes; a failing feature-conditional arm follows its registered disable path; diagnostic rows leave release unchanged; all 53 keys, thresholds, comparisons, sample minima, bounds, and dispositions equal the signed registry; the final SIF and every manifest verify from the public key.

## References

1. Omniverso development plan §§4–13 phase decomposition.
   the predecessor development plan.
