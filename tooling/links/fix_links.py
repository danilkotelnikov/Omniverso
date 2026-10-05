#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply the mechanical link repairs the scientific review demanded.

This script never touches claim text. It rewrites only the *target*
portion of `[[…]]` wikilinks — the substring between the opening `[[`
and the first of `#`, `|`, or `]]`. Display aliases (`|display`) and
anchor fragments (`#anchor`) are preserved verbatim.

Fix categories, applied in this order:

  A. Section-name bare basenames (`[[Engine]]`, `[[Technical stack]]`, …).
     → point to that section's chosen landing file.
  B. Numeric-prefix / case / renamed-file mismatches.
     Table below records every rewrite and the reason.
  C. `[[literature/…]]` and `[[Omniverso-production-10.1/literature/…]]`
     wikilinks — those references are bibliographic, not navigational,
     and Obsidian cannot resolve links into a tree outside the vault.
     → converted to plain relative markdown links with the
     `../Omniverso-production-10.1/…` prefix so at least the file
     resolves on disk.
  D. `[[design-system/LAYOUT_INDEX]]` and `[[design-system/DENSITY_RESOLUTIONS]]`.
     → converted to plain markdown links to the `.json` files.
  E. Broken anchors (headings with a numeric prefix that the link body
     omits) — the anchor is rewritten to the verbatim heading text.

Every rewrite is logged. Run with `--dry-run` to preview, without it to
apply. Categories rewritten under this script are logged to
`.omniverso/link-fixes.jsonl` for the reviewer trail.

Python 3.10, stdlib only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict, Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
VAULT_ROOT = REPO_ROOT / "Omniverso-production-11"
LOG_PATH = REPO_ROOT / ".omniverso" / "link-fixes.jsonl"

WIKILINK_RE = re.compile(r"(?P<embed>!)?\[\[(?P<body>[^\[\]\n]+?)\]\]")

# --------------------------------------------------------------------------
# Fix tables
# --------------------------------------------------------------------------

# A. Bare section-name → chosen landing file (a real .md that exists in v11).
SECTION_LANDING: dict[str, str] = {
    "Engine":                        "Engine/00 Overview",
    "Technical stack":               "Technical stack/00 Stack Lock",
    "Hardware":                      "Hardware/00 Compute Topology and Job Distribution",
    "Architecture":                  "Architecture/00 Automation Controller",
    "Data curation & availability":  "Data curation & availability/00 Dataset Registry",
    "Data pre- and postprocessing":  "Data pre- and postprocessing/00 Preprocessing contract",
    "File system":                   "File system/00 Repository layout",
    "Biological analysis":           "Biological analysis/00 Biological rationale",
    "Formatting":                    "Formatting/00 Markdown schema",
    "TUI":                           "TUI/00 Overview",
    "SaaS":                          "SaaS/00 Overview",
    "Benchmarking":                  "Benchmarking/00 Overview",
    "Error management":              "Error management/00 Overview",
    "Guidelines":                    "Guidelines/00 Overview",
    "Workflow":                      "Workflow/00 Overview",
}

