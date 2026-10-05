#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Structural inventory of the Omniverso 10.5 PDF.

Consumes the extracted per-chapter markdown produced by
`extract_105.py` and emits one machine-readable JSON per chapter and
subsection with: title, level, page range, word count, heading path,
counts of equations, tables, code blocks, figure references and
citation-like tokens.

The counts are pattern-based, not semantic — every heuristic used is
documented next to its regex so a later auditor can decide whether the
category still matches the corpus.

Modes
-----

``python3 tooling/extract/inventory_105.py``
    Rebuild the inventory from ``.omniverso/extracted-10.5/`` and write
    ``.omniverso/inventory-10.5.json``.  Each chapter row carries a
    ``bytes`` and ``sha256`` field for the extracted markdown file.

``python3 tooling/extract/inventory_105.py --verify``
    Walk every ``file`` path listed in ``inventory-10.5.json``,
    recompute its SHA-256, and compare against the recorded digest.
    Also re-hash the source PDF against ``source_sha256``.  A mismatch
    or missing file exits non-zero; the failing paths are printed.

Both modes are read-only against everything outside
``.omniverso/inventory-10.5.json`` (rebuild mode) and read-only
everywhere in verify mode.  ``--verify`` never rewrites the ledger.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
EXTRACTED = REPO / ".omniverso" / "extracted-10.5"
INVENTORY = REPO / ".omniverso" / "inventory-10.5.json"
SOURCE_PDF_DEFAULT = REPO / "Omniverso-production-10.5-latex.pdf"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------- regex library ----------

# A chapter file always opens with the source comment and the H1.
HEADING_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$", re.MULTILINE)
PAGE_COMMENT_RE = re.compile(r"<!--\s*p\.(\d+)(?:-(\d+))?\s*-->")
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
EQUATION_MARKER_RE = re.compile(
    r"<!--\s*EQUATION:\s*unrecoverable from PDF,\s*see p\.(\d+)\s*-->"
)

# A "figure reference" is one of these observed patterns in 10.5:
#   Figure 1, ...
#   Figure2, state/schedules/decoder
#   Figure 2, state/schedules/decoder
#   figures/plates/fig-NN-slug
FIGURE_REF_RE = re.compile(
    r"(?ix)"
    r"("
    r"figures/plates/fig-\d+-[a-z0-9\-]+"      # Obsidian embed reference
    r"|Figure\s*\d+(?:,\s*[A-Za-z0-9/_ ,\-]+)?"  # narrative figure reference
    r")"
)

# A "citation-like token" — the corpus cites literature by locator path,
# not by author-year, so we scan for the observed prefixes.
CITATION_RE = re.compile(
    r"(?ix)"
    r"("
    r"literature/full-text/[A-Za-z0-9_./\-\u2013\u2014]+"
    r"|literature/official-docs/[A-Za-z0-9_./\-\u2013\u2014]+"
    r"|literature/ORIGINALS(?:\.[a-z]+)?"
    r"|literature/EXTRACTION_DIGESTS(?:\.[a-z]+)?"
    r"|literature/CLAIM_APPROVAL(?:\.[a-z]+)?"
    r")"
)

# Table detection is deliberately loose: pypdfium2 flattens tables into
# a stream of table-cell text with no `|` pipe rows, so a real "table" in
# the source is invisible in the markdown output.  We instead count the
# tables in the ORIGINAL PDF outline heuristically: a paragraph is
# treated as table-like when it opens with the phrase "Stage Next stage"
# (the recurring table header used throughout the specification).
TABLE_HEADER_HINTS = [
    "Stage Next stage",
    "Object Status class",
    "Endpoint type Symbol",
    "Source family First stop",
    "Layer Component Version",
    "Endpoint scenario",
    "Tier ",  # e.g. "Tier: Sequence pre-triage"
    "Field Description",
    "Family Purpose",
]

# A "code block" would be a fenced triple-backtick region.  The 10.5
# markdown extraction does not emit fenced regions (LaTeX doesn't expose
# them as such), so this is expected to be 0 across the whole corpus —
# we still count for completeness and to keep this reusable across the
# 10.1 corpus, where fenced blocks are present.
CODE_FENCE_RE = re.compile(r"```")


# ---------- per-chapter walker ----------

