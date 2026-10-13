"""Assemble the manuscript and the supplementary information from the section files.

Usage:  py -3 manuscript/build/assemble.py [main|supp|both|main-ru|supp-ru|both-ru] [--draft]

Reads manuscript/sections/*.md, expands {{IMG:key}}, {{CODE:path}} and the cross-reference markers,
numbers the citations ([@key]) in order of appearance, appends the reference list, and writes
manuscript/manuscript.md and manuscript/supplementary-information.md.
--draft allows missing figures and missing citation keys (they are reported, not fatal).
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MS = HERE.parent
REPO = MS.parent
SECTIONS = MS / "sections"
SECTIONS_RU = MS / "ru" / "sections"
FIG_OUT = MS / "figures" / "out"
FIG_CAP = MS / "figures" / "captions"
FIG_CAP_RU = MS / "ru" / "captions"
HEADS_RU = {"# Introduction {#sec_intro}": "# Введение {#sec_intro}",
            "# Materials and Methods {#sec_methods}": "# Материалы и методы {#sec_methods}"}
LB, RB = "⟦", "⟧"

MAIN = [
    ("front", ["000-front.md"]),
    ("# Introduction {#sec_intro}", ["101-biology-and-formats.md", "102-computational-antibody-design.md",
                                     "103-generative-protein-models.md", "104-antibody-generators.md",
                                     "105-evaluation-specificity-developability.md", "106-gaps-aims-scope.md"]),
    ("# Materials and Methods {#sec_methods}", [
        "201-system-overview.md", "202-state-and-geometry.md", "203-immunoglobulin-contract.md", "204-data.md",
        "205-generative-model.md", "206-cycle1-training.md", "207-conditioning-and-jepa.md",
        "208-guidance-and-smc.md", "209-maturation.md", "210-judging-and-specificity.md",
        "211-liability-immunogenicity-glycans.md", "212-selection-and-decisions.md", "213-evaluation-design.md",
        "214-software-platform.md", "215-compute-and-reproducibility.md", "216-scope-ethics-licence.md"]),
    ("plain", ["300-results.md", "400-discussion.md", "500-conclusions.md", "600-declarations.md"]),
]
SUPP = [
    ("front", ["s00-front.md"]),
    ("plain", ["s01-mathematical-supplement.md", "s02-data-tables.md", "s03-evidence-gates.md",
               "s05-code.md", "s06-reproducibility-record.md",
               "s07-supplementary-figures.md"]),
]

LANG = {".py": "python", ".sh": "bash", ".json": "json", ".def": "text", ".md": "markdown", ".yaml": "yaml",
        ".yml": "yaml", ".toml": "toml", ".lean": "lean", ".txt": "text"}


def read(name: str, warn: list[str], ru: bool = False) -> str:
    p = (SECTIONS_RU if ru else SECTIONS) / name
    if not p.exists():
        warn.append(f"missing section file {name}")
        return ""
    t = p.read_text(encoding="utf-8")
    assert "\r" not in t, f"{name}: CR characters"
    return t.strip() + "\n"


def expand_img(text: str, warn: list[str], draft: bool, ru: bool = False) -> str:
    def rep(m):
        key = m.group(1)
        png = FIG_OUT / f"{key}.png"
        prov = FIG_OUT / f"{key}.provenance.json"
        cap = FIG_CAP / f"{key}.md"
        if ru:
            if (FIG_CAP_RU / f"{key}.md").exists():
                cap = FIG_CAP_RU / f"{key}.md"
            else:
                warn.append(f"no Russian caption for {key}; the English caption is used")
        if not (png.exists() and prov.exists() and cap.exists()):
            warn.append(f"figure {key} not ready (png/provenance/caption)")
            return f"**[Figure {key} pending]**"
        w_mm = min(json.loads(prov.read_text(encoding="utf-8"))["size_mm"][0], 160.0)  # text block of the Word page
        caption = " ".join(cap.read_text(encoding="utf-8").split())
        return (f'::: {{custom-style="Figure Holder"}}\n![]({png.relative_to(MS / "figures").as_posix()})'
                f'{{width={w_mm / 10:.2f}cm}}\n:::\n\n'
                f'::: {{custom-style="Image Caption"}}\n{{{{FIG:{key}}}}} {caption}\n:::')
    return re.sub(r"^\{\{IMG:([A-Za-z0-9_]+)\}\}\s*$", rep, text, flags=re.M)


def expand_code(text: str, warn: list[str]) -> str:
    def rep(m):
        rel = m.group(1)
        p = REPO / rel
        if not p.exists():
            warn.append(f"code file missing: {rel}")
            return f"**[code {rel} missing]**"
        data = p.read_bytes()
        body = data.decode("utf-8").replace("\r\n", "\n").rstrip("\n")
        digest = hashlib.sha256(data).hexdigest()
        lang = LANG.get(p.suffix, "text")
        n = body.count("\n") + 1
        return (f'::: {{custom-style="Code Title"}}\n`{rel}`  ({n} lines)\n:::\n\n'
                f'```{lang}\n{body}\n```')
    return re.sub(r"^\{\{CODE:([^}\s]+)\}\}\s*$", rep, text, flags=re.M)


def convert_markers(text: str) -> str:
    return re.sub(r"\{\{(TAB|FIG|REF|SEC|CHART|TOC):([A-Za-z0-9_]+)\}\}", lambda m: f"{LB}{m.group(1)}:{m.group(2)}{RB}", text)


def build(kind: str, draft: bool) -> Path:
    ru = kind.endswith("-ru")
    base = kind[:-3] if ru else kind
    plan = MAIN if base == "main" else SUPP
    warn: list[str] = []
    parts: list[str] = []
    for head, files in plan:
        if head not in ("front", "plain"):
            parts.append((HEADS_RU.get(head, head) if ru else head) + "\n")
        for f in files:
            parts.append(read(f, warn, ru))
    text = "\n".join(parts)
    text = expand_img(text, warn, draft, ru)
    text = expand_code(text, warn)
    # cross-reference validation (before the markers are converted)
    heading_ids = set(re.findall(r"\{#([A-Za-z0-9_]+)\}", text))
    defs = set(re.findall(r"\{\{(?:TAB|FIG):([A-Za-z0-9_]+)\}\}", text))
    for key in sorted(set(re.findall(r"\{\{SEC:([A-Za-z0-9_]+)\}\}", text)) - heading_ids):
        warn.append(f"SEC reference to unknown heading id: {key}")
    for key in sorted(set(re.findall(r"\{\{REF:([A-Za-z0-9_]+)\}\}", text)) - defs):
        warn.append(f"REF to a figure or table with no caption in this document: {key}")
    dup = [k for k in heading_ids if len(re.findall(r"\{#" + k + r"\}", text)) > 1]
    for key in sorted(dup):
        warn.append(f"duplicate heading id: {key}")
    text = convert_markers(text)

    # citations
    sys.path.insert(0, str(HERE))
    try:
        import cite  # type: ignore
        bib = cite.load_bib(MS / "ledger") if hasattr(cite, "load_bib") else json.loads((MS / "ledger" / "references.json").read_text(encoding="utf-8"))
        text, keys = cite.process(text, bib)
        refs = cite.references_markdown(keys, bib)
        entries = []
        for line in refs.splitlines():
            m = re.match(r"^\s*(\d+)\.\s+(.*)$", line)
            if m:
                entries.append(f'::: {{custom-style="Reference Entry"}}\n[{m.group(1)}] {m.group(2)}\n:::')
        text += '\n\n::: {custom-style="Heading Unnumbered"}\n' + ('Список литературы' if ru else 'References') + '\n:::\n\n' + "\n\n".join(entries) + "\n"
        print(f"{kind}: {len(keys)} cited references")
    except Exception as exc:  # noqa: BLE001
        warn.append(f"citation processing failed or unavailable: {exc}")
        if not draft:
            raise

    out = MS / (("manuscript" if base == "main" else "supplementary-information") + ("-ru" if ru else "") + ".md")
    out.write_text(text, encoding="utf-8", newline="\n")
    words = len(re.sub(r"\s+", " ", text).split())
    print(f"{kind}: wrote {out.name}, {words} words, {len(warn)} warning(s)")
    for w in warn:
        print("  WARN:", w)
    if warn and not draft:
        raise SystemExit("assemble: warnings present; rerun with --draft to allow")
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    draft = "--draft" in sys.argv
    which = args[0] if args else "both"
    for k in (["main", "supp"] if which == "both" else ["main-ru", "supp-ru"] if which == "both-ru" else [which]):
        build(k, draft)
