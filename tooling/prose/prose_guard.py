#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prose guard for the Omniverso documentation.

A drop-in replacement for the host-resident checker that
``tooling/run_prose.py`` used to call at
``/home/user2/.writing-guard/bin/prose_guard.py``. That file does not exist on
this machine, so ``make verify-prose`` fails before it reads a single word. The
rules below are reconstructed from the repository's own written standard —
``documentation/Guidelines/05 The house rules.md`` §1 for the refused
vocabulary and the laboratory-notebook register, ``tooling/measure_slop.py``
for the four slop detectors, and ``.writing-guard.json`` for the project
glossary and the ABS-D1 thresholds — and calibrated against the 227 accepted
Markdown files of the vault, whose measured prose statistics are recorded in
``PROFILE`` below.

Interface (unchanged, so ``run_prose.py`` needs no edit):

    prose_guard.py --json [--min-severity error|warn] FILE [FILE ...]
    prose_guard.py --brief FILE [FILE ...]

``--json`` writes a list of ``{"path", "findings": [{"line", "severity",
"rule", "message", "excerpt"}]}`` to stdout. Exit status is 0 when no finding
of severity ``error`` was raised, 1 otherwise.

Severity contract: an ``error`` marks prose the house rules refuse outright. A
``warn`` marks a measurement outside the corpus envelope, which is advisory —
a long sentence is sometimes the right sentence.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Measured over the 227 accepted Markdown files of documentation/ on
# 2026-10-04: 57,169 sentences, 1,375,135 words. Thresholds below are set from
# these values, so the envelope is the vault's own practice rather than an
# imported house style.
PROFILE = {
    "sentence_words": {"median": 17, "p90": 36, "warn_above": 45, "error_above": 130},
    "sentences_per_paragraph": {"median": 3, "p90": 6, "warn_above": 9},
    "abstraction_density_per_1000_words": {"warn_above": 75, "error_above": 95},
}

# House rules §1 names the first five outright. The remainder are the
# promotional and filler registers the same paragraph refuses by description
# ("no editorialising vocabulary").
REFUSED = (
    "robust", "powerful", "seamless", "comprehensive", "state-of-the-art",
    "cutting-edge", "best-in-class", "world-class", "game-changing",
    "revolutionary", "groundbreaking", "unparalleled", "effortless",
    "turnkey", "synergy", "synergistic", "paradigm shift", "deep dive",
    "delve", "supercharge", "plethora", "myriad", "key enabler",
)
# Terms of art that must never be flagged, read from .writing-guard.json when
# it is present; this literal list is the fallback when it is not.
GLOSSARY_FALLBACK = ("harness", "Harness-of-Harness", "observability",
                     "controllability", "revertibility")

ABSTRACT_NOUNS = (
    "aspect", "aspects", "consideration", "considerations", "dimension",
    "dimensions", "element", "elements", "entity", "entities", "factor",
    "factors", "framework", "frameworks", "functionality", "functionalities",
    "insight", "insights", "landscape", "mechanism", "mechanisms", "notion",
    "notions", "paradigm", "paradigms", "perspective", "perspectives",
    "realm", "solution", "solutions", "approach", "approaches", "capability",
    "capabilities", "methodology", "methodologies", "optimisation",
    "optimization", "utilisation", "utilization", "implementation",
    "implementations", "integration", "integrations", "innovation",
    "innovations", "value", "values", "impact", "impacts",
)

CODE_FENCE = re.compile(r"```.*?```", re.S)
INLINE_CODE = re.compile(r"`[^`\n]+`")
TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$")
HEADING = re.compile(r"^\s*#{1,6}\s")
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")
MATH_BLOCK = re.compile(r"\$\$.*?\$\$", re.S)
URL = re.compile(r"https?://\S+")
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.S)
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\[(])")

RULES = {
    "VOCAB-01": "refused vocabulary (house rules §1)",
    "CONTRAST-01": "negation-definition contrast formula",
    "META-01": "meta-instruction opening",
    "HEDGE-01": "stacked hedging",
    "ABS-D1": "abstraction density over the corpus envelope",
    "LEN-01": "sentence length over the corpus envelope",
    "PARA-01": "paragraph length over the corpus envelope",
    "DECOR-01": "decorative formatting",
    "SELFREF-01": "self-referential document framing",
}

CONTRAST = re.compile(
    r"\b(?:is|are|was|were)\s+not\s+(?:just|merely|simply|only)?\s*(?:a|an|the)\b"
    r"[^.!?\n]{0,120}?[,;]\s*(?:it|they|but)\s+(?:is|are|rather)\b", re.I)
