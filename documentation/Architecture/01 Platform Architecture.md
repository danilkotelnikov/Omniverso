# Platform architecture

This chapter specifies the software the project builds: the immutable records, the logical API, the execution graph, and the capability boundary that turn a scientific design question into an auditable candidate package. The chapter admits no biological outcome by design. A candidate that leaves the platform is a fully specified proposal for testing, never an assay result. The mathematical contracts live in the engine's mathematical-foundations chapter, the molecular contracts in the biological-analysis chapter, the pinned runtime in [[Technical stack/00 Stack Lock]], and hardware admission in [[Hardware/01 NVIDIA Training and Inference Qualification]]. The platform exposes exactly one generation lane eligible for activation: a qualified model bundle sampled by the deterministic integrator named in its sampling profile. The lane becomes callable only when every qualification record it references passes. Every other lane is a typed interface behind an activation gate, or a typed refusal. The design prevents an absent asset, an unmeasured runtime property, a model prediction, or an agent's agreement from appearing as an experimental measurement.

## 1. Terms and design rules

A campaign is one bounded design question together with its declared antigen state, molecular format, selection policy, and proposed experimental decision. An **artifact** is a named file, image, dataset, model, executable, or report identified by a cryptographic digest. A **record** is a versioned typed object persisted with a campaign. A **capability** is a callable platform lane with an explicit state and declared activation evidence. A **checkpoint** is a saved model-and-training-state snapshot. **DistributedDataParallel** (DDP) is the PyTorch execution mode that holds a full model replica on each accelerator and synchronizes gradients. **Sequential Monte Carlo** (SMC) is a particle method that reweights trajectories. A **triangular pair-update** is an optional residue-pair operation that aggregates information through intermediate residues. **GPU physics** denotes molecular-physics computation on a graphics processing unit. **NetMHCIIpan** is an external predictor of peptide presentation by major histocompatibility complex class II (MHC-II). A **score** is the gradient of a log-density; on this platform the score is a derived quantity, never a separate learned network head (see §5).

The architecture obeys five rules, and every component inherits them:

- A mutable name may locate an artifact, but only a digest identifies an execution input.
- A downstream record may cite an upstream record by digest and may not modify it. Records are append-only and content-addressed after serialization.
- A component may return a typed failure. It may not substitute another dataset, model, numbering scheme, threshold, unit, endpoint, or biological definition to avoid the failure.
- A computational output is a prediction or a calculation. Experimental observations live in a separate evidence channel and cross no boundary into the computational one (§6).
- A capability is available only when its declared activation evidence is present and agrees with the campaign's immutable identities. Three channels stay distinct throughout: the design condition (what the campaign asked the generator to satisfy), the model prediction (what a computational judge reported), and the experimental observation (what a physical or clinical measurement recorded). No report may render one as another.

## 2. Canonical records

The records below are the interchange contract. Each carries a schema identifier, its own content digest after serialization, creation provenance, and digest references to the records it was made from. Optional fields are explicit, never encoded as absent prose.

| Record | Purpose | Required content |
|---|---|---|
| `CampaignSpec` | Defines a campaign before any execution. | campaign question, intended molecular format, antigen reference, proposed contact intent, selection policy, proposed experimental decision, allowed capabilities, and compute-ceiling policy |
| `ArtifactRef` | Names one immutable external or local object. | object class, source locator, digest algorithm, digest, licence or consent receipt, retrieval record, and availability state |
| `StateSchema` | Defines the model state that may be transported and decoded. | transported tensor fields and units, coordinate frame, all masks, sequence alphabet, base law and covariance, anchored global-translation policy, molecular-format rules, decoder identity, velocity-head layout, score-derivation identity, numbering policy, and schema fixtures |
| `TrainingLock` | Binds a training run to its exact inputs. | runtime profile, dependency and container references, data and transform manifests, split manifest, architecture configuration, optimizer configuration, precision and distributed configuration, seed policy, and training command |
| `ModelBundle` | Makes a checkpoint usable rather than merely storable. | weights reference (velocity heads only), decoder reference, `StateSchema`, `TrainingLock`, evaluation fixtures, checkpoint cursor, and qualification disposition |
| `SamplingProfile` | Declares how one model bundle is sampled. | model-bundle reference, deterministic solver, coordinate and latent schedules, open-endpoint and terminal-projection rule, seed policy, compute ceiling, enabled guidance mode, and — for any future stochastic profile — registered per-block bridge-noise profiles $(\gamma_x,\gamma_z)$ and diffusion profiles $(\epsilon_x,\epsilon_z)$ |
| `CandidateRecord` | Represents one decoded proposed molecule. | parent run, sampled state, ancestry, final assembled construct, coordinates, atom mask, numbering result, transformations, and separate judge outputs |
| `JudgeRecord` | Records one evaluation without altering candidate identity. | judge identity and version, input identities, configuration, output fields, calibration or applicability reference, execution status, and evidence class |
| `RunRecord` | Captures one attempt to execute a stage. | input-record digests, command, runtime and host qualification references, random-state reference, timestamps, logs, outputs, retry lineage, and terminal status |
| `EvidencePackage` | Preserves a campaign result for independent inspection. | campaign, run, candidate, control, selection, failure, provenance, capability-manifest, claim-departure, and experimental-evidence references |
| `CapabilityManifest` | States which lanes may be called in a release. | capability identifier, state, required artifacts, admission tests, failure behavior, owner role, and supersession lineage |