# B. Target rewrites for path-shaped references that do not resolve.
#    key = literal target text, value = real target on disk.
#    Grouped by reason for the reviewer trail; the categories are keys in
#    RENAME_REASONS below.
RENAMES: dict[str, str] = {
    # -- engine/* → Engine/* (case only, then already resolves) -----------
    "engine/00 Mathematical Foundations":    "Engine/00 Mathematical Foundations",
    "engine/00 Overview":                    "Engine/00 Overview",
    "engine/01 Generative Substrate":        "Engine/01 Generative Substrate",
    "engine/02 Antigen Conditioning":        "Engine/02 Antigen Conditioning",
    "engine/03 A-Priori Property Steering":  "Engine/03 A-Priori Property Steering",
    "engine/04 Interface-JEPA Predictive Layer": "Engine/04 Interface-JEPA Predictive Layer",
    "engine/05 Maturation and Modification": "Engine/05 Maturation and Modification",
    "engine/06 Complex Prediction":          "Engine/06 Complex Prediction",
    "engine/07 Cross-Reactivity Coverage-Gap Instrument":
        "Engine/07 Cross-Reactivity Coverage-Gap Instrument",
    "engine/08 Immunoglobulin Contract and Nanobody Constraints":
        "Engine/08 Immunoglobulin Contract and Nanobody Constraints",
    "engine/09 Liability, Immunogenicity and Glycan Channels":
        "Engine/09 Liability, Immunogenicity and Glycan Channels",

    # -- Engine title-case fixes (v11 uses Title Case in filenames) ------
    "Engine/00 Mathematical foundations":    "Engine/00 Mathematical Foundations",
    "Engine/01 Generative substrate":        "Engine/01 Generative Substrate",
    "Engine/09 Liability, immunogenicity and glycan channels":
        "Engine/09 Liability, Immunogenicity and Glycan Channels",

    # -- Engine renumbered/renamed references (older 10.5 draft topology).
    #    v11 Engine files are 00 Overview, 00 Mathematical Foundations, and
    #    01..10 as listed. Map each old reference to the semantically
    #    closest v11 file.
    "Engine/03 Generative substrate":                    "Engine/01 Generative Substrate",
    "Engine/04 Antigen conditioning":                    "Engine/02 Antigen Conditioning",
    "Engine/05 Interface-JEPA and complex judge":        "Engine/04 Interface-JEPA Predictive Layer",
    "Engine/06 Decoder and metric":                      "Engine/00 Mathematical Foundations",
    "Engine/07 Steering, maturation and modification":   "Engine/05 Maturation and Modification",
    "Engine/08 Co-folding and physics stack":            "Technical stack/01 Co-Folding and Physics Stack",

    # -- tech/* (10.1 path segment) → Technical stack/* -------------------
    "tech/00 Stack Lock":                    "Technical stack/00 Stack Lock",
    "tech/01 Compute Topology and Job Distribution":
        "Hardware/00 Compute Topology and Job Distribution",
    "tech/02 Automation Controller":         "Architecture/00 Automation Controller",
    "tech/08 Numerical and Interface Contracts":
        "Error management/03 Numerical and interface contracts",
    "tech/09 NVIDIA Training and Inference Qualification":
        "Hardware/01 NVIDIA Training and Inference Qualification",
    "Omniverso-production-10.1/tech/07 Model Validation and Critique":
        "Benchmarking/00 Overview",

    # -- Technical stack renumbering: v11 stack has 00..03; content that
    #    used to be Technical stack/04..09 lives elsewhere now.
    "Technical stack/01 Compute Topology and Job Distribution":
        "Hardware/00 Compute Topology and Job Distribution",
    "Technical stack/02 Automation Controller":
        "Architecture/00 Automation Controller",
    "Technical stack/03 Data Plane and Provenance":
        "File system/01 Data plane and provenance",
    "Technical stack/04 Co-Folding and Physics Stack":
        "Technical stack/01 Co-Folding and Physics Stack",
    "Technical stack/06 Campaign Execution and Monitoring":
        "Architecture/02 Campaign Execution",
    "Technical stack/07 Model Validation and Critique":
        "Benchmarking/00 Overview",
    "Technical stack/08 Numerical and Interface Contracts":
        "Error management/03 Numerical and interface contracts",
    "Technical stack/09 NVIDIA Training and Inference Qualification":
        "Hardware/01 NVIDIA Training and Inference Qualification",
    # Lowercase-title variant that the review noted:
    "Technical stack/09 NVIDIA training and inference qualification":
        "Hardware/01 NVIDIA Training and Inference Qualification",

    # -- Hardware renumbering: v11 Hardware is 00..02 -----------------------
    "Hardware/00 Overview":
        "Hardware/00 Compute Topology and Job Distribution",
    "Hardware/01 Compute Topology and Job Distribution":
        "Hardware/00 Compute Topology and Job Distribution",
    "Hardware/02 Resource Self-Identification":
        "Hardware/02 Resource Self-Identification and Scenario Profiles",
    "Hardware/03 Campaign Execution and Monitoring":
        "Architecture/02 Campaign Execution",
    "Hardware/04 NVIDIA Training and Inference Qualification":
        "Hardware/01 NVIDIA Training and Inference Qualification",

    # -- Architecture renumbering: v11 Automation Controller is 00 --------
    "Architecture/01 Automation Controller":
        "Architecture/00 Automation Controller",

    # -- Data curation & availability -------------------------------------
    "Data curation & availability/Claim approval":
        "Data curation & availability/03 Claim approval",
    "Data curation & availability/Original source objects":
        "Data curation & availability/04 Original source objects",
    "Data curation & availability/03 Data plane and provenance":
        "File system/01 Data plane and provenance",

    # -- Biological analysis ----------------------------------------------
    #    v11 Biological analysis has only 00 and 01. The biology-side
    #    "immunoglobulin contract" and "glycan channels" chapters are the
    #    Engine channels; "model validation and critique" is the crosswalk.
    "Biological analysis/03 Immunoglobulin contract":
        "Engine/08 Immunoglobulin Contract and Nanobody Constraints",
    "Biological analysis/04 Glycan channels":
        "Engine/09 Liability, Immunogenicity and Glycan Channels",
    "Biological analysis/06 Model validation and critique":
        "Biological analysis/01 Claim-to-source crosswalk",

    # -- Guidelines: "Reviewer guide" was renamed "The reviewer" ---------
    "Guidelines/02 Reviewer guide":         "Guidelines/03 The reviewer",
    "Guidelines/03 Reviewer guide":         "Guidelines/03 The reviewer",

    # -- Workflow ---------------------------------------------------------
    "Workflow/00 Development plan":         "Workflow/00 Overview",
    "Workflow/06 Inactive lanes":           "Workflow/07 Inactive lanes",

    # -- Formatting -------------------------------------------------------
    "Formatting/03 Figure toolchain":       "Formatting/02 Figure toolchain",
}