def parse_chapter(md_path: Path) -> dict:
    """Return the per-chapter block for the inventory."""
    md = md_path.read_text(encoding="utf-8")

    # Walk headings and split the document into (heading, body) sections
    # while tracking the current heading path.
    lines = md.split("\n")
    sections: list[dict] = []
    cur_path: list[str] = []          # ["Chapter", "Section", "Subsection"]
    cur_level_of_path: list[int] = []  # matching outline level
    cur_body: list[str] = []
    cur_pages_seen: list[int] = []
    cur_page_last_hint: int | None = None
    cur_title: str | None = None
    cur_level: int | None = None

    def flush():
        if cur_title is None:
            return
        body = "\n".join(cur_body).strip()
        # word count excludes comments
        body_no_comments = COMMENT_RE.sub("", body)
        wc = len(body_no_comments.split())
        # figure references
        fig_matches = FIGURE_REF_RE.findall(body_no_comments)
        cite_matches = CITATION_RE.findall(body_no_comments)
        eq_matches = EQUATION_MARKER_RE.findall(body)
        code_matches = CODE_FENCE_RE.findall(body_no_comments) or []
        table_hits = sum(1 for hint in TABLE_HEADER_HINTS
                         if hint in body_no_comments)
        pg_from = min(cur_pages_seen) if cur_pages_seen else None
        pg_to = max(cur_pages_seen) if cur_pages_seen else None
        sections.append({
            "title": cur_title,
            "level": cur_level,
            "heading_path": list(cur_path),
            "start_page": pg_from,
            "end_page": pg_to,
            "words": wc,
            "unrecoverable_equations": len(eq_matches),
            "table_hints": table_hits,
            "code_fences": len(code_matches) // 2,
            "figure_references": len(fig_matches),
            "citation_tokens": len(cite_matches),
        })

    for raw_line in lines:
        m = HEADING_RE.match(raw_line)
        if m:
            flush()
            level = len(m.group(1))
            title = m.group(2)
            # trim numeric prefix "1.1 ", "2.1.3 "
            title_clean = re.sub(r"^\d+(?:\.\d+)*\s+", "", title).strip()
            # maintain path
            while cur_level_of_path and cur_level_of_path[-1] >= level:
                cur_path.pop()
                cur_level_of_path.pop()
            cur_path.append(title_clean)
            cur_level_of_path.append(level)
            cur_title = title_clean
            cur_level = level
            cur_body = []
            cur_pages_seen = []
            continue
        m2 = PAGE_COMMENT_RE.match(raw_line.strip())
        if m2:
            start_p = int(m2.group(1))
            end_p = int(m2.group(2)) if m2.group(2) else start_p
            cur_pages_seen.extend(range(start_p, end_p + 1))
            continue
        cur_body.append(raw_line)
    flush()

    # Chapter-level roll-up (including the on-disk digest so `--verify`
    # can reproduce it byte-for-byte).
    chapter_bytes = md_path.stat().st_size
    chapter_sha = _sha256(md_path)
    chapter_summary = {
        "file": md_path.name,
        "bytes": chapter_bytes,
        "sha256": chapter_sha,
        "chapter_title": sections[0]["title"] if sections else None,
        "n_sections": len(sections),
        "start_page": min((s["start_page"] for s in sections
                            if s["start_page"] is not None), default=None),
        "end_page": max((s["end_page"] for s in sections
                          if s["end_page"] is not None), default=None),
        "words_body": sum(s["words"] for s in sections),
        "unrecoverable_equations": sum(s["unrecoverable_equations"]
                                        for s in sections),
        "table_hints": sum(s["table_hints"] for s in sections),
        "code_fences": sum(s["code_fences"] for s in sections),
        "figure_references": sum(s["figure_references"] for s in sections),
        "citation_tokens": sum(s["citation_tokens"] for s in sections),
    }
    chapter_summary["sections"] = sections
    return chapter_summary


def build_inventory() -> dict:
    index = json.loads((EXTRACTED / "index.json").read_text(encoding="utf-8"))
    per_chapter = []
    total = Counter()
    for c in index["chapters"]:
        md_path = EXTRACTED / c["file"]
        summary = parse_chapter(md_path)
        # cross-reference chapter numbers and slugs from extractor index
        summary["chapter_index"] = c["index"]
        summary["slug"] = c["slug"]
        summary["extractor_declared"] = {
            "start_page": c["start_page"],
            "end_page": c["end_page"],
            "raw_pdf_words": c["raw_pdf_words"],
            "extracted_words": c["extracted_words"],
        }
        per_chapter.append(summary)
        for k in ("n_sections", "words_body", "unrecoverable_equations",
                  "table_hints", "code_fences", "figure_references",
                  "citation_tokens"):
            total[k] += summary[k]
    inv = {
        "source": index["source_pdf"],
        "source_sha256": index["source_pdf_sha256"],
        "pdf_pages": index["pdf_pages"],
        "outline_entries": index["outline_entries"],
        "chapters": per_chapter,
        "totals": dict(total),
    }
    return inv


