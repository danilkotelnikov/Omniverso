# The developer

You are extending Omniverso. This guide names the package boundary, the
extension points, and the way to add a new capability without breaking a
gate.

## 1. Package boundary

The `omniverso/` package is fixed [1]:

```text
omniverso/
  cli.py
  config.py
  provenance/     canonical.py manifest.py signing.py run_card.py
  data/           acquire.py curate.py split.py shard.py loader.py
  model/          state_schema.py decoder.py flow.py conditioning.py jepa.py property_heads.py maturation.py
  numerics/       precision.py stability.py cg.py transport.py minnorm.py smc.py
  infer/          sample.py guide.py judge.py portfolio.py
  eval/           evidence.py gates.py platform.py regression.py
  workflow/       controller.py checkpoint.py telemetry.py retention.py
```

The command surface is stable [1]:

```text
omniverso acquire | curate | msa | pack-shards | build-image | verify-image
omniverso qualify-platform | train | resume | test | assemble | sample
omniverso judge | select | benchmark | report
```

Snakemake owns execution order and resource requests. DVC records
declared file dependencies and outputs. `omniverso.workflow.controller`
validates both before a job starts [1].

## 2. Extension points

A new capability lives in exactly one place. If you cannot decide which
subpackage owns it, the design is not ready to implement.

- **New coordinate profile** — `omniverso.model.state_schema`. Register
  under `coordinate_profile`. Add PT-N property tests before code [2].
- **New judge**, `omniverso.eval.contracts`. Emit a JudgeRecord with a
  typed `capability_state`. Bind the judge to `inference_mode`, detached
  tensors, and its own model/data provenance [1].
- **New search arm** — `omniverso.infer.guide` or `omniverso.infer.smc`.
  A new sampling profile arrives with its own compute ceiling and
  admission fixture; the stochastic sampler and SMC lanes stay inactive
  until a complete transition profile is registered [3].
- **New endpoint predictor**, `omniverso.model.property_heads`.
  Register the endpoint adapter with explicit units and a calibration
  map [1].
- **New notifier adapter** — `tooling/notify/adapters/<name>.py`.
  Interface matches `console.py`. New adapters do not open a network
  connection to a domain not on the sandbox allowlist without a matching
  `request_network_access` grant.

## 3. Test-first execution

Every implementation task begins from a failing unit, property, process
or integration test that encodes the intended behaviour, and that
recorded failure is the entry in the run crate that authorises production
code [4]. A defect receives a bounded number of repair attempts; when
those are exhausted it returns to root-cause analysis and is not closed
by widening a tolerance or substituting a different dataset, model,
threshold, unit or biological definition [4].

The testing directory holds four layers [1]:

```text
tests/
  unit/          → per-module contracts
  property/      → PT-1…PT-35 property fixtures
  mutation/      → deliberate contract violations that must be rejected
  vectors/       → RV-1…RV-9 regression vectors
  integration/   → cross-module and cross-gate flows
```

A new module ships with fixtures under `unit/`, one PT-N under
`property/` if it adds a mathematical contract, at least one mutation
under `mutation/`, and, if it produces a pinned numerical output — an
RV-k under `vectors/`.

## 4. Numerical discipline

Eager IEEE FP32 is the numerical reference [1]. Mixed precision,
distributed execution, compiler profiles, custom kernels, CUDA Graphs,
and TensorRT are admitted through measured comparison profiles. A new
compute path does not become active until it has a passing comparison
against the FP32 reference with a declared, scientifically justified
tolerance.

`gradient_as_bucket_view=True` is the qualified default; the alternative
adds up to 4 bytes/parameter [5]. `mixed_precision=None` and no
communication hook keep the baseline reduction in FP32 [5]. Any change
to these settings reopens the affected `Q-PLATFORM` arms in the
qualification profile.

## 5. Commit policy

**One section, one commit** [6]. A commit touches exactly one
documentation section (for example `Engine/`, `Data curation & availability/`)
or one piece of tooling under `tooling/`. Multi-section commits are
refused; split them.

The commit subject follows `<section>: <what changed>`, imperative and
specific. 72 characters maximum. The body records what moved, why now,
and what was ruled out. Every commit ends with an `Evidence:` trailer
naming the artefacts the reviewer must inspect [6].

## 6. Decision log

Every design or scientific decision appends one JSON object to
`.omniverso/decisions.jsonl` [6]. Do not hand-edit the file. Use:

```
python3 tooling/log_decision.py \
    --actor "developer:<name>" \
    --phase phase-<N> \
    --decision "<one-sentence summary>" \
    --alt "<alternative considered>" \
    --evidence "<path or url>" \
    --reversible
```

The decision log is the machine-readable spine of the project. A
reviewer walks the commit graph plus the decisions log without loading
any external tool [6].

## 7. Continuation

If your change is large enough that it will span sessions, publish it as
a skill so the next session inherits the setup [7]. A skill is a
directory under `.claude-science/skills/` with `SKILL.md`, optional
`kernel.py`, and a stable name. The skill is the durable form of "the
recipe we finally landed on."

## References

1. Omniverso development plan §§1–3 delivery contract, package
   boundary, phase graph.
   the predecessor development plan.
2. Numerical and interface contracts (10.5 revision), §24.1 state
   schema. `Omniverso-production-10.5-latex.pdf` pp. 294–296.
3. Development plan (10.5 ch28) §28.7.1 unavailable sampling and
   physics lanes. `Omniverso-production-10.5-latex.pdf` pp. 353–354.
4. Development plan (10.5 ch28) §28.1 operating contract, test-first
   execution. `Omniverso-production-10.5-latex.pdf` p. 347.
5. Development plan (10.5 ch28) §28.3 runtime and hardware
   qualification (G1). `Omniverso-production-10.5-latex.pdf` p. 349.
6. `CONTRIBUTING.md`.
7. Scientific-council protocol §7 domain routing on this platform.
   [Local skill snapshot](../../../home/user2/.claude-science/skills/scientific-council-protocol/).