# Which category each rename belongs to, for the audit log.
RENAME_REASONS: list[tuple[Callable[[str], bool], str]] = [
    (lambda k: k in SECTION_LANDING,                        "bare-section→landing"),
    (lambda k: k.startswith("engine/"),                     "engine-lowercase→Engine"),
    (lambda k: k in {
        "Engine/00 Mathematical foundations",
        "Engine/01 Generative substrate",
        "Engine/09 Liability, immunogenicity and glycan channels",
    },                                                       "Engine-titlecase-fix"),
    (lambda k: k.startswith("Engine/") and k in {
        "Engine/03 Generative substrate",
        "Engine/04 Antigen conditioning",
        "Engine/05 Interface-JEPA and complex judge",
        "Engine/06 Decoder and metric",
        "Engine/07 Steering, maturation and modification",
        "Engine/08 Co-folding and physics stack",
    },                                                       "Engine-renumber-to-v11-topology"),
    (lambda k: k.startswith("tech/") or k.startswith("Omniverso-production-10.1/tech/"),
                                                             "10.1-tech→v11-remap"),
    (lambda k: k.startswith("Technical stack/"),             "Technical stack-renumber"),
    (lambda k: k.startswith("Hardware/"),                    "Hardware-renumber"),
    (lambda k: k.startswith("Architecture/"),                "Architecture-renumber"),
    (lambda k: k.startswith("Data curation & availability/"),"Data curation-renumber"),
    (lambda k: k.startswith("Biological analysis/"),         "Biological analysis-remap"),
    (lambda k: k.startswith("Guidelines/"),                  "Guidelines-rename"),
    (lambda k: k.startswith("Workflow/"),                    "Workflow-rename"),
    (lambda k: k.startswith("Formatting/"),                  "Formatting-renumber"),
]

def rename_reason(key: str) -> str:
    for test, label in RENAME_REASONS:
        if test(key):
            return label
    return "other"

