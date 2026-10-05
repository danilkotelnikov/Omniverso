# Open gates worked examples

Three gates on this platform cannot be verified inside the sandbox that
authored v11 [1]. Each is a worked example of correct handling: a gate that
cannot be checked is reported OPEN and never defaulted to `pass`. This
document names the reason, the automatic response, the host-executed
completion path, and the notification pattern for each.

## 1. Container build

**Gate.** `container-build` — the platform runtime image is built from
its pinned Apptainer definition, reproduced across two builders, and its
signature verifies.

**Why it cannot close in-sandbox.** The Docker daemon socket is
permission-denied inside the sandbox, and
`/etc/apptainer/apptainer.conf` is absent [1]. Both preconditions require
host root, which the sandbox does not have.

**Disposition.** OPEN. Author and statically validate the build
definition; ship the privileged host script; record the gate as OPEN in
the run crate. Never assume the container passes on the strength of the
static validation alone.

**Detector.** `tooling/container/verify.py` runs the static validation
inside the sandbox (definition file syntax, dependency graph, digest
declarations). It emits a `gate_fail` **warn** whose `evidence_ref` is
the static-validation output, with the summary
`container-build gate OPEN — awaits host builder`.

**Host completion path.** A privileged operator on the host runs the
build script under `tooling/container/`. The script writes the SIF
digest, the signature, and the build log to the run crate. The
post-completion hook emits a `gate_pass` event whose `evidence_ref` is
the SIF digest and whose severity is `info`.

**What must not happen.** The gate is never marked `active` inside the
sandbox. A downstream stage that consumes an unbuilt container is
`blocked`, not `active`. A build log that does not match the static
validation is a `gate_fail` **error**, not a diagnostic.

## 2. Telegram delivery

**Gate.** `telegram-delivery` — a `critical` event reaches the operator's
Telegram inbox.

**Why it cannot close in-sandbox.** `api.telegram.org` is on the platform
built-in exfiltration denylist [1]. The sandbox cannot open the socket
under any network grant. `request_network_access(domain="api.telegram.org")`
does not clear the denylist.

**Disposition.** OPEN. Build the host-executed notifier plus the local
event bus; delivery is verified only by the user on the host [1].

**Detector.** `tooling/notify/adapters/telegram.py` writes an outbox
line into `run-crate/notify/outbox/<sha>.json`. The host-side worker
reads the outbox, calls Telegram from a host process (not from the
sandbox), and moves the line to `sent/<sha>.json`. The sandbox sees only
the outbox and its acknowledgement stub.

**Host completion path.** A host operator either runs the worker
continuously or invokes it after a campaign. The worker's exit code and
Telegram API response body are written to `sent/<sha>.log`. A
`reconciliation_done` event is emitted per outbox flush.

**What must not happen.** The sandbox never claims delivery from the
outbox alone. The outbox contains the intent to notify, not the
notification. A `critical` event that a downstream reader consumes without
the corresponding `sent/` record is treated as undelivered.

## 3. Claude Code hook wiring

**Gate.** `claude-code-hook-wiring` — the writing-guard hooks
(`hook_session_start.py`, `hook_post_tool.py`, `hook_stop.py`,
`hook_user_prompt.py`) are installed under the Claude Code and Codex
configurations and fire on the intended matchers.

**Why it cannot close in-sandbox.** `~/.claude` is masked or absent
inside the sandbox even though the host path exists [1]. The sandbox
cannot list the effective settings under which Claude Code is running.

**Disposition.** OPEN. Write the installer and a host verification
script; report the gate `UNKNOWN`, not `failed`; record it as OPEN [1].

**Detector.** `writing-guard/bin/install.py` writes the hook payloads
into a workspace-relative directory. A companion
`writing-guard/bin/verify_install.sh` runs on the host, reads
`~/.claude/settings.json` and the Codex configuration, and confirms the
hook entries and their matcher regexes.

**Host completion path.** The host operator runs `verify_install.sh`
after a fresh install and after any Claude Code or Codex upgrade. The
script writes its verdict to the run crate; the emit-once script produces
a `gate_pass` event on success and a `gate_fail` **error** on failure.
The verification script does not attempt any write to `~/.claude`; it
only reads.

**What must not happen.** The sandbox never marks the wiring `active`.
`UNKNOWN` is a first-class state. A session that begins before the wiring
gate reports `active` runs the guard as if the hooks were disabled — the
guard commands are runnable from the CLI, so the writer must run them
explicitly per [[Guidelines/06 The agent#6. Pre-commit checklist]].

## 4. Common pattern

The three gates above are worked examples of one pattern. The pattern is
what Error management institutionalises across every future gate that a
sandbox cannot check for itself.

1. **Static validation runs in the sandbox** and produces a machine-
   readable record. The record does not claim admission; it claims that
   the static conditions for admission are present.
2. **A host completion path** finishes what the sandbox cannot. Its
   output is a signed record that the sandbox can subsequently verify by
   digest.
3. **The gate stays OPEN** until the host record is present and verified
   by digest. `UNKNOWN` is the disposition; `pass` is not.
4. **One event per outcome** on the bus. `gate_fail` **warn** with the
   OPEN summary at authoring time; `gate_pass` **info** when the host
   completion record verifies; `gate_fail` **error** or **critical**
   when a verification finds the host record inconsistent with the
   static validation.

The pattern preserves the failure integrity rules of the council
protocol: a missing evaluator never defaults to `pass`, and specialist or
model agreement never substitutes for a deterministic check [2].

## References

1. Omniverso task contract OMNI-V11-001
   §gates_that_cannot_close_in_sandbox.
2. Council failure-integrity rules; see [[Guidelines/06 The agent#7. Never do]].