An `ArtifactRef` is valid only when the digest, the licence or consent receipt, and the declared use agree with the consuming record; a resolving locator is a necessary but insufficient condition. A `ModelBundle` is not loadable without its `StateSchema` and `TrainingLock`. A `CandidateRecord` is not selectable without the `SamplingProfile` and judge identities that produced its fields. The `StateSchema` fixes two facts that other chapters rely on. First, the anchored global-translation policy: the `CONTEXT_ANCHORED` base law adds a single random global translation, drawn once and broadcast to every transported residue, so the anchored coordinate base law is correlated and not identity-covariance. The schema records that covariance because the pose variable it carries cannot be recovered from an $I_{3n_e}$ assumption. Second, the score-derivation identity (§5): the bundle stores velocity heads only, and any score is computed algebraically from velocity rather than read from a separate head.

## 3. Components and the logical API

Components exchange the records above through files or service calls that validate both schema and digest before any work begins. A component receives immutable input records and emits a new immutable output record; the component never edits a prior record in place. The logical API is deliberately small, and an implementation may realize it with local files, a workflow engine, or network services provided the input and output types survive the substitution.

| Operation | Input | Output | Refusal condition |
|---|---|---|---|
| `admit_campaign` | `CampaignSpec` and referenced artifacts | admitted-campaign `RunRecord` | missing identity, molecular format, or required policy |
| `admit_artifact` | source receipt and `ArtifactRef` | admitted `ArtifactRef` or transformation manifest | digest, permission, or declared-use mismatch |
| `admit_model` | `StateSchema`, `TrainingLock`, weights, and fixtures | admitted `ModelBundle` | incompatible identity or failed qualification fixture |
| `sample` | `ModelBundle`, `SamplingProfile`, and campaign | sampling `RunRecord` and state ancestry | unavailable lane, incompatible profile, or exhausted compute policy |
| `decode_construct` | sampled state and construct specification | `CandidateRecord` | decoder, format, or assembly-contract failure |
| `judge_candidate` | `CandidateRecord` and registered judge configuration | `JudgeRecord` | unavailable asset, applicability failure, or non-finite result |
| `select_portfolio` | candidate and judge records plus selection policy | selection `RunRecord` and disposition list | absent controls or no feasible candidate |
| `package_evidence` | campaign, run, candidate, control, and selection records | `EvidencePackage` | missing required provenance or capability manifest |

```text
admit_campaign -> admit_artifact -> admit_model -> sample -> decode_construct
              -> judge_candidate -> select_portfolio -> package_evidence
```

**Campaign admission.** `admit_campaign` validates a `CampaignSpec` before resources are allocated. It resolves the antigen only through an `ArtifactRef`, records unresolved assembly, modification, glycan, or contact-intent state, and requires the campaign to name its molecular format. Admission never infers a missing antigen state; it emits an admitted `RunRecord` or a typed failure.

**Reference and data admission.** `admit_artifact` turns approved source objects into versioned data and reference manifests. Each transformation records input digests, command, output digest, licence decision, and split membership, and it must demonstrate the declared split rule is enforced at the biological unit relevant to the evaluation. A rejected or licence-blocked object yields no derived shard to training.

