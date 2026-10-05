# Data plane and provenance

The data plane runs on **Cluster A**. After D0 admission, it converts source bytes into model-ready shards, per-antigen MSAs, and self-proteome panels; freezes leakage-controlled splits; and binds every artefact to provenance. Transfer to Cluster B requires an object- and action-scoped approval. Source databases remain on A under the declared engineering policy ([[Hardware/00 Compute Topology and Job Distribution|Hardware §Compute topology and job distribution]]). `data/manifests/` currently supplies the field contract and contains no realised input manifest. [[Data curation & availability/00 Dataset Registry|Data curation & availability/00 Dataset Registry]] owns the roster and storage reservations.

```mermaid
flowchart TB
    R["Quarantined source bytes"] --> C["Receipt, review, and QC"]
    C --> D{"D0 passed?"}
    D -->|"no"| X["Blocked"]
    D -->|"yes"| N["Normalize and annotate"]
    N --> L["Leakage groups and frozen splits"]
    L --> F["Model-ready shards"]
    M["Admitted MSA database"] --> A["Per-antigen A3M"]
    P["Admitted self proteomes"] --> U["Self and paralog surfaces"]
    F --> H["Manifest-verified handoff"]
    A --> H
    U --> H
```

The complete D0, leakage, and immutable-transfer treatment is shown in [[Formatting/04 Plate register#Figure 15 — Data curation and admission|Formatting §Plate register Figure 15]].

## 1. The curation DAG

Curation is specified as a Snakemake DAG ([[Technical stack/00 Stack Lock|Technical stack §Automation controller]]). Each node is content-addressed; reproducibility is admitted only after the node's implementation, stack, inputs, and declared deterministic or tolerance-qualified output contract reproduce under test:

> raw (purgeable) → checksum + `manifest.yaml` → schema normalise → **ANARCI numbering (IMGT)** → structure and sequence QC → epitope/paratope/contact annotation → **MMseqs2 / Foldseek leakage groups** → frozen splits (leave-one-cluster-out) → feature stores (≤ 50 k structures + ≤ 150 k self-proteome entries) → model-ready shards → Cluster B.

Contact annotation and [[Engine/00 Overview#13.1 Antigen conditioning|Engine §Antigen conditioning]] read the same registry-owned distance-rule digest. Bounded feature stores may materialise tensors and embeddings; large repertoire inputs are read shard by shard. Feature-store caps, archive sizes, and storage totals are planning quantities in [[Data curation & availability/00 Dataset Registry|Data curation & availability/00 Dataset Registry]] §7. They become operational limits after D0 verifies realised byte counts, filesystem capacity, scratch high-water marks, and the displacement policy.

## 2. The MSA service

`omniverso msa` runs on Cluster A in the CPU `curate` environment and writes one `.a3m` file and `manifest.yaml` per antigen. The approved transfer contains these per-antigen outputs; the search database stays on Cluster A.

**Memory qualification.** The planning profile assigns 512 GB RAM to Cluster A and proposes a disk-backed MMseqs2/ColabFold path. The exact build records peak RSS, scratch high-water mark, wall time, and fit status in `msa_manifest.qualification` before admission:

```bash
# candidate one-time database setup; the admitted invocation binds exact database manifests
MMSEQS_NO_INDEX=1 ./setup_databases.sh /data/msa_db

# candidate per-antigen invocation; the pinned-release fixture verifies mode semantics
antigen_id="replace-with-antigen-id"
colabfold_search --mmseqs /opt/mmseqs/bin/mmseqs --db-load-mode 2 \
  antigen.fasta /data/msa_db "/data/out/${antigen_id}/msas"
```

The proposal omits a precomputed resident index and requests load mode 2. Qualification measures resident pages, peak RSS, scratch use, and wall time under the registered workload. The admitted bucket is the largest one that preserves the signed host-memory reserve.

Tool builds are admitted by the content digests in [[Technical stack/00 Stack Lock|Technical stack §Stack lock]]. Formatted-database bytes, peak resident memory, scratch use, and Cluster-A capacity come from realised manifests. The co-folding profile passes antibody chains as single sequences and precomputes an MSA for the antigen ([[Technical stack/00 Stack Lock|Technical stack §Co-folding and physics stack]]). This is the registered input profile. Qualified offline inference reads the admitted `.a3m`; an explicitly qualified MSA-free profile emits its own profile identifier.

The MSA record follows `msa_manifest` in `data/manifests/_schema.yaml`: `schema_id`, antigen and input digests, database registry keys and source-manifest digests, tool-build digests, the exact search configuration, realised hardware qualification, typed output quantities, and output checksums. Snapshot labels and tool names do not substitute for those content-bound fields.

## 3. Self-proteome and paralog surfaces

The off-target retrieval panel of [[Engine/00 Overview|Engine §Cross-reactivity coverage gap]] is built without candidate-binder scores. Its registered builder searches target surfaces against a declared human-proteome structure snapshot and campaign paralogs with the pinned Foldseek profile. Counts and index size come from the realised source and index manifests:

```bash
foldseek createdb     /data/alphafold_human/ /data/self_surf/humanDB
foldseek easy-cluster /data/alphafold_human/ /data/self_surf/clust /tmp -c 0.8
foldseek easy-search  antigen.pdb /data/alphafold_human/ aln tmp        # createdb + search + convert
```

The panel covers protein and peptide surfaces under its finite database, representation, query, and threshold. Its scope record includes the snapshot identifier, inclusion rules, missing structures, paralog additions, search parameters, and hit counts. `reference_mass_covered` follows [[Engine/00 Overview|Engine §Cross-reactivity coverage gap]] §7 and returns `unavailable_open_frame` when the sampling frame is open-ended or its mass cannot be normalized.

## 4. Splits and leakage control

Splits are leakage-controlled, frozen, and hashed on Cluster A before image assembly. Downstream stages verify that Cluster-A gate:

- leave-one-epitope-cluster-out partitioning over the MMseqs2/Foldseek groups;
- the four leakage axes A1–A4 of [[Data curation & availability/00 Dataset Registry|Data curation & availability/00 Dataset Registry]] §5. Axis A1 applies that section's registered identity and coverage pair together, so short high-identity local alignments remain subject to the coverage rule. A candidate test cluster is admitted when it shares no A1, A2, A3, or A4 group with a training or calibration record;
- the Chimera-Bench temporal / epitope-group / antigen-fold splits as the evaluation standard ([[Data curation & availability/00 Dataset Registry|Data curation & availability/00 Dataset Registry]]).

[[Data curation & availability/00 Dataset Registry|Data curation & availability/00 Dataset Registry]] §5 is the **sole owner of every leakage threshold in the corpus**. This note names the axes and their consumer discipline; the pipeline reads the numerical values from the signed registry object.

The frozen `splits.json` and its hash are bound into `curate/data.lock`; every downstream run-card carries that `data_lock_profile_id` ([[Technical stack/00 Stack Lock|Technical stack §Automation controller]] §3), so a campaign's exact split membership is reproducible and auditable.

### 4.1 Cluster-B training input contract

`pack_shards` emits a deterministic sample index containing sample id, source-record digest, split, length bucket, MSA-depth bucket, format profile, coordinate profile, state-schema digest, shard id, member offset, and payload hash. Each payload stores full padded arrays plus $m_{\mathrm{res}}$, $e_{\mathrm{res}}$, and $d_{\mathrm{res}}$. The model packer constructs the transported state from `e_res` rows alone, with dimension $11n_e-3$ for `UNANCHORED_MONOMER` and $11n_e$ for `CONTEXT_ANCHORED` ([[Engine/00 Overview|Engine §Generative substrate]] §§1 and 5). Training binds the index and preserves sample identity across ranks, workers, epochs, and resumes.

The loader contract requires:

- disjoint shard or sample assignment across ranks and workers;
- a bounded shuffle buffer with recorded generator state;
- exact mask, padding, truncation, crop, transported-row packing, intrinsic-basis, and context-frame semantics for every bucket;
- explicit `drop_last`, microbatch, accumulation, and global-batch denominators;
- sample-count and sample-id conservation at epoch boundaries;
- a stateful sampler or data pipe for mid-epoch restart, with boundary-only restart used by profiles that do not implement a cursor;
- measured selection of worker count, prefetch depth, persistent workers, pinned host memory, and non-blocking H2D transfer.

Qualification replays the loader with one and four ranks and compares the ordered sample/augmentation identifiers. It also records data-wait time, H2D time, CPU RSS, pinned memory, disk throughput, and GPU idle time for each length/MSA bucket. The selected loader configuration enters the training profile of [[Technical stack/00 Stack Lock|Technical stack §Training and inference qualification]] §8. PyTorch documents worker seeding and the reproducibility scope used by this test, while its tuning guide treats worker count and pinned memory as workload-dependent performance controls [1, 2].

DALI, GPUDirect Storage, and GPU-side preprocessing are optional profiles. A profiler trace must first identify the input pipeline as the limiting region, and the candidate path must preserve the sample and transformation contract above.

## 5. Provenance discipline

- Each candidate source receives a `source_manifest` following `data/manifests/_schema.yaml`. Receipt evidence, scientific source approvals, licence review, reported counts, realised count conservation, QC, derivations, deduplication, and overlaps are separate fields. D0 halts unless checksums, source approvals needed by consumers, realised counts, and the requested-action licence decision are present and internally consistent. `blocked` records missing operational evidence and triggers the defined fail-closed path.
- `data.lock` binds named training, calibration, and benchmark profiles to admitted manifest digests.
- Source and derived artefacts stay on or leave Cluster A according to the exact object's reviewed action scope. Derivation never automatically grants transfer or redistribution permission; an absent review keeps the transfer blocked.
- Non-protein antigen records are excluded at curation; the self-background is limited to protein and peptide surfaces, consistent with the executable scope of [[Guidelines/00 Overview|Guidelines]].

## 6. Method qualification

MMseqs2, ColabFold [3], and Foldseek enter a data profile through exact executable and database digests, command fixtures, output-schema tests, count conservation, leakage mutation tests, and measured resource limits. Their scientific consumers read the manifest-bound products defined above. Retrieval performance, MSA value, and leakage control are established on the registered Omniverso evaluation sets; a software name carries no acceptance result by itself.


## References

1. PyTorch. Reproducibility. Local corpus: `literature/official-docs/pytorch-reproducibility.html`; official URL: https://docs.pytorch.org/docs/stable/notes/randomness.html.
2. PyTorch. Performance tuning guide. Local corpus: `literature/official-docs/pytorch-tuning-guide.html`; official URL: https://docs.pytorch.org/tutorials/recipes/recipes/tuning_guide.html.
3. Mirdita M, Schütze K, Moriwaki Y, Heo L, Ovchinnikov S, Steinegger M. ColabFold: making protein folding accessible to all. Nat Methods. 2022;19(6):679–682. doi:10.1038/s41592-022-01488-1.
