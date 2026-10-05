# Phases G0-G7

The programme runs eight gates in strict order [1]. Each gate is a
machine-readable rule that admits, rejects or holds a stage output.
Later stages consume only artefacts that an earlier gate admitted. A
change to any identity-bearing input returns every dependent stage to
qualification.

Every gate below carries an entry condition, a bounded work
description, its evidence and controls, its exit gate, its gate-specific
stop condition, and its R3 delta — the human approval that the gate
requires at the R3 risk class [1].

## 1. Gate graph

```mermaid
flowchart TB
    G0["G0 governance and identities"] --> G1["G1 runtime and hardware qualification"]
    G1 --> G2["G2 data and reference admission"]
    G2 --> G3["G3 state, construct and antigen contracts"]
    G3 --> G4["G4 decoder and generative field"]
    G4 --> G5["G5 sampling, judges and selection"]
    G5 --> G6["G6 experimental validation and release"]
    G6 --> G7["G7 clean replay and archival release"]
```

The diagram above follows the earlier `v11-workflow-gate-graph` layout skeleton
(split A/B/C/D — four panels of ≤5 nodes/rank to stay within density
limits).

## 2. Gate summary

| Gate | Stage | Main question |
|---|---|---|
| G0 | governance and identities | Are the campaign, schema, and approvals admissible? |
| G1 | runtime and hardware qualification | Does the runtime match the qualified host and accelerator profile? |
| G2 | data and reference admission | Are the source objects, licences, and splits admissible? |
| G3 | state, construct and antigen contracts | Do the molecular and antigen records satisfy the schema? |
| G4 | decoder and generative field | Does the frozen bundle reproduce the registered field? |
| G5 | sampling, judges and selection | Can the run sample, judge, and select under budget? |
| G6 | experimental validation and release | Do the physical assays support the release claim? |
| G7 | clean replay and archival release | Can the decision be reconstructed from immutable receipts? |

## 3. Operating contract

### 3.1 Run crate

Every stage writes a run crate: one directory holding the stage's input
and output manifests, exact commands and working directory,
configuration, environment identity, random-seed policy, logs, exit
status, positive/negative/failure controls, and content checksums. A
run crate is the unit another operator replays. Nothing outside a run
crate is authoritative [1].

### 3.2 Capability manifest

Every stage updates a capability manifest that records, for each
feature, whether it is `active`, `inactive`, `unsupported`, `failed` or
`not_applicable`, together with the exact artefact that caused that
state. The typed statuses are data, not silent failures. `unsupported`
means the operation is defined but its prerequisites are unregistered.
`inactive` means the capability is in the schema but has no admitted
implementation. `not_applicable` means it is outside the campaign's
domain. `blocked` means an object- or action-level review is
incomplete. `failed`, `unresolved` and `budget_exceeded` carry their
literal meaning [1].

### 3.3 Executable gate ledger

