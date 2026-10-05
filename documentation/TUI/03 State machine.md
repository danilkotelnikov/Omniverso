# State machine

The interface is a Mealy machine over the campaign directory. States are named after the artefact class that most recently produced admissible output; transitions are named after the subcommand that produced them. The design keeps every screen a projection of an on-disk state and every action either a subcommand invocation or a projection change.

## 1. States

| State | Entered by | Left by | On-disk marker |
|---|---|---|---|
| `HOME` | interface start with no campaign selected | operator picks a directory | none |
| `DEFINED` | `campaign.yaml` present and validated | operator dispatches `sample` | `campaign.yaml` |
| `REGISTRATION` | operator opens the registration screen from `DEFINED` | operator dismisses the screen | none — the state is purely UI |
| `SAMPLE_RUNNING` | `sample` dispatched | `sample` exits | `stage.log`, `heartbeat.json` |
| `PROPOSED` | `sample` exited 0 | operator dispatches `judge` | `proposals/manifest.json` |
| `JUDGE_RUNNING` | `judge` dispatched | `judge` exits | `stage.log` under `judged/` |
| `JUDGED` | `judge` exited 0 | operator opens the portfolio-size modal | `judged/manifest.json` |
| `SELECT_MODAL` | portfolio-size modal opened | modal committed or aborted | none — the state is purely UI |
| `SELECT_RUNNING` | `select` dispatched with a committed size | `select` exits | `stage.log` under `portfolio/` |
| `SELECTED` | `select` exited 0 with a portfolio | operator dispatches `benchmark` | `portfolio/manifest.json`, `portfolio/portfolio.json` |
| `INFEASIBLE_PORTFOLIO` | `select` exited with the infeasibility verdict | never — the state is terminal | `portfolio/INFEASIBLE_PORTFOLIO.json` |
| `BENCHMARK_RUNNING` | `benchmark` dispatched | `benchmark` exits | `stage.log` under `benchmark/` |
| `BENCHMARKED` | `benchmark` exited 0 | operator dispatches `report` | `benchmark/manifest.json`, `benchmark/fgate.json` |
| `REPORT_RUNNING` | `report` dispatched | `report` exits | `stage.log` under `reports/` |
| `EXPORTED` | `report` exited 0 and manifest hashes reconciled | never — the state is terminal for this campaign | `reports/manifest.json`, `reports/report.html` |

The two terminal states `INFEASIBLE_PORTFOLIO` and `EXPORTED` are non-recoverable in the sense that the interface never modifies the campaign directory to leave them. A new run against the same antigen requires a new campaign directory, per the artefact-directory contract in [[Hardware/00 Compute Topology and Job Distribution#3. Artefact-directory contract]].

## 2. Transitions

The diagram below names one transition per arrow. Three arrow styles are used. A **double-headed** arrow (`==>`) means the transition is dispatched by the operator and confirmed by the subcommand's exit code. A **single-headed** arrow (`-->`) means the interface takes it on an explicit operator action inside the front end (opening a screen, accepting a form, dismissing a modal); no subcommand runs. An **undecorated** line (`---`) marks a screen-to-screen navigation that is purely UI: the underlying campaign state does not advance and no marker file is produced or consumed.

```mermaid
flowchart TD
  HOME -- open --> DEFINED
  DEFINED --- REGISTRATION
  REGISTRATION -- accept --> DEFINED
  DEFINED == sample ==> SAMPLE_RUNNING
  SAMPLE_RUNNING == exit 0 ==> PROPOSED
  PROPOSED == judge ==> JUDGE_RUNNING
  JUDGE_RUNNING == exit 0 ==> JUDGED
  JUDGED --- SELECT_MODAL
  SELECT_MODAL == commit ==> SELECT_RUNNING
  SELECT_MODAL -- abort --> JUDGED
  SELECT_RUNNING == exit 0, feasible ==> SELECTED
  SELECT_RUNNING == exit N, INFEASIBLE ==> INFEASIBLE_PORTFOLIO
  SELECTED == benchmark ==> BENCHMARK_RUNNING
  BENCHMARK_RUNNING == exit 0 ==> BENCHMARKED
  BENCHMARKED == report ==> REPORT_RUNNING
  REPORT_RUNNING == exit 0 ==> EXPORTED
```

## 3. Recovery on start

When the interface starts inside an existing campaign directory, the state is *derived*, not remembered. The derivation is a fixed cascade: the highest marker file present names the state. If `reports/manifest.json` exists and matches the recorded report hash, the state is `EXPORTED`; if `portfolio/INFEASIBLE_PORTFOLIO.json` exists, the state is `INFEASIBLE_PORTFOLIO`; otherwise the highest of `benchmark/manifest.json`, `portfolio/manifest.json`, `judged/manifest.json`, `proposals/manifest.json`, or `campaign.yaml` names the state.

A partial marker, meaning a directory that exists but has no manifest, is treated as a crashed stage and offered as such on the home screen. Recovery is one of two actions: dispatch the stage again from the same inputs, or delete the partial directory. The interface offers both actions; neither runs automatically.

## 4. The modal invariant

`SELECT_MODAL` is the only state during which candidate scores are not visible on any screen. The invariant is enforced by the screen router. Score widgets refuse to render whenever the current state is `SELECT_MODAL`. The invariant restates the pre-commit rule that carries the mathematical requirement forward from [[Engine/00 Mathematical Foundations]] §13.

The invariant covers three concrete UI behaviours. The judge histograms from [[TUI/02 Screen wireframes#5. Channel evaluation]] disappear behind the modal. The overlay in the sample screen freezes to its last-known values. The telemetry chart continues to update from live monitor polls but the value labels are hidden.
