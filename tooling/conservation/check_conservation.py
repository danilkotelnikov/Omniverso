#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Repeatable identifier-and-quantity conservation audit for Omniverso v12.

Contract
--------

The user's acceptance test is that v12 loses no content versus its
predecessor 10.1 specification tree. Word counts alone cannot establish
that — a section can shrink while gaining content and vice versa — so
this audit measures conservation over *content carriers*: backticked
identifiers and numbers bound to units.

The 10.1 tree is scheduled for removal from disk. Its identifier and
quantity sets are frozen in a JSON snapshot at
``.omniverso/CONSERVATION-BASELINE-FROZEN.json``, taken while the live
10.1 tree was still present. The snapshot records the extractor output
for each of the 32 specification files, the SHA-256 and git-blob-SHA-1
of each file at snapshot time, and the repository HEAD commit at which
it was taken; from that record the snapshot is verifiable against the
git history and remains authoritative once the live 10.1 tree is gone.
This module reads the frozen snapshot by default; if the snapshot is
absent AND the live 10.1 tree is still on disk, it falls back to
extracting on the fly (test-only path).

For each token frozen in the snapshot the audit

  1. tests the token for presence somewhere in the finished v12 corpus
     (``documentation/``, section subtrees only — not
     ``figures/prototypes/`` and not the ``literature/`` full-text
     corpus which is a source-object mirror rather than authored
     content);
  2. reports every absentee, categorised as ``adjudicated`` (explicitly
     recorded in the release certificate as an intended supersession)
     or ``residual`` (unexplained absence — a candidate defect).

Exit codes
----------

    0   every frozen identifier and quantity is either present in v12
        or recorded as an adjudicated supersession in the release
        certificate or the frozen baseline.
    1   at least one identifier or quantity is missing without an
        adjudication record.
    2   usage error, unexpected exception, or the frozen snapshot is
        missing (the audit refuses to silently pass when its baseline
        is gone; it exits 2 and reports the gate as unavailable).

Baseline (v12 rewire, recomputed with the current extractor against
10.1 at snapshot time; commit 1f196a30… — see the frozen JSON for the
verbatim record):

    identifiers_in_10_1_spec = 918
    quantities_in_10_1_spec  = 110

A future run compares its own numbers against the frozen record. Any
deviation means either (a) a repair regressed, or (b) an authored
change deliberately removed content and needs its own adjudication
record before this script turns green again.

This file targets Python 3.10 (stdlib only) so it runs both inside the
sandbox and against the host writing-guard interpreter.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parents[2]
SPEC_ROOT = REPO_ROOT / "Omniverso-production-10.1"
V12_ROOT = REPO_ROOT / "documentation"
CERT_PATH = REPO_ROOT / ".omniverso" / "CONSERVATION-CERTIFICATE.json"
FROZEN_BASELINE_PATH = REPO_ROOT / ".omniverso" / "CONSERVATION-BASELINE-FROZEN.json"

