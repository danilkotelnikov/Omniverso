#!/usr/bin/env python3
"""Measure a documentation tree: word count, identifiers, slop-class rates."""
import json, re, sys
from pathlib import Path
from collections import Counter

DETECTORS = {
    "negation_definition_strict":
        re.compile(r"\b(?:is|are|was|were)\s+not\s+(?:a|an|the)\b[^.!?\n]{0,180}"),
    "meta_instruction":
        re.compile(r"(?:(?<=[.!?]\s)|(?<=\n)|^)\s*(This|The following|The next)\s+(section|chapter|document|table|figure|appendix|part|paragraph|note|README|file)\s+(describes?|defines?|records?)\b"),
    "meta_head":
        re.compile(r"(?im)^\s*#+\s*(how\s+to\s+read|reading\s+guide|about\s+this\s+(?:section|document))\b"),
    "abstract_hedging":
        re.compile(r"\b(?:the\s+)?(?:values?|vocabular(?:y|ies)|distinctions?|dimensions?|categor(?:y|ies)|kinds?|forms?|modes?|considerations?|aspects?|elements?|notions?|entities|objects)\b(?:\s+\w+){0,3}\s+(?:above|below|here|noted|listed)?\s*(?:describes?|define(?:s|d)?|denotes?|captures?|represents?|encodes?|reflects?|characteri[sz]es?|instantiates?|carries|carry)\b"),
}
IDENT_RE = re.compile(r"`([^`\n]+)`")
CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)

CONTENT_DIRS = {
    "Architecture","Benchmarking","Biological analysis","Data curation & availability",
    "Data pre- and postprocessing","Engine","Error management","File system",
    "Formatting","Guidelines","Hardware","SaaS","TUI","Technical stack","Workflow"
}

def measure(root: Path):
    per_section = {}
    all_words = 0
    all_idents = Counter()
    slop_counts = Counter()
    for d in sorted(root.iterdir()):
        if not d.is_dir() or d.name not in CONTENT_DIRS: continue
        words_here = 0
        idents_here = Counter()
        slop_here = Counter()
        for md in sorted(d.rglob("*.md")):
            text = md.read_text(encoding="utf-8")
            words_here += len(text.split())
            stripped = CODE_FENCE_RE.sub("", text)
            for m in IDENT_RE.finditer(stripped):
                idents_here[m.group(1)] += 1
            for cls, rx in DETECTORS.items():
                slop_here[cls] += len(rx.findall(stripped))
        per_section[d.name] = {
            "words": words_here,
            "identifiers": sum(idents_here.values()),
            "unique_identifiers": len(idents_here),
            "slop": dict(slop_here),
        }
        all_words += words_here
        all_idents.update(idents_here)
        slop_counts.update(slop_here)
    return {
        "per_section": per_section,
        "total_words": all_words,
        "total_identifier_occurrences": sum(all_idents.values()),
        "total_unique_identifiers": len(all_idents),
        "slop_counts": dict(slop_counts),
        "unique_idents_set": sorted(all_idents.keys()),
    }

if __name__ == "__main__":
    root = Path(sys.argv[1])
    out = measure(root)
    if len(sys.argv) > 2 and sys.argv[2] == "--dump-idents":
        Path(sys.argv[3]).write_text("\n".join(out["unique_idents_set"]))
    out.pop("unique_idents_set")
    print(json.dumps(out, indent=2, ensure_ascii=False))