**Model training and admission.** Training accepts a `StateSchema`, admitted data manifests, and a `TrainingLock`, and writes checkpoints only as members of a `ModelBundle` carrying the decoder, schema, runtime, data, configuration, and resume state needed to reproduce them. The coordinate time $t_x$ and latent time $t_z$ are drawn independently during training — $p_{t_x} = 0.02\cdot\mathrm{Unif}(0,1) + 0.98\cdot\mathrm{Beta}(1.9,1)$ and $p_{t_z} = 0.02\cdot\mathrm{Unif}(0,1) + 0.98\cdot\mathrm{Beta}(1,1.5)$ [1] — which assigns positive density across the whole $(t_x, t_z)$ square and lets one frozen checkpoint serve any inference schedule. The schedule pair is therefore an inference field on the `SamplingProfile`, not a training choice. The distributed configuration is not reconstructed by the platform: a run references the exact DDP, precision, checkpoint, and timing contract in its qualified compute record and the pinned receipts in [[Technical stack/00 Stack Lock]]. A missing qualification record prevents training or sampling from starting. Timing figures are observations bound to a hardware profile, never platform defaults.

**Sampling, decoding, and construct assembly.** `sample` accepts only an admitted `ModelBundle` and a compatible `SamplingProfile` and records the solver path, random state, decoded-state ancestry, resource counters, and terminal status in a `RunRecord`. The deterministic production solver is fixed-step Heun over the open master-time interval, integrating to a registered last interior checkpoint and closing with a registered posterior-mean terminal projection rather than evaluating a singular coefficient at the data endpoint. `decode_construct` transforms a sampled state into the molecular product; construct assembly then attaches the declared partner chain, linker, tags, and format context before biological checks run. No judge may evaluate a sequence or coordinate representation other than the one stored in the `CandidateRecord`.

**Judges and selection.** `judge_candidate` consumes a `CandidateRecord` and emits a `JudgeRecord`. Geometric model outputs, sequence-rule results, structure predictions, and physical measurements are distinct evidence classes. `select_portfolio` consumes only the fields allowed by the campaign's precommitted policy and writes the selected candidates, rejected comparators, controls, and per-disposition reasons into the `EvidencePackage`. Selection is a computational decision unless a separate experimental evidence package supplies the relevant measurements; a favorable judge output cannot by itself create a binding, specificity, expression, stability, presentation, immunogenicity, or clinical-safety claim.

## 4. State transitions and the execution DAG

Records advance through a small status enum: `draft`, `admitted`, `running`, `completed`, `rejected`, `blocked`, `unsupported`, `budget_exceeded`, and `failed`. Terminal status is append-only. A later process may cite a terminal record and cannot relabel it; a different policy produces a new record and a new lineage edge.

The execution directed acyclic graph is materialized from record references. A node starts only when every required input is admitted and every required capability is active. The controller treats the following as hard edges; a violation blocks the dependent node rather than degrading it:

- `CampaignSpec` must precede any acquisition, training, or sampling run.
- `ArtifactRef` and transformation manifests must precede a `TrainingLock`.
- `StateSchema`, `TrainingLock`, and checkpoint evidence must precede `ModelBundle` admission.
- an admitted `ModelBundle`, a compatible `SamplingProfile`, and hardware qualification must precede a sampling `RunRecord`.
- the final assembled construct must precede every construct-specific `JudgeRecord`.
- the precommitted selection policy and required controls must precede an `EvidencePackage`.

A mismatch in digest, schema, capability state, or a required control blocks the dependent node. Re-execution creates a new `RunRecord` linked to the prior failed attempt; the platform never overwrites logs or outputs.

## 5. Active and gated lanes

The `CapabilityManifest` makes current behavior machine-readable, recording each lane's state independently so that enabling one lane never implies another is usable. An inactive lane returns its declared state and the missing activation records; it never returns a proxy on the unavailable lane's scale.

| Lane | Current behavior | Re-entry requirement |
|---|---|---|
| deterministic generation | inactive pending qualification; its only admissible implementation is deterministic sampling from an admitted model bundle | model, runtime, hardware, endpoint, and fixture checks agree |
| preference search | inactive | frozen utility, unguided comparator, replay fixture, and selected-hardware record |
| score-dependent diagnostics | inactive | registered derived-score identity, mathematical-validity domain, and independent calibration record |
| stochastic sampling | inactive | registered per-block bridge-noise and diffusion profiles, endpoint rule, transition-law treatment, support tests, and numerical fixtures |
| SMC | inactive | active stochastic transition profile, path potential, resampling policy, ancestry record, and matched control |
| triangular pair-update arm | inactive preferred capacity ablation | exact implementation, full-optimizer-step allocator trace, and architecture comparison on the selected profile |
| GPU physics | inactive | separate compatible runtime, driver qualification, reference-system tests, and approved scientific protocol |
| enhanced sampling | inactive | admitted adapter, immutable dependency closure, deterministic fixture, and method controls |
| third-party structure predictors | inactive | separate runtime, weights, licence receipts, resource trace, and frozen input/output fixtures |
| immunoglobulin numbering and cross-check | inactive | exact executable and reference identities with round-trip and discrepancy tests |
| NetMHCIIpan MHC-II presentation | inactive | replayable local run, licensed executable and assets, panel, molecule-level aggregation, and declared calibration scope [2,3] |
| data-versioning service | inactive | Linux-native immutable runtime, recovery tests, and storage-policy admission |
| experimental-claim lane | not a computational capability | registered experiment, material identity, controls, raw observations, and expert-approved interpretation |

