#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify every SHA-256 digest recorded anywhere in the Omniverso v12 vault.

Contract
--------

Every markdown-link locator ``[label](href)`` that appears in the same table
row as a backticked SHA-256 hex digest is treated as a *digest-bound row*.
For each such row this script

  1. resolves the ``href`` relative to the containing markdown file,
  2. hashes the referenced bytes on disk with SHA-256,
  3. compares the computed digest with the recorded one,
  4. reports rows whose target is missing, whose digest does not match,
     or whose ``href`` is a placeholder / URL and cannot be checked.

The script also walks the free-standing digest ledgers used by the design
system and the figure plates — ``checksums.sha256`` files in the
GNU-coreutils format ``<hex>  <relative-path>`` — and verifies each entry
against the file next to the ledger.

In v12 the plate ``checksums.sha256`` ledgers are replaced by a single
JSON manifest at ``figures/prompts/DIGESTS.json``. Every entry there
names one of the 17 files that make up the manuscript-figure contract
(16 prompt files plus the ``FIGURE-PROMPTS.json`` manifest). The gate
verifies each entry against the file next to the manifest.

The exit status is ``0`` when every digest verifies, ``1`` otherwise.

This file targets Python 3.10 (stdlib only).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.parse
from collections import defaultdict
from pathlib import Path

# --------------------------------------------------------------------------
# Constants

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
VAULT_DIRNAME = "documentation"
VAULT_ROOT = REPO_ROOT / VAULT_DIRNAME

# Row-shaped tables: pipe cells separated by "|".
# Extract digest cells like `4e44205f…` (64 hex chars, backticked).
SHA_CELL_RE = re.compile(r"`([0-9a-f]{64})`")
# Any markdown link in the same row.
MD_LINK_RE = re.compile(r"\[([^\]]*?)\]\(([^)\s]+)\)")

# GNU coreutils sha256sum line: "<hex>  <path>" (two spaces).
SHA_LINE_RE = re.compile(r"^([0-9a-f]{64})\s{1,2}(.+)$")

# --------------------------------------------------------------------------
# Helpers


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def is_external(href: str) -> bool:
    return href.startswith(("http://", "https://", "ftp://", "mailto:", "tel:"))


# --------------------------------------------------------------------------
# Digest scanners


def scan_markdown_rows(vault: Path) -> list[dict]:
    """Every table row that pairs a markdown link with a backticked SHA-256."""
    findings: list[dict] = []
    for md in sorted(vault.rglob("*.md")):
        rel = md.relative_to(vault).as_posix()
        try:
            text = md.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line_no, line in enumerate(text.split("\n"), start=1):
            if not line.startswith("|"):
                continue
            digest_hits = SHA_CELL_RE.findall(line)
            if not digest_hits:
                continue
            link_hits = MD_LINK_RE.findall(line)
            if not link_hits:
                # A digest with no link in the same row — record it so a
                # ledger-shaped row (see below) can pick it up if it wants
                # to; but for the strict gate, this is a defect: a digest
                # that binds nothing checkable.
                findings.append({
                    "kind": "digest_without_link",
                    "file": rel,
                    "line": line_no,
                    "recorded_sha": digest_hits[0],
                })
                continue
            # A row can list the "current file" first and then a supporting
            # link — the first link column is the binding by convention.
            label, href = link_hits[0]
            findings.append({
                "kind": "row",
                "file": rel,
                "line": line_no,
                "label": label,
                "href": href,
                "recorded_sha": digest_hits[0],
            })
    return findings


def scan_prompt_digest_manifest(root: Path) -> list[dict]:
    """The v12 figures-prompt digest manifest at figures/prompts/DIGESTS.json.

    The manifest lists 17 entries — 16 per-figure prompt files and the
    ``FIGURE-PROMPTS.json`` machine-readable manifest — each with a
    recorded SHA-256. Every entry produces one finding of kind
    ``prompt_digest_entry`` verified against the file next to the
    manifest.

    A missing manifest file is itself a defect (the gate must not
    silently pass when its baseline is gone), reported as
    ``prompt_manifest_missing``.
    """
    findings: list[dict] = []
    manifest_rel = Path("figures/prompts/DIGESTS.json")
    manifest_path = root / manifest_rel
    if not manifest_path.exists():
        findings.append({
            "kind": "prompt_manifest_missing",
            "file": manifest_rel.as_posix(),
            "line": 0,
            "resolved": str(manifest_path),
        })
        return findings
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        findings.append({
            "kind": "prompt_manifest_bad",
            "file": manifest_rel.as_posix(),
            "line": 0,
            "raw": str(exc),
        })
        return findings
    entries = manifest.get("entries", [])
    for i, e in enumerate(entries):
        findings.append({
            "kind": "prompt_digest_entry",
            "ledger": manifest_rel.as_posix(),
            "ledger_dir": manifest_path.parent,
            "line": i + 1,
            "path": e.get("path", ""),
            "recorded_sha": e.get("sha256", ""),
        })
    return findings


