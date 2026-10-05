#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wrap the writing-guard so the section-scope prose gate is one call.

Enumerates every markdown file under the 15 authored v12 sections and
runs ``tooling/prose/prose_guard.py --min-severity error --json``
against them. Section names contain spaces, so the file list is built in
Python rather than the shell. Exit code is 0 when zero errors are
reported by the guard, 1 otherwise.

The guard was copied unchanged from ``_rewrite/tooling/prose/prose_guard.py``
on 2026-10-05; the ``_rewrite`` copy stays until the rewrite lands. The
guard's default ``--repo-root`` counts three directory levels up from its
own file, which is right for ``_rewrite/tooling/prose/`` and wrong here,
so the repository root is passed explicitly.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOST_PY = sys.executable
PROSE = str(Path(__file__).resolve().parent / "prose" / "prose_guard.py")

SECTIONS = (
    "Architecture", "Benchmarking", "Biological analysis",
    "Data curation & availability", "Data pre- and postprocessing",
    "Engine", "Error management", "File system", "Formatting",
    "Guidelines", "Hardware", "SaaS", "TUI", "Technical stack", "Workflow",
)


def _files() -> list[str]:
    root = REPO / "documentation"
    files: list[Path] = []
    for s in SECTIONS:
        files.extend(sorted((root / s).rglob("*.md")))
    return [str(p) for p in files]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="run_prose")
    p.add_argument("--json-out", type=Path, default=None,
                   help="write the guard's raw JSON output to this path")
    args = p.parse_args(argv)

    files = _files()
    print(f"scanning {len(files)} markdown files across "
          f"{len(SECTIONS)} sections")
    if not files:
        print("no files found — nothing to check", file=sys.stderr)
        return 2

    proc = subprocess.run(
        [HOST_PY, PROSE, "--min-severity", "error", "--json",
         "--repo-root", str(REPO), *files],
        capture_output=True, text=True,
    )
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(proc.stdout, encoding="utf-8")
    try:
        rows = json.loads(proc.stdout)
    except ValueError:
        print("prose_guard returned non-JSON output", file=sys.stderr)
        print(proc.stderr, file=sys.stderr)
        return 2

    errs = sum(1 for f in rows for x in f.get("findings", [])
               if x.get("severity") == "error")
    warns = sum(1 for f in rows for x in f.get("findings", [])
                if x.get("severity") == "warn")
    files_with_err = [(f["path"], sum(1 for x in f.get("findings", [])
                                       if x.get("severity") == "error"))
                      for f in rows]
    files_with_err = [(p, n) for p, n in files_with_err if n > 0]

    print(f"files checked  : {len(rows)}")
    print(f"prose errors   : {errs}")
    print(f"prose warnings : {warns}")
    if files_with_err:
        print("files with errors:")
        for path, n in files_with_err:
            print(f"  {n:>3}  {path}")
    return 0 if errs == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
