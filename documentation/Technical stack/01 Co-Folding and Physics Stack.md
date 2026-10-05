# Co-Folding and Physics Stack

The campaign judge combines a cofolder family, a learned reranker, and stochastic replicate inference on Cluster B. Boltz-2 is the primary candidate and Chai-1 supplies a cross-family comparison. Classical MD, MM-GBSA, Rosetta Flex-ddG, and well-tempered metadynamics supply structural and energetic diagnostics. The in-flow binding surrogate and the external judge carry separate checkpoint, training-data, feature, and random-stream records; their errors may still be dependent. Pair-specific specificity is evaluated by the cross-reactivity coverage-gap instrument.

**Implementation status.** This note specifies candidate profiles, not operational tools. No admitted cofolder, GPU-physics, enhanced-sampling, or external-judge image exists in this edition; those lanes are inactive. The OpenMM 8.6.0 CPU-reference profile is `build_required` and does not license the CUDA MD path below. Admission requires reviewed objects and actions, an exact separately resolved image and inventory, immutable model assets, method fixtures, and signed numerical and acceptance records ([[Technical stack/00 Stack Lock]]).

```mermaid
flowchart TB
    S["Flow survivors"] --> J{"Complex-JEPA admits?"}
    J -->|"yes"| B["Boltz-2 seeds"]
    J -->|"yes"| C["Chai-1 check"]
    J -->|"no"| X["Stop escalation"]
    B --> R["Pose reranker"]
    C --> R
    R --> D["Shortlist and short MD"]
    D --> M{"MD gate passes?"}
    M -->|"no"| X
    M -->|"yes"| E["Registered energetics"]
    E --> O["Enrichment ranking"]
```

Stop escalation remains the typed failure branch when either gate rejects the candidate. The pose-search and physics-tier separation is shown in the final molecular gates figure of the design system.

## 1. Co-folders on the selected A100-40 GB profile

The selected target profile contains either Option A's 2×A100-40 GB cards or Option B's 4×A100-40 GB cards; each cofolder invocation still owns one qualified device unless its own profile says otherwise ([[Hardware/00 Compute Topology and Job Distribution]]). The stack proposes upstream Boltz 2.2.1 and `chai-lab` 0.6.1 in their native precision policies with device-resident model state. Qualification measures peak allocated and reserved memory for every combination of sequence length, chain count, MSA depth, and model settings. Passing buckets enter the capability manifest. LMI4Boltz requires its own object review and validation profile.

- **MSA discipline.** Antibody chains use `msa: empty`; the antigen reads the admitted `.a3m` precomputed on Cluster A. The offline invocation schema rejects `--use_msa_server`.
- **Templates.** The default cofolder profile is template-free. A campaign with an experimental antigen structure may select a registered antigen-only template profile. The run-card records that template and leaves antibody chains template-free, preserving the interface-separation test.
- **Registered stochastic-replicate profile.** A seed identifies a reproducible pseudorandom stream. The F-C4 comparator uses **$S=15$ seed-distinct invocations with one diffusion sample per invocation**. Seed-profile qualification selects the smallest fixed $S_{\mathrm{profile}}$ that clears the registered pose and yield margins at matched compute. Campaigns use that signed profile and the exact seed roster.

`run_boltz_judge.sh` comparator flags are `--seed`, `--diffusion_samples 1`, `--recycling_steps 3`, `--sampling_steps 200`, `--use_potentials`, `--output_format pdb`, `--accelerator gpu`, and `--devices 1`. `--use_potentials` enables Boltz-2's steering potentials and is carried as a measured arm in bucket qualification against the potentials-off baseline, not a silent default. The two arms use matched inputs, seeds, and budgets and report pose yield, score fields, geometry, and downstream MD admission and rejection separately; no avoided-rejection effect is assumed before measurement. `--write_full_pae` is set for candidates in the retention tier of [[Hardware/00 Compute Topology and Job Distribution#6. Artefact retention and per-campaign size caps]]. The Chai comparator likewise fixes server-free MSA input, recycles, diffusion timesteps, samples, seed, and device. Acquisition tests resolve the exact CLI or API spellings for each pinned release and store them in the invocation manifest. A missing admitted cofolder or incompatible length bucket returns `profile_unavailable`.

## 2. Classical MD (OpenMM, A100)

The proposed admitted MD profile would run GPU-only on Cluster B (`Platform.getPlatformByName("CUDA")`, `{"Precision": "mixed"}`) through the following stage sequence:

