#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harness prediction ledger.

Design change from arXiv 2604.25850 ("Agentic Harness Engineering") adapted to
a scientific pipeline whose real outcome (does the designed antibody bind)
cannot be measured in the loop that decides on edits. The paper's third
observability pillar — decision observability — is what transfers verbatim:
every edit ships with a self-declared prediction and is verified against the
next round's task-level outcomes. What does NOT transfer is the outcome signal
itself: AHE scores against pass@1 on Terminal-Bench 2, a cheap rerunnable
benchmark. Omniverso has no such thing for wet-lab success, so every entry
here carries a `proxy` (the actually-measurable thing the prediction will be
scored against) and a `proxy_distance` sentence stating how far the proxy sits
from the claim.

The ledger is one JSONL file at repository root, `harness-ledger.jsonl`. One
JSON object per line, append-only. This file is the mechanical body of the
paper's "change manifest". `control.py` is the outer loop that reads it.

STRUCTURAL RULES — these are refused at the file, not warned about.
Prose-level strategy does not transfer (see AHE §3 ablation; the paper's own
verdict). The rules that must hold get refused-into-existence:

  * Missing metric, direction, magnitude, proxy, proxy_distance, falsifier,
    signal_available: `register` fails non-zero, nothing is written.
  * `signal_available == "unmeasurable_here"` entries can be scored `blocked`
    but never `held`. `score --status held` on such an entry is refused.
  * The revert command emitted by `control.py` is always `git revert` or
    `git checkout` at the file granularity the paper specifies. There is no
    path in this tool that emits `rm`, `unlink`, `rmdir`, or `shutil.rmtree`.
    That rule is enforced by the fact those verbs never appear in the code
    below, verified by the guard in `control.py`.

Subcommands
-----------

    register    Append a new prediction record. Refuses malformed input.
    score       Attach an outcome to a prediction: held | failed | blocked.
    report      Emit machine-readable status for every open entry.
    show        Dump one entry by id.
    verdicts    Emit one line per entry with its current verdict.

Storage schema, per line (all fields required at register time)

    id               short human-typeable identifier, unique per ledger
    ts               ISO-8601 UTC (Z suffix) — when the registration was made
    actor            who registered it
    change_ref       git ref this prediction is attached to (commit sha,
                     branch name, or the string "unstaged" if pre-commit)
    what_changes     one-sentence description of the edit
    metric           the observable being predicted (e.g. "peak_rss_gb",
                     "verify-numerics exit_code", "F-J3 gate on planted defect")
    direction        one of "increase" | "decrease" | "flip_pass_to_fail"
                     | "flip_fail_to_pass" | "hold_at"
    magnitude        numeric change expected: {"value": <float>,
                     "unit": "<str>", "tolerance": <float>}
    falsifier        one sentence stating the exact observation that
                     would refute the prediction
    proxy            what will actually be measured to score this entry
                     (a gate exit code, a numeric check, a peak-RSS reading)
    proxy_distance   one sentence stating how far the proxy sits from the
                     underlying claim it stands for
    signal_available one of "direct" | "proxy" | "unmeasurable_here"
    at_risk          list of things the change might regress
    predicted_fixes  list of things the change should improve

Score records (a second JSON object with the same id, appended)

    id               matches the registration
    ts               when the score was made
    scorer           who scored it
    status           "held" | "failed" | "blocked"
    observed         the observation that closed the entry
    proxy_used       the proxy actually measured (may differ from proxy at
                     registration if the check tool changed; log the drift)

Every registration and score is one line, opened with O_APPEND, so concurrent
writers on the same host are safe.

Exit codes
----------

    0  success
    2  malformed input; message on stderr; nothing written
    3  attempted to score an "unmeasurable_here" entry as "held"
    4  attempted to score an entry with no matching registration
    5  duplicate id at register time
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
LEDGER_PATH = REPO_ROOT / "harness-ledger.jsonl"

REQUIRED_REGISTER_FIELDS = (
    "id",
    "actor",
    "change_ref",
    "what_changes",
    "metric",
    "direction",
    "magnitude",
    "falsifier",
    "proxy",
    "proxy_distance",
    "signal_available",
)

VALID_DIRECTIONS = frozenset(
    {"increase", "decrease", "flip_pass_to_fail", "flip_fail_to_pass", "hold_at"}
)
VALID_SIGNAL = frozenset({"direct", "proxy", "unmeasurable_here"})
VALID_STATUS = frozenset({"held", "failed", "blocked"})


def _iso_utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _die(code: int, message: str) -> None:
    sys.stderr.write(f"ledger: {message}\n")
    sys.exit(code)


