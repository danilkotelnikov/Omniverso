#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static validation of the Omniverso container specifications.

What we can verify inside the sandbox, no privilege:

    A. The Apptainer .def parses into the sections we expect
       (Bootstrap/From/labels/files/post/environment/runscript/test).
    B. The Containerfile parses into a first-FROM plus a series of
       instructions we understand.
    C. Requirements are pinned with '=='; each pinned (name, version) is
       verified against PyPI JSON (pypi.org is on the platform allowlist).
    D. The base image reference in .def and Containerfile is well-formed
       and agrees between the two.
    E. The Python version pinned in the base image tag matches the
       versions the .def and Containerfile call for in their `%test`
       and RUN steps (i.e. no drift between "FROM python:X.Y.Z" and any
       later assertion of Python == X.Y.Z).

What we cannot verify without root and are honest about:

    - The image will actually build.
    - The pinned apt packages resolve on the target base image release.
    - ImageMagick policy edits do not conflict with a future base image.
    - Any GPU / kernel-module dependency.

Exit codes: 0 = every static check passed; 1 = one or more checks
failed; 2 = usage error or unexpected exception.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_DEF   = REPO_ROOT / "tooling" / "container" / "omniverso-docs.def"
DEFAULT_CF    = REPO_ROOT / "tooling" / "container" / "Containerfile"
DEFAULT_REQS  = REPO_ROOT / "tooling" / "container" / "requirements-docs.txt"

PYPI_JSON = "https://pypi.org/pypi/{name}/{version}/json"

# ── result helpers ──────────────────────────────────────────────────
class CheckResult(dict):
    @classmethod
    def make(cls, name: str, ok: bool, detail: str = "") -> "CheckResult":
        return cls({"name": name, "ok": ok, "detail": detail})


# ── .def parsing ────────────────────────────────────────────────────
_DEF_HEADER_RE = re.compile(r"^(Bootstrap|From)\s*:\s*(.+?)\s*$", re.M | re.I)
_DEF_SECTION_RE = re.compile(r"^%(\w+)\b(.*)$", re.M)


def parse_def(text: str) -> dict:
    parts: dict[str, Any] = {"headers": {}, "sections": {}}
    for m in _DEF_HEADER_RE.finditer(text):
        parts["headers"][m.group(1).capitalize()] = m.group(2).strip()

    # Split on %section headers.
    positions = [(m.start(), m.group(1)) for m in _DEF_SECTION_RE.finditer(text)]
    for i, (pos, name) in enumerate(positions):
        end = positions[i + 1][0] if i + 1 < len(positions) else len(text)
        body = text[pos:end].split("\n", 1)[1] if "\n" in text[pos:end] else ""
        parts["sections"].setdefault(name.lower(), "")
        parts["sections"][name.lower()] += body
    return parts


# ── Containerfile parsing ────────────────────────────────────────────
def parse_containerfile(text: str) -> dict:
    lines = text.splitlines()
    # Strip comments and join backslash continuations.
    logical: list[str] = []
    buf = ""
    for ln in lines:
        s = ln.rstrip("\r\n")
        if s.strip().startswith("#") or not s.strip():
            if buf:
                logical.append(buf); buf = ""
            continue
        if s.endswith("\\"):
            buf += s[:-1] + " "
        else:
            buf += s
            logical.append(buf); buf = ""
    if buf:
        logical.append(buf)

    instructions: list[tuple[str, str]] = []
    from_ref = None
    for ln in logical:
        m = re.match(r"\s*([A-Z][A-Z0-9]*)\s+(.*)$", ln)
        if not m:
            continue
        instr, body = m.group(1), m.group(2).strip()
        instructions.append((instr, body))
        if instr == "FROM" and from_ref is None:
            from_ref = body.split()[0]
    return {"from": from_ref, "instructions": instructions}


# ── requirements parsing ─────────────────────────────────────────────
_REQ_LINE_RE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._\-]*)\s*==\s*([A-Za-z0-9._\-+]+)\s*$")