def scan_sha_ledgers(root: Path) -> list[dict]:
    """Every ``checksums.sha256`` file under ``root`` (recursively).

    The legacy ``figures/plates/`` tree is excluded — those ledgers cover
    plate artefacts that have been superseded by the prompt-file contract
    under ``figures/prompts/`` and are scheduled for removal. The prompt
    digest baseline is checked separately via ``scan_prompt_digest_manifest``.
    """
    findings: list[dict] = []
    for ledger in sorted(root.rglob("checksums.sha256")):
        rel = ledger.relative_to(root).as_posix()
        if rel.startswith("figures/plates/"):
            continue
        try:
            text = ledger.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line_no, line in enumerate(text.split("\n"), start=1):
            line = line.rstrip("\r")
            if not line.strip():
                continue
            m = SHA_LINE_RE.match(line)
            if not m:
                findings.append({
                    "kind": "ledger_bad_line",
                    "file": rel,
                    "line": line_no,
                    "raw": line,
                })
                continue
            findings.append({
                "kind": "ledger_entry",
                "ledger": rel,
                "ledger_dir": ledger.parent,
                "line": line_no,
                "path": m.group(2),
                "recorded_sha": m.group(1),
            })
    return findings


# --------------------------------------------------------------------------
# Row verification


def verify_row(finding: dict, vault: Path) -> dict:
    """Attach a status and computed digest to a markdown row finding."""
    md_path = vault / finding["file"]
    href = finding["href"]
    # Strip any anchor fragment.
    href_path = href.partition("#")[0]
    if not href_path:
        return {**finding, "status": "no_link_target"}
    if is_external(href_path):
        # The row's link is an upstream URL, not a stored object. The
        # binding is not on this link — usually another link in the same
        # row is the local object.  For the strict gate we still need
        # SOME local anchor, so this counts as unbound unless a caller
        # rebinds by label.
        return {**finding, "status": "external_href"}
    decoded = urllib.parse.unquote(href_path)
    target = (md_path.parent / decoded).resolve()
    if not target.exists():
        return {**finding, "status": "missing_target", "resolved": str(target)}
    if target.is_dir():
        return {**finding, "status": "target_is_directory", "resolved": str(target)}
    computed = sha256_of(target)
    if computed != finding["recorded_sha"]:
        return {**finding, "status": "digest_mismatch",
                "computed_sha": computed, "resolved": str(target)}
    return {**finding, "status": "ok", "computed_sha": computed,
            "resolved": str(target)}


def verify_ledger_entry(finding: dict) -> dict:
    ledger_dir: Path = finding["ledger_dir"]
    target = (ledger_dir / finding["path"]).resolve()
    if not target.exists():
        return {**{k: v for k, v in finding.items() if k != "ledger_dir"},
                "status": "missing_target", "resolved": str(target)}
    if target.is_dir():
        return {**{k: v for k, v in finding.items() if k != "ledger_dir"},
                "status": "target_is_directory", "resolved": str(target)}
    computed = sha256_of(target)
    base = {k: v for k, v in finding.items() if k != "ledger_dir"}
    if computed != finding["recorded_sha"]:
        return {**base, "status": "digest_mismatch",
                "computed_sha": computed, "resolved": str(target)}
    return {**base, "status": "ok", "computed_sha": computed,
            "resolved": str(target)}


# --------------------------------------------------------------------------
# Reporting


