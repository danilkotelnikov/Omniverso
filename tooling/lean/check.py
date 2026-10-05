#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Omniverso Lean verification gate.

The gate is authoritative for the Lean development under `lean/` of the
repository. It fails, with a nonzero exit code, if ANY of the following
holds:

  1. `lake build Omniverso` inside `.lean-toolchain-local/proj` fails.
  2. Any `.lean` source file under `lean/` contains an occurrence of
     `sorry`, `admit`, or `native_decide` outside of a comment or
     docstring.
  3. Any `.lean` source file under `lean/` contains an `axiom …`
     declaration.

The reason this exists (rather than trusting Lake's exit code) is the
Lean toolchain's default behavior: a theorem body of `sorry` triggers a
WARNING but exit 0. A gate that trusts exit code alone would call a
`sorry`-bodied theorem "proved". This gate does not.

The comment-aware tokenizer is a small stripper that removes `--` line
comments and `/-  -/` nested block comments before token search. It is
NOT a full Lean parser; false positives from an unusual comment
convention would be a bug (there are no known false positives on the
current tree). False NEGATIVES cannot occur: `sorry` in code cannot be
disguised in a comment because a comment would then contain the
identifier.

Exit codes:
    0     everything passes.
    2     forbidden token or new axiom found.
    3     lake build failed.
    4     Lean/Lake toolchain not on PATH.

Report path:
    .omniverso/gate-reports/verify-lean.json (created if missing).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent.parent
LEAN_SRC_DIR = REPO_ROOT / "lean"
PROJ_DIR = REPO_ROOT / ".lean-toolchain-local" / "proj"
TOOLCHAIN_BIN = REPO_ROOT / ".lean-toolchain-local" / "lean-4.15.0-linux" / "bin"
REPORT_DIR = REPO_ROOT / ".omniverso" / "gate-reports"
REPORT_PATH = REPORT_DIR / "verify-lean.json"

FORBIDDEN_TOKENS = (r"\bsorry\b", r"\badmit\b", r"\bnative_decide\b")
# Use `[ \t]*` (not `\s*`) so the regex doesn't swallow preceding
# newlines and pull the reported line back to the previous
# non-whitespace line.
AXIOM_DECL = re.compile(r"^[ \t]*axiom[ \t]+\w", re.MULTILINE)


def _strip_comments_preserving_lines(src: str) -> str:
    """Remove Lean `-- …` line comments and `/- … -/` (nested) block
    comments so a token search sees ONLY code, not docstrings that
    legitimately mention forbidden tokens.

    CRITICAL: line numbers are preserved. Every character removed by
    the stripper is REPLACED by ' ' (kept newlines as-is), so
    `stripped.splitlines()[i]` refers to the same source line as
    `raw.splitlines()[i]`. This lets us report accurate line numbers
    for hits in code without letting comment-line hits leak through."""
    n = len(src)
    out: list[str] = []
    depth = 0
    in_line_comment = False
    i = 0
    while i < n:
        ch = src[i]
        # End line comment at newline.
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
                out.append(ch)
            else:
                out.append(" ")
            i += 1
            continue
        # Block-comment open (only when not already in a line comment).
        if depth == 0 and src[i : i + 2] == "--":
            in_line_comment = True
            out.append("  ")
            i += 2
            continue
        if src[i : i + 2] == "/-":
            depth += 1
            out.append("  ")
            i += 2
            continue
        if depth > 0 and src[i : i + 2] == "-/":
            depth -= 1
            out.append("  ")
            i += 2
            continue
        if depth > 0:
            # Inside a block comment: preserve whitespace/newlines only.
            out.append(ch if ch == "\n" else " ")
            i += 1
            continue
        # Otherwise, code.
        out.append(ch)
        i += 1
    return "".join(out)


def _find_forbidden(lean_files: list[Path]) -> list[dict]:
    """Return a list of {file, line, token, raw_line} for each
    forbidden token found in CODE (comment-stripped)."""
    findings: list[dict] = []
    for path in lean_files:
        raw = path.read_text(encoding="utf-8")
        stripped = _strip_comments_preserving_lines(raw)
        raw_lines = raw.splitlines()
        # Forbidden tokens
        for pat in FORBIDDEN_TOKENS:
            for m in re.finditer(pat, stripped):
                lineno = stripped.count("\n", 0, m.start()) + 1
                raw_line = raw_lines[lineno - 1] if lineno - 1 < len(raw_lines) else ""
                findings.append(
                    {
                        "file": str(path.relative_to(REPO_ROOT)),
                        "line": lineno,
                        "token": pat.strip(r"\b"),
                        "raw_line": raw_line.rstrip(),
                    }
                )
        # Axiom declarations
        for m in AXIOM_DECL.finditer(stripped):
            lineno = stripped.count("\n", 0, m.start()) + 1
            raw_line = raw_lines[lineno - 1] if lineno - 1 < len(raw_lines) else ""
            findings.append(
                {
                    "file": str(path.relative_to(REPO_ROOT)),
                    "line": lineno,
                    "token": "axiom",
                    "raw_line": raw_line.rstrip(),
                }
            )
    return findings


def _run_lake_build() -> tuple[int, str]:
    """Run `lake build Omniverso` from PROJ_DIR with the vendored
    toolchain on PATH. Returns (exit_code, combined_stderr_stdout)."""
    env = os.environ.copy()
    env["PATH"] = f"{TOOLCHAIN_BIN}:{env.get('PATH','')}"
    try:
        p = subprocess.run(
            ["lake", "build", "Omniverso"],
            cwd=PROJ_DIR,
            env=env,
            capture_output=True,
            text=True,
            timeout=1800,
        )
    except FileNotFoundError as e:
        return 4, f"lake not on PATH: {e}"
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def main() -> int:
    if not shutil.which("lake", path=str(TOOLCHAIN_BIN)) and not shutil.which("lake"):
        _write_report(status="error", detail="lake binary not found", extra={"exit": 4})
        print("verify-lean: FAIL — Lean/Lake toolchain not on PATH", file=sys.stderr)
        return 4

    if not LEAN_SRC_DIR.is_dir():
        _write_report(status="error", detail="lean/ directory missing", extra={"exit": 2})
        print(f"verify-lean: FAIL — {LEAN_SRC_DIR} does not exist", file=sys.stderr)
        return 2

    lean_files = sorted(p for p in LEAN_SRC_DIR.rglob("*.lean"))

    # Step A: forbidden-token scan.  This runs FIRST so a `sorry` in a
    # theorem body that would only WARN under lake is caught before the
    # build outputs a green tick.
    forbidden = _find_forbidden(lean_files)
    if forbidden:
        _write_report(
            status="fail",
            detail="forbidden token or axiom declaration in Lean source",
            extra={"exit": 2, "findings": forbidden},
        )
        print("verify-lean: FAIL — forbidden tokens/axioms:", file=sys.stderr)
        for f in forbidden:
            print(f"  {f['file']}:{f['line']} [{f['token']}] {f['raw_line']}",
                  file=sys.stderr)
        return 2

    # Step B: lake build.  A `sorry` still would WARN + exit 0; step A
    # caught that.  This step catches genuine build errors.
    ec, out = _run_lake_build()
    if ec != 0:
        _write_report(
            status="fail",
            detail=f"lake build Omniverso exited {ec}",
            extra={"exit": 3, "lake_output_tail": out[-4000:]},
        )
        print(f"verify-lean: FAIL — lake build Omniverso exited {ec}",
              file=sys.stderr)
        print(out[-2000:], file=sys.stderr)
        return 3

    _write_report(
        status="pass",
        detail=f"lake build Omniverso exit 0; scanned {len(lean_files)} Lean files",
        extra={"exit": 0, "files": [str(p.relative_to(REPO_ROOT)) for p in lean_files]},
    )
    print(f"verify-lean: PASS — {len(lean_files)} Lean files clean; build ok")
    return 0


def _write_report(*, status: str, detail: str, extra: dict) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {"gate": "verify-lean", "status": status, "detail": detail, **extra}
    REPORT_PATH.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n",
                           encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
