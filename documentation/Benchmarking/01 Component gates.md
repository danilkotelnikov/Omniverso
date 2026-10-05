# Component gates

| Component | Gate |
|---|---|
| Partially-latent all-atom flow | reconstruction audit, atom-clash audit, residue-local trust-region cap |
| Frozen decoder | holdout reconstruction, per-CDR RMSD, side-chain clash rate |
| Decoder-Jacobian-preconditioned guidance | rotation-compatible $W$, full intrinsic solve, residual and condition checks, metric trust region, diagonal and Euclidean failure branches, F-Gphi |
| Contact plan | antigen shuffle, epitope-mask and framework-dropout tests, contact-position parity, log-domain UOT residual |
| Interface-JEPA heads | F-J1a/F-J1b/F-J1c conjunction; F-J2–F-J6 value, comparison, calibration, and separation checks; F-J7 offline schedule replay; F-J8 format transfer |
| Target-set conditioning | per-target coverage floor + clone-collision penalty |
| Self-proteome background | provenance-stamped panel, nearest-self-surface report, effective calibration size |
| Binding surrogate | parameter-separated judge, decoy-antigen margin, typed endpoint, calibration, and F-IND/F-DEP residual diagnostics |
| Specificity potential $U_-$ | reported as empirical steering only (Wilcoxon decoy-margin test) |
| Entropic surrogate-world utility | leave-one-source and leave-one-target-family stress tests |
| Pairwise affinity ranker | pairwise labels, assay-family stratification, calibration by target family |
| Boltz-2 / Chai-1 | multi-seed sampling, decoy-antigen panel, cross-tool agreement, and registered reranking |
| Learned reranker | leave-target-out ranking, hard decoy set, best-vs-top gap report |
| OpenMM MD | interface-RMSD drift, contact retention, energy sanity (5 ns ≠ binding free energy) |
| MM-GBSA | rank-only, per-frame variance, salt/radii profile recorded |
| Rosetta Flex-ddG | 35-model ensemble, WT/mutant paired protocol, replicate seeds |
| WT-MetaD | half-trajectory FES convergence, reblock analysis, ranking-only |
| Developability | named evaluation set, fixed-horizon one-sided interval, registry orientation, disagreement flag, and cached-reference boundary |
| Immunoglobulin contract | IMGT numbering round-trip over the full corpus; every mask, CDR definition, hallmark position and liability coordinate is an IMGT index |
| Sequence-liability scanner | deterministic motif inventory, structure-aware adjudication, region-resolved thresholds |
| Snakemake + DVC | manifest hash + run-card validation before stage start; Snakemake is the execution authority, DVC the provenance ledger |
| NVIDIA/PyTorch platform | `Q-PLATFORM`: signed inventory and topology; CUDA and NCCL correctness; precision, distributed, memory, checkpoint, compiler, inference, and telemetry arms |
| In-container console | Pydantic schema validation; report server bound to `127.0.0.1`, non-loopback host rejected |
| Run-cards | a run is invalid unless all required hashes are present |

### 1.1 Engineering platform gate

`Q-PLATFORM` is an engineering precondition and remains outside the 53-row scientific falsifier registry. It evaluates implementation behavior on one immutable image and realised hardware profile. A passing record contains the ten arms defined in [[Hardware/01 NVIDIA Training and Inference Qualification]] §13:

| Arm | Decision |
|---|---|
| inventory | hardware, driver, loaded libraries, topology, environment, and raw command outputs are complete |
| CUDA runtime | allocation, kernel, synchronization, and error propagation pass |
| NCCL | four-GPU collective correctness and the preregistered bandwidth floor pass |
| precision | production BF16/TF32 settings pass the IEEE-FP32 comparison |
| distributed | selected DDP/FSDP backend passes one-versus-four-GPU parity and its memory-throughput objective |
| memory | every enabled length/MSA bucket completes with its registered reserve |
| checkpoint | transaction, corruption, interruption, round-trip, and resume tests pass |
| compiler | every enabled compiled profile passes equivalence and graph-break/recompilation limits |
| inference | every enabled inference profile passes accuracy, ranking, latency, throughput, and memory criteria |
| telemetry | required per-rank raw logs and summaries are present |

The precision, distributed, compiler, and inference arms compare the same registered fixture roster and preserve sample order, global batch, and decision thresholds. Tolerances are profile-specific and fixed before candidate results are read. PyTorch scopes reproducibility to a fixed release and platform, and NVIDIA's numerical guidance requires comparison with a reference implementation under appropriate tolerances. ([local PyTorch reproducibility note](../../literature/official-docs/pytorch-reproducibility.html); [official URL](https://docs.pytorch.org/docs/stable/notes/randomness.html); [local CUDA Best Practices Guide](../../literature/official-docs/nvidia-cuda-best-practices.html); [official URL](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html))

`Q-PLATFORM` reopens after a driver, topology, PyTorch, CUDA, cuDNN, NCCL, distributed backend, precision, compiler, checkpoint format, or inference engine change. Feature-conditional compiler and inference arms may report `not_enabled` only when the capability manifest excludes those profiles. Eager execution remains required.