```text
PDBFixer prep -> ForceField("amber14/protein.ff14SB.xml", "amber14/tip3p.xml")
              -> solvate (1.0 nm pad, 0.15 M NaCl, neutralize)
              -> minimize
              -> restrained NVT (100 ps)
              -> restrained NPT (200 ps)
              -> release (200 ps)
              -> 5 ns production
```
 System: `nonbondedMethod=PME`, `nonbondedCutoff=1.0 nm`, `constraints=HBonds`, `hydrogenMass=4*amu` (HMR gives a 4 fs step), `LangevinMiddleIntegrator(300 K, 1/ps, 0.004 ps)`, `MonteCarloBarostat(1 bar, 300 K, 25)`; restraint `k=1000 kJ/mol/nm²` relaxed to 0.

**Role-based chain selection.** The co-folding stage emits `{binder_chains: [...], antigen_chains: [...]}` beside every model. Before an MDAnalysis selection is constructed, the loader requires both lists to be nonempty arrays of unique identifiers from the registered chain-id alphabet, requires the two sets to be disjoint, and requires their union to equal the expected protein-chain roster emitted for that model. Unknown, duplicate, overlapping, missing, or selection-language-bearing values are schema errors. Only those validated identifiers are interpolated, after which analysis still asserts nonempty binder, antigen, and interface selections before RMSD is computed. This handles single-chain VHHs, paired Fvs, and arbitrary antigen-chain order through one schema:

```python
roles      = json.loads((model_dir / "chain_roles.json").read_text())
binder_ids  = validate_chain_ids(roles["binder_chains"])
antigen_ids = validate_chain_ids(roles["antigen_chains"])
assert binder_ids and antigen_ids
assert set(binder_ids).isdisjoint(antigen_ids)
assert set(binder_ids) | set(antigen_ids) == expected_protein_chain_ids(model_dir)
binder  = " ".join(binder_ids)   # e.g. "A" for a VHH, "H L" for an Fv
antigen = " ".join(antigen_ids)
sel_b = u.select_atoms(f"chainID {binder} and not name H*")
sel_a = u.select_atoms(f"chainID {antigen} and not name H*")
assert sel_b.n_atoms > 0 and sel_a.n_atoms > 0, (binder, antigen, model_dir)
iface = u.select_atoms(f"chainID {binder} and not name H* "
                       f"and around 5.0 (chainID {antigen} and not name H*)")
assert iface.n_atoms > 0, "empty interface selection"
```

The validator admits only the project's chain-id alphabet; it does not pass raw JSON fragments to the selection language. An empty selection raises a schema error. The short-MD screen aligns every frame on the antigen backbone, holds the time-zero interface-heavy-atom membership fixed, discards the first 1 ns of the 5 ns production segment, computes mean iRMSD over 1–5 ns, and fits a Theil–Sen slope to iRMSD versus time. The provisional pass condition is mean iRMSD < 3.0 Å and a one-sided 95% moving-block-bootstrap upper bound on the slope $\le 0.25$ Å ns⁻¹ with 0.25 ns blocks. Registered stable and unstable reference complexes calibrate these engineering operating points. The endpoint type is `short_trajectory_pose_retention`; affinity and binding free energy use their own endpoint types.

## 3. Energetic ranking endpoints

Each method supplies a protocol-bound ranking endpoint.

