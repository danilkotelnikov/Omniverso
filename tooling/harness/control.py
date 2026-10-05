#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harness outer loop.

Adapts Algorithm 1 of arXiv 2604.25850 (Agentic Harness Engineering) to a
science pipeline that has no cheap self-rerunnable benchmark. The paper's
outer loop rolls out on Terminal-Bench 2, attributes prior manifest entries
against observed pass@1 deltas, then reverts entries whose predictions failed
before evolving. This tool implements that decision layer over the local
`harness-ledger.jsonl`:

  1. read every entry that has been registered but not held,
  2. for entries whose most recent two scores are both `failed`, emit the
     exact `git revert` / `git checkout` command that undoes the referenced
     change,
  3. never call a deletion verb. `rm`, `unlink`, `rmdir`, and
     `shutil.rmtree` do not appear anywhere in this tool; a self-check at
     start-up refuses to run if it finds them in this file or in
     `ledger.py`. Component observability (paper §3, pillar 1) is the paper's
     structural guarantee that edits are file-level-revertible; this local
     guard is the mechanical analogue for our filesystem discipline.

Subcommands
-----------

    review     Print machine-readable review of every open ledger entry.
    revert-plan Emit the (revert command, entry) pairs the ledger would
               execute if this loop had authority to. The tool NEVER
               executes them; the user runs them.
    proxy-note Print a human-readable line stating which proxy each
               registration will be scored against, and the proxy_distance.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
LEDGER_PATH = REPO_ROOT / "harness-ledger.jsonl"
LEDGER_TOOL = Path(__file__).resolve().parent / "ledger.py"
THIS_FILE = Path(__file__).resolve()

BANNED_VERBS = (
    r"\brm\s+-",
    r"\bshutil\s*\.\s*rmtree\b",
    r"\bos\s*\.\s*unlink\b",
    r"\bPath\s*\.\s*unlink\b",
    r"\.\s*unlink\s*\(",
    r"\bos\s*\.\s*remove\b",
    r"\bos\s*\.\s*rmdir\b",
    r"\bsubprocess\.[^(]*\(\s*\[?\s*['\"]rm['\"]",
)


def _strip_comments_and_strings(source: str) -> str:
    """Return `source` with comments, all string literals, and the
    `BANNED_VERBS` list itself replaced by placeholders. This is what the
    deletion-verb guard scans: we want to catch real code, not docstring
    mentions of the very verbs the guard rejects.

    The tokenize module gives us this cleanly: STRING and COMMENT tokens are
    replaced by a single-space of the same conceptual weight. Everything else
    passes through as-is.
    """
    import io
    import tokenize

    # Handle Python 3.10 (no FSTRING_* tokens) and 3.12+ (has them).
    string_like_types = {tokenize.STRING, tokenize.COMMENT}
    for attr in ("FSTRING_START", "FSTRING_MIDDLE", "FSTRING_END"):
        maybe = getattr(tokenize, attr, None)
        if maybe is not None:
            string_like_types.add(maybe)
    layout_types = {
        tokenize.NEWLINE, tokenize.NL, tokenize.INDENT,
        tokenize.DEDENT, tokenize.ENCODING, tokenize.ENDMARKER,
    }

    scrubbed_parts: list[str] = []
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except tokenize.TokenizeError:
        return source
    for tok in toks:
        if tok.type in string_like_types:
            scrubbed_parts.append(" ")
        elif tok.type in layout_types:
            scrubbed_parts.append("\n" if tok.type in (tokenize.NEWLINE, tokenize.NL) else "")
        else:
            scrubbed_parts.append(tok.string + " ")
    out = "".join(scrubbed_parts)
    # Also mask the BANNED_VERBS literal list itself, so the tuple of pattern
    # strings on top of this file is not counted against the guard.
    out = re.sub(r"BANNED_VERBS\s*=[^\n]*(?:\n\s+[^\n)]*)*\)", "", out, flags=re.DOTALL)
    return out


def _guard_no_deletion() -> None:
    """Refuse to run if a deletion verb appears in the executable code of this
    tool. This is the structural analogue of AHE's file-level revertibility
    (paper §3, pillar 1). The revert path must emit `git revert` /
    `git checkout`, never a filesystem delete.

    We scan the AST-carrying part of the source only — comments and string
    literals are stripped first — so this docstring's mention of the verbs
    below does not count.
    """
    banned = re.compile("|".join(BANNED_VERBS))
    for src in (THIS_FILE, LEDGER_TOOL):
        if not src.exists():
            continue
        raw = src.read_text(encoding="utf-8")
        stripped = _strip_comments_and_strings(raw)
        m = banned.search(stripped)
        if m:
            sys.stderr.write(
                f"control.py refuses to run: deletion verb {m.group(0)!r} "
                f"present in {src.name}. The AHE-adapted control layer must "
                "route removals through git, not through filesystem deletes.\n"
            )
            sys.exit(6)


