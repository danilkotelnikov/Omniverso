# Preprocessing contract

Preprocessing is the deterministic, content-addressed transformation from admitted source bytes to model-ready shards. Its stages and their thresholds live in [[Data curation & availability/00 Dataset Registry|Dataset registry]] and [[File system/01 Data plane and provenance|Data plane and provenance]]; this page names each stage's input, transformation, output, and admitted parameters as one contract.

## 1. State schema

The state schema $\mathcal S_\text{state}=(L_\text{max}, m_\text{res}, e_\text{res}, d_\text{res}, g)$ binds every downstream tensor. $L_\text{max}$ is the padded tensor length. $m_\text{res}\in\{0,1\}^{L_\text{max}}$ is the assembled-residue mask, $e_\text{res}$ is the transported-residue mask, and $d_\text{res}$ is the sequence-design mask, with $d_\text{res}\preceq e_\text{res}\preceq m_\text{res}$. The residue latent width is $d_z=8$ and $\ell_0>0$ is the registered coordinate scale in ångströms. The full derivation and coordinate-profile table live in [[Engine/00 Overview|Engine §Generative substrate §§1–2]].

Two coordinate profiles are admitted:

- `UNANCHORED_MONOMER` transports centre-of-mass-free coordinates in an intrinsic basis. It requires $e_\text{res}=m_\text{res}$. Its transported dimension is $d_\text{design}=3(n_e-1)+8n_e=11n_e-3$.
- `CONTEXT_ANCHORED` transports coordinates relative to a registered rotation and origin. Its transported dimension is $d_\text{design}=11n_e$.

The state schema selects the shard packer. A shard whose profile field disagrees with the master schema is rejected at D0.

## 2. Numbering and QC