def _read_lines() -> list[dict[str, Any]]:
    if not LEDGER_PATH.exists():
        return []
    out: list[dict[str, Any]] = []
    with LEDGER_PATH.open("r", encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                out.append(json.loads(raw))
            except json.JSONDecodeError as exc:
                _die(
                    2,
                    f"ledger corrupt at line {lineno}: {exc.msg}; "
                    "fix in place, do not rewrite",
                )
    return out


def _append(record: dict[str, Any]) -> None:
    line = json.dumps(record, sort_keys=True, ensure_ascii=False)
    # O_APPEND is the correct concurrent-writer discipline.
    fd = os.open(
        str(LEDGER_PATH),
        os.O_WRONLY | os.O_CREAT | os.O_APPEND,
        0o644,
    )
    try:
        os.write(fd, (line + "\n").encode("utf-8"))
    finally:
        os.close(fd)


def _existing_ids() -> set[str]:
    ids: set[str] = set()
    for row in _read_lines():
        if row.get("kind") == "register":
            ids.add(row["id"])
    return ids


def _last_registration(entry_id: str) -> dict[str, Any] | None:
    match: dict[str, Any] | None = None
    for row in _read_lines():
        if row.get("kind") == "register" and row.get("id") == entry_id:
            match = row
    return match


def _last_score(entry_id: str) -> dict[str, Any] | None:
    match: dict[str, Any] | None = None
    for row in _read_lines():
        if row.get("kind") == "score" and row.get("id") == entry_id:
            match = row
    return match


def _score_history(entry_id: str) -> list[dict[str, Any]]:
    return [
        row for row in _read_lines()
        if row.get("kind") == "score" and row.get("id") == entry_id
    ]


def _validate_register(record: dict[str, Any]) -> None:
    missing = [f for f in REQUIRED_REGISTER_FIELDS if f not in record or record[f] in ("", None)]
    if missing:
        _die(2, f"missing required fields: {missing}")
    if record["direction"] not in VALID_DIRECTIONS:
        _die(2, f"direction must be one of {sorted(VALID_DIRECTIONS)}")
    if record["signal_available"] not in VALID_SIGNAL:
        _die(2, f"signal_available must be one of {sorted(VALID_SIGNAL)}")
    mag = record["magnitude"]
    if not isinstance(mag, dict):
        _die(2, "magnitude must be a JSON object with value/unit/tolerance")
    for k in ("value", "unit", "tolerance"):
        if k not in mag:
            _die(2, f"magnitude missing field {k!r}")
    if not isinstance(mag["value"], (int, float)):
        _die(2, "magnitude.value must be numeric")
    if not isinstance(mag["tolerance"], (int, float)):
        _die(2, "magnitude.tolerance must be numeric")
    if not isinstance(mag["unit"], str) or not mag["unit"].strip():
        _die(2, "magnitude.unit must be a non-empty string")
    for list_field in ("at_risk", "predicted_fixes"):
        if list_field in record and not isinstance(record[list_field], list):
            _die(2, f"{list_field} must be a list")


def cmd_register(args: argparse.Namespace) -> None:
    try:
        magnitude = json.loads(args.magnitude)
    except json.JSONDecodeError as exc:
        _die(2, f"magnitude is not valid JSON: {exc.msg}")
    record = {
        "kind": "register",
        "id": args.id,
        "ts": _iso_utc_now(),
        "actor": args.actor,
        "change_ref": args.change_ref,
        "what_changes": args.what_changes,
        "metric": args.metric,
        "direction": args.direction,
        "magnitude": magnitude,
        "falsifier": args.falsifier,
        "proxy": args.proxy,
        "proxy_distance": args.proxy_distance,
        "signal_available": args.signal_available,
        "at_risk": args.at_risk or [],
        "predicted_fixes": args.predicted_fix or [],
    }
    _validate_register(record)
    if record["id"] in _existing_ids():
        _die(5, f"id {record['id']!r} already registered; pick a fresh one")
    _append(record)
    print(json.dumps({"registered": record["id"]}))


def cmd_score(args: argparse.Namespace) -> None:
    reg = _last_registration(args.id)
    if reg is None:
        _die(4, f"no registration for id {args.id!r}")
    if args.status not in VALID_STATUS:
        _die(2, f"status must be one of {sorted(VALID_STATUS)}")
    # STRUCTURAL RULE: an unmeasurable_here prediction cannot be closed as held.
    if reg["signal_available"] == "unmeasurable_here" and args.status == "held":
        _die(
            3,
            f"id {args.id!r} declared signal_available=unmeasurable_here at "
            "registration; it cannot be scored 'held' from this host. Add the "
            "measuring host and re-score, or close as 'blocked'.",
        )
    record = {
        "kind": "score",
        "id": args.id,
        "ts": _iso_utc_now(),
        "scorer": args.scorer,
        "status": args.status,
        "observed": args.observed,
        "proxy_used": args.proxy_used or reg["proxy"],
    }
    _append(record)
    print(json.dumps({"scored": args.id, "status": args.status, "proxy_used": record["proxy_used"]}))


def _fold_status(entry_id: str) -> dict[str, Any]:
    reg = _last_registration(entry_id)
    scores = _score_history(entry_id)
    verdict = "open"
    consec_failed = 0
    for s in scores:
        if s["status"] == "failed":
            consec_failed += 1
        else:
            consec_failed = 0
    if scores:
        latest = scores[-1]["status"]
        if latest == "held":
            verdict = "held"
        elif latest == "blocked":
            verdict = "blocked"
        elif latest == "failed":
            verdict = "failed_once" if consec_failed == 1 else "failed_twice_revert"
    return {
        "id": entry_id,
        "verdict": verdict,
        "signal_available": reg["signal_available"] if reg else None,
        "consecutive_failures": consec_failed,
        "score_count": len(scores),
        "last_score": scores[-1] if scores else None,
        "registration": reg,
    }


def cmd_report(_args: argparse.Namespace) -> None:
    ids = sorted({row["id"] for row in _read_lines() if row.get("kind") == "register"})
    payload = {
        "ledger_path": str(LEDGER_PATH),
        "generated_at": _iso_utc_now(),
        "entries": [_fold_status(i) for i in ids],
    }
    payload["summary"] = {
        "total": len(payload["entries"]),
        "held": sum(1 for e in payload["entries"] if e["verdict"] == "held"),
        "failed_once": sum(1 for e in payload["entries"] if e["verdict"] == "failed_once"),
        "failed_twice_revert": sum(
            1 for e in payload["entries"] if e["verdict"] == "failed_twice_revert"
        ),
        "blocked": sum(1 for e in payload["entries"] if e["verdict"] == "blocked"),
        "open": sum(1 for e in payload["entries"] if e["verdict"] == "open"),
    }
    print(json.dumps(payload, indent=2, sort_keys=True))


def cmd_show(args: argparse.Namespace) -> None:
    fold = _fold_status(args.id)
    if fold["registration"] is None:
        _die(4, f"no registration for id {args.id!r}")
    print(json.dumps(fold, indent=2, sort_keys=True))


def cmd_verdicts(_args: argparse.Namespace) -> None:
    ids = sorted({row["id"] for row in _read_lines() if row.get("kind") == "register"})
    for i in ids:
        f = _fold_status(i)
        print(json.dumps({"id": i, "verdict": f["verdict"], "signal": f["signal_available"]}, sort_keys=True))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ledger", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    reg = sub.add_parser("register", help="Append a new prediction record.")
    reg.add_argument("--id", required=True)
    reg.add_argument("--actor", required=True)
    reg.add_argument("--change-ref", required=True, dest="change_ref")
    reg.add_argument("--what-changes", required=True, dest="what_changes")
    reg.add_argument("--metric", required=True)
    reg.add_argument("--direction", required=True, choices=sorted(VALID_DIRECTIONS))
    reg.add_argument(
        "--magnitude",
        required=True,
        help='JSON object: {"value": <number>, "unit": "<str>", "tolerance": <number>}',
    )
    reg.add_argument("--falsifier", required=True)
    reg.add_argument("--proxy", required=True)
    reg.add_argument("--proxy-distance", required=True, dest="proxy_distance")
    reg.add_argument("--signal-available", required=True, dest="signal_available", choices=sorted(VALID_SIGNAL))
    reg.add_argument("--at-risk", action="append", default=[], dest="at_risk", help="Repeatable.")
    reg.add_argument("--predicted-fix", action="append", default=[], dest="predicted_fix", help="Repeatable.")
    reg.set_defaults(func=cmd_register)

    sc = sub.add_parser("score", help="Attach an outcome to a prediction.")
    sc.add_argument("--id", required=True)
    sc.add_argument("--scorer", required=True)
    sc.add_argument("--status", required=True, choices=sorted(VALID_STATUS))
    sc.add_argument("--observed", required=True)
    sc.add_argument("--proxy-used", default=None, dest="proxy_used")
    sc.set_defaults(func=cmd_score)

    rep = sub.add_parser("report", help="Emit machine-readable status.")
    rep.set_defaults(func=cmd_report)

    sh = sub.add_parser("show", help="Dump one entry by id.")
    sh.add_argument("--id", required=True)
    sh.set_defaults(func=cmd_show)

    vv = sub.add_parser("verdicts", help="One line per entry with current verdict.")
    vv.set_defaults(func=cmd_verdicts)

    return p


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
