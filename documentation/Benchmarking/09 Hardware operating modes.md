# Hardware operating modes

This section names the hardware profiles the benchmark stage runs under, and states — arm by arm — what each profile can measure, what it must degrade explicitly, and what it must refuse. The rule is stated once and repeated in [[Benchmarking/08 Benchmark harness]]: the stage never estimates a value it did not measure, and never masks a component-gate failure.

Three profiles are declared. A fourth, *cluster A CPU curation*, is used for `msa` and `pack-shards` and does not touch the benchmark harness; see [[Hardware/00 Compute Topology and Job Distribution]] for its role.

## 1. Profile: `cluster_b_multi_gpu_a100`

Four NVIDIA A100-40 GB GPUs on one Cluster-B host. `cluster_b_multi_gpu_a100` is the qualification profile: every arm that the falsifier registry declares runs to completion under it. The `hardware_profile` field of `fgate.json` records the name verbatim.

Under this profile, every one of the 53 falsifiers in [[Benchmarking/03 Falsifier registry]] resolves to a real evaluation. Blocked states (`blocked_missing_assets`, `blocked_no_implementation`, `blocked_source_incomplete`, `blocked_mixed`) fire only under a stated missing dataset asset or a stated unimplemented consumer; a blocked verdict under this profile is a scientific finding, not a hardware limitation.

## 2. Profile: `cluster_b_single_gpu_a100`

One NVIDIA A100-40 GB on one Cluster-B host. The single-GPU profile drops the collective-correctness arm of `Q-PLATFORM` (see [[Hardware/01 NVIDIA Training and Inference Qualification]]) and drops the four-GPU DDP/FSDP parity arm; it drops no scientific falsifier.

Under this profile, an arm whose fixture set was pre-registered with a per-rank fixture larger than one A100 can hold reports as `blocked_missing_assets` for the *hardware sub-slice* that does not fit and reports its evaluated slice as `partial`. A `partial` verdict at the arm level with a `hardware_sub_slice` reason is admissible for the campaign's `feature_conditional` release disposition; it is not admissible for the `required` disposition (see [[Benchmarking/07 Gate record schema]] and the `release_disposition` enum, which admits `required`, `feature_conditional`, `diagnostic`, and `not_applicable`).

## 3. Profile: `cluster_b_cpu_only`

No GPU. The profile is invoked as `apptainer run image.sif benchmark …` (no `--nv`) on a Cluster-B host that satisfies the platform record's CPU floor. The current sandbox is one such host: 76 CPU cores, 503 GiB RAM, no GPU (see [[Hardware/02 Resource Self-Identification and Scenario Profiles]]).

Under this profile, the harness enumerates every arm from the registry and writes one arm-level status per arm from the arm-level enum defined in §5, then derives the row-level status per row (also §5). The enumeration is the point of this section — it is the *degrade explicitly when the profile is absent* rule made concrete. The table below states, per arm class, the arm-level status that fires under this profile and, where the derivation is not trivial, the resulting row-level status and any campaign-report field.

| Arm class | Arm-level status | Derived row-level status and campaign-report field |
|---|---|---|
| deterministic checks that touch no learned model | *not applicable — the arm evaluates* | row `evaluated` |
| calibration diagnostics on cached predictions | *not applicable — the arm evaluates* | row `evaluated` |
| co-folder cross-validation on cached decoder outputs | `blocked_missing_assets` when the cached decoder outputs are absent; otherwise the arm evaluates | row `partial` if some arms of the row evaluate; row `blocked_missing_assets` if every arm of the row shares this blocker |
| Boltz-2 or Chai-1 arms without a mock CPU fallback | `blocked_no_implementation` | row `blocked_no_implementation` if every arm of the row shares this blocker; row `blocked_mixed` if the row's other arms are blocked with a different reason; row `partial` if the row also has at least one evaluated arm |
| oracle-versus-docking specificity arms without both oracles (F-ORAC) | `source_unavailable` on the arm that requires the missing oracle | row-level `partial` if the row's other arm evaluates; campaign-report field `de_novo_cross_validation_unavailable=true` set at the campaign level for the F-ORAC row per [[Benchmarking/03 Falsifier registry#Falsifier registry]] |
| arms whose scientific claim would require GPU-dependent numerical precision (BF16/TF32) | `blocked_source_incomplete` on the affected arm (the CPU-only image does not carry a matching precision class) | row-level `partial` when the row also carries an evaluated arm; row-level `blocked_source_incomplete` when every arm of the row shares this blocker; row-level `blocked_mixed` only when every arm of the row is blocked but the arms disagree on blocker kind. The row status is derived by the semantic validator, not assigned by hand. |

The two right-hand columns above are the direct application of the row-derivation rule from [[Benchmarking/07 Gate record schema]]:

- Row `evaluated` when every arm of the row evaluates.
- Row `partial` when at least one arm evaluates and at least one does not.
- Row `blocked_<kind>` when every arm shares that blocker kind.
- Row `blocked_mixed` when every arm is blocked but the arms disagree on blocker kind.
- The value `de_novo_cross_validation_unavailable` is *never* an arm-level or row-level status: it is a Boolean campaign-report field on the F-ORAC row that the F-ORAC availability contract sets when the two required oracles are not both available. The field accompanies the row status; it does not replace it.

