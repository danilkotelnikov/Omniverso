"""Machine-readable stage status.

Each stage writes `status/<stage>.json` at start, on every checkpoint,
and at end. `run.sh` reads these to decide whether to resume or restart.
The atomic writer is (tempfile + os.replace) so a killed process never
leaves a half-written status behind. That property is what lets us claim
"a killed stage RESUMES rather than restarts" — a torn status file would
force a restart.

Schema (all fields required except `checkpoint`, `resumed_from`, `error`):

    {
      "stage":        "data" | "train" | "finetune" | "test" | ...,
      "state":        "starting" | "running" | "checkpoint" | "done" | "failed",
      "started_at":   ISO-8601 UTC,
      "updated_at":   ISO-8601 UTC,
      "step":         int,
      "total_steps":  int,
      "checkpoint":   {"path": str, "step": int} | null,
      "resumed_from": {"path": str, "step": int} | null,
      "error":        str | null,
      "extra":        object                # stage-defined
    }
"""

from __future__ import annotations

import datetime as _dt
import json
import os
import tempfile
from pathlib import Path
from typing import Any


def utc_now() -> str:
    """ISO-8601 UTC with 'Z' suffix, seconds resolution."""
    return _dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _atomic_write_json(path: Path, obj: dict) -> None:
    """Write JSON atomically: tempfile in same directory, then os.replace.

    The two properties this gives us that matter for resume:
      * A reader never sees a torn file mid-write (replace is atomic on
        POSIX and NTFS).
      * A killer never leaves the file half-written: if the process dies
        before replace, the OLD file is intact; if after, the NEW file
        is intact. There is no in-between state.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".status-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=2, sort_keys=True)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        # Cleanup path: overwrite the tempfile with zero bytes, do NOT
        # unlink — this codebase forbids delete verbs. A leftover .tmp
        # file is harmless; the next writer will produce a new one.
        try:
            with open(tmp, "wb") as fh:
                fh.truncate(0)
        except OSError:
            pass
        raise


def read(status_dir: Path, stage: str) -> dict | None:
    """Return the stage's status dict, or None if no status exists yet.

    A file that fails to parse returns None as well (rather than raising),
    so `run.sh` can treat "no valid status" and "no status" identically —
    both mean "start from scratch or from a checkpoint if present".
    """
    path = Path(status_dir) / f"{stage}.json"
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return None


def write(
    status_dir: Path,
    stage: str,
    state: str,
    step: int,
    total_steps: int,
    checkpoint: dict | None = None,
    resumed_from: dict | None = None,
    error: str | None = None,
    extra: dict | None = None,
    started_at: str | None = None,
) -> Path:
    """Atomically write `<status_dir>/<stage>.json`.

    `started_at` is only used on the first write (state="starting" /
    "running" with step==0 and no prior status); on subsequent writes we
    preserve whatever was already there.
    """
    path = Path(status_dir) / f"{stage}.json"
    prior = read(status_dir, stage) or {}
    obj: dict[str, Any] = {
        "stage": stage,
        "state": state,
        "started_at": started_at or prior.get("started_at") or utc_now(),
        "updated_at": utc_now(),
        "step": int(step),
        "total_steps": int(total_steps),
        "checkpoint": checkpoint,
        "resumed_from": resumed_from,
        "error": error,
        "extra": extra or {},
    }
    _atomic_write_json(path, obj)
    return path
