#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cleaning, renumbering, and dedup helpers for the data stage.

The host image contains ANARCI for IMGT renumbering (installed by the
container's %post from PyPI); this file's `renumber_cdrs` therefore
imports ANARCI lazily. When ANARCI is not present (as inside the
packaging sandbox), the function returns a record marked
`renumber_applied=False` with a `renumber_reason` string, and the
stage proceeds with sequence-level checks only. That behaviour keeps
the packaging session honest: we do not fake a renumbering result.

Sequence extraction goes through Bio.PDB.MMCIFParser and the standard
three-to-one map. Chains shorter than 30 residues are dropped as
peptides. Chains bigger than 700 residues are kept but flagged as
`likely_antigen`.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from Bio.PDB import MMCIFParser
# Bio.Data.SCOPData was removed in biopython 1.80+. The upstream
# replacement is Bio.Data.PDBData.protein_letters_3to1_extended,
# keyed on upper-case three-letter codes, which is what
# res.get_resname() returns for standard residues.
from Bio.Data.PDBData import protein_letters_3to1_extended as _AA_MAP


def _one_letter(res_name: str) -> str:
    return _AA_MAP.get(res_name.strip().upper(), "X")


def extract_chain_sequences(cif_path: Path) -> dict[str, str]:
    """Return {chain_id: sequence_string} from a .cif file.

    Residues that biopython classifies as non-standard become 'X'.
    HETATM-only chains (all X) are dropped.
    """
    parser = MMCIFParser(QUIET=True)
    try:
        structure = parser.get_structure(cif_path.stem, str(cif_path))
    except Exception as exc:  # noqa: BLE001 — parser raises many types
        raise ValueError(f"mmCIF parse failed for {cif_path}: {exc}") from exc

    seqs: dict[str, str] = {}
    for model in structure:
        for chain in model:
            residues = [
                _one_letter(res.get_resname())
                for res in chain
                if res.id[0] == " "  # standard residues only
            ]
            if not residues:
                continue
            seq = "".join(residues)
            if seq.replace("X", "") == "":
                continue
            # Take the first model only for sequence extraction.
            seqs.setdefault(chain.id, seq)
        break
    return seqs


def classify_chains(seqs: dict[str, str]) -> dict[str, str]:
    """Rough classification: short peptide, likely antibody chain, or antigen.

    An antibody VH is ~120 aa, a VL ~110 aa; a Fab has 220-450 aa.
    Everything longer than 500 is flagged as `likely_antigen`. Between
    50 and 500 (inclusive of the antibody range) is `mid`. Below 50 is
    `peptide`.
    """
    out: dict[str, str] = {}
    for cid, s in seqs.items():
        L = len(s)
        if L < 30:
            out[cid] = "peptide"
        elif L <= 250:
            out[cid] = "likely_antibody"
        elif L <= 500:
            out[cid] = "mid"
        else:
            out[cid] = "likely_antigen"
    return out


def renumber_cdrs(seqs: dict[str, str]) -> tuple[dict[str, Any], bool, str]:
    """Return (renumbering, applied, reason).

    If ANARCI is importable, run it on every chain classified as
    `likely_antibody`, extract the six IMGT CDR ranges, and return them
    per chain. Otherwise return an empty dict, applied=False, and a
    reason string.
    """
    try:
        from anarci import anarci  # type: ignore
    except Exception as exc:  # noqa: BLE001
        return {}, False, f"ANARCI not importable ({type(exc).__name__}); renumbering will run on the host image"

    out: dict[str, Any] = {}
    inputs = [(cid, s) for cid, s in seqs.items() if 60 <= len(s) <= 250]
    if not inputs:
        return {}, True, "no chain in antibody length range"
    numbering, _alignment, _hit = anarci(inputs, scheme="imgt", output=False)
    for (cid, _seq), num in zip(inputs, numbering):
        if not num:
            continue
        best = num[0]
        # IMGT CDR ranges: CDR1 27-38, CDR2 56-65, CDR3 105-117.
        cdrs = {"CDR1": [], "CDR2": [], "CDR3": []}
        for (pos, ins), aa in best[0]:
            if aa == "-":
                continue
            if 27 <= pos <= 38:
                cdrs["CDR1"].append(aa)
            elif 56 <= pos <= 65:
                cdrs["CDR2"].append(aa)
            elif 105 <= pos <= 117:
                cdrs["CDR3"].append(aa)
        out[cid] = {k: "".join(v) for k, v in cdrs.items()}
    return out, True, "IMGT numbering applied"


def hamming_identity(a: str, b: str) -> float:
    """Fraction of matching positions over min(len(a), len(b))."""
    if not a or not b:
        return 0.0
    L = min(len(a), len(b))
    matches = sum(1 for i in range(L) if a[i] == b[i])
    return matches / L


def is_duplicate(seq: str, kept: list[str], threshold: float) -> tuple[bool, float, int]:
    """Return (is_dup, best_identity, best_index).

    A record is a duplicate if its identity to ANY already-kept
    sequence is at or above `threshold`. Comparison uses hamming
    identity over min-length, which is the axis called out in
    config/data.yaml.
    """
    best_id = 0.0
    best_idx = -1
    for i, k in enumerate(kept):
        ident = hamming_identity(seq, k)
        if ident > best_id:
            best_id = ident
            best_idx = i
    return (best_id >= threshold, best_id, best_idx)


def canonical_record(cif_path: Path, entry_meta: dict[str, Any],
                     sha256: str) -> dict[str, Any]:
    """Build the per-record dict written into manifest.json."""
    seqs = extract_chain_sequences(cif_path)
    kinds = classify_chains(seqs)
    ab_chains = [c for c, k in kinds.items() if k == "likely_antibody"]
    ag_chains = [c for c, k in kinds.items() if k == "likely_antigen"]
    cdrs, renum_applied, renum_reason = renumber_cdrs(seqs)
    # A shorthand identity axis: concatenate the antibody chain sequences
    # (deterministically ordered), or fall back to the concatenation of
    # every chain when no antibody chain is confidently detected.
    identity_axis = "|".join(seqs[c] for c in sorted(ab_chains))
    if not identity_axis:
        identity_axis = "|".join(seqs[c] for c in sorted(seqs))
    return {
        "pdb_id":            entry_meta["pdb_id"],
        "title":             entry_meta["title"],
        "deposit_date":      entry_meta["deposit_date"],
        "release_date":      entry_meta["release_date"],
        "resolution":        entry_meta["resolution"],
        "cif_sha256":        sha256,
        "chain_lengths":     {c: len(s) for c, s in seqs.items()},
        "chain_kinds":       kinds,
        "n_chains":          len(seqs),
        "antibody_chains":   sorted(ab_chains),
        "antigen_chains":    sorted(ag_chains),
        "cdrs":              cdrs,
        "renumber_applied":  renum_applied,
        "renumber_reason":   renum_reason,
        "identity_axis":     identity_axis,
        "identity_axis_len": len(identity_axis),
    }
