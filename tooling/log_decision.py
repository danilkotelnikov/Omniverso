#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Append one immutable decision record to .omniverso/decisions.jsonl.

The decision log is the machine-readable spine of the Omniverso project.
Every design or scientific decision that a later reader would need to
understand appears here exactly once, as one line of JSON. The file is
append-only by convention and never edited in place. This script is the
only supported writer.

Schema (per line, all fields required):

    {
      "ts":                       ISO-8601 UTC with 'Z' suffix,
      "actor":                    who or what made the decision,
      "phase":                    "phase-0" | "phase-1" | ... | "meta",
      "decision":                 one-sentence summary,
      "alternatives_considered":  list of strings, may be empty,
      "evidence":                 list of strings (paths, urls, section anchors),
      "reversible":               bool
    }

Usage:

    python3 tooling/log_decision.py \
        --actor "chair" \
        --phase phase-0 \
        --decision "Adopt JSONL for the decision log because it is grep-able and diff-able." \
        --alt "SQLite (heavier, opaque diff)" \
        --alt "YAML list (harder to append safely)" \
        --evidence "CONTRIBUTING.md#decision-log" \
        --evidence ".omniverso/decisions.jsonl" \
        --reversible

The script fails loudly if any required field is missing. It never
rewrites existing lines. Concurrent appenders are safe because each
write is one short line opened with O_APPEND.

This file targets Python 3.10 (stdlib only) so it works both inside the
sandbox and on the host writing-guard interpreter.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence


REPO_ROOT = Path(__file__).resolve().parent.parent
# The authoritative decision trail lives at the repository root. It was moved there during
# the clean-room so that .omniverso/ (scratch and gate baselines) could be removed wholesale.
# This constant pointed at the old location for one session, which split the trail across two
# files — neither complete — until they were merged. Keep it at the root.
LOG_PATH = REPO_ROOT / "decisions.jsonl"


def _iso_utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _validate(record: dict) -> None:
    required = ("ts", "actor", "phase", "decision",
                "alternatives_considered", "evidence", "reversible")
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError(f"missing required fields: {missing}")
    if not isinstance(record["alternatives_considered"], list):
        raise ValueError("alternatives_considered must be a list")
    if not isinstance(record["evidence"], list):
        raise ValueError("evidence must be a list")
    if not isinstance(record["reversible"], bool):
        raise ValueError("reversible must be a bool")
    for k in ("actor", "phase", "decision"):
        if not isinstance(record[k], str) or not record[k].strip():
            raise ValueError(f"{k} must be a non-empty string")


def append_decision(actor: str, phase: str, decision: str,
                    alternatives: Sequence[str],
                    evidence: Sequence[str],
                    reversible: bool,
                    ts: str | None = None,
                    log_path: Path = LOG_PATH) -> dict:
    record = {
        "ts": ts or _iso_utc_now(),
        "actor": actor,
        "phase": phase,
        "decision": decision,
        "alternatives_considered": list(alternatives),
        "evidence": list(evidence),
        "reversible": reversible,
    }
    _validate(record)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, sort_keys=True)
    # O_APPEND on POSIX guarantees the write is atomic for lines under
    # PIPE_BUF (typically 4096). We keep well under that.
    if len(line.encode("utf-8")) > 3800:
        raise ValueError("decision record exceeds 3800-byte atomic-write budget")
    fd = os.open(str(log_path), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, (line + "\n").encode("utf-8"))
    finally:
        os.close(fd)
    return record


def _cli(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Append a decision record to the Omniverso decision log.")
    p.add_argument("--actor", required=True)
    p.add_argument("--phase", required=True)
    p.add_argument("--decision", required=True)
    p.add_argument("--alt", action="append", default=[],
                   help="one alternative considered; may be repeated")
    p.add_argument("--evidence", action="append", default=[],
                   help="one piece of evidence; may be repeated")
    reversible = p.add_mutually_exclusive_group(required=True)
    reversible.add_argument("--reversible", dest="reversible", action="store_true")
    reversible.add_argument("--irreversible", dest="reversible", action="store_false")
    p.add_argument("--ts", default=None,
                   help="override timestamp (rare, e.g. backfill); ISO-8601 UTC with Z suffix")
    p.add_argument("--log-path", default=str(LOG_PATH))
    args = p.parse_args(argv)

    try:
        record = append_decision(
            actor=args.actor,
            phase=args.phase,
            decision=args.decision,
            alternatives=args.alt,
            evidence=args.evidence,
            reversible=args.reversible,
            ts=args.ts,
            log_path=Path(args.log_path),
        )
    except Exception as exc:
        print(f"log_decision: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(record, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(_cli())
