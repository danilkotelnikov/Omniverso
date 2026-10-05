#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Append-only local event bus.

The bus is a single JSONL file at $OMNI/.omniverso/events.jsonl. Every
adapter (console, telegram, later slack/email) is a reader of the bus,
not a peer. The bus therefore works with zero credentials and with the
network disabled.

Writes are O_APPEND, one event per short line, so multiple concurrent
writers do not interleave. Reads use a simple offset cursor stored per
adapter in .omniverso/state/cursors.json so an adapter that has been
offline can drain from where it left off.

Targets Python 3.10 for host compatibility.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Iterator

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OMNI_DIR = REPO_ROOT / ".omniverso"
BUS_PATH = OMNI_DIR / "events.jsonl"
STATE_DIR = OMNI_DIR / "state"
CURSORS_PATH = STATE_DIR / "cursors.json"


class Bus:
    """A file-backed append-only bus.

    Everything is a plain file on disk. There is no daemon, no lock, no
    transaction. The only property we depend on is that a POSIX
    O_APPEND write of one short line is atomic.
    """

    def __init__(self, path: Path = BUS_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        STATE_DIR.mkdir(parents=True, exist_ok=True)

    # ── write ────────────────────────────────────────────────────────
    def publish(self, event: dict) -> str:
        line = json.dumps(event, ensure_ascii=False, sort_keys=True)
        encoded = (line + "\n").encode("utf-8")
        if len(encoded) > 3800:
            raise ValueError(
                f"event exceeds 3800-byte atomic-write budget "
                f"(got {len(encoded)}); trim detail or move to evidence_ref"
            )
        fd = os.open(str(self.path), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            os.write(fd, encoded)
        finally:
            os.close(fd)
        return line

    # ── read ─────────────────────────────────────────────────────────
    def read_all(self) -> list[dict]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as f:
            return [json.loads(ln) for ln in f if ln.strip()]

    def read_since(self, cursor: int) -> tuple[list[dict], int]:
        """Return (events with line-index >= cursor, new cursor)."""
        events: list[dict] = []
        if not self.path.exists():
            return events, cursor
        with self.path.open("r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                if i < cursor:
                    continue
                if line.strip():
                    events.append(json.loads(line))
        return events, cursor + len(events)

    def iter_events(self) -> Iterator[dict]:
        if not self.path.exists():
            return
        with self.path.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)

    def count(self) -> int:
        if not self.path.exists():
            return 0
        n = 0
        with self.path.open("rb") as f:
            for _ in f:
                n += 1
        return n


# ── per-adapter cursors ─────────────────────────────────────────────
def _load_cursors() -> dict:
    if not CURSORS_PATH.exists():
        return {}
    try:
        return json.loads(CURSORS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_cursors(cursors: dict) -> None:
    tmp = CURSORS_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(cursors, ensure_ascii=False, sort_keys=True, indent=2),
                   encoding="utf-8")
    os.replace(str(tmp), str(CURSORS_PATH))


def get_cursor(adapter: str) -> int:
    return int(_load_cursors().get(adapter, 0))


def set_cursor(adapter: str, cursor: int) -> None:
    cursors = _load_cursors()
    cursors[adapter] = int(cursor)
    _save_cursors(cursors)
