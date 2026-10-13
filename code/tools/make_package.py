#!/usr/bin/env python3
"""Build the deterministic code package ZIP.

Purpose: pack the code, the figure sources and the document build scripts into one
archive whose bytes depend only on the file contents.

Input: an output directory. The roots are fixed:
    code/   manuscript/figures/src/   manuscript/build/
relative to the repository root (`--base`, default: two levels above this file).
The exclusions are those of `make_manifest.py` (`__pycache__`, `.pytest_cache`, `*.pyc`,
`out/` and `runs/` directories, files under a storage root inside the repository, `*.docx`).

Output: `<out dir>/Omniverso code package.zip` with these entries:
    MANIFEST.json, MANIFEST.sha256   the index of every other entry (see make_manifest.py)
    <path relative to the repository root>   one entry per file
The same two index files are written next to the archive. The command prints the
archive's SHA-256 and its entry count.

Invariants: entries are sorted by name; every entry has the time 2026-10-11 00:00:00,
Unix as the creating system, mode 0644, no extra field and the same compression
level; no directory entries. Two runs over the same files give the same bytes on the
same Python and zlib build (deflate output can differ between zlib versions; the
index files, not the archive hash, are the cross-machine check).

Example:
    py -3 code/tools/make_package.py manuscript/build/out
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_manifest as mm  # noqa: E402

ROOTS = ["code", "manuscript/figures/src", "manuscript/build"]
ARCHIVE_NAME = "Omniverso code package.zip"
FIXED_TIME = (2026, 10, 11, 0, 0, 0)
COMPRESSION_LEVEL = 9


def _info(name: str) -> zipfile.ZipInfo:
    """Archive entry header with the fixed time, creator, mode and compression."""
    info = zipfile.ZipInfo(name, date_time=FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3  # Unix, so the mode below is read as written
    info.external_attr = 0o100644 << 16
    info.extra = b""
    return info


def build(base: Path, out_dir: Path) -> tuple[Path, str, int]:
    """Write the archive and the index files; return (archive path, SHA-256, entry count)."""
    base = base.resolve()
    files = mm.collect(base, ROOTS)
    entries = mm.build_entries(base, files)
    members = {
        mm.MANIFEST_NAMES[1]: mm.render_json(entries, ROOTS).encode("utf-8"),
        mm.MANIFEST_NAMES[0]: mm.render_sha256(entries).encode("utf-8"),
    }
    members.update({e["path"]: (base / e["path"]).read_bytes() for e in entries})

    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / ARCHIVE_NAME
    partial = target.with_name(target.name + ".part")
    with zipfile.ZipFile(partial, "w") as zf:
        for name in sorted(members):
            zf.writestr(_info(name), members[name], compresslevel=COMPRESSION_LEVEL)
    os.replace(partial, target)
    mm.write_manifest(out_dir, entries, ROOTS)
    return target, hashlib.sha256(target.read_bytes()).hexdigest(), len(members)


def main(argv: list[str] | None = None) -> int:
    """Command line: build the archive in `out_dir`, print its path, SHA-256 and entry count."""
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("out_dir", type=Path, help="directory that receives the archive")
    p.add_argument("--base", type=Path, default=mm.DEFAULT_BASE, help="repository root")
    args = p.parse_args(argv)
    try:
        path, digest, count = build(args.base, args.out_dir)
    except ValueError as exc:
        sys.stderr.write(f"{exc}\n")
        return 2
    print(f"{path}\nSHA-256: {digest}\nentries: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
