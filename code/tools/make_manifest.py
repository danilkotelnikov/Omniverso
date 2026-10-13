#!/usr/bin/env python3
"""Write a SHA-256 index (MANIFEST.sha256 and MANIFEST.json) for a set of directory trees.

Purpose: give a code package a checkable list of its files.

Inputs: one or more roots (directories, relative to `--base`), the base directory
(default: the repository root, two levels above this file) and an output directory.

Outputs, in the output directory:
    MANIFEST.sha256   one line per file, `<sha256>  <path>`; the format `sha256sum -c` reads
    MANIFEST.json     {"schema_version", "algorithm", "roots", "files": [{"path", "bytes", "sha256"}]}

Invariants:
  * Paths are relative to `--base`, use `/` and are sorted as text, so the output does
    not depend on the operating system or on directory order.
  * Files are hashed as raw bytes. Nothing in the output depends on time or on the machine.
  * Excluded: any file below a `__pycache__`, `.pytest_cache`, `out` or `runs` directory,
    `*.pyc` files and `*.docx` files. The two output files are never listed.
  * Excluded: any file below a storage root that lies inside the base (the directories named by
    `OMNIVERSO_ALLOWED_ROOT` and `OMNIVERSO_ROOT`), so run output never enters a package. A
    storage root that contains the base (a checkout on the node's storage disk) excludes nothing.
  * A root that does not exist or lies outside the base is an error.

Example:
    py -3 code/tools/make_manifest.py --out manuscript/build/out code manuscript/figures/src
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

EXCLUDED_DIRS = frozenset({"__pycache__", ".pytest_cache", "out", "runs"})
EXCLUDED_SUFFIXES = frozenset({".pyc", ".docx"})
MANIFEST_NAMES = ("MANIFEST.sha256", "MANIFEST.json")
DEFAULT_BASE = Path(__file__).resolve().parents[2]


def is_excluded(rel: Path) -> bool:
    """True if a path relative to the base is excluded from the index."""
    return (
        any(part in EXCLUDED_DIRS for part in rel.parts[:-1])
        or rel.suffix in EXCLUDED_SUFFIXES
        or rel.name in MANIFEST_NAMES
    )


def storage_roots_inside(base: Path) -> list[Path]:
    """Storage roots named in the environment that lie strictly inside `base` (resolved)."""
    found = []
    for name in ("OMNIVERSO_ALLOWED_ROOT", "OMNIVERSO_ROOT"):
        value = os.environ.get(name)
        if (
            value
            and Path(value).resolve() != base
            and Path(value).resolve().is_relative_to(base)
        ):
            found.append(Path(value).resolve())
    return found


def collect(base: Path, roots: list[str]) -> list[Path]:
    """Return the sorted relative paths of all included files below the roots."""
    base = base.resolve()
    storage = storage_roots_inside(base)
    found: set[Path] = set()
    for root in roots:
        top = (base / root).resolve()
        if not top.is_dir() or not top.is_relative_to(base):
            raise ValueError(f"root is not a directory inside the base: {root}")
        for path in top.rglob("*"):
            rel = path.relative_to(base)
            if (
                path.is_file()
                and not is_excluded(rel)
                and not any(path.is_relative_to(s) for s in storage)
            ):
                found.add(rel)
    return sorted(found, key=lambda p: p.as_posix())


def build_entries(base: Path, files: list[Path]) -> list[dict]:
    """Return {"path", "bytes", "sha256"} for each relative path, in the given order."""
    entries = []
    for rel in files:
        data = (base / rel).read_bytes()
        entries.append(
            {
                "path": rel.as_posix(),
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
    return entries


def render_sha256(entries: list[dict]) -> str:
    """Text of MANIFEST.sha256: one `<sha256>  <path>` line per entry."""
    return "".join(f"{e['sha256']}  {e['path']}\n" for e in entries)


def render_json(entries: list[dict], roots: list[str]) -> str:
    """Text of MANIFEST.json: sorted keys, two-space indent, final newline."""
    doc = {
        "schema_version": "manifest/1",
        "algorithm": "sha256",
        "roots": sorted(roots),
        "files": entries,
    }
    return json.dumps(doc, indent=2, sort_keys=True) + "\n"


def write_manifest(
    out_dir: Path, entries: list[dict], roots: list[str]
) -> tuple[Path, Path]:
    """Write both index files (LF line endings) and return their paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    sha_path, json_path = (out_dir / n for n in MANIFEST_NAMES)
    sha_path.write_bytes(render_sha256(entries).encode("utf-8"))
    json_path.write_bytes(render_json(entries, roots).encode("utf-8"))
    return sha_path, json_path


def main(argv: list[str] | None = None) -> int:
    """Command line: index the roots, write the two files; exit code 2 for a bad root."""
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("roots", nargs="+", help="directories relative to --base")
    p.add_argument("--base", type=Path, default=DEFAULT_BASE, help="repository root")
    p.add_argument(
        "--out", type=Path, required=True, help="directory for the two index files"
    )
    args = p.parse_args(argv)
    try:
        files = collect(args.base, args.roots)
    except ValueError as exc:
        sys.stderr.write(f"{exc}\n")
        return 2
    entries = build_entries(args.base.resolve(), files)
    sha_path, json_path = write_manifest(args.out, entries, args.roots)
    print(f"{len(entries)} files indexed; wrote {sha_path} and {json_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