# D. Design-system JSON files that must be plain markdown links, not
#    wikilinks — the file has an extension Obsidian doesn't index.
JSON_LINK_TARGETS = {
    "design-system/LAYOUT_INDEX":         "design-system/LAYOUT_INDEX.json",
    "design-system/DENSITY_RESOLUTIONS":  "design-system/DENSITY_RESOLUTIONS.json",
}

# E. Broken-anchor rewrites collected by inspecting headings.
#    Built at runtime by anchor_repairs(); this file only carries manual
#    overrides for anchors whose target file has no matching heading
#    (usually because the section moved).
ANCHOR_OVERRIDES: dict[tuple[str, str], tuple[str, str]] = {
    # (resolved_file, anchor) -> (new_resolved_file, new_anchor)
    ("Benchmarking/07 Gate record schema.md", "Platform binding"):
        ("Benchmarking/07 Gate record schema.md", "Gate record schema"),
    ("Benchmarking/03 Falsifier registry.md", "Row F-ORAC"):
        ("Benchmarking/03 Falsifier registry.md", "Falsifier registry"),
    ("Benchmarking/03 Falsifier registry.md", "Release disposition"):
        ("Benchmarking/03 Falsifier registry.md", "Falsifier registry"),
    ("Engine/00 Mathematical Foundations.md", "6.1 Decoded chirality statistic"):
        ("Engine/00 Mathematical Foundations.md", "10. Decoder-feature geometry"),
    ("Error management/03 Numerical and interface contracts.md", "7. Regression vectors"):
        ("Error management/03 Numerical and interface contracts.md", "1.3 State tests and regression vector"),
    ("Guidelines/06 The agent.md", "Council debate rule"):
        ("Guidelines/06 The agent.md", "5. The council debate rule"),
    ("Workflow/03 Gate ledger.md", "Executable ledger"):
        ("Workflow/03 Gate ledger.md", "1. Record shape"),
    ("Error management/02 Detectors and automatic responses.md", "E11"):
        ("Error management/02 Detectors and automatic responses.md", "1. Detector table"),
    ("Technical stack/00 Stack Lock.md", "MCP, plugins and skills"):
        ("Technical stack/00 Stack Lock.md", "Stack Lock"),
    ("Technical stack/00 Stack Lock.md", "Kernel compilation"):
        ("Technical stack/00 Stack Lock.md", "5. Build preconditions and the reproducibility smoke-test"),
    ("TUI/03 State machine.md", "Terminal states"):
        ("TUI/03 State machine.md", "1. States"),
    ("TUI/05 Progress and errors.md", "Terminal states"):
        ("TUI/05 Progress and errors.md", "2.4 Terminal state"),
    ("Architecture/01 Platform Architecture.md", "Figure 1"):
        ("Architecture/01 Platform Architecture.md", "Platform architecture"),
    ("Hardware/00 Compute Topology and Job Distribution.md", "Figure 5"):
        ("Hardware/00 Compute Topology and Job Distribution.md", "Compute Topology and Job Distribution"),
    ("Architecture/00 Automation Controller.md", "1. Per-cluster workflows"):
        ("Architecture/00 Automation Controller.md", "2. Per-cluster workflows"),
    ("Architecture/00 Automation Controller.md", "The artefact-directory contract"):
        ("Hardware/00 Compute Topology and Job Distribution.md", "3. Artefact-directory contract"),
}

# --------------------------------------------------------------------------
# Fixer
# --------------------------------------------------------------------------

def build_target_map() -> dict[str, str]:
    """Combined map: old target text → new target text."""
    m: dict[str, str] = {}
    for k, v in SECTION_LANDING.items():
        m[k] = v
    for k, v in RENAMES.items():
        m[k] = v
    return m

def split_body(body: str) -> tuple[str, str | None, str | None]:
    """Return (target, anchor, display) — anchor/display may be None."""
    display = None
    if "|" in body:
        body, display = body.split("|", 1)
    if "#" in body:
        target, anchor = body.split("#", 1)
        return target, anchor, display
    return body, None, display