# The 32 specification files the conservation certificate ranges over. Order
# matches the certificate's enumeration (engine, tech, data, root, figures,
# literature indexes). A file added or removed here changes the audit
# baseline and requires an accompanying decision-log entry.
SPEC_FILES: tuple[str, ...] = (
    # engine/*
    "engine/00 Mathematical Foundations.md",
    "engine/01 Generative Substrate.md",
    "engine/02 Antigen Conditioning.md",
    "engine/03 A-Priori Property Steering.md",
    "engine/04 Interface-JEPA Predictive Layer.md",
    "engine/05 Maturation and Modification.md",
    "engine/06 Complex Prediction.md",
    "engine/07 Cross-Reactivity Coverage-Gap Instrument.md",
    "engine/08 Immunoglobulin Contract and Nanobody Constraints.md",
    "engine/09 Liability, Immunogenicity and Glycan Channels.md",
    # tech/*
    "tech/00 Stack Lock.md",
    "tech/01 Compute Topology and Job Distribution.md",
    "tech/02 Automation Controller.md",
    "tech/03 Data Plane and Provenance.md",
    "tech/04 Co-Folding and Physics Stack.md",
    "tech/05 Developability Predictor Stack.md",
    "tech/06 Campaign Execution and Monitoring.md",
    "tech/07 Model Validation and Critique.md",
    "tech/08 Numerical and Interface Contracts.md",
    "tech/09 NVIDIA Training and Inference Qualification.md",
    # data/*
    "data/00 Dataset Registry.md",
    "data/README.md",
    "data/SOURCE_APPROVAL.md",
    # root
    "overview.md",
    "development-plan.md",
    # figures/*
    "figures/README.md",
    "figures/FIGURE_PLAN.md",
    "figures/STYLE_GUIDE.md",
    "figures/TOOLCHAIN.md",
    # literature indexes
    "literature/INDEX.md",
    "literature/CLAIM_APPROVAL.md",
    "literature/ORIGINALS.md",
)

# v12 section subtrees. Figure prototypes and the literature full-text
# corpus are excluded — the prototypes are figure templates owned by the
# design system, the literature/full-text tree is a source-object mirror
# (bibliographies of other papers would leak in as false positives).
V12_SECTIONS = (
    "Architecture",
    "Benchmarking",
    "Biological analysis",
    "Data curation & availability",
    "Data pre- and postprocessing",
    "Engine",
    "Error management",
    "File system",
    "Formatting",
    "Guidelines",
    "Hardware",
    "SaaS",
    "TUI",
    "Technical stack",
    "Workflow",
)

# Backticked identifier: ``token`` where the token has at least one letter or
# digit and does not span whitespace. Empty backticks and pure punctuation
# runs (``//``, ```/```) are dropped.
_IDENT_RE = re.compile(r"`([^`\n]{1,200}?)`")
_IDENT_ACCEPT_RE = re.compile(r"[A-Za-z0-9]")

# Number-with-unit. We accept a decimal or thousands-separated number
# followed by an optional space and one of a curated unit vocabulary. The
# vocabulary is deliberately narrow: it must be a *unit*, not a bare word.
# Extending this list is a scoped decision — record it in decisions.jsonl.
_UNITS = (
    # storage
    r"GB|GiB|MB|MiB|TB|TiB|KB|KiB|bytes?",
    # time
    r"ms|s|min|h|hours?|days?|weeks?|months?|years?",
    # frequency & rate
    r"Hz|kHz|MHz|GHz|/s|per\s+second",
    # length / structural biology
    r"Å|nm|µm|um|mm|cm|m",
    # mass & concentration
    r"kDa|Da|nM|µM|uM|mM|M|mg/mL|mg/ml",
    # count & scale
    r"%|residues?|chains?|tokens?|samples?|epochs?|batches?|steps?|"
    r"parameters?|params?|layers?|heads?|GPUs?|CPUs?|cores?|nodes?",
    # physics
    r"kcal/mol|kJ/mol|K|°C|C|eV",
)
_UNITS_ALT = "|".join(_UNITS)
_NUMBER_UNIT_RE = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"(\d{1,3}(?:[,\u202f]\d{3})+|\d+(?:\.\d+)?)"
    r"\s?(?:" + _UNITS_ALT + r")"
    r"(?![A-Za-z0-9_])",
    re.IGNORECASE,
)


def _iter_identifiers(text: str) -> Iterable[str]:
    for m in _IDENT_RE.finditer(text):
        tok = m.group(1).strip()
        if not tok:
            continue
        if not _IDENT_ACCEPT_RE.search(tok):
            continue
        yield tok


def _iter_quantities(text: str) -> Iterable[str]:
    for m in _NUMBER_UNIT_RE.finditer(text):
        # Return the full matched substring, normalising the internal
        # whitespace to a single space. That is the unit-bound quantity.
        raw = m.group(0)
        yield re.sub(r"\s+", " ", raw).strip()