META = re.compile(
    r"(?:\A|(?<=[.!?]\s)|(?<=\n))\s*(?:This|The following|The next)\s+"
    r"(?:section|chapter|document|table|figure|appendix|part|paragraph|note|"
    r"README|file|report|review)\s+(?:describes?|defines?|records?)\b", re.I)
SELFREF = re.compile(r"\b(?:in this (?:document|report|section) we will|"
                     r"as (?:we|mentioned) (?:have seen|above|earlier))\b", re.I)
HEDGE_STACK = re.compile(
    r"\b(?:may|might|could|can)\s+(?:possibly|potentially|perhaps|conceivably)\b"
    r"|\b(?:it\s+(?:is|seems)\s+(?:possible|likely)\s+that\s+\w+\s+(?:may|might|could))\b",
    re.I)
# Emoji only. Mathematical and typographic symbols — arrows, set operators,
# en dashes — are notation this vault uses correctly and are never flagged.
DECOR = re.compile(r"[\U0001F300-\U0001FAFF\U0001F900-\U0001F9FF\u2764\u2714\u2705\u274C]")
QUOTED = re.compile(r"[\"\u201c][^\"\u201d\n]{0,300}[\"\u201d]")
REFERENCES_HEAD = re.compile(r"^\s*#{1,6}\s*References\s*$", re.I)


def load_glossary(repo_root: Path) -> set[str]:
    """Read the project glossary; fall back to the literal list."""
    path = repo_root / ".writing-guard.json"
    terms = set(GLOSSARY_FALLBACK)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {t.lower() for t in terms}
    terms.update(data.get("glossary", []))
    return {str(t).lower() for t in terms}


def _prose_lines(text: str) -> list[tuple[int, str, bool]]:
    """Return (1-based line number, prose text, in_reference_list) per line.

    Code fences, tables, headings, blockquote and list markers, maths blocks,
    URLs and front matter are removed: the guard judges sentences, not
    notation. The reference list is marked rather than dropped, because a
    cited title may legitimately contain vocabulary the prose refuses.
    """
    text = FRONTMATTER.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    text = CODE_FENCE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    text = MATH_BLOCK.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    out = []
    in_refs = False
    for i, line in enumerate(text.splitlines(), start=1):
        if REFERENCES_HEAD.match(line):
            in_refs = True
            continue
        if TABLE_ROW.match(line) or HEADING.match(line):
            continue
        line = INLINE_CODE.sub("CODE", line)
        line = URL.sub("URL", line)
        line = re.sub(r"^\s*>+\s?", "", line)
        is_item = bool(LIST_ITEM.match(line))
        line = LIST_ITEM.sub("", line)
        if line.strip():
            out.append((i, line, in_refs, is_item))
    return out


def _sentences(lines):
    """Group prose lines into paragraphs and split them into sentences."""
    paragraphs: list[list[tuple[int, str]]] = []
    current: list[tuple[int, str]] = []
    previous = None
    for num, line, _, is_item in lines:
        # A blank line ends a paragraph; so does a new list item, because
        # joining items would manufacture a sentence nobody wrote.
        if current and (is_item or (previous is not None and num != previous + 1)):
            paragraphs.append(current)
            current = []
        current.append((num, line))
        previous = num
    if current:
        paragraphs.append(current)
    for para in paragraphs:
        start = para[0][0]
        joined = " ".join(line for _, line in para).strip()
        sentences = [s for s in SENTENCE_SPLIT.split(joined) if s.strip()]
        yield start, joined, sentences