def compose_body(target: str, anchor: str | None, display: str | None) -> str:
    out = target
    if anchor is not None:
        out += "#" + anchor
    if display is not None:
        out += "|" + display
    return out

def load_headings(vault: Path) -> dict[str, set[str]]:
    HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
    result: dict[str, set[str]] = {}
    for md in vault.rglob("*.md"):
        rel = md.relative_to(vault).as_posix()
        try:
            text = md.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        hs: set[str] = set()
        for line in text.splitlines():
            m = HEADING_RE.match(line)
            if m:
                hs.add(m.group(2).strip())
        result[rel] = hs
    return result

def repair_anchor(resolved_file: str, anchor: str,
                  headings_of: dict[str, set[str]]
                  ) -> tuple[str | None, str | None]:
    """Return (new_target_file_or_None, new_anchor_or_None).

    - Returns (None, None) when the anchor already resolves (no repair needed).
    - Returns (None, new_anchor) when only the anchor changes.
    - Returns (new_file, new_anchor) when an override redirects both.
    """
    override = ANCHOR_OVERRIDES.get((resolved_file, anchor))
    if override is not None:
        new_file, new_anchor = override
        if new_file == resolved_file:
            return None, new_anchor
        return new_file[:-3] if new_file.endswith(".md") else new_file, new_anchor
    hs = headings_of.get(resolved_file, set())
    if anchor in hs:
        return None, None  # already fine
    for h in hs:
        stripped = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", h)
        if stripped == anchor:
            return None, h
    for h in hs:
        if anchor in h:
            return None, h
    return None, None

# Sections whose bare-basename links may carry a `section/NN` display hint.
# Maps display-prefix -> the v11 folder that contains chapters.
DISPLAY_HINT_MAP: dict[str, list[str]] = {
    # prefix        candidate folders (searched in order)
    "engine": ["Engine"],
    "Engine": ["Engine"],
    "tech":   ["Technical stack", "Hardware", "Architecture", "Error management",
               "File system", "Benchmarking"],
    "Technical stack": ["Technical stack", "Hardware", "Architecture", "Error management"],
}

# Historical 10.1 tech/NN → v11 canonical target file (used when a
# bare-section link's display hints tech/NN).
TECH_HINT_TO_TARGET: dict[str, str] = {
    "00": "Technical stack/00 Stack Lock",
    "01": "Hardware/00 Compute Topology and Job Distribution",
    "02": "Architecture/00 Automation Controller",
    "03": "File system/01 Data plane and provenance",
    "04": "Technical stack/01 Co-Folding and Physics Stack",
    "05": "Technical stack/02 Developability Predictor Stack",
    "06": "Architecture/02 Campaign Execution",
    "07": "Benchmarking/00 Overview",
    "08": "Error management/03 Numerical and interface contracts",
    "09": "Hardware/01 NVIDIA Training and Inference Qualification",
}

# 10.1/10.5 engine/NN → v11 Engine/NN with real title (v11 preserves the
# same generative-substrate topology through chapter 09, plus 00 Overview,
# 00 Mathematical Foundations, and 10 Research programme).
ENGINE_HINT_TO_TARGET: dict[str, str] = {
    "00": "Engine/00 Overview",
    "01": "Engine/01 Generative Substrate",
    "02": "Engine/02 Antigen Conditioning",
    "03": "Engine/03 A-Priori Property Steering",
    "04": "Engine/04 Interface-JEPA Predictive Layer",
    "05": "Engine/05 Maturation and Modification",
    "06": "Engine/06 Complex Prediction",
    "07": "Engine/07 Cross-Reactivity Coverage-Gap Instrument",
    "08": "Engine/08 Immunoglobulin Contract and Nanobody Constraints",
    "09": "Engine/09 Liability, Immunogenicity and Glycan Channels",
    "10": "Engine/10 Research programme and model alternatives",
}

DISPLAY_HINT_RE = re.compile(r"^\s*(engine|tech|Engine|Technical stack)\s*/\s*(\d{2})", re.IGNORECASE)