Three lanes carry architectural notes that fix how they will re-enter. Their predictions and failure states remain subject to the canonical evidence firewall in §6.

**Triangular pair-update arm.** The production denoiser is the efficient-transformer variant of roughly 160 M parameters with no triangular update layers; the triangular variant awaits a full-optimizer allocator trace on the target 40 GB accelerator. The published trade is specific: adding the layers costs about 9 M parameters (≈ 5.7%, taking the denoiser from 158 M to 167 M) and buys about +6.6 points of all-atom co-designability on the source computational benchmark [1]. That gain is a computational-benchmark result, not an experimental one. The arm stays in the schema and becomes active only after its allocator trace and architecture comparison are admitted.

**Score is derived from velocity.** The model has no separate learned denoising or score head; it emits velocity heads only. When a score is required by a future stochastic sampler or a score-dependent diagnostic, block $j$ obtains it algebraically from the corresponding velocity under the registered one-sided Gaussian base-law identity for $t_j < 1$:

$$
s_j = \frac{t_j\, v_j - q_j}{1 - t_j}, \qquad j \in \{x, z\},
$$

with the `CONTEXT_ANCHORED` profile applying the declared base-covariance factor $C_0^{-1}$ [4]. This identity is exact only within a registered independent-coupling domain: the stochastic-interpolant construction needs bridge noise $\gamma(u)\zeta$ with $\zeta \sim \mathcal N(0, I)$ independent of both endpoints, and conditioned on both endpoints without that bridge noise the interpolant law is a Dirac with no density and hence no score. Omniverso has not yet registered the required independent coupling, so the derived score is available mathematically but not operationally, and every score-dependent lane remains gated behind that registration and its calibration record.

**A stochastic profile registers per-block noise, never one scalar.** Because the two block clocks advance on different schedules ($t_x$ and $t_z$), one master-time scalar cannot specify both processes. A future stochastic `SamplingProfile` therefore registers the genuine bridge-noise pair $(\gamma_x, \gamma_z)$, the diffusion pair $(\epsilon_x, \epsilon_z)$, the coordinate in which each coefficient is expressed, and the support relation $\mathsf K_j \ll \mathsf R_j$ that SMC admission requires. The deterministic production profile carries neither profile and reports `smc_status: not_applicable_deterministic_pushforward`. Any lane that superposes a continuous and a categorical generator is admissible only when both generators produce the same marginal path — each solving the Kolmogorov forward equation for that path — and the mixing weights satisfy $\alpha^1, \alpha^2 \ge 0$ with $\alpha^1 + \alpha^2 = 1$ [5].

### 5.1 Order of construction for the preference lanes

Two mechanisms can steer generation toward a declared utility, and they differ by roughly two orders of magnitude in cost per sample. Reward-ranking search decodes candidates, scores them with the registered judges, and reallocates sampling effort; it needs no decoder Jacobian, no linear solve, no trust region, and none of the associated numerical fixtures. Metric-preconditioned gradient guidance adds a preference field to the transported state and carries a symbolic per-sample decoder-derivative bound of $4\,n_{\text{CG}}\,n_{\text{steps}}$ decoder-derivative operations, where $n_{\text{CG}}$ is the realized conjugate-gradient iteration count per guidance solve and $n_{\text{steps}}$ is the integrator-step count. Both are gated lanes and neither is enabled here.

The registered order of construction is:

| Order | Mechanism | What its record establishes |
|---|---|---|
| 1 | best-of-N against the registered judges | the baseline relationship between compute and unique successes |
| 2 | search over partially denoised states, branching at declared intervals | whether early reallocation improves on terminal selection |
| 3 | particle-reweighted steering | whether a reweighting scheme improves on a heuristic one |
| 4 | metric-preconditioned gradient guidance | whether the gradient mechanism improves on search at matched compute |