Every candidate record enters ANARCI-family numbering under the IMGT scheme. Failed alignments are rejected and counted; a numbered record whose highest-scoring alignment has bit score below 100 is rejected. Structural QC gates the record on the fields listed in the [[Data curation & availability/00 Dataset Registry#Structural QC contract|Dataset registry structural QC contract]]:

- resolution at most 4.0 Å for finetune and benchmark rows;
- minimum atom occupancy 0.50;
- highest-occupancy altloc;
- `reject_if_interface` on missing density for interface-bearing rows and `model_gap` on pretraining-only rows;
- `reject` on any missing CDR residue.

Sequence-only records set structure-specific fields to `not-applicable`. Each rejection produces a manifest counter and a discrepancy record; the accepted count enters the D0 conservation check.

## 3. Contact annotation

Contact annotation resolves the 4.5 Å atom-to-atom distance rule between antibody and antigen atoms whose occupancy passes the QC gate. The distance rule digest is shared with [[Engine/00 Overview#13.1 Antigen conditioning|Engine §Antigen conditioning §1]] and read from [[Data curation & availability/00 Dataset Registry|Dataset registry §5.1]]. Contact annotation emits a per-record contact-set bitmap and a rectangular antibody-to-epitope contact matrix. The bitmap seeds A3 leakage grouping; the matrix seeds unbalanced-transport contact loss.

## 4. Leakage grouping

Every accepted record receives four cluster labels $(g_{A1},g_{A2},g_{A3},g_{A4})$ under the axis rules in [[Data curation & availability/00 Dataset Registry#5.1 The four leakage axes|Dataset registry §5.1]]:

| Axis | Rule |
|---|---|
| A1 | MMseqs2 clustering of antigen sequence at $\ge 40\,\%$ identity and $\ge 80\,\%$ coverage, single-linkage |
| A2 | Foldseek clustering of antigen structure at TM-score $\ge 0.50$ and $\ge 80\,\%$ coverage |
| A3 | Jaccard clustering of the 4.5 Å epitope contact set at Jaccard $\ge 0.30$, single-linkage |
| A4 | MMseqs2 clustering of CDR-H3 sequence over IMGT 105–117 at $\ge 80\,\%$ identity and $\ge 80\,\%$ coverage, single-linkage |

The split operates over the union graph of the four grouping graphs. A record inherits its component identifier from that union and is written to the shard alongside its four axis labels.

## 5. Temporal holdout

Every record carries its PDB deposition date. Records with a deposition date on or after the corpus-wide cutoff $T^\ast=\text{2024-06-01}$ are assigned to the temporal holdout and excluded from every training, pretraining, and calibration manifest by the partition precedence of [[Data curation & availability/00 Dataset Registry#4. Cross-source deduplication|Dataset registry §4]]. Chimera-Bench and FoldBench retain their published date rules in their own benchmark manifests.

## 6. Split freezing

`splits.json` records `split`, temporal label, and $(g_{A1},g_{A2},g_{A3},g_{A4})$ per record, plus the six named evaluation splits owned by registered falsifiers (see [[Data curation & availability/00 Dataset Registry#5.3 Named evaluation splits required by registered falsifiers|Dataset registry §5.3]]). Cluster A commits and hashes `splits.json` before image assembly and binds the digest into `curate/data.lock`. Every downstream run-card carries the `data_lock_profile_id`, so a campaign's exact split membership is reproducible and auditable ([[File system/01 Data plane and provenance#4. Splits and leakage control|File system/01 Data plane and provenance §4]]).

## 7. Shard packing

`pack_shards` emits a deterministic sample index containing sample id, source-record digest, split, length bucket, MSA-depth bucket, format profile, coordinate profile, state-schema digest, shard id, member offset, and payload hash. Each payload stores full padded arrays plus $m_\text{res}$, $e_\text{res}$, and $d_\text{res}$. The model packer constructs the transported state from `e_res` rows alone, with dimension $11n_e-3$ for `UNANCHORED_MONOMER` and $11n_e$ for `CONTEXT_ANCHORED`; see [[Engine/00 Overview|Engine §Generative substrate §§1 and 5]]. Training binds the index and preserves sample identity across ranks, workers, epochs, and resumes.

The loader contract requires:

- disjoint shard or sample assignment across ranks and workers;
- a bounded shuffle buffer with recorded generator state;
- exact mask, padding, truncation, crop, transported-row packing, intrinsic-basis, and context-frame semantics for every bucket;
- explicit `drop_last`, microbatch, accumulation, and global-batch denominators;
- sample-count and sample-id conservation at epoch boundaries;
- a stateful sampler or data pipe for mid-epoch restart, with boundary-only restart used by profiles that do not implement a cursor;
- measured selection of worker count, prefetch depth, persistent workers, pinned host memory, and non-blocking H2D transfer.

Qualification replays the loader with one and four ranks and compares the ordered sample and augmentation identifiers. It also records data-wait time, H2D time, CPU RSS, pinned memory, disk throughput, and GPU idle time for each length and MSA bucket. The selected loader configuration enters the training profile of [[Technical stack/00 Stack Lock|Technical stack §Training and inference qualification §8]]. PyTorch documents worker seeding and the reproducibility scope used by this test, while its tuning guide treats worker count and pinned memory as workload-dependent performance controls [1, 2].

DALI, GPUDirect Storage, and GPU-side preprocessing are optional profiles. A profiler trace must first identify the input pipeline as the limiting region, and the candidate path must preserve the sample and transformation contract above.

## 8. MSA service

`omniverso msa` runs on Cluster A in the CPU `curate` environment and writes one `.a3m` file and `manifest.yaml` per antigen. The approved transfer contains these per-antigen outputs; the search database stays on Cluster A. The service reads UniRef30 and colabfold_envdb identities pinned by [[Data curation & availability/00 Dataset Registry#1.1 Pretraining and structural ground truth|Dataset registry §1.1]] and calls ColabFold with `--db-load-mode 2`. Qualification measures resident pages, peak RSS, scratch use, and wall time under the registered workload. The MSA record follows the `msa_manifest` contract in `data/manifests/_schema.yaml`. See [[File system/01 Data plane and provenance#2. The MSA service|File system/01 §2]].

## 9. Ontology of masks and dimensions

Records leave the preprocessing block with the following typed fields:

| Field | Type | Meaning |
|---|---|---|
| `L_max` | int | Padded tensor length used by every downstream loader. |
| `m_res` | bool[L_max] | Assembled residues; padding is zero. |
| `e_res` | bool[L_max] | Transported residues; a subset of `m_res`. |
| `d_res` | bool[L_max] | Sequence-design residues; a subset of `e_res`. |
| `coordinate_profile` | enum | `UNANCHORED_MONOMER` or `CONTEXT_ANCHORED`. |
| `n_e` | int | Sum of `e_res`; drives the transported-dimension formula. |
| `contact_bitmap` | bool[n_ag] | Per-antigen contacting residue set at 4.5 Å. |
| `epitope_contact_matrix` | float[n_ab × n_ag] | Rectangular contact matrix consumed by antigen conditioning. |
| `g_A1..g_A4` | int | Cluster labels of the four leakage axes. |
| `temporal_label` | enum | `train`, `temporal_holdout`, or a named benchmark. |
| `data_lock_profile_id` | hash | The `data.lock` digest that admitted this record. |

Every stage rewriting one of these fields creates a discrepancy record if the new value disagrees with the parent. D0 halts on any discrepancy that cannot be resolved by a manifest-bound derivation.

## References

1. PyTorch. Reproducibility. Local corpus: `literature/official-docs/pytorch-reproducibility.html`; official URL: https://docs.pytorch.org/docs/stable/notes/randomness.html.
2. PyTorch. Performance tuning guide. Local corpus: `literature/official-docs/pytorch-tuning-guide.html`; official URL: https://docs.pytorch.org/tutorials/recipes/recipes/tuning_guide.html.