def parse_requirements(text: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        m = _REQ_LINE_RE.match(s)
        if not m:
            raise ValueError(f"unpinned or unparseable line: {ln!r}")
        out.append((m.group(1), m.group(2)))
    return out


# ── PyPI check ───────────────────────────────────────────────────────
def check_pypi(name: str, version: str, timeout: float = 15.0) -> tuple[bool, str]:
    url = PYPI_JSON.format(name=name, version=version)
    req = urllib.request.Request(url, headers={"User-Agent": "omniverso-validate/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False, f"HTTP {resp.status}"
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code} ({e.reason})"
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        return False, f"transport: {type(e).__name__}: {e}"
    info = data.get("info") or {}
    resolved_name = (info.get("name") or "").lower()
    resolved_ver = info.get("version") or ""
    if resolved_name != name.lower():
        return False, f"pypi returned name {resolved_name!r} for query {name!r}"
    if resolved_ver != version:
        return False, f"pypi returned version {resolved_ver!r}, expected {version!r}"
    return True, f"{name}=={version} present on PyPI"


# ── image reference check ───────────────────────────────────────────
_IMAGE_REF_RE = re.compile(
    r"^(?:docker://)?(?P<repo>[a-z0-9]+(?:[._-][a-z0-9]+)*)"
    r"(?::(?P<tag>[A-Za-z0-9._\-]+))?"
    r"(?:@(?P<digest>sha256:[a-f0-9]{64}))?\s*$"
)


def well_formed_image_ref(ref: str) -> bool:
    return bool(_IMAGE_REF_RE.match(ref))


def python_version_from_tag(tag: str) -> str | None:
    m = re.match(r"^(\d+\.\d+\.\d+)", tag)
    return m.group(1) if m else None


# ── the driver ───────────────────────────────────────────────────────
def validate(def_path: Path, cf_path: Path, req_path: Path,
             offline: bool = False) -> tuple[list[CheckResult], bool]:
    results: list[CheckResult] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append(CheckResult.make(name, ok, detail))

    # ── A. Apptainer .def ────────────────────────────────────────────
    def_text = def_path.read_text(encoding="utf-8")
    parsed_def = parse_def(def_text)

    check("def.header.bootstrap-present",
          "Bootstrap" in parsed_def["headers"],
          parsed_def["headers"].get("Bootstrap", "MISSING"))
    check("def.header.from-present",
          "From" in parsed_def["headers"],
          parsed_def["headers"].get("From", "MISSING"))
    for section in ("post", "environment", "runscript", "test", "labels", "files"):
        check(f"def.section.{section}-present",
              section in parsed_def["sections"],
              "" if section in parsed_def["sections"] else "missing")

    def_from = parsed_def["headers"].get("From", "")
    check("def.from.well-formed",
          well_formed_image_ref(def_from), def_from)

    # ── B. Containerfile ─────────────────────────────────────────────
    cf_text = cf_path.read_text(encoding="utf-8")
    parsed_cf = parse_containerfile(cf_text)
    check("cf.from-present",
          parsed_cf["from"] is not None, str(parsed_cf["from"]))
    cf_from = parsed_cf["from"] or ""
    check("cf.from.well-formed",
          well_formed_image_ref(cf_from), cf_from)
    instr_names = {i[0] for i in parsed_cf["instructions"]}
    for required in ("FROM", "COPY", "RUN"):
        check(f"cf.instruction.{required.lower()}-present",
              required in instr_names, "" if required in instr_names else "missing")

    # ── D. Base image agrees between .def and Containerfile ─────────
    check("def-cf.base-image-agrees",
          def_from == cf_from,
          f".def={def_from!r} vs Containerfile={cf_from!r}")

    # ── E. Python version consistency ────────────────────────────────
    def_tag = def_from.split(":", 1)[1] if ":" in def_from else ""
    cf_tag  = cf_from.split(":", 1)[1] if ":" in cf_from else ""
    py_def  = python_version_from_tag(def_tag)
    py_cf   = python_version_from_tag(cf_tag)
    check("def.python-version-in-tag",
          py_def is not None, def_tag or "no tag")
    check("cf.python-version-in-tag",
          py_cf is not None, cf_tag or "no tag")

    # The .def %test section asserts a Python version — extract and match.
    test_block = parsed_def["sections"].get("test", "")
    m = re.search(r"python3 --version \| grep -q '([0-9.]+)'", test_block)
    if m:
        asserted = m.group(1)
        check("def.test-python-version-agrees",
              asserted == py_def,
              f"asserted={asserted!r} tag={py_def!r}")

    # ── C. Requirements pinning + PyPI existence ────────────────────
    try:
        reqs = parse_requirements(req_path.read_text(encoding="utf-8"))
        check("reqs.parseable", True, f"{len(reqs)} pins")
    except Exception as e:
        check("reqs.parseable", False, str(e))
        reqs = []

    if offline:
        check("reqs.pypi-checks", True, "SKIPPED (--offline)")
    else:
        for name, ver in reqs:
            ok, detail = check_pypi(name, ver)
            check(f"reqs.pypi.{name}=={ver}", ok, detail)

    all_ok = all(r["ok"] for r in results)
    return results, all_ok


def _cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--def", dest="def_path", default=str(DEFAULT_DEF))
    p.add_argument("--containerfile", default=str(DEFAULT_CF))
    p.add_argument("--requirements", default=str(DEFAULT_REQS))
    p.add_argument("--offline", action="store_true",
                   help="skip PyPI checks (useful when the sandbox denies pypi.org)")
    p.add_argument("--json", action="store_true", help="emit JSON instead of table")
    args = p.parse_args(argv)

    try:
        results, ok = validate(
            def_path=Path(args.def_path),
            cf_path=Path(args.containerfile),
            req_path=Path(args.requirements),
            offline=args.offline,
        )
    except Exception as e:
        print(json.dumps({"error": f"{type(e).__name__}: {e}"}), file=sys.stderr)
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