- **MM-GBSA** (AmberTools 25 `MMPBSA.py`): ParmEd exports the OpenMM system to Amber prmtop (no GROMACS round-trip); `ante-MMPBSA.py` splits complex, receptor, and ligand; `&general startframe=1 endframe=250 interval=5 temperature=300`, `&gb igb=5 saltcon=0.150`; `mpirun -np 8 MMPBSA.py.MPI …`. Per-residue decomposition via `&decomp idecomp=2`.
- **Rosetta Flex-ddG** (Rosetta 2025.39): backrub ensemble, 35 000 backrub steps, 35 models, `talaris2014` (the pinned protocol's energy function; current Rosetta defaults to `ref2015`, so the protocol pins it explicitly), GAM reweighting; WT and mutant paired with replicate seeds.
- **WT-MetaD** is a reserved, inactive profile. Its proposed protocol remains PLUMED 2.9.3 via a separately solved `openmm-plumed` image on the A100 — the OpenMM binding whose Python import name is `openmmplumed` and whose activation fixture is referenced by that exact identifier: CV = interface COM distance; `SIGMA=0.05`, `HEIGHT=1.2`, `BIASFACTOR=15`, `PACE=500`, grid 0–4 nm, `TEMP=300`, `CALC_RCT`; 50 ns production; FES via `plumed sum_hills`; convergence by half-trajectory reblock. The endpoint is a one-dimensional PMF rank; a full $\Delta G_{\mathrm{bind}}$ estimate lies outside this protocol. The row emits `unavailable` until the dependency solve and the fixture in [[Technical stack/00 Stack Lock#7. Pinned versions]] pass.

**Where energetics run.** In-campaign single-candidate physics gates run in the qualified Cluster-B image: CPU for MM-GBSA and Flex-ddG, A100 for MD and metadynamics. A measured batch profile may offload large Flex-ddG or MM-GBSA sets from B to A and return a manifest-bound $\Delta G$ table. Admission uses the realised machine, software, licence, and numerical records.

## 4. Judge engineering

The judge adjudicates geometry. Specificity uses the pair-specific oracle and the coverage-gap instrument. Two rules follow from the registered judge evidence:

- **Different families and overlapping corpora.** Separate architectures and parameters diversify the model family; empirical dependence is measured directly. Training-overlap review combines the disclosed data policy and cutoff with sequence, structure, epitope, and antibody-lineage leakage screens. Incomplete disclosure yields `training_overlap_unknown`. Cross-tool score correlation, error overlap, and $\hat I(o_{\mathrm{steer}};o_{\mathrm{meas}}\mid Y)$ are reported with uncertainty as dependence diagnostics. The registered risk bound remains unchanged. Every numerical cross-tool correlation carries its benchmark artefact, sample definition, and interval.
- **Cognate and decoy qualification.** The stored 2026 bioRxiv preprint by Smorodina et al. reports ipTM average precision of 0.187 for AlphaFold 3, 0.067 for Chai-1, and 0.026 for Boltz-2 on its cognate-versus-shuffled VHH–antigen comparison. Its methods construct 106 cognates and 11 130 shuffled pairs, while its abstract reports 11 342 pairs. The report preserves that discrepancy and the source's near-zero correlation between sampling-induced changes in DockQ and ipTM. Omniverso therefore qualifies its reranker on explicit cognate and decoy labels with a separate evidence tuple [1].

AlphaFold 3 is the primary source-of-record cofolding baseline for the community comparison; its exact operator, training corpus, and calibration are those of the primary publication [2].

## 5. Compute budget and triage

The judge dominates the campaign budget. Under the registered baseline, $N_{\text{folds}} = S \cdot M$ co-fold inferences for $S=15$ seed-distinct replicates over $M$ survivors, giving $[15{,}000,\,30{,}000]$ at $M\in[1000,2000]$. Here $S=15$ is the registered F-C4 comparator; seed-profile qualification selects the production value. Two levers reduce the measured cost while preserving the comparison:

1. **Complex-JEPA pre-triage** admits only the top fraction $\rho_{\text{triage}}$ of survivors to the heavy judge, so effective folds are $S \cdot \rho_{\text{triage}} \cdot M$. The ratio is a registered campaign parameter, gated by F-J2: at the same admitted fraction and judge budget, triage must recover its pre-registered share of co-folding hits and beat both uncertainty-blind and uniform-random selection before it may cut the pool.
2. **Candidate adaptive multi-fidelity** is an offline comparison. Release-bearing judging uses one fixed, qualified $S$. $S=15$ is the F-C4 comparator, and storage projection uses the registered production profile.

The declared four-card profile would dispatch survivors data-parallel (one co-fold per card), giving the planning expression $S \cdot \rho_{\text{triage}} \cdot M \cdot t_{\text{fold}} / 4$ only if four workers are measured to run concurrently; queue, I/O, communication, and failure overhead remain measured terms. The per-campaign GPU-hour envelope, the chosen $\rho_{\text{triage}}$, and the measured $t_{\text{fold}}$ are recorded in the campaign run-card ([[Architecture/00 Automation Controller#3. The run-card.json contract]]). The heavy judge tier is admitted only if its reranked top-1 out-selects the registered cheaper baselines, otherwise it is removed as decision-value-free.

## 6. The physics tier cascade

Physics runs as a cascade. The table below is an **illustrative capacity model** for $M=1500$ survivors and $\rho_{\text{triage}}=1.0$. Before execution, pilot measurements on the locked hardware replace every `≈` value with a median and tail, and the run-card stores the resulting projection. The completed campaign reports realised counts, GPU and CPU time, failures, and censoring.

| Tier | Admitting predicate | Expected candidates | Per-candidate cost | Per-campaign envelope |
|---|---|---|---|---|
| Co-fold judge | every survivor | 1500 | 15 co-folds ≈ 0.5 GPU-h | ~750 GPU-h |
| Reranked shortlist | reranker score in the top decile **and** cross-tool ipTM agreement within 0.15 | 150 | — | — |
| Solvated MD, 5 ns | shortlist member with a non-degenerate interface (≥ 20 interface heavy atoms) | 150 | ≈ 1 GPU-h | ~150 GPU-h |
| MM-GBSA | short-MD screen passes: mean iRMSD < 3.0 Å and slope-UCB ≤ 0.25 Å ns⁻¹ under §2 | 60 | ≈ 8 CPU-h (250 frames, `-np 8`) | ~480 CPU-h |
| Rosetta Flex-ddG | MM-GBSA rank in the top third **and** a mutational question posed by the maturation loop | 25 mutant/WT pairs | ≈ 20 CPU-h (35 models × 35 000 backrub steps) | ~500 CPU-h |
| WT-MetaD, 50 ns | **top-$N$ only**, $N=8$ recorded in the run-card | 8 | ≈ 10 GPU-h | ~80 GPU-h |

Metadynamics is an explicit top-$N$ ranking tier. The operator chooses and records $N$ against the campaign GPU budget, and the report scopes its conclusion to those candidates. MM-GBSA and Flex-ddG are CPU tiers; a measured batch profile may place them in the selected profile's host-side role — the Option A node or the Option B Xeon head, both with 512 GB declared host memory — without idling the GPU allocation. GPU tiers stay in the cluster-b execution role. Every candidate carries `tier_reached` and the stopping predicate, letting the acceptance ladder distinguish an evaluated failure from an unevaluated tier.

## 7. Inference execution and optimization

The eager upstream implementation is the reference for every cofolder. Each A100 runs one long-lived worker with one resident model instance. A manifest-bound queue assigns independent candidates to workers, each operating without an NCCL process group. `torch.inference_mode()` covers model evaluation, and the upstream package's qualified precision policy remains explicit. Length, chain-count, MSA-depth, recycle, sampling-step, and output-retention settings define an inference bucket.

The initial profile is eager execution with fixed $S_{\mathrm{profile}}$. The held-out judge qualification selects $S_{\mathrm{profile}}$ before campaign outcomes. $S=15$ remains the F-C4 comparison arm. The adaptive schedule stays in offline replay.

Optimization profiles are admitted in this order:

1. persistent workers and retention-tiered output under eager execution;
2. PyTorch compilation for the exact upstream package and every admitted bucket;
3. CUDA Graph replay for capture-compatible static or bucketed shapes;
4. Torch-TensorRT or TensorRT after export and operator coverage are complete;
5. quantized or distilled models under a new model-profile identifier.

Each profile reports cold start, warm-up, p50, p95, and p99 latency, candidates per second, peak device and host memory, graph breaks and recompilations where applicable, result-field error, rank correlation, top-$k$ overlap, and final gate-decision agreement. TensorRT profiles declare min, opt, and max shapes and bind the engine and timing cache to the model, builder flags, GPU architecture, CUDA, and TensorRT versions. Hardware/01 §§9 and 12 own the test protocol.

Omniverso, Boltz, Chai, and IgFold each require an independent compiler record and cache identity. Quantization, weight compression, altered recycle or sampling counts, and distillation create a new numerical model profile and rerun the judge falsifiers and scientific gates. A distilled judge also reruns the separation audit over training records, checkpoints, features, negative controls, and random streams.

## 8. Primary evidence

| Topic | Complete local original | Approved use | Qualification boundary |
|---|---|---|---|
| Cognate and shuffled VHH–antigen cofolding | `literature/full-text/smorodina-iptm-cognate-discrimination.md` [1] | contextual evidence for testing cofolder confidence against explicit cognate/decoy labels | Omniverso reports its own fixed-horizon discrimination and dependence results |
| Structural chemical liabilities | `literature/full-text/sydow-asn-asp-degradation-sites.md` | structure-context interpretation of nominated Asn/Asp sites | each chemistry and formulation condition receives its own registered profile |
| Complex-structure benchmark context | `foldbench.md`, `snac-db.md` | registered benchmark inputs and comparison protocols | exact assets, splits, metric implementation, and experimental references remain manifest-bound |

The 5 ns MD statistic, MM-GBSA rank, Flex-ddG rank, and one-dimensional metadynamics rank are Omniverso engineering endpoints. Their definitions, units, reference structures, uncertainty procedures, and evidence tuples are committed before evaluation.

## References

[1] Smorodina E, Ali M, Kropivšek Brumat K, et al. Structural plausibility without binding specificity: limits of AI-based antibody-antigen structure prediction confidence scores. bioRxiv preprint. Local record: `literature/full-text/smorodina-iptm-cognate-discrimination.md`. External identifier not resolved: the bioRxiv `10.64898/2026.01.14.699389` DOI on the local record does not currently resolve through Crossref, and the paper carries no arXiv record. The arXiv id `2603.13431` that appears in a sibling filename (`chimera-bench_2603.13431.md`) belongs to a different paper and is not attached to this citation. Cited from the local corpus and treated as unresolved-external per the task contract citation rule until a resolvable identifier is issued.

[2] Abramson J, Adler J, Dunger J, et al. Accurate structure prediction of biomolecular interactions with AlphaFold 3. Nature. 2024;630(8016):493–500. doi:10.1038/s41586-024-07487-w.