Each step is compared against the unguided comparator required by the lane table, at a declared and equal compute policy. The order reflects cost and the availability of an external comparison. It records the resource-driven sequence of arms, and step 4 supplies the actual scientific comparison whose outcome may reverse that order. No mechanism is removed from the schema by this ordering: the metric, its solver contracts, and the particle interfaces all remain registered and gated. The recurring cost this budgeting protects against is large — per-target campaign inference runs about 2.5–15 GPU-h (easy), 5–30 GPU-h (hard), and above 100 GPU-h (hardest), so a 20-target campaign is on the order of 400 GPU-h and recurs every campaign, comparable to one training run [6].

These per-target and 20-target envelopes are read from Proteina-Complexa's source-reported inference-time GPU-hour-versus-success curves as a precedent [6], not as an Omniverso performance claim; the local record is `literature/proteina-complexa_2603.27950.md`. The `SamplingProfile` therefore preregisters GPU-hour, decoder-evaluation, and conjugate-gradient ceilings and emits a typed `budget_exceeded` failure at any ceiling rather than truncating a lineage silently.

## 6. Evidence firewall

Every `JudgeRecord` carries an `evidence_class` field. Permitted classes are computational prediction, deterministic rule evaluation, calibration result, and experimental observation. The class determines where the record may be used:

- **Computational predictions** may rank or prioritize candidates under a recorded policy.
- **Deterministic rules** may reject a candidate only when their reference asset and applicability are admitted.
- **Calibration results** describe a method within its stated domain; they never become a property of a new candidate.
- **Experimental observations** may support a biological claim only when their material identity, protocol, controls, raw data, and analysis record are present.

The report generator renders a missing measurement as missing. The generator must not map a model score, a docking output, a simulation, or agreement among computational tools into an experimental result. The firewall also blocks post-selection relabelling: a prediction made before an assay remains a prediction after the assay, and a downstream reader cannot promote it by citing a later measurement it did not condition on.

## 7. Failure, idempotency, and provenance

Every operation uses a deterministic idempotency key naming one intended operation and its exact inputs, derived from input-record digests, the configuration digest, and the declared output role. The controller may reuse an existing completed output only after verifying the same key, output digest, and validation result. An interrupted or failed attempt stays visible as a `RunRecord` and commits no output pointer.

Failures are typed. Required categories include missing or inaccessible artifact, licence or consent denial, schema mismatch, digest mismatch, incompatible state schema, unavailable capability, failed control, non-finite numerical value, exhausted compute policy, interrupted checkpoint, and failed resume parity. A failure record carries the inputs inspected, the command or operation, logs, a safe next action, and a rollback lineage.

The provenance service packages the accepted context, source and licence receipts, reference and data transforms, container and dependency identities, model and configuration identities, hardware qualification, commands, logs, seeds, outputs, controls, failures, and selection disposition. Replaying a record uses these identifiers, never a working directory, an unversioned database, or a mutable registry tag.

## 8. Isolation, security, and observability

The controller separates acquisition from reproducible execution. An acquisition job may fetch only the sources named in approved `ArtifactRef` records. A production run receives only its declared input mounts and output location; its network availability, executable path, container identity, bind mounts, environment, and access decision are recorded in the `RunRecord`, and a run without that record cannot claim the corresponding isolation property. Credentials and personal paths are never serialized into campaign records, logs, images, or evidence packages. Licence and consent decisions are stored as receipts, without copying restricted objects into a release. Secrets required by an approved acquisition environment are resolved outside the campaign manifest and are redacted before log persistence.

Observability is structured rather than scraped from console text. Each stage emits a start record, validated inputs, environment identity, resource counters, checkpoint and output events, warnings, terminal status, and failure payload. Per-rank logs stay associated with their distributed run. Monitoring may summarize these records, but an alert never changes selection or capability state without a new signed record.

## 9. Test obligations

The platform test suite carries fixtures for valid and malformed records, incompatible schema and digest pairs, unavailable capabilities, missing references, failed controls, interrupted checkpoints, resume attempts, non-finite outputs, exhausted compute policies, and an empty selectable portfolio. Before a profile is admitted it demonstrates all of the following:

