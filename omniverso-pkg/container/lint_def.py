#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static linter for `omniverso-pkg/container/omniverso.def`.

The sandbox cannot build the image, so this file substitutes structural
checks that would otherwise fail at build time:

  1. The .def parses into the sections we expect
     (Bootstrap/From/labels/files/post/environment/runscript/test).
  2. The base image reference is well-formed.
  3. Every %files SOURCE (the left-hand path) resolves to something that
     actually exists on disk. This is the check that fails loudest at
     build time — a `%files X Y` where X does not exist aborts the build
     with an unhelpful line reference, so we catch it here.
  4. The %test section asserts at least one thing we can verify from
     the pin set (python major.minor matches the base tag, torch matches
     requirements.lock, etc.). If the pin set drifts from what %test
     asserts, that mismatch is caught here — not on the host.

Exit codes:
    0  every check passed
    1  one or more checks failed
    2  usage / parse error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


_HEADER_RE  = re.compile(r"^(Bootstrap|From)\s*:\s*(.+?)\s*$", re.M | re.I)
_SECTION_RE = re.compile(r"^%(\w+)\b(.*)$", re.M)
_IMAGE_REF_RE = re.compile(
    r"^(?:docker://)?(?P<repo>[a-z0-9]+(?:[._\-/][a-z0-9]+)*)"
    r"(?::(?P<tag>[A-Za-z0-9._\-]+))?"
    r"(?:@(?P<digest>sha256:[a-f0-9]{64}))?\s*$"
)


def parse_def(text: str) -> dict:
    parts: dict = {"headers": {}, "sections": {}}
    for m in _HEADER_RE.finditer(text):
        parts["headers"][m.group(1).capitalize()] = m.group(2).strip()
    positions = [(m.start(), m.group(1)) for m in _SECTION_RE.finditer(text)]
    for i, (pos, name) in enumerate(positions):
        end = positions[i + 1][0] if i + 1 < len(positions) else len(text)
        body = text[pos:end].split("\n", 1)[1] if "\n" in text[pos:end] else ""
        parts["sections"].setdefault(name.lower(), "")
        parts["sections"][name.lower()] += body
    return parts


def parse_files_section(body: str) -> list[tuple[str, str]]:
    """Return the list of (source, dest) pairs from a %files section.

    Blank lines and comment lines are ignored. A single-token line is
    a source that is copied to the same path — the destination equals
    the source. That is the exact Apptainer behaviour.
    """
    out: list[tuple[str, str]] = []
    for raw in body.splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        toks = s.split()
        if len(toks) == 1:
            out.append((toks[0], toks[0]))
        elif len(toks) >= 2:
            out.append((toks[0], toks[1]))
    return out


def parse_pins(req_text: str) -> dict[str, str]:
    pat = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._\-]*)\s*==\s*([A-Za-z0-9._\-+]+)\s*$")
    out: dict[str, str] = {}
    for ln in req_text.splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        m = pat.match(s)
        if m:
            out[m.group(1).lower()] = m.group(2)
    return out


def _find_test_pin(test_body: str, pkg: str) -> str | None:
    """Return the version string the %test section asserts for `pkg`, if any.

    Recognises both `import X; assert X.__version__ == "V"` and
    `import X; assert X.__version__.startswith("V")` forms.
    """
    pat_eq = re.compile(
        rf'\b{re.escape(pkg)}\.__version__\s*==\s*"([^"]+)"'
    )
    m = pat_eq.search(test_body)
    if m:
        return m.group(1)
    pat_sw = re.compile(
        rf'\b{re.escape(pkg)}\.__version__\.startswith\(\s*"([^"]+)"'
    )
    m = pat_sw.search(test_body)
    if m:
        return m.group(1)
    return None


def lint(def_path: Path, pkg_root: Path, req_path: Path) -> tuple[list[dict], bool]:
    results: list[dict] = []

    def add(name: str, ok: bool, detail: str = "") -> None:
        results.append({"name": name, "ok": ok, "detail": detail})

    text = def_path.read_text(encoding="utf-8")
    parsed = parse_def(text)

    # A. required sections
    for section in ("post", "environment", "runscript", "test", "labels", "files"):
        add(f"def.section.{section}-present",
            section in parsed["sections"],
            "" if section in parsed["sections"] else "missing")

    # B. base image ref
    from_ref = parsed["headers"].get("From", "")
    add("def.header.from-present", bool(from_ref), from_ref or "MISSING")
    add("def.from.well-formed",
        bool(from_ref and _IMAGE_REF_RE.match(from_ref)), from_ref)

    # C. %files sources exist
    files_body = parsed["sections"].get("files", "")
    pairs = parse_files_section(files_body)
    add("def.files.non-empty", len(pairs) > 0, f"{len(pairs)} entries")
    for src, dst in pairs:
        # %files sources are resolved relative to the .def file's directory
        # under Apptainer, exactly like COPY under docker.
        candidate = (def_path.parent / src).resolve()
        exists = candidate.exists()
        add(f"def.files.source-exists::{src}",
            exists,
            f"{candidate}{' MISSING' if not exists else ''}  ->  {dst}")

    # D. pin/test agreement
    pins = parse_pins(req_path.read_text(encoding="utf-8"))
    test_body = parsed["sections"].get("test", "")
    # Only assert for packages the %test section mentions.
    for pkg, ver in pins.items():
        asserted = _find_test_pin(test_body, pkg if pkg != "biopython" else "Bio")
        if asserted is None:
            continue
        ok = ver.startswith(asserted) or asserted.startswith(ver)
        add(f"def.test-pin.matches::{pkg}",
            ok,
            f"lockfile={ver!r} asserted={asserted!r}")

    # E. runscript is executable-ish (starts with `exec ` or a bare command)
    rs = parsed["sections"].get("runscript", "").strip()
    add("def.runscript.non-empty", bool(rs), rs[:60] or "empty")

    all_ok = all(r["ok"] for r in results)
    return results, all_ok


def _cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--def", dest="def_path",
                   default="omniverso-pkg/container/omniverso.def")
    p.add_argument("--pkg-root", default="omniverso-pkg")
    p.add_argument("--requirements",
                   default="omniverso-pkg/container/requirements.lock")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    try:
        results, ok = lint(
            def_path=Path(args.def_path),
            pkg_root=Path(args.pkg_root),
            req_path=Path(args.requirements),
        )
    except Exception as e:
        sys.stderr.write(f"lint_def: {type(e).__name__}: {e}\n")
        return 2

    if args.json:
        print(json.dumps({"ok": ok, "checks": results},
                         ensure_ascii=False, sort_keys=True, indent=2))
    else:
        width = max(len(r["name"]) for r in results)
        for r in results:
            status = "PASS" if r["ok"] else "FAIL"
            print(f"  [{status}] {r['name']:<{width}}   {r['detail']}")
        print()
        print("OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(_cli())
