# Delivery contract

Omniverso runs on two operational domains — Cluster A and Cluster B —
with distinct network rules and durable outputs [1]. Every transfer is
manifest-bound. Every rule in this document is enforced automatically
by the workflow controller before a stage begins.

## 1. Operational domains

| Domain | Role | Network rule | Durable outputs |
|---|---|---|---|
| Cluster A | acquisition, licence review, curation, shard construction, image build and signing | external access only through the approved acquisition workflow | source manifests, data locks, model-ready shards, signed SIF, public verification key |
| Cluster B | platform qualification, training, inference, simulation, evaluation and reporting | no public network access | checkpoints, traces, scientific evidence, run cards, capability manifest |

Every transfer between clusters is manifest-bound. Cluster B verifies
the image signature, the SIF SHA-256, every input SHA-256, and the
stack-lock digest before execution. Returned artefacts carry the
originating platform, data, model, registry, and run-card digests [1].

The design uses file transfer between clusters and requires no cross-
cluster service. A file adapter connects the legacy predictor to the
main runtime; the Cluster-B command template combines `--nv`,
containment flags, and an explicit bind allow-list.

## 2. Implementation rules

The following eight rules are the fixed content of the delivery contract
[1]. Every stage in [[Workflow/02 Phases G0-G7]] operates under them;
no phase exempts itself.

1. `state_schema` is the only state-packing owner. It transports
   $e_{\mathrm{res}}$ rows and emits $d_{\mathrm{design}}=11n_e-3$ for
   `UNANCHORED_MONOMER` or $11n_e$ for `CONTEXT_ANCHORED`.
2. The hard decoder implements the clamped-sequence and Atom37
   factorisation in [[Engine/00 Mathematical Foundations]] §5. The
   metric uses the deterministic soft-token feature map in §10.
3. One master clock $u$ drives $t_x(u)$ and $t_z(u)$. Sampling applies
   $f_\theta=(t_x'v_x,t_z'v_z)$ once per field evaluation.
4. Deterministic guidance defines a controlled pushforward. Sequential
   Monte Carlo, a particle method that reweights a population of
   trajectories — is available only through a registered stochastic
   kernel pair satisfying $\mathsf K_j\ll\mathsf R_j$.
5. Every scientific decision uses the fixed-horizon evidence tuple
   $(P, U, n, T, I, \alpha, \tau, M_{\mathrm{mult}})$ and the signed
   53-row registry in
   [[Biological analysis/01 Claim-to-source crosswalk]] [2].
6. Eager IEEE FP32 is the numerical reference. Mixed precision,
   distributed execution, compiler profiles, custom kernels, CUDA
   Graphs, and TensorRT are admitted through measured comparison
   profiles.
7. A checkpoint is readable only after its committed-generation
   transaction completes.
8. The documentation records planned thresholds and contracts. Runtime
   results enter signed evidence artefacts.

## 3. Package boundary and command surface

The `omniverso/` package boundary is fixed under
[[Guidelines/04 The developer#1. Package boundary]]. The command
surface is stable and matches the 10.1 development plan [1]:

```text
omniverso acquire | curate | msa | pack-shards | build-image | verify-image
omniverso qualify-platform | train | resume | test | assemble | sample
omniverso judge | select | benchmark | report
```

Snakemake owns execution order and resource requests. DVC records
declared file dependencies and outputs. `omniverso.workflow.controller`
validates both before a job starts.

## References

1. Omniverso development plan §§1–2 delivery contract and package
   boundary. the predecessor development plan.
2. Model validation and critique (10.5 ch23), §22 fixed-horizon evidence
   registry. `Omniverso-production-10.5-latex.pdf` pp. 275–293.