- serialization and digest round trips for every canonical record;
- refusal of mutable execution identities and mismatched schema references;
- deterministic replay from a frozen model bundle and sampling profile;
- preservation of candidate identity from sampled state through final construct and judge inputs;
- separation of computational and experimental evidence in generated reports;
- selection replay with the declared controls and rejected comparators;
- distributed checkpoint commit and resume behavior under the qualifying compute profile;
- clean-environment reconstruction of the workflow DAG from immutable records.

Domain-specific fixtures and acceptance rules are defined with the corresponding biological, mathematical, runtime, and experimental contracts. A passing platform serialization test does not qualify an unmeasured biological or numerical capability, and no lane in §5 is enabled by a green platform suite alone.

## 10. Claim departures and capability-manifest semantics

The `EvidencePackage` includes a claim-departure register. For every source-backed implementation decision it stores source scope, implemented behavior, consumer, and either no departure or a named alternative with rationale and required requalification. The register makes source-following and source-departure auditable without treating a project choice as a source result.

The `CapabilityManifest` is the release boundary. A capability entry is active only when all required records are admitted and its stated tests pass on the declared scope; otherwise it remains inactive, unsupported, failed, blocked, or not-applicable under the §6 evidence firewall. Any required artifact, runtime, data transform, state schema, model, sampling profile, host qualification, or biological-reference change supersedes the entry and blocks dependent campaigns until requalification.

## 11. Cross-checked external anchors

Two external anchors this architecture depends on were checked against primary sources during Phase 3 authoring. Their DOIs are recorded in `Architecture/CITATIONS.json`.

- The **enhanced-sampling / metadynamics lane** stays inactive. Upstream `openmm-plumed` release 2.1 (2024-11-14) is the latest resolvable release on the reviewed channels; the earlier requested 2.3 does not resolve. The OpenMM–PLUMED lane remains inactive until an independently solved, digest-bound closure and reference-system tests exist ([[Technical stack/00 Stack Lock#7. Pinned versions]] metadynamics-lane note).
- The **deterministic-generation lane** rests on La-Proteina [1], which supplies the partially-latent flow-matching construction that the frozen `ModelBundle` and the velocity-only score-from-velocity route are built on. The triangular-arm figures remain anchored to the local La-Proteina extraction (`literature/full-text/la-proteina_2507.09466.md`): the 9 M ≈ 5.7% parameter delta from 158 M to 167 M is read from the paper's Batch-size / runtime table (denoiser column), and the +6.6-point all-atom co-designability gain is the row-level difference in Table 1 between `La-Proteina (ηx, ηz) = (0.1, 0.1)` at 68.4% and `La-Proteina tri (ηx, ηz) = (0.1, 0.1)` at 75.0%. The per-target and per-campaign GPU-hour envelopes of §5.1 are anchored to the local Proteina-Complexa extraction [6]. Neither figure is a fetched-page claim.

## References

[1] Geffner T, Didi K, Cao Z, et al. La-Proteina: atomistic protein generation via partially latent flow matching. arXiv:2507.09466; 2025.

[2] Reynisson B, Alvarez B, Paul S, Peters B, Nielsen M. NetMHCpan-4.1 and NetMHCIIpan-4.0: improved predictions of MHC antigen presentation by concurrent motif deconvolution and integration of MS MHC eluted ligand data. Nucleic Acids Res. 2020;48(W1):W449–W454. doi:10.1093/nar/gkaa379.

[3] Nilsson JB, Kaabinejadian S, Yari H, et al. Accurate prediction of HLA class II antigen presentation across all loci using tailored data acquisition and refined machine learning. Sci Adv. 2023;9(47):eadj6367. doi:10.1126/sciadv.adj6367.

[4] Albergo MS, Boffi NM, Vanden-Eijnden E. Stochastic interpolants: a unifying framework for flows and diffusions. arXiv:2303.08797; 2023.

[5] Holderrieth P, Havasi M, Yim J, et al. Generator matching: generative modeling with arbitrary Markov processes. arXiv:2410.20587; 2024.

[6] Didi K, Zhang Z, Zhou G, Reidenbach D, Cao Z, Cha S, Geffner T, Dallago C, Tang J, Bronstein MM, Steinegger M, Kucukbenli E, Vahdat A, Kreis K. Scaling atomistic protein binder design with generative pretraining and test-time compute (Proteina-Complexa). arXiv:2603.27950; 2026. Local record: `literature/proteina-complexa_2603.27950.md`. Source of the inference-time GPU-hour-versus-success curves (Figure 7) referenced in §5.1.
