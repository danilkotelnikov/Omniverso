# Campaign execution and monitoring

A campaign is a **headless, containerised Cluster-B job**. `sample` generates molecular proposals, `judge` performs independent pose evaluation, `select` constructs the fixed-size portfolio, `benchmark` runs the acceptance ladder, and `report` writes the static scientific record ([[Hardware/00 Compute Topology and Job Distribution]]). Textual and FastAPI expose optional live views. Replay binds the configuration, run-card contract, qualified image and platform, checkpoints, data profiles, approvals, licence records, and every other input by digest.

## 1. The headless campaign

```bash
# The epitope mask is optional; omit that option to design against the whole surface.
# --output-count accepts a positive integer and fixes the portfolio size.
antigen_id="replace-with-antigen-id"
apptainer run --nv image.sif sample \
  --antigen "config/antigens/${antigen_id}.fasta" \
  --epitope-mask epitope.json \
  --msa "artifacts/msa/${antigen_id}/" \
  --weights artifacts/weights/ \
  --out "artifacts/design/${antigen_id}/proposals/"
apptainer run --nv image.sif judge \
  --in "artifacts/design/${antigen_id}/proposals/" \
  --out "artifacts/design/${antigen_id}/judged/"
apptainer run --nv image.sif select \
  --in "artifacts/design/${antigen_id}/judged/" \
  --output-count 64 \
  --out "artifacts/design/${antigen_id}/portfolio/"
apptainer run --nv image.sif benchmark \
  --in "artifacts/design/${antigen_id}/portfolio/" \
  --out "artifacts/eval/${antigen_id}/benchmark/"
apptainer run --nv image.sif report \
  --in "artifacts/eval/${antigen_id}/benchmark/" \
  --out "artifacts/reports/${antigen_id}/"
```

`output-count` accepts a positive integer. The configuration commits the portfolio size before candidate scores are inspected. The completed portfolio report may report the removal contribution and marginal coverage curve

$$
\Delta_k \;=\; F_{\mathrm{cov}}(\mathcal B_k)-F_{\mathrm{cov}}(\mathcal B_{k-1}),
\qquad
F_{\mathrm{cov}}(\mathcal B)=\sum_{j=1}^{n_T} w_j\log\!\left(1+\sum_{X\in\mathcal B}p_j(X)\right).
$$

Here $p_j(X)$ is the registered binding-utility input for candidate $X$ and target $j$. The curve is evaluated over the fixed set $\mathcal B$. These descriptive values leave the committed size and release decisions unchanged. The solver returns exactly that many candidates or `INFEASIBLE_PORTFOLIO` with the violated format and risk constraints. Sequential evidence is a separate research interface and has no campaign-sizing consumer.