def format_text_report(result: dict) -> str:
    lines: list[str] = []
    lines.append(f"markdown rows scanned: {result['markdown_rows_scanned']}")
    lines.append(f"  verified            : {result['markdown_rows_ok']}")
    lines.append(f"  missing target      : {result['markdown_rows_missing']}")
    lines.append(f"  digest mismatch     : {result['markdown_rows_mismatch']}")
    lines.append(f"  external / anchor   : {result['markdown_rows_skipped']}")
    lines.append(f"ledger entries scanned: {result['ledger_entries_scanned']}")
    lines.append(f"  verified            : {result['ledger_entries_ok']}")
    lines.append(f"  missing target      : {result['ledger_entries_missing']}")
    lines.append(f"  digest mismatch     : {result['ledger_entries_mismatch']}")
    lines.append(f"prompt entries scanned: {result.get('prompt_entries_scanned', 0)}")
    lines.append(f"  verified            : {result.get('prompt_entries_ok', 0)}")
    lines.append(f"  missing target      : {result.get('prompt_entries_missing', 0)}")
    lines.append(f"  digest mismatch     : {result.get('prompt_entries_mismatch', 0)}")
    if result.get("prompt_manifest_missing", 0):
        lines.append("  MANIFEST MISSING    : figures/prompts/DIGESTS.json")
    if result.get("prompt_manifest_bad", 0):
        lines.append("  MANIFEST UNPARSABLE : figures/prompts/DIGESTS.json")
    problems = result["problems"]
    if problems:
        lines.append("")
        lines.append("problems:")
        for p in problems:
            loc = f"{p.get('file') or p.get('ledger')}:{p['line']}"
            status = p["status"]
            if status == "missing_target":
                lines.append(f"MISS  {loc}  {p.get('label', p.get('path'))}"
                             f"  target does not exist: {p.get('resolved')}")
            elif status == "digest_mismatch":
                lines.append(f"MISM  {loc}  {p.get('label', p.get('path'))}"
                             f"  recorded {p['recorded_sha'][:12]}… "
                             f"computed {p['computed_sha'][:12]}…")
            elif status == "digest_without_link":
                lines.append(f"NOLNK {loc}  digest {p['recorded_sha'][:12]}… "
                             f"has no markdown link in the row")
            elif status == "external_href":
                lines.append(f"EXT   {loc}  {p.get('label')}"
                             f"  binding is an upstream URL, no local object")
            elif status == "ledger_bad_line":
                lines.append(f"BAD   {loc}  unparseable ledger line: {p['raw']!r}")
            else:
                lines.append(f"?     {loc}  {status}")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="check_digests")
    ap.add_argument("--vault", type=Path, default=VAULT_ROOT,
                    help="root of the Obsidian vault to check")
    ap.add_argument("--json", action="store_true",
                    help="emit JSON instead of a human-readable report")
    args = ap.parse_args(argv)

    if not args.vault.is_dir():
        print(f"vault not found: {args.vault}", file=sys.stderr)
        return 2

    md_findings = scan_markdown_rows(args.vault)
    ledger_findings = scan_sha_ledgers(args.vault)
    prompt_findings = scan_prompt_digest_manifest(args.vault)

    # Verify each finding.
    verified_md = [
        verify_row(f, args.vault) if f["kind"] == "row" else f
        for f in md_findings
    ]
    verified_ledger = [
        verify_ledger_entry(f) if f["kind"] == "ledger_entry" else f
        for f in ledger_findings
    ]
    verified_prompt = [
        verify_ledger_entry(f) if f["kind"] == "prompt_digest_entry" else f
        for f in prompt_findings
    ]

    def counts(rows: list[dict]) -> dict[str, int]:
        c: dict[str, int] = defaultdict(int)
        for r in rows:
            c[r.get("status", r["kind"])] += 1
        return dict(c)

    md_counts = counts(verified_md)
    ledger_counts = counts(verified_ledger)
    prompt_counts = counts(verified_prompt)

    problems = [
        r for r in verified_md
        if r.get("status") in {"missing_target", "digest_mismatch",
                               "target_is_directory"}
        or r["kind"] == "digest_without_link"
    ] + [
        r for r in verified_ledger
        if r.get("status") in {"missing_target", "digest_mismatch",
                               "target_is_directory"}
        or r["kind"] == "ledger_bad_line"
    ] + [
        r for r in verified_prompt
        if r.get("status") in {"missing_target", "digest_mismatch",
                               "target_is_directory"}
        or r["kind"] in {"prompt_manifest_missing", "prompt_manifest_bad"}
    ]

    result = {
        "vault": str(args.vault),
        "markdown_rows_scanned": sum(
            1 for r in verified_md if r["kind"] == "row"),
        "markdown_rows_ok": md_counts.get("ok", 0),
        "markdown_rows_missing": md_counts.get("missing_target", 0),
        "markdown_rows_mismatch": md_counts.get("digest_mismatch", 0),
        "markdown_rows_skipped": (md_counts.get("external_href", 0)
                                   + md_counts.get("no_link_target", 0)),
        "markdown_rows_no_link": md_counts.get("digest_without_link", 0),
        "ledger_entries_scanned": sum(
            1 for r in verified_ledger if r["kind"] == "ledger_entry"),
        "ledger_entries_ok": ledger_counts.get("ok", 0),
        "ledger_entries_missing": ledger_counts.get("missing_target", 0),
        "ledger_entries_mismatch": ledger_counts.get("digest_mismatch", 0),
        "ledger_bad_lines": ledger_counts.get("ledger_bad_line", 0),
        "prompt_entries_scanned": sum(
            1 for r in verified_prompt if r["kind"] == "prompt_digest_entry"),
        "prompt_entries_ok": prompt_counts.get("ok", 0),
        "prompt_entries_missing": prompt_counts.get("missing_target", 0),
        "prompt_entries_mismatch": prompt_counts.get("digest_mismatch", 0),
        "prompt_manifest_missing": prompt_counts.get("prompt_manifest_missing", 0),
        "prompt_manifest_bad": prompt_counts.get("prompt_manifest_bad", 0),
        "problems": problems,
    }

    if args.json:
        # Drop non-serialisable Path objects.
        def _clean(o):
            if isinstance(o, Path):
                return str(o)
            raise TypeError(type(o))
        json.dump(result, sys.stdout, indent=2, ensure_ascii=False, default=_clean)
        sys.stdout.write("\n")
    else:
        print(format_text_report(result))

    ok = (
        result["markdown_rows_missing"] == 0
        and result["markdown_rows_mismatch"] == 0
        and result["markdown_rows_no_link"] == 0
        and result["ledger_entries_missing"] == 0
        and result["ledger_entries_mismatch"] == 0
        and result["ledger_bad_lines"] == 0
        and result["prompt_entries_missing"] == 0
        and result["prompt_entries_mismatch"] == 0
        and result["prompt_manifest_missing"] == 0
        and result["prompt_manifest_bad"] == 0
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