def _read_ledger() -> list[dict[str, Any]]:
    if not LEDGER_PATH.exists():
        return []
    out: list[dict[str, Any]] = []
    for lineno, raw in enumerate(LEDGER_PATH.read_text(encoding="utf-8").splitlines(), 1):
        raw = raw.strip()
        if not raw:
            continue
        try:
            out.append(json.loads(raw))
        except json.JSONDecodeError as exc:
            sys.stderr.write(f"ledger corrupt at line {lineno}: {exc.msg}\n")
            sys.exit(2)
    return out


def _entries() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for row in _read_ledger():
        if row.get("kind") == "register":
            out[row["id"]] = {"registration": row, "scores": []}
    for row in _read_ledger():
        if row.get("kind") == "score":
            entry = out.get(row["id"])
            if entry is not None:
                entry["scores"].append(row)
    return out


def _classify(entry: dict[str, Any]) -> str:
    scores = entry["scores"]
    if not scores:
        return "open"
    last = scores[-1]["status"]
    if last == "held":
        return "held"
    if last == "blocked":
        return "blocked"
    # last == failed
    if len(scores) >= 2 and scores[-2]["status"] == "failed":
        return "failed_twice_revert"
    return "failed_once"


def _revert_command(change_ref: str) -> str:
    """Emit the exact command to undo a change. Never a delete verb.

    Committed changes → `git revert <sha> --no-edit` (the paper's file-level
    revert; keeps history honest).
    Unstaged / staged-only → `git checkout -- <files>` or `git restore <files>`
    to undo in the working tree; the operator supplies the file list.
    """
    ref = change_ref.strip()
    if ref == "unstaged":
        return "# unstaged change — run: git restore -- <files>  (or git checkout -- <files>)"
    # A sha, branch, or tag: use git revert.
    return f"git revert {ref} --no-edit"


def cmd_review(_args: argparse.Namespace) -> None:
    payload = {"entries": []}
    for entry_id, entry in sorted(_entries().items()):
        verdict = _classify(entry)
        row = {
            "id": entry_id,
            "verdict": verdict,
            "signal_available": entry["registration"]["signal_available"],
            "proxy": entry["registration"]["proxy"],
            "proxy_distance": entry["registration"]["proxy_distance"],
            "change_ref": entry["registration"]["change_ref"],
            "score_history": [
                {"ts": s["ts"], "status": s["status"], "observed": s["observed"]}
                for s in entry["scores"]
            ],
        }
        if verdict == "failed_twice_revert":
            row["revert_command"] = _revert_command(entry["registration"]["change_ref"])
            row["revert_reason"] = (
                "prediction failed on two consecutive scoring rounds; "
                "under the AHE contract this edit is a rejected hypothesis"
            )
        payload["entries"].append(row)
    payload["revert_orders"] = [
        {"id": e["id"], "command": e["revert_command"], "change_ref": e["change_ref"]}
        for e in payload["entries"]
        if "revert_command" in e
    ]
    print(json.dumps(payload, indent=2, sort_keys=True))


def cmd_revert_plan(_args: argparse.Namespace) -> None:
    revert_orders = []
    for entry_id, entry in sorted(_entries().items()):
        if _classify(entry) == "failed_twice_revert":
            revert_orders.append(
                {
                    "id": entry_id,
                    "change_ref": entry["registration"]["change_ref"],
                    "what_changes": entry["registration"]["what_changes"],
                    "command": _revert_command(entry["registration"]["change_ref"]),
                }
            )
    print(json.dumps({"revert_orders": revert_orders}, indent=2, sort_keys=True))


def cmd_proxy_note(_args: argparse.Namespace) -> None:
    for entry_id, entry in sorted(_entries().items()):
        r = entry["registration"]
        print(
            json.dumps(
                {
                    "id": entry_id,
                    "signal_available": r["signal_available"],
                    "proxy": r["proxy"],
                    "proxy_distance": r["proxy_distance"],
                    "falsifier": r["falsifier"],
                },
                sort_keys=True,
            )
        )


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="control", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("review", help="Machine-readable review of every open entry.").set_defaults(func=cmd_review)
    sub.add_parser("revert-plan", help="Emit the revert commands the loop would order.").set_defaults(func=cmd_revert_plan)
    sub.add_parser("proxy-note", help="Print proxy + proxy_distance per entry.").set_defaults(func=cmd_proxy_note)
    return p


def main(argv: list[str] | None = None) -> None:
    _guard_no_deletion()
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
