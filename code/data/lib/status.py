"""Machine-readable stage status.

Purpose: let a person or a wrapper script see how far a stage got, and whether
it finished, without parsing logs.

Each stage writes `<status_dir>/<stage>.json` at the start, after each unit of
work, and at the end. The write is atomic (temporary file in the same
directory, then `os.replace`), so a reader never sees a half-written file and
a crash leaves either the old or the new content.

Schema (all fields present; `checkpoint`, `resumed_from` and `error` may be null):

    {
      "stage":        str,
      "state":        "starting" | "running" | "done" | "failed",
      "started_at":   ISO-8601 UTC, seconds,
      "updated_at":   ISO-8601 UTC, seconds,
      "step":         int,
      "total_steps":  int,
      "checkpoint":   {"path": str, "step": int} | null,
      "resumed_from": {"path": str, "step": int} | null,
      "error":        str | null,
      "extra":        object
    }

Invariant: `started_at` is kept from the first write of a stage unless the
caller passes a new one.
"""

from __future__ import annotations

import datetime as _dt
import json
import os
import tempfile
from pathlib import Path
from typing import Any


def utc_now() -> str:
    """Current UTC time as ISO-8601 with a `Z` suffix, seconds resolution."""
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _atomic_write_json(path: Path, obj: dict) -> None:
    """Write `obj` as JSON to `path` through a temporary file and `os.replace`.

    If writing fails, the temporary file is truncated to zero bytes (this
    package never deletes files) and the error is re-raised.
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
        try:
            with open(tmp, "wb") as fh:
                fh.truncate(0)
        except OSError:
            pass
        raise


def read(status_dir: Path, stage: str) -> dict | None:
    """Return the stage's status dict, or None if the file is absent or unreadable."""
    path = Path(status_dir) / f"{stage}.json"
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
    """Atomically write `<status_dir>/<stage>.json` and return its path."""
    path = Path(status_dir) / f"{stage}.json"
    prior = read(status_dir, stage) or {}
    _atomic_write_json(
        path,
        {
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
        },
    )
    return path
