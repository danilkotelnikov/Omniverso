# Progress and error states

The interface has three progress modes and five error modes. Each mode has a fixed on-screen appearance and a fixed set of allowed operator actions. Every error message names the exact artefact or subcommand that failed so that an operator can act without opening a log file.

## 1. Progress modes

**Determinate.** The monitor is returning a completion ratio. The main pane shows a percentage, an elapsed time, and a rate-derived estimate of the remaining wall time. When the rate becomes unstable (variance in step p95 exceeds twice the mean over the last thirty steps), the estimate is suppressed and replaced with `est. remaining: unknown` until stability returns.

**Indeterminate.** The monitor is not returning a completion ratio, but a heartbeat is arriving. The main pane shows a spinner glyph, the last heartbeat age in seconds, and the current phase name. The spinner has one frame per heartbeat, not a frame per redraw; a stalled monitor produces a stalled spinner, not a spurious animation.

**Silent.** The monitor is not returning a heartbeat and no stage log has been written for the site-configured `silence.threshold_seconds` (default 60). The main pane shows a static amber banner naming the last heartbeat age and offers three actions: wait, `SIGTERM` and re-dispatch, and `SIGKILL` and re-dispatch. The interface never chooses one of these actions on the operator's behalf.

## 2. Error modes

Errors are named by the class of check that raised them and by the exact fact the check consulted. Every mode terminates the current transition without touching state.

### 2.1 Configuration error

Raised when `campaign.yaml` fails the Pydantic schema described in [[Architecture/02 Campaign Execution#3. Campaign configuration]]. The error banner names the field, the violated constraint, and the schema anchor. The screen returns to `DEFINED`.

Example: `field: seeds — length must equal profile S = 8, saw 6. See judge_profile_id → judge-fixedS64-a100.v2`.

### 2.2 Environment invariant error

Raised when one of the four invariants from [[TUI/01 Command surface#4. Environment invariants the interface checks]] is not satisfied at dispatch time. The error banner names the invariant and the file that carries it.

Example: `platform not qualified — artifacts/platform/qualified.json age 187 200 s > platform.max_age_seconds 172 800 s. Run: apptainer run --nv image.sif qualify-platform --out artifacts/platform/`.

### 2.3 Subcommand exit error

Raised when a subcommand exits with any non-zero code other than the specific `INFEASIBLE_PORTFOLIO` code. The error banner names the exit code, the last twenty lines of the stage log, and the campaign directory. The screen returns to the state the campaign was in before dispatch.

Example: `sample exited 137 (SIGKILL). tail(20) shown below. campaign: artifacts/design/spike-rbd-v3/. Not re-dispatched automatically.`

### 2.4 Terminal state

Two states are terminal and are not errors, but they use the same banner surface so that an operator cannot mistake them for a running stage.

- `INFEASIBLE_PORTFOLIO`. Named by [[TUI/03 State machine]]. The banner names the violated format and risk constraints and points at `portfolio/INFEASIBLE_PORTFOLIO.json`. No retry action.
- `EXPORTED`. Named by [[TUI/03 State machine]]. The banner names `reports/report.html` and its manifest hash. The `q` key is the only allowed action.

### 2.5 Monitor unreachable

Raised when the monitor's `/health` endpoint does not respond within `monitor.timeout_seconds` (default 3). The interface enters *silent* progress mode and offers the three actions listed above; it never falls back to a plausibly cached value.

## 3. What error banners never say

- They never quote the traceback of a Python exception. A stage that failed with a traceback is reported by exit code and by the last twenty lines of the stage log; the traceback is available in that log for a reviewer, not in the operator's chrome.
- They never say `retry recommended`. A retry is a scientific decision, not a UI suggestion; the interface offers the action and lets the operator choose it.
- They never say `unknown error`. Every code path that raises the subcommand exit error names the exit code and the last log lines; a code path that cannot name those is a bug in the interface, not an unknown class of failure.

## 4. Dump action

The interface provides a `dump` action bound to `ctrl-alt-d`. It writes a JSON file under `./interface-dumps/<utc>.json` naming the current screen, the current state, the last heartbeat timestamp, the last twenty telemetry samples, and the last ten log lines. The action is documented in the accessibility floor because it is also the way a screen-reader user requests an audit trail for the current view; see [[TUI/06 Accessibility floor#4. Screen-reader audit trail]].
