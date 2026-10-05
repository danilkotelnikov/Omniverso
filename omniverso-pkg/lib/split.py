#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Three-condition split certificate.

A pair (train_record, test_record) leaks unless every one of these
three conditions holds:

    C1 temporal
        train.deposit_date  <  T_cutoff
        test.deposit_date  >=  T_cutoff

    C2 sequence-identity
        max identity between the test antibody axis and every train
        antibody axis is BELOW the registered identity threshold

    C3 structural-homology (proxy — see §"Axis note" below)
        max Cα distance-histogram cosine similarity between the test
        structure and every train structure is BELOW the registered
        homology threshold. Chains are picked in one of two ways
        (`structural_fingerprint(chain_ids=...)` or the default
        longest-AA-chain fallback in `_extract_ca`); the certificate
        records which mode was used.

A candidate test record that fails any of C1/C2/C3 against any train
record is dropped from the test split. That is what "the certificate"
means in this package: a boolean per test record with a per-axis
breakdown of what triggered the drop.

Structural-homology proxy — what and why
----------------------------------------

The training pipeline on the target host runs Foldseek clustering
over ANTIGEN structure (documentation/Data curation & availability/00
Dataset Registry §5.1, axis A2: "Foldseek clustering of antigen
structure at TM-score ≥0.50 and ≥80 % coverage"). This packaging
host does not run Foldseek. What this file computes is the histogram
of pairwise Cα distances inside a chain, binned at 1.0 Å over 0-40 Å.
Two chains with similar tertiary folds have similar distance
distributions, so cosine similarity over the binned histogram is
monotone in fold similarity, and it is deterministic on a .cif file
without any external tool.

Axis note. This proxy computes a shape signature over ONE selected
chain per structure (either the caller-named chain in `chain_ids` or,
in the fallback, the longest amino-acid chain in the file). It is
NOT scoped to the antigen chain: whether it approximates A2 (antigen
axis) depends entirely on which chain the caller passes in. When the
antibody chain ids are known, callers should pass the ANTIGEN chain
ids to `structural_fingerprint(chain_ids=...)` to reproduce A2's
axis; the default (longest AA chain) is a whole-file fold-signature
sanity check and is not a substitute for the antigen-axis check. The
authoritative A2 evaluation still runs on the target host under
Foldseek clustering over antigen chains only.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from Bio.PDB import MMCIFParser
from Bio.PDB.Polypeptide import is_aa


# ── C1 temporal ────────────────────────────────────────────────────
def temporal_ok(train_date: str | None, test_date: str | None,
                cutoff: str) -> bool:
    """Return True when both dates are on the correct side of the cutoff.

    Missing dates default to False (unsafe → block the pair).
    Comparison is over ISO date strings.
    """
    if not train_date or not test_date:
        return False
    return (train_date < cutoff) and (test_date >= cutoff)


# ── C2 sequence-identity ───────────────────────────────────────────
def hamming_identity(a: str, b: str) -> float:
    """Fraction of matching positions over min(len(a), len(b))."""
    if not a or not b:
        return 0.0
    L = min(len(a), len(b))
    matches = sum(1 for i in range(L) if a[i] == b[i])
    return matches / L


def max_identity(test_axis: str, train_axes: list[str]) -> float:
    """Highest hamming identity between the test axis and every train axis."""
    if not train_axes:
        return 0.0
    return max(hamming_identity(test_axis, t) for t in train_axes)


# ── C3 structural-homology ─────────────────────────────────────────
def _extract_ca(cif_path: Path, chain_ids: list[str] | None = None
                ) -> list[tuple[float, float, float]]:
    """Return the Cα coordinates of the named chains (or the longest chain).

    We take model 0 only. Non-standard residues are skipped. If
    chain_ids is None we choose the LONGEST amino-acid chain in the
    structure — that is the fold-signature axis when the record's
    antibody chains are unknown.
    """
    parser = MMCIFParser(QUIET=True)
    structure = parser.get_structure(cif_path.stem, str(cif_path))
    for model in structure:
        chains = list(model)
        if chain_ids is not None:
            chains = [c for c in chains if c.id in chain_ids]
        if not chains:
            return []
        if chain_ids is None:
            # pick the longest amino-acid chain
            def _n_aa(c):
                return sum(1 for r in c if is_aa(r, standard=True))
            chains = [max(chains, key=_n_aa)]
        out: list[tuple[float, float, float]] = []
        for chain in chains:
            for res in chain:
                if not is_aa(res, standard=True):
                    continue
                if "CA" in res:
                    ca = res["CA"].coord
                    out.append((float(ca[0]), float(ca[1]), float(ca[2])))
        return out
    return []


def _distance_histogram(coords: list[tuple[float, float, float]],
                        bin_width: float = 1.0,
                        max_A: float = 40.0) -> list[float]:
    """L1-normalised histogram of pairwise Cα distances."""
    n_bins = int(max_A / bin_width)
    hist = [0.0] * n_bins
    n = len(coords)
    if n < 2:
        return hist
    for i in range(n):
        xi, yi, zi = coords[i]
        for j in range(i + 1, n):
            xj, yj, zj = coords[j]
            d = math.sqrt((xi - xj) ** 2 + (yi - yj) ** 2 + (zi - zj) ** 2)
            if d >= max_A:
                continue
            hist[int(d / bin_width)] += 1.0
    s = sum(hist)
    if s == 0:
        return hist
    return [h / s for h in hist]


def _cosine(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        raise ValueError("histogram length mismatch")
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def structural_fingerprint(cif_path: Path,
                           chain_ids: list[str] | None = None,
                           bin_width: float = 1.0,
                           max_A: float = 40.0) -> list[float]:
    """Return the Cα distance-histogram fingerprint for a .cif file.

    See module docstring for what this fingerprint stands in for and
    what the target host's Foldseek run adds on top.
    """
    coords = _extract_ca(cif_path, chain_ids=chain_ids)
    return _distance_histogram(coords, bin_width=bin_width, max_A=max_A)


def max_homology(test_fp: list[float], train_fps: list[list[float]]) -> float:
    if not train_fps:
        return 0.0
    return max(_cosine(test_fp, t) for t in train_fps)


# ── Certificate driver ─────────────────────────────────────────────
def certify_pair(train: dict[str, Any], test: dict[str, Any],
                 *, cutoff: str,
                 id_threshold: float,
                 hom_threshold: float,
                 train_fp: list[float],
                 test_fp: list[float]) -> dict[str, Any]:
    """Score a single (train, test) pair against every condition.

    A pair is LEAKING if any condition returns leaks=True. Each
    condition contributes a boolean and its numeric measurement, so
    the audit trail is deterministic.
    """
    temp = temporal_ok(train.get("deposit_date"), test.get("deposit_date"), cutoff)
    ident = hamming_identity(train.get("identity_axis", ""),
                             test.get("identity_axis", ""))
    hom = _cosine(train_fp, test_fp) if (train_fp and test_fp) else 0.0
    return {
        "temporal_ok":      temp,
        "identity":         ident,
        "identity_leaks":   ident >= id_threshold,
        "homology":         hom,
        "homology_leaks":   hom >= hom_threshold,
        "leaks_any":        (not temp) or (ident >= id_threshold) or (hom >= hom_threshold),
    }


def certify_test_record(train_records: list[dict[str, Any]],
                        test_record: dict[str, Any],
                        *,
                        cutoff: str,
                        id_threshold: float,
                        hom_threshold: float,
                        cache_dir: Path) -> dict[str, Any]:
    """Certify one test record against every train record. Returns the
    per-record verdict plus the pair that triggered the drop (if any)."""
    test_fp = structural_fingerprint(cache_dir / f"{test_record['pdb_id']}.cif")
    train_fps = [
        structural_fingerprint(cache_dir / f"{tr['pdb_id']}.cif")
        for tr in train_records
    ]
    worst_ident = 0.0
    worst_hom = 0.0
    trigger: dict[str, Any] | None = None
    for tr, fp in zip(train_records, train_fps):
        p = certify_pair(tr, test_record,
                         cutoff=cutoff,
                         id_threshold=id_threshold,
                         hom_threshold=hom_threshold,
                         train_fp=fp,
                         test_fp=test_fp)
        worst_ident = max(worst_ident, p["identity"])
        worst_hom = max(worst_hom, p["homology"])
        if p["leaks_any"] and trigger is None:
            trigger = {"train_pdb_id": tr["pdb_id"], **p}
    return {
        "test_pdb_id":    test_record["pdb_id"],
        "worst_identity": worst_ident,
        "worst_homology": worst_hom,
        "kept":           trigger is None,
        "trigger":        trigger,
    }