A CPU-only benchmark that has produced a valid F-gate result for the deterministic-check class *and* correctly recorded the arm-level statuses and derived row-level statuses for the other classes is still a valid benchmark. Its `release_disposition` value cannot be `required` for any arm that scored blocked, but the campaign can still be admitted for `feature_conditional` or `diagnostic` output. The relevant enum is `["required", "feature_conditional", "diagnostic", "not_applicable"]`; the campaign report names the assigned disposition per arm.

## 4. What every profile writes to `run-card.json`

Every profile writes the same fields; the values differ. The record is what a reviewer reads to know what hardware produced a given verdict.

```json
{
  "profile": "cluster_b_multi_gpu_a100",
  "cpu_cores_qualified": 76,
  "ram_gib_qualified": 503,
  "gpu_count": 4,
  "gpu_class": "A100-40GB",
  "cuda_version": "12.4.1",
  "driver_version": "550.90.07",
  "nccl_version": "2.21.5",
  "image_digest": "sha256:…",
  "platform_digest": "sha256:…",
  "qualified_utc": "2026-08-19T12:04:11Z"
}
```

## 5. Refusal states — the exact vocabulary

Two enums are used by the harness. Both are stated in [[Benchmarking/07 Gate record schema]]; both are reproduced here so the mapping to hardware operating modes is complete.

The **row-level enum** covers a whole falsifier row and is:

```text
["evaluated", "partial", "blocked_mixed", "blocked_source_incomplete",
 "blocked_missing_assets", "blocked_no_implementation",
 "source_unavailable", "not_evaluated"]
```

The **arm-level enum** covers one non-evaluated arm inside a row. It drops the two success states (`evaluated`, `partial`) and drops `blocked_mixed`, because `blocked_mixed` is a derived row-status computed by the semantic validator when a row's arms carry two or more distinct blocker kinds; an individual arm cannot itself be `blocked_mixed`. The arm-level enum is therefore:

```text
["blocked_source_incomplete", "blocked_missing_assets",
 "blocked_no_implementation", "source_unavailable", "not_evaluated"]
```

The row-level `blocked_mixed` value in section 3 of this file appears on the *row* status when the CPU-only profile has produced a mixture of blocker kinds across a row's arms (for example, one arm `blocked_no_implementation` because Boltz-2 does not ship in the CPU-only image plus another arm `blocked_missing_assets` because the cached decoder outputs are absent). The precision-class example in the section-3 table is one instance of that row-status derivation, not an arm-level status.

The refusal state `de_novo_cross_validation_unavailable` in section 3 is *not* part of either the row-level or the arm-level enum: it is a **campaign-report field** that a `feature_conditional` release disposition sets when the F-ORAC arm cannot be evaluated because the two required oracles are not both available. The field carries through from the F-ORAC row's availability cell in [[Benchmarking/03 Falsifier registry]]. The state is documented in [[Benchmarking/03 Falsifier registry]] and preserved verbatim from the 10.1 source (row F-ORAC, availability cell).

Every value in either enum carries a `reason` string that must be non-empty. Every reason must name the specific fact that made the arm inadmissible. Examples:

- `blocked_missing_assets`: *complete S5F source and exact motif assets are not admitted*.
- `blocked_no_implementation`: *cpu-only image does not ship Boltz-2 consumer*.
- `source_unavailable`: *reference oracle checkpoint expired and no replacement admitted*.
- `not_evaluated`: *arm is deterministic-enumeration only; nothing to evaluate for this campaign*.
- `blocked_source_incomplete` (row-level example): *arm A is evaluated, arm B is `blocked_missing_assets`, arm C is `blocked_no_implementation`; the row's derived status is `blocked_mixed`.*
- Campaign-report field `de_novo_cross_validation_unavailable` (F-ORAC): *the assay-trained polyspecificity oracle and the workflow-separated docking evaluator cannot both run under this profile; deliver single-oracle reporting with the divergence printed.*

## 6. Cross-profile parity

An arm that is `evaluated` under `cluster_b_multi_gpu_a100` and `blocked_missing_assets` under `cluster_b_single_gpu_a100` is the expected result of two profiles that carry different fixture sets. What is a bug is a claim that a CPU-only benchmark run produced a `required` gate. The gate scorer refuses that combination, and the harness exit code names the offending arm.

## 7. Sandbox operating rule

The sandbox this documentation was written under is a `cluster_b_cpu_only` host. A reviewer replaying any benchmark result on this host takes the CPU-only refusal states as evidence of the profile, not as evidence of a failing campaign. A campaign whose original run was `cluster_b_multi_gpu_a100` cannot be replayed to R3 (clean-environment rerun) on a CPU-only host; the R3 replay is deferred until a matching GPU host is available. That deferral is a stated limitation of the sandbox, not a limitation of the harness.