def check_text(text: str, glossary: set[str]) -> list[dict]:
    findings: list[dict] = []

    def add(line, severity, rule, message, excerpt):
        findings.append({"line": line, "severity": severity, "rule": rule,
                         "message": message, "excerpt": excerpt[:160]})

    lines = _prose_lines(text)
    words_total = 0
    abstract_total = 0

    for num, line, in_refs, _item in lines:
        low = line.lower()
        quoted = [m.span() for m in QUOTED.finditer(line)]
        for term in REFUSED:
            if term in glossary or in_refs:
                continue
            for m in re.finditer(rf"\b{re.escape(term)}\b", low):
                surface = line[m.start():m.end()]
                # A capitalised occurrence belongs to a title, a product name
                # or a quoted rule, none of which is the author's own register.
                if surface[:1].isupper():
                    continue
                if any(a <= m.start() < b for a, b in quoted):
                    continue
                add(num, "error", "VOCAB-01",
                    f"refused vocabulary: {term!r}", line.strip())
                break
        if DECOR.search(line):
            add(num, "error", "DECOR-01",
                "decorative glyph in prose", line.strip())
        for rx, rule, message, severity in (
            (CONTRAST, "CONTRAST-01", "negation-definition contrast formula", "error"),
            (META, "META-01", "meta-instruction opening", "error"),
            (SELFREF, "SELFREF-01", "self-referential framing", "warn"),
            (HEDGE_STACK, "HEDGE-01", "stacked hedging", "warn"),
        ):
            m = rx.search(line)
            if m:
                add(num, severity, rule, message, m.group(0).strip())

    for start, joined, sentences in _sentences(lines):
        words = joined.split()
        words_total += len(words)
        abstract_total += sum(
            1 for w in words
            if re.sub(r"\W+", "", w).lower() in ABSTRACT_NOUNS)
        if len(sentences) > PROFILE["sentences_per_paragraph"]["warn_above"]:
            add(start, "warn", "PARA-01",
                f"paragraph of {len(sentences)} sentences "
                f"(corpus p90 is {PROFILE['sentences_per_paragraph']['p90']})",
                joined[:120])
        for sentence in sentences:
            n = len(sentence.split())
            if n > PROFILE["sentence_words"]["error_above"]:
                add(start, "error", "LEN-01",
                    f"sentence of {n} words "
                    f"(corpus p90 is {PROFILE['sentence_words']['p90']})",
                    sentence[:160])
            elif n > PROFILE["sentence_words"]["warn_above"]:
                add(start, "warn", "LEN-01",
                    f"sentence of {n} words "
                    f"(corpus p90 is {PROFILE['sentence_words']['p90']})",
                    sentence[:160])

    if words_total >= 200:
        density = 1000.0 * abstract_total / words_total
        limits = PROFILE["abstraction_density_per_1000_words"]
        if density > limits["error_above"]:
            add(1, "error", "ABS-D1",
                f"abstraction density {density:.1f} per 1000 words "
                f"(limit {limits['error_above']})", "")
        elif density > limits["warn_above"]:
            add(1, "warn", "ABS-D1",
                f"abstraction density {density:.1f} per 1000 words "
                f"(limit {limits['warn_above']})", "")
    return findings


def check_file(path: Path, glossary: set[str]) -> dict:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return {"path": str(path),
                "findings": [{"line": 1, "severity": "error", "rule": "IO-01",
                              "message": f"unreadable: {exc}", "excerpt": ""}]}
    return {"path": str(path), "findings": check_text(text, glossary)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="prose_guard")
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true",
                        help="emit the machine-readable finding list")
    parser.add_argument("--brief", action="store_true",
                        help="emit one line per finding")
    parser.add_argument("--min-severity", choices=("warn", "error"),
                        default="warn")
    parser.add_argument("--repo-root", type=Path,
                        default=Path(__file__).resolve().parents[3])
    args = parser.parse_args(argv)

    glossary = load_glossary(args.repo_root)
    rows = [check_file(p, glossary) for p in args.files]
    if args.min_severity == "error":
        for row in rows:
            row["findings"] = [f for f in row["findings"]
                               if f["severity"] == "error"]

    errors = sum(1 for row in rows for f in row["findings"]
                 if f["severity"] == "error")
    if args.json:
        json.dump(rows, sys.stdout, indent=1)
        sys.stdout.write("\n")
    elif args.brief:
        for row in rows:
            for f in row["findings"]:
                print(f"{row['path']}:{f['line']}: {f['severity']}: "
                      f"{f['rule']}: {f['message']}")
    else:
        for row in rows:
            if row["findings"]:
                print(f"{row['path']}: {len(row['findings'])} finding(s)")
        print(f"errors: {errors}")
    return 0 if errors == 0 else 1


def selftest() -> None:
    """Assert the guard fires on refused prose and stays quiet on house prose."""
    glossary = {"harness"}
    bad = ("The pipeline offers a robust and comprehensive solution.\n")
    good = ("The pipeline writes one manifest per run and refuses a record "
            "whose checksum does not match.\n")
    assert any(f["rule"] == "VOCAB-01" for f in check_text(bad, glossary))
    assert not check_text(good, glossary)
    assert not any(f["rule"] == "VOCAB-01"
                   for f in check_text("The harness froze the candidate.\n",
                                       glossary))
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        raise SystemExit(main())
