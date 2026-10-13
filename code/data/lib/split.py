"""Local split certificate: a temporal rule and two similarity proxies.

Purpose: decide, record by record, whether a candidate test record leaks
against the training records. The registered rule is in
`documentation/Data curation & availability/00 Dataset Registry.md` section 5
(four leakage axes A1 to A4 and the temporal cutoff T* = 2025-01-01). Its
values are restated in `config/split.yaml`; this module does not need the
registry file.

A pair (train record, test record) leaks if any of these holds:

  C1 temporal
      The train record was deposited before T* and the test record on or
      after T*. A missing date counts as a leak.
  C2 antibody-chain identity (local check `antibody_identity`)
      Positional identity between the two `identity_axis` strings is at or
      above the configured threshold.
  C3 fold similarity (local check `fold_proxy`, a proxy for axis A2)
      Cosine similarity between the two C-alpha distance histograms (1 A bins
      from 0 to 40 A) is at or above the configured threshold.

What this module does not compute: A1 (antigen sequence, MMseqs2), the exact
A2 (antigen structure, Foldseek), A3 (epitope Jaccard) and A4 (CDR-H3,
MMseqs2). Those run on the node. C2 compares whole antibody chains, which the
registry deliberately does not use as an axis (conserved frameworks dominate
it), so it works as a duplicate guard only. C3 follows the chain names given
to `structural_fingerprint`; `certify_test_record` passes the record's antigen
chains when it has any, and the longest amino-acid chain otherwise. The
registry removes a leaking component from the training side. This module drops
the test record instead, and the stage reports it.

Invariants: every function is deterministic; no function touches the network;
a histogram is L1-normalised, so two chains of different length are compared by
shape.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from Bio.PDB import MMCIFParser
from Bio.PDB.Polypeptide import is_aa

from .clean import hamming_identity


def temporal_ok(train_date: str | None, test_date: str | None, cutoff: str) -> bool:
    """True when the train date is before `cutoff` and the test date is on or after it.

    Dates are ISO `YYYY-MM-DD` strings, compared as text. A missing date
    returns False (the pair is blocked).
    """
    if not train_date or not test_date:
        return False
    return train_date < cutoff <= test_date


def _extract_ca(
    cif_path: Path, chain_ids: list[str] | None = None
) -> list[tuple[float, float, float]]:
    """C-alpha coordinates of the named chains, or of the longest amino-acid chain.

    Model 0 only; non-standard residues are skipped. Returns [] if no chain matches.
    """
    structure = MMCIFParser(QUIET=True).get_structure(cif_path.stem, str(cif_path))
    for model in structure:
        chains = [c for c in model if chain_ids is None or c.id in chain_ids]
        if not chains:
            return []
        if chain_ids is None:
            chains = [
                max(chains, key=lambda c: sum(1 for r in c if is_aa(r, standard=True)))
            ]
        return [
            tuple(float(x) for x in res["CA"].coord)
            for chain in chains
            for res in chain
            if is_aa(res, standard=True) and "CA" in res
        ]
    return []


def _distance_histogram(
    coords: list[tuple[float, float, float]],
    bin_width: float = 1.0,
    max_A: float = 40.0,
) -> list[float]:
    """L1-normalised histogram of pairwise distances below `max_A`."""
    hist = [0.0] * int(max_A / bin_width)
    for i, (xi, yi, zi) in enumerate(coords):
        for xj, yj, zj in coords[i + 1 :]:
            d = math.sqrt((xi - xj) ** 2 + (yi - yj) ** 2 + (zi - zj) ** 2)
            if d < max_A:
                hist[int(d / bin_width)] += 1.0
    total = sum(hist)
    return [h / total for h in hist] if total else hist


def cosine(a: list[float], b: list[float]) -> float:
    """Cosine similarity of two equal-length vectors; 0.0 if either is all zero."""
    if len(a) != len(b):
        raise ValueError("histogram length mismatch")
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def structural_fingerprint(
    cif_path: Path,
    chain_ids: list[str] | None = None,
    bin_width: float = 1.0,
    max_A: float = 40.0,
) -> list[float]:
    """C-alpha distance-histogram fingerprint of the chosen chains of a `.cif` file."""
    return _distance_histogram(
        _extract_ca(cif_path, chain_ids), bin_width=bin_width, max_A=max_A
    )


def certify_pair(
    train: dict[str, Any],
    test: dict[str, Any],
    *,
    cutoff: str,
    id_threshold: float,
    hom_threshold: float,
    train_fp: list[float],
    test_fp: list[float],
) -> dict[str, Any]:
    """Score one (train, test) pair against C1, C2 and C3.

    Returns the three measurements, one boolean per condition and `leaks_any`.
    Empty fingerprints give homology 0.0.
    """
    temp = temporal_ok(train.get("deposit_date"), test.get("deposit_date"), cutoff)
    ident = hamming_identity(
        train.get("identity_axis", ""), test.get("identity_axis", "")
    )
    hom = cosine(train_fp, test_fp) if (train_fp and test_fp) else 0.0
    return {
        "temporal_ok": temp,
        "identity": ident,
        "identity_leaks": ident >= id_threshold,
        "homology": hom,
        "homology_leaks": hom >= hom_threshold,
        "leaks_any": (not temp) or ident >= id_threshold or hom >= hom_threshold,
    }


def certify_test_record(
    train_records: list[dict[str, Any]],
    test_record: dict[str, Any],
    *,
    cutoff: str,
    id_threshold: float,
    hom_threshold: float,
    cache_dir: Path,
    fingerprints: dict[str, list[float]] | None = None,
) -> dict[str, Any]:
    """Certify one test record against every training record.

    `fingerprints` maps PDB id to fingerprint; pass the same dict for all test
    records of a run so each structure file is read once. Returns the test id,
    the worst identity and homology over all pairs, `kept`, and `trigger`, the
    first pair (in training-list order) that leaks, or None.
    """
    memo = {} if fingerprints is None else fingerprints

    def fp(record: dict[str, Any]) -> list[float]:
        """Fingerprint of the record's antigen chains, read from its file once per run."""
        pid = record["pdb_id"]
        if pid not in memo:
            memo[pid] = structural_fingerprint(
                cache_dir / f"{pid}.cif", chain_ids=record.get("antigen_chains") or None
            )
        return memo[pid]

    test_fp = fp(test_record)
    worst_ident = worst_hom = 0.0
    trigger: dict[str, Any] | None = None
    for tr in train_records:
        p = certify_pair(
            tr,
            test_record,
            cutoff=cutoff,
            id_threshold=id_threshold,
            hom_threshold=hom_threshold,
            train_fp=fp(tr),
            test_fp=test_fp,
        )
        worst_ident = max(worst_ident, p["identity"])
        worst_hom = max(worst_hom, p["homology"])
        if p["leaks_any"] and trigger is None:
            trigger = {"train_pdb_id": tr["pdb_id"], **p}
    return {
        "test_pdb_id": test_record["pdb_id"],
        "worst_identity": worst_ident,
        "worst_homology": worst_hom,
        "kept": trigger is None,
        "trigger": trigger,
    }