Every phase publishes exactly one JSON gate record at
`run-crate/gates/<gate-id>.json`. The record is immutable after
publication; a repair does not edit it but creates a new run
identifier and a new record. Its shape is defined in
[[Workflow/03 Gate ledger#1. Record shape]] [1].

### 3.4 Test-first execution

Every implementation task begins from a failing unit, property,
process or integration test that encodes the intended behaviour, and
that recorded failure is the entry in the run crate that authorises
production code. A defect receives a bounded number of repair
attempts; when those are exhausted it returns to root-cause analysis
and is not closed by widening a tolerance or substituting a different
dataset, model, threshold, unit or biological definition [1].

### 3.5 R3 approvals

The human scientific lead approves the gates marked R3 in each gate's
description below. A domain expert supplies the discipline-specific
approval — an antibody engineer for construct and developability
decisions, an immunologist for presentation and immune-risk studies,
a structural biologist for structure and assay interpretation, and a
research-software or platform owner for runtime and release. Every
approval record names the considered artefacts, the decision, its
scope and its date, and binds an exact digest rather than a mutable
name [1].

### 3.6 Shared lifecycle and rollback

All gates share one lifecycle rule. Stop the affected lane when an
identity, permission, schema, digest, control, runtime qualification,
material identity, or analysis prerequisite is absent, ambiguous, or
failed. Preserve the failed record as historical evidence, publish no
admitted downstream target, and resume only from the earliest changed
identity after the defect is corrected. A repair creates a new run
identifier or superseding record; it never edits a prior admitted
record or changes an endpoint, dataset, model, threshold, unit,
biological definition, tolerance, or claim class after outcomes are
known [1].

## 4. G0 — governance and identities

**Entry.** The campaign question, accepted context, task contract and
edition specification are present. The selected hardware is either
Option A (2×A100) or Option B (4×A100) from the Compute chapter; any
other arrangement requires a recorded human approval before
qualification begins [1].

**Work.** Define versioned schemas for the campaign specification,
antigen record, design schema, model bundle, sampling profile,
candidate record, capability manifest and run crate. Bind immutable
identities for source and licence records, reference assets, data
transformations, container definitions, dependency locks, model
weights, configuration, seed policy and output location. Define typed
failure outcomes for absent inputs, invalid schemas, exhausted compute
ceilings, non-finite values, interrupted runs and failed controls.

The persistent-state size of the planned model is fixed here as a
project definition, not a fit: the nominal 160 M-parameter model
carries an AdamW ledger of 16 bytes per parameter, which is 2.56 GB (fp32
master weights, fp32 gradient, two fp32 moments), which excludes activations,
communication buckets, compiler workspaces and allocator reserve and
is therefore neither a memory fit nor a ceiling [1].

**Evidence and controls.** Save schema versions and fixtures for valid
records, malformed records, missing required fields and incompatible
identity pairs. Test serialization, deserialization, manifest-digest
validation, refusal of a mutable execution identity, and preservation
of a failure state through every downstream record. The negative
controls are the fixtures that must be rejected.

**Exit gate.** A campaign specification validates with no network
access; every identity-bearing field has a digest or an explicit
`unavailable` state; a deliberately incompatible schema or digest is
rejected.

**Stop condition.** G0 cannot pass unless the campaign names an
antigen, molecular format, intended endpoint and experimental
decision.

**R3 delta.** The human scientific lead approves the campaign
boundary, intended use, and decision that the eventual experiment is
meant to inform.

## 5. G1 — runtime and hardware qualification

**Entry.** The foundation artefacts are admitted, and the site can
build or pull the pinned runtime profiles: the workflow controller,
the training profile and the CPU physics profile. The relevant
resolved pins are PyTorch 2.9.1+cu126 (frozen — newer builds exist, but
advancing it changes the Triton/CUDA/NCCL closure), CUDA userspace
12.6.3, driver floor 560.35.05, Python 3.12.14, and OpenMM 8.5.2 for
CPU physics [1].

**Work.** Build each SIF image from its pinned definition and lock,
record the builder identity and the resulting SIF digest, then run
image tests in a clean environment. Inventory the host operating
system, accelerator names and identifiers, installed driver,
accelerator memory and interconnect topology. Run a single-accelerator
eager IEEE FP32 execution before any distributed execution, as the
numerical reference. Qualify the chosen distributed profile, precision
settings, activation-checkpoint boundaries, checkpoint save and resume
behaviour, data loading, telemetry and error handling on the actual
site.

Two settings that materially change the memory ledger are pinned here
rather than left implicit: `gradient_as_bucket_view=True` lets steady-
state buckets alias FP32 gradient storage after the first iteration,
while `False` may add up to 4 bytes/parameter; `mixed_precision=None`
and no communication hook keep the baseline reduction in FP32 [1].
One 160 M-parameter gradient payload is therefore 640 MB before the
ring-transfer factor. The observed NVLink/NVSwitch/PCIe topology and
achieved collective time must be recorded with `nvidia-smi topo -m`
and bound to the selected qualification record [2, 3].

**Evidence and controls.** Preserve build logs, image-test output,
hardware inventory, topology report, smoke-test records, the peak-
memory allocator trace, the numerical-reference comparison, the
distributed collective test and a fault-injected checkpoint recovery.
Compare each enabled lower-precision or compiled path against the
recorded FP32 reference with a declared, scientifically justified
tolerance. Exercise a corrupted checkpoint and a missing-rank record
as negative controls.

**Exit gate.** Each active runtime has a built SIF digest, a
successful image test and a matching host-qualification record. The
selected training profile reproduces the registered reference
behaviour after checkpoint resume, and the memory trace covers forward
pass, backward pass, optimizer update, communication buffers, compiler
workspaces and allocator reserve — the full optimizer step, not merely
the 2.56 GB persistent state.

**Stop condition.** G1 blocks training and sampling if an image
digest, driver/runtime pairing, host inventory, numerical comparison,
collective test, allocator trace or resume test is absent or fails.
The prior qualified image and host profile stay addressable.

**R3 delta.** The platform owner approves the selected Option A or
Option B qualification record. Any topology, driver, container,
precision-policy or distributed-strategy change requires a new
qualification record before campaign data are processed [1].

## 6. G2 — data and reference admission

**Entry.** A qualified workflow controller and runtime profile are
available. Each candidate source has an acquisition route, a licence
or consent decision and a declared use [1].

**Work.** Acquire only approved sources. Preserve raw-object
identity, retrieval record, licence terms, checksum, transformation
command and output checksum. Build a reference registry for
immunoglobulin numbering, germline assignment, HLA alleles, and
structural and sequence assets, each named by a literal release
identifier rather than a bare month.

Construct train, validation and evaluation splits by the relevant
biological unit — antibody, antigen, epitope, donor, target family —
so that related sequences, structures, donors or campaigns cannot
leak across the split. Add antigen-glycan and molecular-format fields
to the data schema rather than carrying either as prose metadata.

**Interface-corpus requirement.** Before flow pretraining, the run
must admit two separate manifest rows: one for a synthetic-dimer
corpus and one for a generally filtered structural-multimer corpus,
each with acquisition-versus-rebuild provenance, source-object
identities, clustering and filter parameters, split lineage,
checksums, and any recorded departure from the source construction.
If either row is absent, the run card records an explicit source-
departure ablation; it may never silently treat the antibody-complex
sets as an equivalent interface corpus [4].

The closest published precedent trains on 3,556,223 synthetic-dimer
clusters plus 45,856 filtered structural multimers, and its ablation
of the synthetic set reports degradations of 4.1×, 8.6× and 24× in
unique computational successes across three sequence-design routes.
These are computational benchmark results from that source, not
experimental measurements, and they do not establish an outcome here;
they establish that the absence of the corpus is a declared departure
with a measured cost in the precedent [4].

**Evidence and controls.** Produce source receipts, a transformation
directed acyclic graph, split manifests, a deduplication report,
schema-validation output, and fixtures for duplicate, malformed,
licence-blocked and wrong-reference inputs. Test that a known related
unit is not admitted to both sides of a split, and that every packed
shard reconstructs its raw-source lineage.

**Exit gate.** Every admitted shard traces through its transformations
to a licensed source and to exact reference assets; the split and
leakage tests pass; an unavailable source, reference release or
licence decision is represented in the capability manifest and has no
downstream consumer. Flow pretraining additionally requires the two
interface-corpus rows above, or an approved, matched source-departure
ablation record.

**Stop condition.** G2 blocks a data lane when source identity,
permission, checksum, transformation lineage or split isolation is
missing. Its outputs are quarantined until rebuilt from the last
admitted raw object.

**R3 delta.** The human scientific lead approves sensitive-data or
consent decisions. The domain expert approves the biological population
definition and evaluation-control relevance before model training
begins [1].

## 7. G3 — state, construct and antigen contracts

**Entry.** Data and reference admission is complete for the intended
molecular format and antigen context [1].

**Work.** Implement the state schema and decoder interfaces from
Engine. Implement the antigen record with sequence, structure
revision, biological assembly, chain map, residue map, modifications,
glycan scenarios and unresolved states. Implement distinct contracts
for a VHH — a single camelid heavy-chain variable domain — and a
paired Fv — a heavy-chain variable domain paired with a light-chain
variable domain.

Store the unnumbered canonical sequence and its IMGT mapping,
including the insertion order at the apex of a long CDR3 and the
deletion or gap order of a short one, both as tables over the
supported lengths rather than by extrapolation. Apply format,
disulfide, glycan-sequon and final-construct checks to the assembled
molecule, not to an isolated token sequence; the sequon screen is the
motif N-X-S/T with X ≠ Pro, scanned as `N[^P][ST]` over the final
construct, retaining Pro-after-Ser/Thr as an occupancy-suppressor
annotation [5, 6].

For a pose-carrying `CONTEXT_ANCHORED` schema, register the non-
degenerate global-translation distribution and its covariance; a
schema without that component is a matched source-departure ablation,
not the pose-carrying activation profile.

**Evidence and controls.** Save round-trip fixtures for VHH and
paired-Fv records; records with short and long loop numbering; missing
partner chains; present, absent and junction-spanning sequons; antigen
assemblies with ambiguous chain identity; and antigen states with or
without a declared glycan scenario. Test mask relations, coordinate-
frame rules, residue mapping, final-construct assembly and the
rejection of a construct that violates a hard contract.

**Exit gate.** A complete antigen and construct record can be
assembled, numbered, decoded and validated without silently filling
an unresolved biological state. Each biological screen names its
exact reference asset and method. A blocked screen remains
`unavailable` rather than being replaced by an unrelated predictor.

**Stop condition.** G3 blocks a campaign when antigen assembly,
residue map, molecular format, partner chain, reference release or a
required construct rule is indeterminate. A new antigen state, format
or biological rule creates a new campaign lineage.

**R3 delta.** The antibody engineer approves the construct
specification; the structural biologist approves antigen assembly and
structural assumptions; the scientific lead approves the generator
condition [1].

## 8. G4 — decoder and generative field

**Entry.** The state, antigen and construct contracts have passed
their gate, and the training runtime and data manifests are qualified.

**Work.** Train the partially latent decoder and the joint continuous
field using independent draws of coordinate time $t_x$ and latent time
$t_z$. The block-time training laws are
$p_{t_x} = 0.02\cdot\mathrm{Unif}(0,1) + 0.98\cdot\mathrm{Beta}(1.9, 1)$
and
$p_{t_z} = 0.02\cdot\mathrm{Unif}(0,1) + 0.98\cdot\mathrm{Beta}(1, 1.5)$,
and the schedule choice is placed at inference, in the sampling
profile, not at training [7].

Implement deterministic integration with its declared open-endpoint
policy. Keep the hard decoder — which emits the molecule to be checked
— distinct from the soft decoder used for differentiable quantities.
The master-clock schedule family is registered but not committed at
training: the geometry-leading pair
$t_x(u) = (1 - 10^{-2u})/(1 - 10^{-2})$ with $t_z(u) = u^2$ and the
equal-clock control $t_x = t_z = u$ are inference-time schedules over
one master clock [7].

**Schedule discipline.** The source schedule and equal-clock schedule
are evaluation arms run on the same frozen checkpoint, matched for
solver and compute. Independent square training gives both paths
positive support; a schedule comparison is still an inference
comparison, not evidence about a different training law. Test the
score-from-velocity identity $s = (t\cdot v - q)/(1 - t)$ only within
its stated approximation and fitted-head domain [8, 9].

**Triangular capacity note.** The triangular pair-update layers are a
preferred, inactive capacity ablation. In the source model they cost
9 M parameters (167 M with triangular versus 158 M without, a 5.7 %
increase) and buy 6.6 points of all-atom co-designability
(75.0 − 68.4), a computational benchmark, not an experiment [7]. The
arm is admitted only after the full optimizer-step allocator trace on
the selected hardware, and it is treated as `inactive` until then.

**Evidence and controls.** Record loss traces, checkpoint manifests,
input-cursor state, per-rank logs, resume records, numerical-invariant
tests, decoder round trips, and a frozen-checkpoint schedule ablation
under matched initial states, seeds, solver tolerances and declared
function-evaluation budgets.

**Exit gate.** A frozen model bundle has complete data and runtime
lineage, resumes from an interruption under its registered parity
rule, and passes the decoder, field, coordinate-frame and endpoint
tests. A schedule comparison reports computational outcomes and makes
no experimental performance claim.

**Stop condition.** G4 blocks on non-finite loss, gradients,
coordinates, decoded probabilities or solver values; changed data
lineage; or failed resume parity. The last admitted checkpoint remains
historical only, and checkpoints from different schema or data
lineages are never combined.

**R3 delta.** The model owner and independent scientific-method
assessor approve the frozen bundle, data lineage, schedule arms and
capability state. The receipt binds the exact model-bundle digest and
authorises no changed checkpoint or sampling profile [1].

## 9. G5 — sampling, judging and selection

**Entry.** A frozen, qualified model bundle, an admitted antigen and
construct record, and a campaign specification with a declared
selection rule are available [1].

**Work.** Generate an unguided baseline first, then run any registered
active search arm under its own sampling profile and compute ceiling.
Record random-number state, solver path, decoder evaluations,
accelerator use, typed failures, and every retained or rejected
candidate needed to audit selection. Decode each candidate once into
its final molecular form. Run only the geometry, sequence, liability,
glycan and MHC-II presentation analyses whose individual judge
capability is `active`; each emitted JudgeRecord is labelled a
prediction. An inactive judge emits its typed `unavailable` state and
has no selection score. A negative control is an input or condition
expected not to produce the target effect; use appropriate decoys and
blinded or held-out comparators where the method allows them.

The per-target inference cost is planned from the source envelope:
2.5–15 GPU-h for an easy target, 5–30 GPU-h for a hard target, and
> 100 GPU-h for the hardest, so a 20-target campaign at ~20 GPU-h per
target is ≈ 400 GPU-h — about 8.3 days on Option A or 4.2 days on
Option B, comparable to a single training run and recurring every
campaign [4].

**Evidence and controls.** Save candidate ancestry, final sequences
and structures, all judge inputs and outputs, control dispositions,
calibration records, and the precommitted selection record. Test
budget exhaustion, a non-finite judge output, a failing hard construct
rule, a missing external asset and an empty feasible portfolio.
Verify that a selected candidate can be reconstructed from the
recorded model bundle and sampling profile.

**Exit gate.** Selection is reproducible from immutable inputs and
includes the declared unguided comparator, the controls and the
rejected comparators needed to audit the rule. Computational judges
remain labelled as predictions; missing biological measurements remain
missing.

**Stop condition.** G5 blocks the affected arm when a compute ceiling,
hard contract, calibration or judge identity fails. Failed candidates
may remain in the run crate but cannot enter selection.

**R3 delta.** The scientific lead and relevant domain expert approve
the selection rule, comparator set, controls and nomination boundary
against the exact candidate-bundle digest. Their receipt authorises
experimental nomination, not a biological conclusion [1].

## 10. G6 — experimental validation and campaign release

**Entry.** The candidate package has passed every active computational
gate and has a complete provenance record. Experimental work begins
only after a campaign-specific protocol, a materials plan and an
approval record exist [1].

**Work.** Design experiments that answer the campaign question with
positive, negative, baseline and technical controls; inclusion and
exclusion rules; independent biological units; blinding or
randomisation where feasible; assay acceptance criteria; and a
prespecified method for analysing failures and missing values. Confirm
construct identity and quality before drawing any claim about binding
or developability. Record the physical material, construct sequence,
assay protocol, instrument, reagents, operators, raw observations,
calibration and analysis code in the experimental evidence package.

**Evidence and controls.** Keep raw assay outputs, sample identities,
construct checksums, instrument records, control results, deviations,
excluded observations with their reasons, and analysis outputs.
Compare computational nominations with the prespecified experimental
endpoint without relabelling model output as an observation.

**Exit gate.** The experimental package supports only the claim class
justified by its controls, independent units and measurements. A
candidate without the required measurement is described as a
computational nomination even when its model scores are favourable.

**Stop condition.** G6 stops interpretation when a control fails,
material identity is lost, assay validity is not established, or the
protocol departs from its prespecified form without an approved
amendment. Raw data and deviations remain reportable evidence.

**R3 delta.** The scientific lead and relevant domain expert approve
the experimental protocol before execution and the scope of any
biological conclusion after the complete evidence package is available.

## 11. G7 — clean replay and archival release

**Entry.** A release candidate contains admitted artefacts from every
applicable stage, including the final capability manifest and the
experimental evidence package where an experimental claim is made [1].

**Work.** Reconstruct the campaign in a clean workspace using only
pinned source receipts, reference and data manifests, container
definitions, dependency locks, model and configuration digests,
commands and seeds. Build or obtain images by digest, verify their
identity, execute the workflow from declared inputs, compare outputs
under the registered deterministic or tolerance-aware rule, and
regenerate the candidate and report manifests. Archive the workflow
DAG, all run crates, logs, failure records, control results and
output digests with the release.

**Evidence and controls.** Preserve the replay command, clean-
environment inventory, image and input digests, workflow report,
regenerated output digests, comparison report and the justified
numeric tolerances. Include negative replay cases for a changed input
digest, a missing model-weight receipt and a corrupted checkpoint or
manifest.

**Exit gate.** An independent operator reproduces the recorded
computational decision from the released identities without mutable
external names or private user directories. Any experimental
statement links to its separate physical evidence package. The
release report names inactive features, failures and limitations as
well as active results.

**Stop condition.** G7 blocks release if replay fails, a digest
cannot be retrieved, an image cannot be rebuilt or pass its identity
check, a required control is absent, or the final capability manifest
contradicts the report. The prior release remains unchanged.

**R3 delta.** The scientific lead, relevant domain expert and
independent software or provenance assessor approve the release
package and its evidence boundary [1].

## References

1. Development plan (10.5 ch28) §§28.1–28.9.
   `Omniverso-production-10.5-latex.pdf` pp. 344–355.
2. NCCL User Guide.
   [Local snapshot](../../literature/official-docs/nvidia-nccl-overview.html);
   [source](https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/overview.html).
3. Nsight Systems User Guide.
   [Local snapshot](../../literature/official-docs/nvidia-nsight-systems.html);
   [source](https://docs.nvidia.com/nsight-systems/UserGuide/index.html).
4. Bose et al., Scaling Atomistic Protein Binder Design with
   Generative Pretraining and Test-Time Compute, arXiv:2603.27950.
   `literature/proteina-complexa_2603.27950.md`.
5. van de Bovenkamp et al., Fab N-glycosylation liability anchor.
   `literature/van-de-bovenkamp-fab-n-glycosylation.md`.
6. Sydow et al., Asn-Asp forced-degradation liability anchor.
   `literature/full-text/sydow-asn-asp-degradation-sites.md`.
7. Geffner et al., La-Proteina: Atomistic Protein Generation via
   Partially Latent Flow Matching, arXiv:2507.09466, ICLR 2026.
   `literature/full-text/la-proteina_2507.09466.md`.
8. Albergo et al., Stochastic Interpolants: A Unifying Framework for
   Flows and Diffusions, arXiv:2303.08797.
   `literature/full-text/stochastic-interpolants_2303.08797.md`.
9. Holderrieth et al., Generator Matching: Generative modelling with
   arbitrary Markov processes, arXiv:2410.20587.
   `literature/full-text/generator-matching_2410.20587.md`.
