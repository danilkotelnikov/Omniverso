# Omniverso

Omniverso is a specification for a computational system that designs antibodies against a registered antigen and epitope. It defines the mathematics, model, training and inference stacks, data plane, evidence gates, hardware profile, operator interface, service boundary, error handling, and campaign workflow — one contract per subject and one folder per contract. The document is a research specification, not a benchmark: no efficacy, potency, or assay-outcome claim is stated here.

Sections whose predecessor content existed in prior versions were merged with a conservation audit at identifier granularity; sections with no predecessor were authored from primary sources. The release record — every gate that passed, every gate that stayed open, and every defect closed on the way — is stored at [`.omniverso/RELEASE-VERIFICATION.json`](../.omniverso/RELEASE-VERIFICATION.json).
## 1. How to read this vault

Start with [[Engine/00 Overview|Engine §Overview]]. It fixes one small teaching campaign, walks the five responsibility boundaries end to end, and points at the mathematical foundations, the generative substrate, and each evaluation channel in turn. Every downstream section is written against the same campaign so terminology stays stable.

For a specific question:

- What is the exact mathematical object at each stage? Go to [[Engine/00 Mathematical Foundations|Engine §Mathematical Foundations]].
- What software runs on what hardware? Go to [[Technical stack/00 Stack Lock|Technical stack §Stack Lock]] and [[Hardware/00 Compute Topology and Job Distribution|Hardware §Compute Topology]].
- Which dataset does what, and under what licence? Go to [[Data curation & availability/00 Dataset Registry|Data curation §Dataset Registry]] and [[Data curation & availability/01 Source approval|§Source approval]].
- How is a release actually gated? Go to [[Benchmarking/00 Overview|Benchmarking §Overview]] and [[Workflow/03 Gate ledger|Workflow §Gate ledger]].
- What does the operator see day to day? Go to [[TUI/00 Overview|TUI §Overview]] and [[SaaS/00 Overview|SaaS §Overview]].

The [[Formatting/00 Markdown schema|Formatting §Markdown schema]] documents the conventions this vault is authored under; the [[Guidelines/00 Overview|Guidelines §Overview]] states the reader-and-writer contract by role.

## 2. The fifteen sections

Each section is one folder. The order below mirrors the target-sections list in the release contract and reads bottom-up: mathematics and generative model first, hardware and data next, then evaluation, delivery, and the human interfaces.

- [[Engine/00 Overview|Engine]]. The generative substrate, antigen conditioning, property steering, interface-JEPA layer, maturation and modification, complex prediction, cross-reactivity instrument, immunoglobulin contract, and liability channels. The mathematical foundations sit at [[Engine/00 Mathematical Foundations|Engine §Mathematical Foundations]] and the research-programme record at [[Engine/10 Research programme and model alternatives|Engine §Research programme]].
- [[Technical stack/00 Stack Lock|Technical stack]]. Pinned versions of every framework, the co-folding and physics stack, the developability predictor stack, and the writing-guard tooling that this repository depends on.
- [[Hardware/00 Compute Topology and Job Distribution|Hardware]]. Compute topology, NVIDIA training and inference qualification, and the five scenario profiles the resource self-identification probe classifies a host into.
- [[Architecture/00 Automation Controller|Architecture]]. The automation controller contract, the platform architecture that binds it to the data plane, and the campaign-execution loop.
- [[Data curation & availability/00 Dataset Registry|Data curation & availability]]. Dataset registry, source approval and licence review, literature index, claim-approval ledger, and the original-source objects with their SHA-256 digests.
- [[Data pre- and postprocessing/00 Preprocessing contract|Data pre- and postprocessing]]. The preprocessing contract that turns admitted source bytes into model-ready shards; the postprocessing pipeline that turns model output into scored, chirality-checked constructs.
- [[File system/00 Repository layout|File system]]. Every path, format, transfer, and index record the repository keeps on disk; the Cluster A / Cluster B data plane; the register of stored originals and the register of extracted 10.5 chapters.
- [[Biological analysis/00 Biological rationale|Biological analysis]]. The biological rationale for each design decision, and the claim-to-source crosswalk that binds every biological proposition to the paper it came from.
- [[Formatting/00 Markdown schema|Formatting]]. Markdown schema, style guide, figure prompt-file contract, tool documentation index, and the plate register that names every figure by identifier.
- [[TUI/00 Overview|TUI]]. The terminal interface: command surface, screen wireframes, state machine, keybindings, progress and error reporting, and the accessibility floor.
- [[SaaS/00 Overview|SaaS]]. The service boundary, multi-tenancy and identity, API surface, job scheduling and metering, artefact storage and data isolation, and the regulatory boundary.
- [[Benchmarking/00 Overview|Benchmarking]]. Component gates, the acceptance rule, the falsifier registry, the F-gate artefact, external benchmarks, residual-dependence diagnostics, the gate-record schema, the benchmark harness, hardware operating modes, the primary evidence map, and the acceptance tests.
- [[Error management/00 Overview|Error management]]. Error taxonomy, detectors and automatic responses, numerical and interface contracts, fixed-horizon evidence gates, security-reproducibility-recovery, notification-bus wiring, and worked examples for every open gate.
- [[Guidelines/00 Overview|Guidelines]]. The reader-and-writer contract by role: operator, scientist, reviewer, developer, agent, and the house rules.
- [[Workflow/00 Overview|Workflow]]. The delivery contract, phases G0–G7, the gate ledger, phase decomposition, the phase-to-gate crosswalk, campaign execution, inactive lanes, agent orchestration, and requalification-and-invalidation.