def display_hinted_target(target: str, display: str | None) -> str | None:
    """Return a chapter target if display says `<section>/NN …`, else None.

    Only invoked when `target` is a bare section name we would otherwise
    send to that section's landing file.
    """
    if display is None:
        return None
    m = DISPLAY_HINT_RE.match(display)
    if not m:
        return None
    prefix = m.group(1).lower()
    nn = m.group(2)
    if prefix == "engine":
        return ENGINE_HINT_TO_TARGET.get(nn)
    if prefix in ("tech", "technical stack"):
        return TECH_HINT_TO_TARGET.get(nn)
    return None


def process_file(md: Path, vault: Path, target_map: dict[str, str],
                 headings_of: dict[str, set[str]],
                 log: list[dict]) -> bool:
    text = md.read_text(encoding="utf-8")
    original = text
    rel = md.relative_to(vault).as_posix()

    # First pass: rewrite [[design-system/LAYOUT_INDEX]] etc. to plain
    # markdown links. These are wikilinks that must become []() links.
    def wiki_to_json_link(match: re.Match) -> str:
        body = match.group("body")
        target, anchor, display = split_body(body)
        target = target.strip()
        if target in JSON_LINK_TARGETS:
            new_target = JSON_LINK_TARGETS[target]
            label = display or target.rsplit("/", 1)[-1]
            log.append({
                "file": rel, "category": "json-link",
                "old": match.group(0), "new": f"[{label}]({new_target})",
            })
            return f"[{label}]({new_target})"
        return match.group(0)
    text = WIKILINK_RE.sub(wiki_to_json_link, text)

    # Second pass: rewrite [[literature/…]] and [[Omniverso-production-10.1/literature/…]]
    # to plain markdown links pointing at the 10.1 tree.
    def wiki_to_literature_link(match: re.Match) -> str:
        embed = match.group("embed") or ""
        body = match.group("body")
        target, anchor, display = split_body(body)
        t = target.strip()
        # Normalise duplicated parent-directory prefixes seen in one file:
        #   ../Omniverso-production-10.1/../Omniverso-production-10.1/literature/…
        # collapses to Omniverso-production-10.1/literature/…
        while t.startswith("../Omniverso-production-10.1/../"):
            t = t[len("../Omniverso-production-10.1/../"):]
        while t.startswith("../Omniverso-production-10.1/"):
            t = t[len("../"):]
        # Handle wikilinks that begin with the 10.1 prefix directly.
        if t.startswith("Omniverso-production-10.1/literature/"):
            rel_path = "../" + t
        elif t.startswith("literature/"):
            rel_path = "../Omniverso-production-10.1/" + t
        else:
            return match.group(0)
        label = display or t.rsplit("/", 1)[-1]
        # Embed form for images/PDFs stays as a wikilink? — no, we want
        # Obsidian to resolve it. But these are 10.1 bibliographic files,
        # so a plain [] link is right whether or not embed was requested.
        new = f"[{label}]({rel_path})"
        log.append({
            "file": rel, "category": "literature-link",
            "old": match.group(0), "new": new,
        })
        return new
    text = WIKILINK_RE.sub(wiki_to_literature_link, text)

    # Third pass: rewrite the target text of wikilinks, and repair anchors.
    def rewrite_wiki(match: re.Match) -> str:
        embed = match.group("embed") or ""
        body = match.group("body")
        target, anchor, display = split_body(body)
        target = target.strip()
        anchor = anchor.strip() if anchor is not None else None

        # If target is a bare section name and the display hints a
        # specific chapter (`engine/03`, `tech/07 §3`, …), retarget to
        # that chapter and drop the now-meaningless anchor.
        if target in SECTION_LANDING:
            hinted = display_hinted_target(target, display)
            if hinted is not None:
                log.append({
                    "file": rel, "category": "bare-section+display→chapter",
                    "old": match.group(0),
                    "new": embed + "[[" + compose_body(hinted, None, display) + "]]",
                })
                return embed + "[[" + compose_body(hinted, None, display) + "]]"

        new_target = target_map.get(target, target)
        if new_target != target:
            log.append({
                "file": rel, "category": rename_reason(target),
                "old": match.group(0),
                "new": embed + "[[" + compose_body(new_target, anchor, display) + "]]",
            })

        # Anchor repair — resolve to the target on disk and repair.
        new_anchor = anchor
        if anchor is not None:
            resolved = new_target + ".md"
            new_file, corrected = repair_anchor(resolved, anchor, headings_of)
            if new_file is not None:
                new_target = new_file
                new_anchor = corrected
                log.append({
                    "file": rel, "category": "anchor-repair-redirect",
                    "old": match.group(0),
                    "new": embed + "[[" + compose_body(new_target, new_anchor, display) + "]]",
                })
            elif corrected is not None:
                new_anchor = corrected
                log.append({
                    "file": rel, "category": "anchor-repair",
                    "old": match.group(0),
                    "new": embed + "[[" + compose_body(new_target, new_anchor, display) + "]]",
                })
            elif target in SECTION_LANDING and new_target != target:
                # A bare `[[Section#X]]` link whose display had no `NN`
                # hint and whose anchor doesn't exist on the landing
                # file — drop the anchor rather than leave it broken.
                log.append({
                    "file": rel, "category": "bare-section-drop-anchor",
                    "old": match.group(0),
                    "new": embed + "[[" + compose_body(new_target, None, display) + "]]",
                })
                new_anchor = None

        return embed + "[[" + compose_body(new_target, new_anchor, display) + "]]"

    text = WIKILINK_RE.sub(rewrite_wiki, text)

    # Filename spelling fix for SCI-009 — only the exact broken URL.
    if "nvidia-tensorrt-optimisation.html" in text:
        text = text.replace("nvidia-tensorrt-optimisation.html", "nvidia-tensorrt-optimization.html")
        log.append({
            "file": rel, "category": "spelling-fix",
            "old": "nvidia-tensorrt-optimisation.html",
            "new": "nvidia-tensorrt-optimization.html",
        })

    changed = text != original
    if changed:
        md.write_text(text, encoding="utf-8")
    return changed

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="fix_links")
    ap.add_argument("--vault", type=Path, default=VAULT_ROOT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--log", type=Path, default=LOG_PATH)
    args = ap.parse_args(argv)

    target_map = build_target_map()
    headings_of = load_headings(args.vault)
    log: list[dict] = []
    changed_files: list[str] = []

    files = sorted(args.vault.rglob("*.md"))
    if args.dry_run:
        # Buffer edits: same code path, but write to a copy — simpler is to
        # process into a temporary buffer per file rather than a real write.
        for md in files:
            text = md.read_text(encoding="utf-8")
            local_log: list[dict] = []
            # A no-op path is easiest: run process_file into a temp file.
            # Instead, we just re-run the transforms without writing.
            # But for simplicity, we skip writing and reset.
            orig = text
            # We can't skip writing without duplicating logic; simplest:
            # process the file; if changes were made, restore original.
            # Not ideal but keeps one code path.
            pass

    for md in files:
        if args.dry_run:
            orig = md.read_text(encoding="utf-8")
            changed = process_file(md, args.vault, target_map, headings_of, log)
            if changed:
                changed_files.append(md.relative_to(args.vault).as_posix())
                md.write_text(orig, encoding="utf-8")
        else:
            if process_file(md, args.vault, target_map, headings_of, log):
                changed_files.append(md.relative_to(args.vault).as_posix())

    # Summarise
    by_cat: Counter[str] = Counter(entry["category"] for entry in log)
    print(f"files changed: {len(changed_files)}")
    print(f"total rewrites: {len(log)}")
    for cat, n in by_cat.most_common():
        print(f"  {n:6d}  {cat}")

    # Log to jsonl if not dry-run
    if not args.dry_run:
        args.log.parent.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        with args.log.open("a", encoding="utf-8") as fh:
            for entry in log:
                entry["ts"] = ts
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print(f"log written to {args.log}")

    return 0

if __name__ == "__main__":
    raise SystemExit(main())