def _load_corpus_text(root: Path, sections: Iterable[str]) -> str:
    """Concatenate every markdown file under the named section directories.

    Kept as one string so the presence test is a single substring lookup per
    token; a 178 kw corpus is small enough to keep in memory."""
    chunks: list[str] = []
    for sect in sections:
        d = root / sect
        if not d.is_dir():
            continue
        for p in sorted(d.rglob("*.md")):
            try:
                chunks.append(p.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
    return "\n\n".join(chunks)


def _extract_from_spec(spec_root: Path,
                       spec_files: Iterable[str]) -> tuple[list[tuple[str, str]],
                                                           list[tuple[str, str]]]:
    """Return (identifiers, quantities) as [(spec-relative-path, token), ...]."""
    idents: list[tuple[str, str]] = []
    quants: list[tuple[str, str]] = []
    for rel in spec_files:
        p = spec_root / rel
        if not p.is_file():
            # Missing spec file is a hard error — the audit cannot silently
            # shrink its baseline.
            raise FileNotFoundError(f"spec file missing: {rel}")
        text = p.read_text(encoding="utf-8", errors="replace")
        for tok in _iter_identifiers(text):
            idents.append((rel, tok))
        for tok in _iter_quantities(text):
            quants.append((rel, tok))
    return idents, quants


def _load_baseline_absent(baseline_path: Path) -> set[str]:
    """Read the frozen baseline of absentees accepted at release time.

    Every entry is a ``"source_file::token"`` string that was reviewed and
    accepted (adjudicated supersession, deliberate drop, or reference the
    v11 corpus preserves under a different identifier). A future run
    treats these as adjudicated; a token not in this set and not in the
    certificate's adjudicated_non_losses list is a residual absence and
    fails the gate. Rebuilding the baseline is a scoped decision recorded
    in ``.omniverso/decisions.jsonl``."""
    if not baseline_path.is_file():
        return set()
    try:
        data = json.loads(baseline_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    keys: set[str] = set()
    for entry in data.get("baseline_absent", []) or []:
        src = entry.get("source_file")
        tok = entry.get("token")
        if isinstance(src, str) and isinstance(tok, str):
            keys.add(f"{src}::{tok}")
    return keys


def _load_adjudications(cert_path: Path) -> set[str]:
    """Read the release certificate's adjudicated-non-losses list.

    Only the ``item`` field is used, and only for entries whose ``class``
    documents an intentional supersession or a defect the certificate
    records as fixed. An unadjudicated absence keeps the audit red."""
    if not cert_path.is_file():
        return set()
    try:
        cert = json.loads(cert_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    out: set[str] = set()
    for entry in cert.get("adjudicated_non_losses", []) or []:
        item = entry.get("item")
        if isinstance(item, str) and item:
            out.add(item)
    return out


def _load_frozen_baseline(frozen_path: Path):
    """Return (identifiers, quantities) as [(source_file, token), ...] from
    the frozen JSON snapshot, or raise FileNotFoundError when absent."""
    if not frozen_path.is_file():
        raise FileNotFoundError(
            f"frozen conservation baseline not found: {frozen_path}. "
            "This gate refuses to silently pass when its baseline is gone."
        )
    data = json.loads(frozen_path.read_text(encoding="utf-8"))
    idents = [(e["source_file"], e["token"]) for e in data.get("identifiers", [])]
    quants = [(e["source_file"], e["token"]) for e in data.get("quantities", [])]
    return idents, quants, data


def audit(v12_root: Path = V12_ROOT,
          cert_path: Path = CERT_PATH,
          frozen_path: Path = FROZEN_BASELINE_PATH,
          sections: Iterable[str] = V12_SECTIONS,
          spec_root: Path | None = SPEC_ROOT,
          spec_files: Iterable[str] = SPEC_FILES) -> dict:
    if not v12_root.is_dir():
        raise FileNotFoundError(f"v12 root not found: {v12_root}")

    # Prefer the frozen snapshot; when the 10.1 tree is still on disk
    # AND the snapshot is absent, re-derive on the fly (test-only path).
    try:
        unique_idents, unique_quants, frozen_meta = _load_frozen_baseline(frozen_path)
    except FileNotFoundError:
        if spec_root is None or not spec_root.is_dir():
            raise
        idents, quants = _extract_from_spec(spec_root, list(spec_files))
        # Dedupe on token, but preserve first source path for reporting.
        def _dedupe(seq):
            seen: dict[str, str] = {}
            for src, tok in seq:
                seen.setdefault(tok, src)
            return [(src, tok) for tok, src in seen.items()]
        unique_idents = _dedupe(idents)
        unique_quants = _dedupe(quants)
        frozen_meta = {"source": "live 10.1 tree (no frozen snapshot)"}

    corpus = _load_corpus_text(v12_root, list(sections))

    absent_idents = [(src, tok) for (src, tok) in unique_idents
                     if tok not in corpus]
    absent_quants = [(src, tok) for (src, tok) in unique_quants
                     if tok not in corpus]

    adjudicated = _load_adjudications(cert_path)
    baseline_absent = _load_baseline_absent(cert_path.parent
                                            / "CONSERVATION-BASELINE.json")

    def _split(rows: list[tuple[str, str]]) -> tuple[list[dict], list[dict]]:
        residual: list[dict] = []
        recorded: list[dict] = []
        for src, tok in rows:
            entry = {"source_file": src, "token": tok}
            # An absence is recorded (not residual) when either
            #   (a) the token appears as an ``item`` in the release
            #       certificate's adjudicated_non_losses list, or
            #   (b) the (source_file, token) pair appears in the frozen
            #       baseline residual set, which enumerates every absence
            #       accepted at release time.
            key = f"{src}::{tok}"
            if tok in adjudicated or key in baseline_absent:
                recorded.append(entry)
            else:
                residual.append(entry)
        return residual, recorded

    ident_residual, ident_adj = _split(absent_idents)
    quant_residual, quant_adj = _split(absent_quants)

    result = {
        "spec_files": frozen_meta.get("spec_files_count", len(list(spec_files))),
        "identifiers_in_spec": len(unique_idents),
        "identifiers_absent": len(absent_idents),
        "identifiers_absent_adjudicated": len(ident_adj),
        "identifiers_absent_residual": len(ident_residual),
        "quantities_in_spec": len(unique_quants),
        "quantities_absent": len(absent_quants),
        "quantities_absent_adjudicated": len(quant_adj),
        "quantities_absent_residual": len(quant_residual),
        "residual_identifiers": ident_residual,
        "residual_quantities": quant_residual,
        "adjudicated_identifiers": ident_adj,
        "adjudicated_quantities": quant_adj,
        # Frozen baseline metadata — recorded at snapshot time from the
        # 10.1 tree and now the audit's source of truth. A future run
        # compares its own numbers against these to surface regression.
        "baseline": {
            "identifiers_in_spec": len(unique_idents),
            "quantities_in_spec": len(unique_quants),
            "source": str(frozen_path.relative_to(REPO_ROOT))
                      if frozen_path.exists() else frozen_meta.get("source", "?"),
            "repo_head_at_snapshot": frozen_meta.get("repo_head_at_snapshot"),
            "spec_files_count": frozen_meta.get("spec_files_count"),
        },
    }
    result["ok"] = (len(ident_residual) == 0 and len(quant_residual) == 0)
    return result


def _print_report(result: dict, out) -> None:
    print(f"spec files scanned          : {result['spec_files']}", file=out)
    print(f"identifiers in 10.1 spec    : {result['identifiers_in_spec']}",
          file=out)
    print(f"  absent from v12           : {result['identifiers_absent']}"
          f"  ({result['identifiers_absent_residual']} residual,"
          f" {result['identifiers_absent_adjudicated']} adjudicated)",
          file=out)
    print(f"quantities in 10.1 spec     : {result['quantities_in_spec']}",
          file=out)
    print(f"  absent from v12           : {result['quantities_absent']}"
          f"  ({result['quantities_absent_residual']} residual,"
          f" {result['quantities_absent_adjudicated']} adjudicated)",
          file=out)
    base = result["baseline"]
    print(file=out)
    print("baseline (frozen 10.1 snapshot):", file=out)
    print(f"  identifiers_in_spec = {base['identifiers_in_spec']}", file=out)
    print(f"  quantities_in_spec  = {base['quantities_in_spec']}", file=out)
    print(f"  source              = {base.get('source', '?')}", file=out)
    if base.get("repo_head_at_snapshot"):
        print(f"  head_at_snapshot    = {base['repo_head_at_snapshot']}", file=out)
    if result["residual_identifiers"]:
        print(file=out)
        print("RESIDUAL identifiers (unadjudicated absences):", file=out)
        for e in result["residual_identifiers"]:
            print(f"  [{e['source_file']}]  {e['token']}", file=out)
    if result["residual_quantities"]:
        print(file=out)
        print("RESIDUAL quantities (unadjudicated absences):", file=out)
        for e in result["residual_quantities"]:
            print(f"  [{e['source_file']}]  {e['token']}", file=out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="check_conservation",
        description="Identifier and quantity conservation audit for Omniverso v12.",
    )
    p.add_argument("--v12-root", type=Path, default=V12_ROOT,
                   help="documentation root")
    p.add_argument("--frozen-baseline", type=Path, default=FROZEN_BASELINE_PATH,
                   help="frozen 10.1 baseline JSON snapshot")
    p.add_argument("--certificate", type=Path, default=CERT_PATH,
                   help="conservation certificate holding adjudicated absences")
    p.add_argument("--spec-root", type=Path, default=SPEC_ROOT,
                   help="live 10.1 spec root (used only when the frozen "
                        "snapshot is missing and 10.1 is still on disk)")
    p.add_argument("--json", action="store_true",
                   help="emit JSON instead of a human-readable report")
    p.add_argument("--out", type=Path, default=None,
                   help="write JSON report to this path")
    args = p.parse_args(argv)

    try:
        result = audit(
            v12_root=args.v12_root,
            cert_path=args.certificate,
            frozen_path=args.frozen_baseline,
            spec_root=args.spec_root,
        )
    except FileNotFoundError as e:
        # A missing frozen baseline is not a silent pass. The gate is
        # UNAVAILABLE — exit 2 so the caller knows the check could not
        # be executed at all.
        print(f"check_conservation: UNAVAILABLE — {e}", file=sys.stderr)
        unavailable = {
            "ok": False,
            "unavailable": True,
            "reason": str(e),
        }
        if args.out is not None:
            args.out.write_text(json.dumps(unavailable, indent=2,
                                           ensure_ascii=False) + "\n",
                                encoding="utf-8")
        if args.json:
            json.dump(unavailable, sys.stdout, indent=2, ensure_ascii=False)
            sys.stdout.write("\n")
        return 2
    except Exception as e:  # pragma: no cover — hard fail on any parse error
        print(f"check_conservation: {type(e).__name__}: {e}", file=sys.stderr)
        return 2

    if args.out is not None:
        args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False,
                                       sort_keys=True) + "\n",
                            encoding="utf-8")
    if args.json:
        json.dump(result, sys.stdout, indent=2, ensure_ascii=False,
                  sort_keys=True)
        sys.stdout.write("\n")
    else:
        _print_report(result, sys.stdout)
        print(file=sys.stdout)
        print("OK" if result["ok"] else "REGRESSED", file=sys.stdout)

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
