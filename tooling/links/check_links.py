#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resolve every wikilink and embed in the documentation vault.

Obsidian semantics implemented:

    [[target]]              — bare basename or path fragment
    [[target#Section]]      — anchor to an ATX heading in the target
    [[target|display]]      — display text ignored for resolution
    [[dir/NN Title]]        — path-relative reference (with or without .md)
    [[dir/NN Title#Anchor]] — path + anchor
    ![[figures/.../x.svg]]  — asset embed; resolved as a real file on disk

Resolution order for the target part of [[…]] (mirrors Obsidian's default,
"Shortest path when possible" turned OFF — i.e. path suffix wins over
basename collision, which is how this vault is written):

  1. If the reference contains a slash, treat as vault-relative path.
     Try target, target + .md, target + / (a folder with an index file),
     and as a plain file-with-extension.
  2. If no slash, try basename match (with and without .md) across the
     whole vault. If exactly one file has that basename, use it.
  3. If the reference has no extension and no file matched, it is
     unresolved. We do NOT invent index pages.

Anchor resolution: the heading text after '#' must match some ATX heading
in the resolved file verbatim, ignoring the leading `#+ ` and trailing
whitespace. Numeric prefixes (`## 1. Foo`) count as part of the heading
text — a link `[[…#Foo]]` does not match `## 1. Foo`; it must be
`[[…#1. Foo]]`. This mirrors Obsidian's actual behaviour and is the
whole point of SCI-003.

Exit status: 0 if there are no unresolved links or broken anchors, 1
otherwise.

The vault root is the directory that contains this script's parent's
parent (…/Omniverso/tooling/links/check_links.py -> …/Omniverso).
The vault the checker walks is `documentation/`, but external
prefixes like `Omniverso-production-10.1/…` are considered *out-of-vault*
and never resolve (Obsidian would render them as unresolved).

This file targets Python 3.10 (stdlib only).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Iterable

# --------------------------------------------------------------------------
# Constants
# --------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
VAULT_DIRNAME = "documentation"
VAULT_ROOT = REPO_ROOT / VAULT_DIRNAME

# [[target]] or ![[target]] — target may include #anchor and |display.
WIKILINK_RE = re.compile(r"(?P<embed>!)?\[\[(?P<body>[^\[\]\n]+?)\]\]")

# ATX heading: at least one '#', a space, then the heading text.
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")

# --------------------------------------------------------------------------
# Vault index
# --------------------------------------------------------------------------

class VaultIndex:
    """Index of every file under the vault, keyed for Obsidian resolution."""

    def __init__(self, root: Path) -> None:
        self.root = root
        # basename (with and without .md) -> list of vault-relative paths
        self.by_basename: dict[str, list[Path]] = defaultdict(list)
        # vault-relative path (str) -> Path on disk
        self.by_path: dict[str, Path] = {}
        # heading cache: vault-relative md path -> set of heading texts
        self._heading_cache: dict[str, set[str]] = {}

        for p in root.rglob("*"):
            if p.is_dir():
                continue
            rel = p.relative_to(root)
            self.by_path[rel.as_posix()] = p
            self.by_basename[rel.name].append(rel)
            if rel.suffix == ".md":
                self.by_basename[rel.stem].append(rel)

    # ----------------------------------------------------------------------
    # Target resolution

    def resolve_target(self, target: str) -> Path | None:
        """Return the vault-relative Path a target resolves to, or None."""
        if not target:
            return None

        # An explicit out-of-vault prefix cannot resolve inside the vault.
        # E.g. `Omniverso-production-10.1/literature/foo`.
        first_seg = target.split("/", 1)[0]
        if first_seg == VAULT_DIRNAME or first_seg.startswith("Omniverso-production-"):
            # If the caller wrote the full vault path, strip it and retry.
            if first_seg == VAULT_DIRNAME:
                return self.resolve_target(target[len(VAULT_DIRNAME) + 1:])
            return None

        # 1. Path-shaped reference.
        if "/" in target:
            candidates = [target]
            if not target.endswith(".md"):
                candidates.append(target + ".md")
            for cand in candidates:
                if cand in self.by_path:
                    return Path(cand)
            # Try a folder + README.md (Obsidian recognises folder notes when
            # the folder shares the note's name; we accept README.md too since
            # v11 uses it as a section index).
            folder_candidates = [
                target + "/README.md",
                target + ".md",
            ]
            for cand in folder_candidates:
                if cand in self.by_path:
                    return Path(cand)
            return None

        # 2. Bare basename — try with and without .md.
        for key in (target, target + ".md"):
            hits = self.by_basename.get(key, [])
            if len(hits) == 1:
                return hits[0]
            if len(hits) > 1:
                # Ambiguous basename — Obsidian would pick shortest path;
                # we refuse to guess and mark unresolved so the author picks.
                return None
        return None

    # ----------------------------------------------------------------------
    # Anchor resolution

    def headings_of(self, rel_path: Path) -> set[str]:
        key = rel_path.as_posix()
        cached = self._heading_cache.get(key)
        if cached is not None:
            return cached
        full = self.root / rel_path
        headings: set[str] = set()
        try:
            for line in full.read_text(encoding="utf-8").splitlines():
                m = HEADING_RE.match(line)
                if m:
                    headings.add(m.group(2).strip())
        except (FileNotFoundError, UnicodeDecodeError):
            pass
        self._heading_cache[key] = headings
        return headings

# --------------------------------------------------------------------------
# Link extraction and checking
# --------------------------------------------------------------------------

def iter_wikilinks(text: str) -> Iterable[tuple[int, str, bool]]:
    """Yield (line_number, body, is_embed) for every wikilink in text."""
    for m in WIKILINK_RE.finditer(text):
        line_no = text.count("\n", 0, m.start()) + 1
        yield line_no, m.group("body"), bool(m.group("embed"))

def parse_body(body: str) -> tuple[str, str | None]:
    """Return (target, anchor_or_None) from a wikilink body.

    A `|display` suffix is ignored — Obsidian uses only the target part
    for resolution.
    """
    # Strip the display alias first: `target#anchor|display`.
    if "|" in body:
        body = body.split("|", 1)[0]
    if "#" in body:
        target, anchor = body.split("#", 1)
        return target.strip(), anchor.strip()
    return body.strip(), None

# Wikilinks that use a placeholder or a documentation example: the vault
# author wrote `[[<directory>/NN Title]]` on purpose to show the schema.
# Detect and skip them.
PLACEHOLDER_TARGET_RE = re.compile(r"<[A-Za-z][^>]*>|NN[- ]slug|/NN Title")

# Path prefixes whose *contents* are treated as copied evidence: their
# internal wikilinks target predecessor vaults and are out of scope for
# the v12 checker. `literature/` holds full-text source objects with
# their own bibliographies; `figures/prototypes/` holds prototype
# templates that reference predecessor design-system layouts;
# `figures/plates/` is a legacy tree scheduled for removal — its
# README/caption files reference the earlier engine/tech/data paths
# that no longer exist and are not the release contract for v12
# figures (the release contract lives in figures/prompts/).
EVIDENCE_PREFIXES = (
    "literature/",
    "figures/prototypes/",
    "figures/plates/",
)

def is_evidence_file(rel: str) -> bool:
    return any(rel.startswith(p) for p in EVIDENCE_PREFIXES)

def check_vault(vault: VaultIndex) -> dict:
    """Walk every markdown file under the vault and record findings."""
    findings: list[dict] = []
    total = 0
    for md in sorted(vault.root.rglob("*.md")):
        rel = md.relative_to(vault.root).as_posix()
        if is_evidence_file(rel):
            continue
        try:
            text = md.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line_no, body, is_embed in iter_wikilinks(text):
            total += 1
            target, anchor = parse_body(body)
            if PLACEHOLDER_TARGET_RE.search(target):
                continue
            resolved = vault.resolve_target(target)
            if resolved is None:
                findings.append({
                    "kind": "unresolved_link",
                    "file": rel,
                    "line": line_no,
                    "body": body,
                    "target": target,
                    "anchor": anchor,
                    "is_embed": is_embed,
                })
                continue
            # For embeds of non-md assets there's no anchor check to do.
            if anchor and resolved.suffix == ".md":
                if anchor not in vault.headings_of(resolved):
                    findings.append({
                        "kind": "broken_anchor",
                        "file": rel,
                        "line": line_no,
                        "body": body,
                        "target": target,
                        "anchor": anchor,
                        "resolved": resolved.as_posix(),
                    })
    return {
        "total": total,
        "findings": findings,
    }

# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def format_text_report(result: dict) -> str:
    lines: list[str] = []
    total = result["total"]
    findings = result["findings"]
    by_kind: dict[str, int] = defaultdict(int)
    for f in findings:
        by_kind[f["kind"]] += 1
    lines.append(f"wikilinks scanned: {total}")
    lines.append(f"unresolved links : {by_kind['unresolved_link']}")
    lines.append(f"broken anchors   : {by_kind['broken_anchor']}")
    if findings:
        lines.append("")
        for f in findings:
            loc = f"{f['file']}:{f['line']}"
            if f["kind"] == "unresolved_link":
                lines.append(f"UNRESOLVED  {loc}  [[{f['body']}]]")
            else:
                lines.append(
                    f"BAD ANCHOR  {loc}  [[{f['body']}]]  "
                    f"(target {f['resolved']} has no heading '{f['anchor']}')"
                )
    return "\n".join(lines)

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="check_links")
    ap.add_argument(
        "--vault",
        type=Path,
        default=VAULT_ROOT,
        help="root of the Obsidian vault to check",
    )
    ap.add_argument(
        "--json",
        action="store_true",
        help="emit JSON instead of a human-readable report",
    )
    ap.add_argument(
        "--categorise",
        action="store_true",
        help="print a category breakdown of unresolved links",
    )
    args = ap.parse_args(argv)

    if not args.vault.is_dir():
        print(f"vault not found: {args.vault}", file=sys.stderr)
        return 2

    vault = VaultIndex(args.vault)
    result = check_vault(vault)

    if args.json:
        json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
    else:
        print(format_text_report(result))
        if args.categorise:
            print()
            print("category breakdown of unresolved:")
            cats: dict[str, int] = defaultdict(int)
            for f in result["findings"]:
                if f["kind"] != "unresolved_link":
                    continue
                t = f["target"]
                if t.startswith("Omniverso-production-10.1/literature"):
                    cat = "external-10.1-literature"
                elif t.startswith("literature/full-text"):
                    cat = "bare-literature-fulltext"
                elif t.startswith("literature/"):
                    cat = "bare-literature-other"
                elif "/" not in t:
                    cat = "bare-basename"
                else:
                    cat = "path-mismatch"
                cats[cat] += 1
            for k, v in sorted(cats.items(), key=lambda x: -x[1]):
                print(f"  {v:6d}  {k}")

    unresolved = sum(1 for f in result["findings"] if f["kind"] == "unresolved_link")
    broken = sum(1 for f in result["findings"] if f["kind"] == "broken_anchor")
    return 0 if unresolved == 0 and broken == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