## 3. Automation, evidence, and provenance

The `../tooling/` tree next to this vault holds every checker the release depends on. `make verify-all` (from the repository root, one level above this vault) runs the closable set — links, digests, citations, prose, extraction, and identifier-and-quantity conservation — and each closes with exit code 0 at the recorded release. `../HOST-ACTIONS.md` names the four gates that cannot close inside the sandbox and the exact host commands that close them. `../CONTINUATION.md` states the rules a later agent session must follow to move the specification forward without regressing what is here. All three files sit at the repository root, alongside `../CONTRIBUTING.md`, which fixes the commit contract every change to this vault must satisfy.

Every design or scientific decision has one line in `../.omniverso/decisions.jsonl`, appended through `../tooling/log_decision.py`. Every phase's cross-model reconciliation record sits under `../.omniverso/reconciliation/`. Every commit that changes prose ends with an `Evidence:` trailer that names the file, the line, and — where applicable — the reconciliation record and the decision-log timestamp. A reviewer walks the commit graph and never has to guess.

## 4. The four open gates

Four release gates could not close inside the build sandbox. Each is open because the sandbox cannot execute the closure step, not because the step was skipped. The full closure procedure — command lines, expected output, and the sign-off record — lives in `../HOST-ACTIONS.md`.

| Gate | Reason it is open | Where it closes |
|---|---|---|
| container-build | `docker.sock` unwritable; `/etc/apptainer/apptainer.conf` absent — both need host root. | Host, `sudo bash ../tooling/container/build_on_host.sh`. |
| telegram-delivery | `api.telegram.org` is on the platform's built-in exfiltration denylist and is unreachable under any network grant. | Host, with `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` exported and `python3 ../tooling/notify/selftest.py --live`. |
| claude-code-hook wiring | `~/.claude` is not mounted inside the sandbox. Codex hooks are wired and verified; Claude Code hooks are authored but their installation is not verified from here. | Host, `python3 /home/user2/.writing-guard/bin/install.py --only claude`. |
| R3 clean-environment replay of GPU-bound stages | No GPU is attached to this workstation. | A NVIDIA host running `apptainer exec --nv omniverso-docs.sif …` on each stage's declared command. |

Each open gate is recorded as OPEN in [`../.omniverso/RELEASE-VERIFICATION.json`](../.omniverso/RELEASE-VERIFICATION.json) and re-checked in [`../.omniverso/RELEASE-SWEEP.json`](../.omniverso/RELEASE-SWEEP.json). No open gate defaults to pass in either record.

## 5. Where the release record lives

- [`../.omniverso/RELEASE-VERIFICATION.json`](../.omniverso/RELEASE-VERIFICATION.json). The chair's release record: every closable gate, its verifier, the four open gates, and the thirteen defects the build found and closed.
- [`../.omniverso/RELEASE-SWEEP.json`](../.omniverso/RELEASE-SWEEP.json). The exit-code sweep from the last `make sweep` run — same gates, current state.
- [`../.omniverso/CONSERVATION-CERTIFICATE.json`](../.omniverso/CONSERVATION-CERTIFICATE.json). The identifier-and-quantity conservation audit at release, including the three adjudicated non-losses.
- [`../.omniverso/decisions.jsonl`](../.omniverso/decisions.jsonl). Every design or scientific decision, one JSON object per line, append-only.
- [`../.omniverso/reconciliation/`](../.omniverso/reconciliation). Cross-model reconciliation records from the reviewer runs.
- [`../.omniverso/REVIEW-scientific.md`](../.omniverso/REVIEW-scientific.md) and [`../.omniverso/REVIEW-reproducibility.md`](../.omniverso/REVIEW-reproducibility.md). The two Phase 4 review reports.

Everything under `.omniverso/` is part of the release; the vault reader treats it as read-only evidence next to the prose.