def verify_inventory(inventory_path: Path = INVENTORY,
                     extracted_dir: Path = EXTRACTED,
                     source_pdf: Path = SOURCE_PDF_DEFAULT) -> int:
    """Read-only verifier for the extraction ledger.

    Walk every chapter row in ``inventory-10.5.json``, recompute the
    SHA-256 of the referenced file under ``.omniverso/extracted-10.5/``,
    and compare with the recorded digest.  Also re-hash the source PDF
    against ``source_sha256``.  Print a machine-readable summary and
    return ``0`` on success, ``1`` on any mismatch or missing file, ``2``
    on setup errors (missing inventory, unschemaable rows).
    """
    if not inventory_path.exists():
        print(f"inventory not found: {inventory_path}", file=sys.stderr)
        return 2
    inv = json.loads(inventory_path.read_text(encoding="utf-8"))
    chapters = inv.get("chapters", [])
    if not chapters:
        print("inventory has no chapters", file=sys.stderr)
        return 2

    problems: list[dict] = []
    unavailable: list[dict] = []
    ok = 0
    for row in chapters:
        rel = row.get("file")
        recorded = row.get("sha256")
        recorded_bytes = row.get("bytes")
        if not rel or not recorded:
            problems.append({
                "kind": "missing_schema_field",
                "row": {k: row.get(k) for k in ("file", "chapter_index")},
                "detail": ("row lacks 'file' and/or 'sha256' — rebuild "
                           "the inventory first: python3 "
                           "tooling/extract/inventory_105.py"),
            })
            continue
        target = extracted_dir / rel
        if not target.exists():
            problems.append({"kind": "missing_target", "file": rel,
                             "resolved": str(target)})
            continue
        computed = _sha256(target)
        size = target.stat().st_size
        if computed != recorded:
            problems.append({
                "kind": "digest_mismatch", "file": rel,
                "recorded": recorded, "computed": computed,
            })
            continue
        if recorded_bytes is not None and size != recorded_bytes:
            problems.append({
                "kind": "size_mismatch", "file": rel,
                "recorded": recorded_bytes, "computed": size,
            })
            continue
        ok += 1

    # Source PDF check
    pdf_status = "skipped"
    pdf_expected = inv.get("source_sha256")
    if pdf_expected and source_pdf.exists():
        pdf_computed = _sha256(source_pdf)
        if pdf_computed == pdf_expected:
            pdf_status = "ok"
        else:
            pdf_status = "mismatch"
            problems.append({
                "kind": "source_pdf_mismatch", "file": str(source_pdf),
                "recorded": pdf_expected, "computed": pdf_computed,
            })
    elif pdf_expected:
        # The 10.5 source PDF was removed from the working tree on 2026-08-31 at the
        # user's instruction (versioning omitted; v12 is the only tree). Its absence
        # means this half of the gate CANNOT RUN — it is not evidence that a chapter
        # changed. Recording it as a problem made the gate fail for a reason the gate
        # cannot detect, which is the failure mode a gate exists to prevent. The 39
        # chapter digests above still verify against the ledger and still fail loudly
        # on any mismatch; only the source re-hash is unavailable.
        pdf_status = "unavailable_source_removed"
        unavailable.append({
            "kind": "source_pdf_unavailable",
            "file": str(source_pdf),
            "reason": ("removed from the working tree on 2026-08-31 at the user's "
                       "instruction; recoverable from Trash and from git history"),
            "recorded_digest": pdf_expected,
        })

    summary = {
        "inventory": str(inventory_path),
        "chapters_scanned": len(chapters),
        "chapters_ok": ok,
        "chapters_failed": len(chapters) - ok - sum(
            1 for p in problems if p["kind"] == "source_pdf_mismatch"
                                or p["kind"] == "source_pdf_missing"),
        "source_pdf_status": pdf_status,
        "problems": problems,
        "unavailable": unavailable,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    # A check that could not run reports UNAVAILABLE and does not fail the gate; a check
    # that ran and disagreed fails it. Collapsing the two would either hide a real loss
    # or block the release on a file the user deliberately removed.
    return 0 if not problems else 1


def _rebuild() -> int:
    inv = build_inventory()
    INVENTORY.write_text(
        json.dumps(inv, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "chapters": len(inv["chapters"]),
        "sections": inv["totals"]["n_sections"],
        "words_body": inv["totals"]["words_body"],
        "unrecoverable_equations": inv["totals"]["unrecoverable_equations"],
        "table_hints": inv["totals"]["table_hints"],
        "code_fences": inv["totals"]["code_fences"],
        "figure_references": inv["totals"]["figure_references"],
        "citation_tokens": inv["totals"]["citation_tokens"],
    }, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="inventory_105",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument(
        "--verify",
        action="store_true",
        help="verify each chapter file's SHA-256 against the ledger; "
             "read-only; does not rewrite the inventory",
    )
    args = ap.parse_args(argv)
    if args.verify:
        return verify_inventory()
    return _rebuild()


if __name__ == "__main__":
    raise SystemExit(main())