The `sample` stage runs the flow with admitted in-flow steering and Interface-JEPA consumers. `judge` triages and evaluates proposals through [[Technical stack/01 Co-Folding and Physics Stack]]. `select` emits the exact-size portfolio or `INFEASIBLE_PORTFOLIO`. Every stage writes a run-card ([[Architecture/00 Automation Controller#3. The run-card.json contract]]).

## 2. The report artefact and the live surfaces

**The primary artefact is a static, self-contained HTML report** written by `report` into `reports/<ag>/report.html`, with canonical data alongside as `report.json` and both hashes in the directory manifest. The file embeds styles and figures and opens without a server. Canonical JSON and asset hashes define the scientific content. A compatibility test covers the locked reference renderer; browser, font, and rendering-engine differences may change rasterised pixels. Campaign completion requires a verified manifest and passing content checks.

The live surfaces are optional. The console (Textual 8.2.7) and the report viewer (FastAPI 0.136.3 / Uvicorn 0.38.0) run **inside the image on Cluster B** and bind to `127.0.0.1:8717`; startup rejects a non-loopback address. The site qualification records the container network mode, demonstrates that the listener belongs to the allocated compute node, and tests the approved access path. The initial site profile forwards a two-hop SSH tunnel through the login node:

```bash
squeue -u "$USER" -o '%i %N' -h          # obtain the allocated node, e.g. gpu003
login_host="login.example.org"             # replace with the registered login host
compute_node="gpu003"                      # replace with the allocated node
ssh -J "$login_host" -L 8717:127.0.0.1:8717 "$compute_node"
# then browse http://127.0.0.1:8717 on the workstation
```

The SSH profile activates only when the site permits access to the allocated node. Other sites expose the Slurm log, the completed `report.html`, and an in-allocation console through `srun --jobid <id> --pty apptainer run image.sif console`. Both profiles bind the viewer to loopback; the network fixture rejects every non-loopback listener.

### 2.1 Accelerator telemetry and profiling

The canonical report records accelerator measurements for every GPU stage. Raw observations remain per-rank; the report derives a rank-zero summary without discarding outliers.

| Layer | Recorded fields |
|---|---|
| work rate | samples, residues, tokens, candidates, or MD steps per second |
| latency | step/request p50, p95, p99; cold start and warm steady state |
| phase time | data wait, H2D, forward, backward, collective, optimizer, checkpoint, cofolder, post-processing |
| memory | CUDA allocated, reserved, and peak bytes; device total use; pinned host memory; host RSS |
| communication | collective type, bytes, duration, overlap, timeout, rank skew |
| device | utilization, clocks, power, temperature, throttle reasons, ECC, Xid, PCIe and NVLink counters available at the site |
| compiler | graph breaks, recompilations, guards, compile time, cache hit or miss |
| storage | checkpoint and output bytes, write bandwidth, staging and commit duration |

Continuous collection uses low-overhead counters. PyTorch Profiler samples a bounded set of steady steps. NVTX ranges label input, H2D, forward, backward, collectives, optimizer, checkpoint, cofolder, and output regions. Nsight Systems captures focused timelines; Nsight Compute examines representative kernels selected from those timelines. Full-run kernel profiling is excluded because measurement overhead changes the workload.

`Q-PLATFORM` defines the minimum telemetry required for an admissible GPU run ([[Hardware/01 NVIDIA Training and Inference Qualification#13. Platform admission gate]]). A missing optional hardware counter is reported with its site reason. Missing phase timings, memory high-water marks, per-rank logs, or platform digest invalidate the GPU run-card.

## 3. Campaign configuration

The campaign config is a Pydantic 2.12.5 model and is validated before compute is requested. `extra="forbid"` turns an unknown or misspelled key into a configuration error. The immutable model binds every field that can change the generated distribution, fixed-horizon evidence, external judge, or export decision.

```python
class MaturationSchedule(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    rounds:                 PositiveInt
    edit_budget_by_round:   list[PositiveInt]
    budget_mode_by_round:   list[Literal["expected_budget", "exact_budget"]]
    guidance_profile_sha256_by_round: list[str]
    judge_budget_by_round:  list[PositiveInt]
    proposal_kernel_by_round: list[Literal["K_structure", "K_sequence"]]
    reentry_calibration_sha256: str

    @model_validator(mode="after")
    def _schedule_is_total(self) -> "MaturationSchedule":
        per_round = (
            self.edit_budget_by_round,
            self.budget_mode_by_round,
            self.guidance_profile_sha256_by_round,
            self.judge_budget_by_round,
            self.proposal_kernel_by_round,
        )
        if any(len(values) != self.rounds for values in per_round):
            raise ValueError("every maturation schedule array must contain one value per round")
        if any(not 1 <= k <= 10 for k in self.edit_budget_by_round):
            raise ValueError("every release-bearing edit budget must be in F-M4's qualified range 1..10")
        return self


class ThresholdSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    value:               float
    comparison:          Literal["ge", "le", "gt", "lt"]
    failure_direction:   Literal["lower", "upper"]


class EvidenceContract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    consumer_id:         str
    P:                   str
    U:                   str
    n:                   PositiveInt
    T:                   str
    I:                   str
    alpha:               float
    tau:                 ThresholdSpec
    M_mult:              str

    @field_validator("alpha")
    @classmethod
    def _alpha_is_probability(cls, v: float) -> float:
        if not 0.0 < v < 1.0:
            raise ValueError("evidence alpha must lie strictly in (0,1)")
        return v


class SamplerProfile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    mode: Literal["controlled_ode_pushforward", "registered_stochastic_smc"]
    controlled_drift_profile_sha256: str | None = None
    stochastic_kernel_profile_sha256: str | None = None
    particles: PositiveInt | None = None

    @model_validator(mode="after")
    def _sampler_fields_match_mode(self) -> "SamplerProfile":
        if self.mode == "controlled_ode_pushforward":
            if self.controlled_drift_profile_sha256 is None:
                raise ValueError("ODE pushforward requires a registered field or controlled-drift profile")
            if self.stochastic_kernel_profile_sha256 is not None or self.particles is not None:
                raise ValueError("ODE pushforward cannot carry stochastic SMC fields")
        elif self.stochastic_kernel_profile_sha256 is None or self.particles is None:
            raise ValueError("SMC requires a registered stochastic-kernel profile and particle count")
        return self


class CampaignConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    antigen:              FilePath
    epitope_mask:         list[int] | FilePath | None = None
    panel_size:           PositiveInt                 # operator-supplied; no auto/default size
    campaign_mode:        Literal["export", "exploratory"] = "export"
    export_profile_id:    str                          # signed release-disposition profile
    export_profile_digest: str                         # sha256:<64 lowercase hex>
    judge_profile_id:     str                          # one pre-outcome-qualified fixed-S profile
    seeds:                list[int]                    # required; length must equal profile S
    triage_ratio:         float = 1.0
    reference_measure_id: str
    reference_measure_sha256: str
    artefact_budget_gb:   PositiveInt = 400
    state_schema_sha256:  str
    sampler_profile:      SamplerProfile
    evidence_contracts:   list[EvidenceContract]

    tau_G:                PositiveFloat = 1e-3     # preconditioner ridge
    free_cysteine_mode:   Literal["FREE_CYS_PROHIBITED", "CONJUGATION_HANDLE"]
    conjugation_profile_sha256: str | None = None

    weights_dir:          DirectoryPath
    msa_dir:              DirectoryPath
    out_dir:              Path

    @field_validator("seeds")
    @classmethod
    def _seeds_distinct(cls, v: list[int]) -> list[int]:
        if len(set(v)) != len(v):
            raise ValueError("judge seeds must be distinct; a repeated seed replays the "
                             "same pseudorandom stream and inflates the replicate count")
        if not v:
            raise ValueError("at least one judge seed is required")
        return v

    @field_validator("export_profile_digest")
    @classmethod
    def _profile_digest_shape(cls, v: str) -> str:
        if re.fullmatch(r"sha256:[0-9a-f]{64}", v) is None:
            raise ValueError("export_profile_digest must be sha256:<64 lowercase hex>")
        return v

    @field_validator("triage_ratio")
    @classmethod
    def _triage_range(cls, v: float) -> float:
        if not 0.0 < v <= 1.0:
            raise ValueError("triage_ratio must lie in (0, 1]")
        return v

    @field_validator("evidence_contracts")
    @classmethod
    def _evidence_consumers_unique(cls, v: list[EvidenceContract]) -> list[EvidenceContract]:
        ids = [item.consumer_id for item in v]
        if len(ids) != len(set(ids)):
            raise ValueError("evidence consumer_id values must be unique")
        if not ids:
            raise ValueError("at least one fixed-horizon evidence contract is required")
        return v
```

`triage_ratio=1.0` is the default identity map. A smaller value requires F-J2 and F-J6 records for the current checkpoint. The signed judge profile fixes $S_{\mathrm{profile}}$ and the config supplies exactly that many distinct seeds. The $S=15$ roster remains the F-C4 comparison.

`panel_size`, the export-profile id and digest, judge profile, seed roster, reference-measure id and digest, state-schema digest, sampler profile, and evidence contracts carry no inferred scientific defaults. The reference measure $\nu$ is committed before the campaign and supplies the population object read by the cross-reactivity coverage-gap instrument. The run-card binds the complete config and every referenced artefact digest. Replay begins only after those objects verify.

The state-schema loader checks $d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}}$, packs coordinate and latent rows selected by $e_{\mathrm{res}}$, and verifies the coordinate profile. `UNANCHORED_MONOMER` requires the deterministic CoM-free basis and $d_{\mathrm{design}}=11n_e-3$. `CONTEXT_ANCHORED` requires its registered antigen or framework frame and $d_{\mathrm{design}}=11n_e$. The sampler registry verifies one master clock, both schedules, the chain-rule field, and the selected ODE or stochastic-kernel contract before `sample` starts.

### 3.1 Operator-set scientific controls

Four scientific controls are written verbatim into the campaign block. Each is chosen before generation and remains immutable throughout the run.

| Field | Quantity | Consequence of changing it |
|---|---|---|
| `glycan_profile` | scenario-set and scenario-profile digests, represented regime, optional evidence-bound weights, epitope weights, required residues, floors, unresolved policy | fixes accessibility estimates, support, and decision states |
| `maturation_schedule` | fixed round count; per-round budget, budget mode, guidance profile, judge budget, and proposal kernel; re-entry calibration digest | maps each requested budget to one $u^\ast$ on the master-clock curve and fixes every release-bearing round |
| `tau_G` | preconditioner ridge $\tau_G$ | changes the conditioning of every $G_\phi$ solve and hence the guidance direction |
| `free_cysteine_mode` | `FREE_CYS_PROHIBITED` or `CONJUGATION_HANDLE`, with a conjugation-profile digest for the latter | fixes the cysteine-ledger admission profile and required assembled-product assays |

`glycan_profile`, `maturation_schedule`, and `free_cysteine_mode` carry no defaults. The selected $\tau_G$ is always recorded. F-M4 qualifies the registered edit-budget range and re-entry calibration; an unavailable iso-budget contour returns `budget_unavailable`. The sampler profile is a separate implementation object. Production uses `controlled_ode_pushforward` unless the run explicitly selects registered stochastic base and proposal kernels satisfying $\mathsf K_j(q,\cdot)\ll\mathsf R_j(q,\cdot)$ and a passing weight, resampling, and particle-count qualification.

### 3.2 Fixed-horizon evidence contracts

Every release-bearing consumer supplies the canonical tuple

$$
\mathcal E_k=(\mathcal P_k,\mathcal U_k,n_k,T_k,I_k,\alpha_k,\tau_k,\mathcal M_{\mathrm{mult},k})
$$

for one population and sampling rule, independent unit, terminal count, statistic, uncertainty procedure, error probability, threshold with failure direction, and multiplicity rule. Evaluation fires once when $n_k$ independent units are available. A numerical or resource abort returns `not_evaluated` and preserves the abort reason. Diagnostic sidecars carry separate digests and admit no gate consumer.

### 3.3 Per-lineage and per-round evidence records

The maturation loop reads one budget, budget mode, guidance profile, judge budget, and proposal kernel per round. The signed re-entry calibration maps the requested budget to $u^{\ast(r)}$ on its qualified grid. Each lineage records that $u^{\ast(r)}$, the derived pair $(t_x(u^{\ast(r)}),t_z(u^{\ast(r)}))$, the calibration digest, proposal-kernel identifier, random seeds, raw endpoint vector, and terminal status in `{fixed_horizon_complete, numerical_abort, budget_abort}`. A missing iso-budget contour returns `budget_unavailable`; an abort maps the relevant evidence arm to `not_evaluated`.

### 3.4 Typed emitted-record fields

The emitted record is assembled from the owner schemas across the engine chapters. A field without its required provenance is a schema error.

| Record block | Required fields |
|---|---|
| substrate | `state_schema`, format profile, hard sequence, Atom37 coordinates, pose proposal, chemical-validity status, optional `flow_divergence_diagnostic` with numerical profile |
| judge | judge profile, antigen state, seed roster, pose clusters, reranker features, selected pose, epitope registration, fixed-horizon F-JUDGE, F-C1, F-BAI records |
| coverage gap | panel-manifest digest, campaign profile, reference measure, pair-oracle versions, sampled losses and weights, candidate and cohort risks, panel coverage, oracle status, shift records, selected-set and epitope-bin records |
| immunoglobulin | numbering and converter versions, scaffold profile, CDR3-prior id, cysteine ledger, pairing and assembled-format fields when applicable, component statuses, final admission status |
| liability and glycan | final-construct checksum, nominated and structure-adjudicated sites, MHC-II tool, windows, HLA panel, glycan scenario and support records, decision states, F-LIAB, F-IMM, F-GLY, F-GLY-REF records |

`flow_divergence_diagnostic` records coordinate profile, all three masks, packed dimension, integration orientation, master-clock schedules, solver tolerances, probe law and seed when Hutchinson estimation is used, standard error, NFE, and convergence status. Set-level evidence remains attached to its evidence tuple and gate arm. Diagnostic dependence, allocation, and sequential-research fields use `scientific_scope="diagnostic_only"`.

## 4. Qualified execution surface and bridge quarantine

Campaign inference runs in the signed Cluster-B image on a platform profile admitted by `Q-PLATFORM`. The console and report viewer are loopback-only views of the same run and read the canonical report data. An additional GPU class, quantized checkpoint, host-offload path, or compiler engine receives its own memory, numerical-equivalence, latency, and gate-decision qualification under [[Hardware/01 NVIDIA Training and Inference Qualification#9. Compiler and kernel profiles]] and §12.

**Agent-orchestration boundary.** Claude Opus fills the lead scientific chair role; a GPT-5.6 Sol Codex session running in a separate process reviews it. Communication passes through static files and the reconciliation harness of [[Technical stack/03 Writing Guard and Tooling#8. Host-side tooling]]; no live cross-agent bridge is admitted for release-bearing work. Any experimental bridge (Claude and Codex debate, MCP-mediated fan-out, cross-session ledger) enters through a read-only `dry_run: true` bridge profile that must pass the harness MCP-policy and security-recovery contracts before it may write. Claude project subagents provide bounded exploration, domain review, implementation support, and continuity, and do not replace the independent Codex primary. Project roles live under `.claude/agents/`. Read-only roles deny `Write` and `Edit`; writing roles use `isolation: worktree`, and no two writers own overlapping files or shared mutable data. Task continuity lives in `.scientific-harness/shared/ledgers/progress.md` and canonical shared records; a replacement controller verifies git, bridge, and external state before repeating actions.

The fixed-horizon evidence construction is authoritative in the engine's mathematical-foundations chapter. Campaign release uses only the fixed-horizon tuples bound in `evidence_contracts`.
