# Stack Lock

The runtime is a **content-locked Apptainer image** together with separately manifest-bound artefacts and a signed platform-qualification record. The image carries software and reference objects whose exact use and distribution actions pass §8. Cluster A owns acquisition, build, and curation. Cluster B executes the admitted GPU stages under the inventory, topology, precision, distributed, compiler, checkpoint, and inference contracts of [[Hardware/01 NVIDIA Training and Inference Qualification]]. Reproducibility is scoped to the image-content-manifest, the input artefact digests, the run-card, and the qualified runtime profile.

```mermaid
flowchart TB
    A["D0-admitted retrieval"] --> B["CUDA 12.6 base"]
    subgraph E["Content-locked environments"]
        direction LR
        C["curate · CPU"]
        R["runtime · CUDA"]
        T["tempro · CPU"]
    end
    B --> C
    B --> R
    B --> T
    C --> V["Admitted assets"]
    R --> V
    T --> V
    V --> P["Omniverso package"]
    P --> S(["Signed Apptainer SIF"])
```

Signed-image handoff sits in [[Architecture/01 Platform Architecture#Platform architecture]], and realised runtime qualification in [[Hardware/00 Compute Topology and Job Distribution#Compute Topology and Job Distribution]].

## 1. The image

The software stack ships as one Singularity Image Format file. A build-host fixture selects and records the admitted unprivileged Apptainer mode. The image contains isolated `curate`, `runtime`, and `tempro` environments, the `omniverso` package, and one stage entrypoint. A file adapter connects the legacy predictor to the main runtime. The Cluster-B command template combines `--nv`, containment flags, and an explicit bind allow-list. Its mount fixture inventories every visible path and accepts only the registered set. The design uses file transfer between clusters and requires no cross-cluster service.

**Kernel compilation.** The image carries `ptxas`, `nvrtc`, and CUDA headers when their exact acquisition and distribution actions are admitted. Binary CUDA wheels must match the locked Python, PyTorch, CUDA, glibc, and `sm_80` profile. PyTorch scaled-dot-product attention is the baseline attention implementation. Each optional FlashAttention or custom-kernel build carries a separate compatibility, numerical-equivalence, memory, and throughput record. PyTorch owns the compatible Triton closure unless an explicit override passes the same tests. `omniverso warmup` compiles and exercises every admitted shape bucket on Cluster B. It records graph breaks, guards, recompilations, cold compilation time, warm performance, memory, and cache keys. Eager execution is the semantic reference, and a cache hit never substitutes for equivalence testing. The exact compiler contract is [[Hardware/01 NVIDIA Training and Inference Qualification#9. Compiler and kernel profiles]].

## 2. The acquisition tier and the provenance contract

Acquisition is a logical security boundary on Cluster A or on an authorised staging service. It may use the network only to retrieve predeclared objects; D0 then verifies receipts and curation runs in the offline profile. Registry byte totals are planning reservations, not a reason to invent a third physical machine or a realised transfer volume.

The acquisition boundary downloads bytes and records the exact resolver invocation. Training and inference run in later qualified stages. Platform and ABI filters are resolver inputs; target compatibility additionally requires installation, import, accelerator, and regression qualification.

**The provenance contract.** Every staged object follows `source_manifest` in the data-manifest field contract: receipt and checksums, scientific source approvals, realised counts, QC, derivations, and an object- and action-scoped licence decision each occupy their own record. Admission requires both the acquisition receipt and the completed source manifest. D0 halts on a digest mismatch, a count-conservation failure, a missing approval needed by a consumer, or a blocked requested action. Realised scratch space determines each transfer tranche.

Under the signing procedure, the private key stays under operator control on A and never enters the image or the transfer set. The public verification record accompanies the SIF. Both statements remain engineering policy until a realised signature and key-management record exist.

## 3. Offline policy

The qualified Cluster-B profile blocks outbound access. The runtime must therefore succeed without network retrieval:

- Review-admitted Python dependencies are installed from a content-addressed local wheelhouse with `--no-index`; the qualified B-side run performs no package installation.
- Model weights are either review-admitted into the image or supplied as separately reviewed, manifest-bound inputs. A blocked weight disables its path. Offline environment variables are defense in depth; the socket-blocking test is the operative qualification.
- Co-folding runs **without `--use_msa_server`**: a reviewed alignment may be precomputed on A and transferred as a per-antigen input, or the judge uses an explicitly supported MSA-free mode ([[Technical stack/01 Co-Folding and Physics Stack]]). The default keeps genetic databases on A; derived status alone never authorises transfer.
- Kernel compilation uses the toolchain inside the admitted image. The image excludes `pykeops`, whose first-call compilation would add an unqualified build path. Optimal-transport reference tests use the tensorized `geomloss` backend.

## 4. Locks, hashes, and signing

Reproducibility rests on four locks, all bound into every run-card:

1. **Stack-lock hash** — a SHA-256 over a canonical content-manifest of the extracted image root. This project identity is independent of container packaging metadata. Every regular file contributes `(path, mode, sha256)` and every symlink contributes `(path, mode, target)`. Records are sorted by `path` under `LC_ALL=C`, serialised as canonical JSON with sorted keys, no insignificant whitespace, and `\n` line endings, concatenated with the canonically serialised pinned-version table of §7, and hashed. The same canonical-JSON rule governs every platform manifest ([[Architecture/00 Automation Controller#6. Canonical serialisation]]).
2. **`sif_sha256`** — the SHA-256 of the delivered SIF blob, used for transport integrity. Run comparability uses the content-manifest hash defined in item 1.
3. **`data.lock`** — the resolved dataset-profile id, fixing exactly which records and splits a run used.
4. **Per-artefact manifests** — each artefact directory carries `manifest.json` (file list + SHA-256 + producing stage) and `run-card.json`, so a consumer verifies completeness and provenance before running ([[Hardware/00 Compute Topology and Job Distribution#3. Artefact-directory contract]]).

**The reproducible-build recipe.** The project build profile sets a recorded `SOURCE_DATE_EPOCH`, applies it to files in the sandbox root, sets `PYTHONDONTWRITEBYTECODE=1`, removes `__pycache__` directories and `.pyc` files, clears package caches, sets `umask 022`, normalises recorded modes, and invokes the pinned `mksquashfs` command with `-noappend -no-exports -all-root -mkfs-time $SOURCE_DATE_EPOCH -all-time $SOURCE_DATE_EPOCH -processors 1 -no-recovery`. Two independent builds from the same manifest must yield identical extracted-root content-manifests. The SIF blob has its own transport hash and may differ while the extracted-root manifest remains equal; the qualification report records both comparisons.

**Signing is a verified step.** The pinned container profile registers the key-generation, signing, public-key import, and verification command templates. The private key stays on Cluster A under operator control. The completed SIF, the exported public key, the key fingerprint, and the SIF digest form one transfer unit. The literal first command of the Cluster-B smoke-test is

```bash
apptainer verify image.sif    # local public key already imported; exit non-zero stops the run
```

and a non-zero exit halts the ladder before any stage is scheduled. Qualification signs a fixture, accepts it with the registered public key, and rejects a mutated SIF and an unrelated key. The verification result, the signing-key fingerprint, the content-lock hash, `sif_sha256`, the command templates, and the captured tool output are written into the smoke-test run-card. These behaviors are project acceptance requirements for the pinned executable.

## 5. Build preconditions and the reproducibility smoke-test

**Build precondition.** Before acquisition, the build host executes a minimal unprivileged build and records the command, effective user and group mappings, selected build mode, mounts, exit status, and captured output. It then tests the actual Omniverso definition file. Failure stops the pipeline before the wheelhouse is assembled. An administrator-built SIF from the same hashed definition and inputs is accepted only after extracted-root content-manifest comparison and the Cluster-B smoke-test, with the build authority recorded in the run-card. These observations qualify the pinned build host; the documentation does not infer one host's privilege behavior from another.

**The smoke-test contract.** The first Cluster-B stage verifies the image, records the hardware and runtime inventory, and replays registered fixtures. Implementation creates the following artefacts before any scientific value is reported:

| Statistic | Fixture construction | Tolerance construction |
|---|---|---|
| Deviation of $(v_\theta^x,v_\theta^z)$ and $f_\theta=(t_x'v_\theta^x,t_z'v_\theta^z)$ from the eager IEEE-FP32 reference | manifest-bound short, median, maximum-length, and degenerate cases across both coordinate profiles and registered schedule points; fixed seeds and tensor bytes | registered from repeatability and mutation tests before a candidate build is evaluated |
| Cofolder result-field and ranking deviation | manifest-bound antigen–binder inputs covering admitted MSA and length modes | registered from repeatability and decision-sensitivity studies for the exact upstream version |
| Distributed one-step parity | identical global batch, sample order, initialization, optimizer, and scheduler under one GPU and the selected full allocation (two GPUs on Option A or four on Option B) | registered for loss, gradients, parameter update, and scientific observables |

Every fixture, reference output, threshold derivation, and mutation test enters the image-content-manifest. A mismatch blocks the affected platform profile. [[Hardware/01 NVIDIA Training and Inference Qualification#6. Numerical equivalence gates]] and [[Hardware/01 NVIDIA Training and Inference Qualification#13. Platform admission gate]] define the complete GPU gate.

## 6. Determinism policy

`omniverso.provenance.determinism.configure()` runs at process entry before tensor allocation and writes the resolved settings into the run-card.

- **Environment.** The launcher exports `PYTHONHASHSEED` before interpreter start. A profile that requires deterministic cuBLAS workspace behavior records its supported `CUBLAS_WORKSPACE_CONFIG` value and passes the numerical regression suite.
- **Torch.** The deterministic profile resolves `torch.use_deterministic_algorithms`, cuDNN deterministic selection, and cuDNN benchmarking once at startup. An unsupported deterministic operator fails that profile. TF32 settings belong to the tensor-role precision record of [[Hardware/01 NVIDIA Training and Inference Qualification#5. Tensor-role precision contract]].
- **Seeding.** The declared seeding adapter initialises global, rank, worker, sampler, and library-specific generators from a registered derivation rule. Distinct seeds avoid accidental stream reuse but do not create independent biological observations. The run-card records the seed vector, the derivation-rule digest, and the initial RNG-state digest in its `rng` object ([[Architecture/00 Automation Controller#3. The run-card.json contract]]); a framework convenience function is admitted only after its actual worker/rank behavior passes regression tests.
- **Pinning.** The run-card records the cuDNN and NCCL libraries actually loaded. A library change invalidates the affected platform qualification and triggers the corresponding numerical or collective tests.

Floating regression vectors reproduce within declared tolerances on one qualified hardware/software profile. Cross-release, cross-platform, and CPU-vs-GPU identity lie outside PyTorch's reproducibility guarantee. Integer identifiers, masks, sample order, manifests, and immutable-file hashes require exact equality. Multi-rank mixed-precision training uses statistical and scientific-observable comparisons because floating-point reductions are order-sensitive.

The training regression artefact is built from realised seed replicates after the backend and precision profile pass one-step parity. Its preregistered summary reports loss trajectories, gradient and update norms, nonfinite events, and terminal scientific observables with uncertainty across seeds. The short-run regression diagnoses implementation drift; scientific acceptance belongs to the model-validation contract.

## 7. Pinned versions

Every active lock resolves to an exact version and digest. The resolved set freezes into the image and enters the stack-lock hash through the canonically serialised version table. Candidate and unresolved rows remain planning inputs and cannot enter an active image. The `used_by` column identifies each consumer; build review removes entries with no consumer.

| Layer | Component | Version / build | `used_by` |
|---|---|---|---|
| Container | Apptainer | 1.5.3 candidate; controller image `build_required` | §1, §4, §5 |
| Driver | NVIDIA resident driver | inventory-bound; CUDA 12.6 Update 3 corresponding-driver reference 560.35.05; other paths require compatibility qualification | [[Hardware/01 NVIDIA Training and Inference Qualification#2. Hardware, driver, and topology inventory]] |
| Compute | CUDA userspace | 12.6.3 | §1, §3 |
| Compute | cuDNN | candidate 9.5.1; actual loaded library recorded | §6 |
| Compute | NCCL | candidate 2.23.4; actual loaded library recorded | [[Hardware/01 NVIDIA Training and Inference Qualification#3. NCCL and communication qualification]] |
| Language | CPython | 3.12.14 candidate Linux training profile, `build_required` | all |
| Training | PyTorch | 2.9.1 (CUDA 12.6) | [[Hardware/00 Compute Topology and Job Distribution#4. Training qualification on the selected hardware profile]] |
| Training | Lightning Fabric | candidate 2.6.5; optional pinned FSDP1 profile | Hardware/00 §4 |
| Training | Triton | PyTorch-tested dependency closure | §1 |
| Training | flash-attn | optional qualified profile | §1; PyTorch SDPA remains the eager baseline |
| Training | safetensors | 0.8.0 candidate Linux wheel receipt, `build_required` | Hardware/00 §3 (`weights/`) |
| Training | einops | 0.8.0 | tensor rearrangement in the generative substrate |
| Training | torchmetrics | 1.6.0 | model-validation §1 |
| Array | NumPy | 2.5.2 candidate Linux wheel receipt, `build_required` | all |
| Array | SciPy | 1.18.1 candidate Linux wheel receipt, `build_required` | numerical-contracts §9 |
| Transport | geomloss | 0.2.6 (tensorized backend; no `pykeops`) | numerical-contracts §5, test path only |
| Data | pandas | 2.2.3 | [[Data curation & availability/00 Dataset Registry]] §1 |
| Data | pyarrow | 18.1.0 | `predictions.parquet`, `sequences.parquet` |
| Data | webdataset | 0.2.100 | `shards/shard-*.tar` (Hardware/00 §3) |
| Orchestration | Snakemake | 9.25.2 candidate controller image, `build_required` | [[Architecture/00 Automation Controller#2. Per-cluster workflows]] |
| Orchestration | `snakemake-executor-plugin-slurm` | 1.2.0 | Architecture/00 §1 |
| Provenance | DVC | 3.67.1 | Architecture/00 §2 |
| Numbering | ANARCII | 2.0.8 candidate production numbering package; `unavailable` until model/reference assets and the long-/short-loop fixture suite are bound | immunoglobulin-contract |
| Numbering cross-check | ANARCI / HMMER | exact releases and HMM digests required | separate method cross-check; no admitted executable/reference bundle |
| Numbering | IgBLAST | 1.22.0 | V(D)J germline assignment |
| Germline | IMGT reference directory | literal IMGT/GENE-DB release identifier required; a bare `2026-05` month does not resolve under the `data.lock` guarantee | germline assignment; §8 |
| Search / cluster | MMseqs2 | 18-8cc5c | data-plane §§2, 4 |
| MSA | ColabFold | 1.6.1 (disk-backed path only) | data-plane §2 |
| Structure search | Foldseek | 10-941cd33 | data-plane §3 |
| Structure I/O | gemmi / biotite / Biopython | 0.6.7 / 1.0.1 / 1.88 (candidate Biopython target-resolution update; `build_required`) | mmCIF parsing and chain-role extraction ([[Technical stack/01 Co-Folding and Physics Stack#2. Classical MD (OpenMM, A100)]]) |
| Structure prep | PDBFixer | 1.10 | Technical stack/01 §2 |
| Embeddings | `fair-esm` + ESM-2 checkpoints | 2.0.0; `esm2_t33_650M_UR50D`, `esm2_t36_3B_UR50D` | Chai-1 `use_esm_embeddings`; [[Technical stack/02 Developability Predictor Stack]] §1 |
| Co-folding | Boltz | 2.2.1 | Technical stack/01 §1 |
| Co-folding | `chai-lab` | 0.6.1 | Technical stack/01 §1 |
| Antibody structure | IgFold | 0.4.0 | unbound-Fv reference geometry, §7 note |
| Physics | OpenMM | 8.6.0 candidate, CPU-reference profile only; GPU physics is separately inactive | Technical stack/01 §2 |
| Physics | `openmm-plumed` (Python import name `openmmplumed`) | candidate 2.1 — 2.3 does not resolve on the queried channels; unresolved pending an environment solve (see the metadynamics-lane note below) | Technical stack/01 §3 (WT-MetaD) |
| Physics | PLUMED | 2.9.3 | Technical stack/01 §3 |
| Physics | AmberTools | 25 (`MMPBSA.py`, `ante-MMPBSA.py`, `parmed`) | Technical stack/01 §3 |
| Physics | Open MPI | 4.1.6 | `mpirun -np 8 MMPBSA.py.MPI` |
| Design / energetics | Rosetta | 2025.39 | Technical stack/01 §3 (Flex-ddG) |
| Analysis | MDAnalysis | 2.10.0 | interface-RMSD gate |
| Analysis | MDTraj | 1.10.3 | trajectory post-processing |
| Topology | ParmEd | 4.3.0 | OpenMM → Amber prmtop export |
| Assessment | DockQ | 2.1.3 | model-validation §3 (FoldBench, SNAC-DB) |
| Nativeness | AbNatiV family | exact release, checkpoint, and digests required | object action `blocked`; scientific adapter `unavailable`; Technical stack/02 §1 |
| Thermostability | NanoMelt | release, source commit, and digest unresolved | `blocked`; primary method/release record and licence review absent |
| Thermostability | TEMPRO | release, environment closure, and digests unresolved | `blocked`; primary method/release record and licence review absent |
| Humanness | BioPhi (OASis) | release commit and file digests unresolved | `blocked`; scorer and OASis database are reviewed as separate objects |
| Humanness | OASis 9-mer peptide database | exact release and realised manifest required | object action `blocked`; scientific adapter `unavailable` until the review permits image inclusion |
| Immunogenicity | NetMHCIIpan | 4.3k (DTU lettered revision, retrained 2026-07-06) | [[Biological analysis/00 Biological rationale]]; service-default %Rank strong < 1 %, weak < 5 % — release-specific annotations tied to the executable, not biological cutoffs [1,2] |
| Console | Textual | 8.2.7 | [[SaaS/00 Overview]] |
| Report server | FastAPI / Uvicorn | 0.136.3 / 0.38.0 | SaaS report viewer |
| Schemas | Pydantic | 2.12.5 | [[Architecture/02 Campaign Execution]] §3 |

**Status of the table.** A row becomes an active lock when its acquisition object, digest, object-scoped licence review, and compatibility result are present. `blocked` is the object/action review state. An engine consumer that requires a blocked object emits `unavailable` with the review reason. Candidate version numbers remain planning inputs.

**Publication state.** No site-built SIF, model-weight bundle, or target accelerator qualification record is admitted in this edition. The controller, Linux training, and CPU reference profiles are `build_required`; GPU physics, enhanced sampling, external predictors, and licensed biological tools are inactive or unavailable until their own exact images, assets, licence receipts, fixtures, and qualification records exist. Descriptions of image contents below are build contracts, not claims that such an image has been materialised.

**Pin rationale.** PyTorch 2.9.1 with CUDA 12.6 is a candidate compatibility pair. The official matrix also lists later CUDA-12.6 builds, so the acquisition closure and model tests decide the retained pair. The loaded cuDNN and NCCL versions enter `Q-PLATFORM`. The GPU layer is deliberately frozen to this qualified pair rather than to the newest documented release: the repository's own cached reference snapshots already describe later PyTorch 2.13, CUDA 13.3 Update 1, and NCCL 2.30.7 against the retained pins of 2.9.1, 12.6.3, and 2.23.4. That gap is intentional — advancing any of them re-opens the full platform qualification (`Q-PLATFORM`); recorded as a driver event rather than as a pin bump. Rosetta's Flex-ddG release and `talaris2014` weights are recorded together ([[Technical stack/01 Co-Folding and Physics Stack#3. Energetic ranking endpoints]]). A production-numbering or cross-check change reopens the CDR-boundary tests in [[Biological analysis/00 Biological rationale]].

**Driver change.** A site driver upgrade preserves the image-content and SIF digests and invalidates the platform qualification. The compatibility check follows NVIDIA's CUDA rules, then the CUDA smoke-test, GPU regression vectors, collectives, precision, compiler, and inference profiles run again. An incompatible image receives a new CUDA-dependent closure and content lock. Every run-card records the resident driver separately from image libraries.

**Estimator dependencies.** The fixed-horizon beta endpoint uses the pinned SciPy implementation and registered numerical fixtures [4]. The separate sequential-research interface uses fp64 NumPy/SciPy sidecars with no release consumer. The flow-divergence diagnostic binds its integration orientation, scheme, step count or tolerance, trace mode, probe construction, NFE, and convergence test. An added solver dependency or changed numerical protocol reopens platform qualification.

**Energetics path.** MM-GBSA runs through **AmberTools `MMPBSA.py`** on a ParmEd-exported Amber topology ([[Technical stack/01 Co-Folding and Physics Stack#3. Energetic ranking endpoints]]). The canonical route begins with the qualified OpenMM system, exports an Amber topology through ParmEd, and invokes the pinned AmberTools programs. Every $\Delta G$ output is typed as a rank under that profile.

**Metadynamics lane.** The well-tempered-metadynamics path in Technical stack/01 §3 depends on the `openmm-plumed` conda-forge / conda distribution package (imported as `openmmplumed`, the identifier that appears in OpenMM's Python `import` statements and in the qualification fixture); the former requested 2.3 release does not resolve on the reviewed channels. Candidate 2.1 is necessary but not sufficient: the community recipe pins its OpenMM major-and-minor build compatibility, and the admitted CPU-reference OpenMM 8.6.0 profile does not qualify an enhanced-sampling adapter. Before this row can leave candidate state it needs an actual dependency solve of the `openmm` / `openmm-plumed` (`openmmplumed`) / PLUMED triple in a separate target image. If that solve fails, the registered alternatives are holding OpenMM to the adapter's compatible line, or moving the lane to a separately qualified GROMACS + PLUMED profile. The lane stays inactive until the solve, image, licence receipt, and method fixture exist.

**IgFold's role.** IgFold supplies unbound-Fv reference geometry for candidates without an experimental structure. [[Biological analysis/00 Biological rationale]] §2 consumes that geometry for structure-context liability checks, and the interface-RMSD and $\Delta\Delta G$ protocols of [[Technical stack/01 Co-Folding and Physics Stack]] consume it as their unbound reference. Binding scores come from the typed judge and affinity endpoints. The stored Sydow study reports the sequence-only and structure-aware Asn/Asp classification results that motivate the structure-context branch.

## 8. Licence compliance

Scientific source approval and licence review are separate gates. For each exact object and requested action, the build reads `licence_review_contract` from the data-manifest field contract: the primary terms record and its digest, the exact governed object, the requested action, the decision (`allow`, `restrict`, or `blocked`), the scope, the conditions, the accountable reviewer or authority, and the review-record digest. A reported licence label is not itself a permission decision. Missing fields yield `blocked`; the technical documentation makes no legal inference about derivation, redistribution, commercial scope, or inheritance from a parent object.

Every external model, checkpoint, database, service-derived annotation, and derived asset requires a referenced licence-review record that admits the intended action. An object without that record stays blocked from the image. The consequence table defines operational behavior:

| Exact object family | Requested action requiring review | Fail-closed consequence while blocked |
|---|---|---|
| Boltz and Chai code and weights | acquire, use, vendor, distribute | terminal pose-judge profile unavailable; no substitute inherits its gate |
| IgFold code and weights | acquire, use, vendor, distribute | unbound-Fv reference path unavailable; structure-dependent consumers report unavailable |
| ESM checkpoints | acquire, use, vendor, distribute | every declared embedding consumer requiring that build is disabled |
| NanoMelt and TEMPRO code, weights, and training-derived artefacts | acquire, use, vendor, distribute | thermostability axis and cross-model disagreement record unavailable |
| BioPhi code and the OASis index | acquire, use, derive, vendor, distribute | F-M6 and its OASis-scale humanness floor are unavailable; no other score is substituted on that scale [3] |
| Rosetta binaries and databases | acquire, use, vendor, distribute | Flex-ddG path unavailable; its acceptance arm reports blocked |
| IMGT reference content | acquire, use, derive, vendor, distribute | numbering or germline operations requiring the blocked object do not run; curate-time output is not assumed permitted |
| NetMHCIIpan code, data, or derived tables | acquire, use, derive, vendor, distribute | the MHC-II channel is unavailable and emits no default score |
| Human Protein Atlas source and derived surfaces | acquire, use, derive, transfer, distribute | self-background path remains unavailable; a derived surface is reviewed independently rather than presumed transferable |
| Web-service outputs such as optional CamSol or TAP annotations | acquire, use, derive, publish | annotations may not enter a gating artefact without a manifest-bound review for the exact output |

The image embeds the admitted review-set digest and only the review records whose distribution is itself allowed. A downstream reader can verify which recorded decision governed the build; the reader is not asked to infer permission from a software name or a source citation.

## 9. Credentials

**Nothing secret enters the image.** The signing private key stays on Cluster A under operator control (§4). No API token, SSH key, `.netrc`, `.git-credentials`, cloud credential file, or Slurm account secret is vendored, because an image that is copied between institutions is a distribution channel for whatever it contains. The build runs a credential scan over the sandbox root before packing: it rejects any file matching a PEM private-key header, any `id_*` without a `.pub` suffix, `.netrc`, `.git-credentials`, `.aws/`, `.ssh/`, `.config/gh/`, `.conda/.condarc` containing a token, and any file whose content matches the token patterns of the vendored model hubs. A hit fails the build; there is no allowlist and no override flag. The scan result and the number of files examined are recorded in the build manifest, so a build that scanned nothing is distinguishable from a build that scanned everything and found nothing.

## 10. Container qualification record

The admitted container profile stores the pinned executable digest, captured version and help output, build and execution command templates, effective identity and mount observations, the signing fixture, the tamper fixture, the containment fixture, the extracted-root manifest comparison, and the Cluster-B smoke-test result. A changed executable, command template, signing key, host privilege profile, or containment result invalidates this record.

## References

[1] Reynisson B, Alvarez B, Paul S, Peters B, Nielsen M. NetMHCpan-4.1 and NetMHCIIpan-4.0: improved predictions of MHC antigen presentation by concurrent motif deconvolution and integration of MS MHC eluted ligand data. Nucleic Acids Res. 2020;48(W1):W449–W454. doi:10.1093/nar/gkaa379.

[2] Nilsson JB, Kaabinejadian S, Yari H, et al. Accurate prediction of HLA class II antigen presentation across all loci using tailored data acquisition and refined machine learning. Sci Adv. 2023;9(47):eadj6367. doi:10.1126/sciadv.adj6367.

[3] Prihoda D, Maamary J, Waight A, et al. BioPhi: a platform for antibody design, humanization, and humanness evaluation based on natural antibody repertoires and deep learning. MAbs. 2022;14(1):2020203. doi:10.1080/19420862.2021.2020203.

[4] Virtanen P, Gommers R, Oliphant TE, Haberland M, Reddy T, Cournapeau D, et al. SciPy 1.0: fundamental algorithms for scientific computing in Python. Nat Methods. 2020;17(3):261–272. doi:10.1038/s41592-019-0686-2.
