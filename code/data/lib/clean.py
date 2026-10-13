"""Chain extraction, labelling, CDR numbering and duplicate removal.

Purpose: turn one mmCIF file plus its RCSB metadata into the per-record
dictionary that the data stage writes into `manifest.json`.

Inputs: a path to an mmCIF file (Biopython parses it) and a metadata dict with
`pdb_id`, `title`, `deposit_date`, `release_date`, `resolution`.
Outputs: sequences per chain, a length-based label per chain, optional IMGT
CDR ranges, and a duplicate decision.

Invariants:
  * Only the first model is read; only standard amino-acid residues
    (`res.id[0] == " "`) count. A non-standard residue is written as `X`;
    a chain made only of `X` is dropped.
  * Chain labels depend on length alone. The labels are a heuristic, not a
    classification of the molecule (a 240-residue antigen is labelled
    `likely_antibody`). Thresholds: under 30 residues `peptide`, up to 250
    `likely_antibody`, up to 500 `mid`, above 500 `likely_antigen`.
  * ANARCI is imported lazily. Without it `renumber_cdrs` reports
    `applied=False` with a reason and no CDR ranges are invented.
  * The IMGT ranges are CDR1 27-38, CDR2 56-65, CDR3 105-117, collected per
    chain. The chain type (heavy or light) is not recorded, so the CDR3 of a
    chain is a CDR-H3 only when that chain is a heavy chain.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from Bio.Data.PDBData import protein_letters_3to1_extended as _AA_MAP
from Bio.PDB import MMCIFParser

PEPTIDE_MAX = 29  # chains shorter than 30 residues are labelled peptide
ANTIBODY_MAX = 250  # up to here: likely_antibody
MID_MAX = 500  # up to here: mid; above: likely_antigen


def _one_letter(res_name: str) -> str:
    """One-letter code of a residue name; `X` for any name Biopython does not map."""
    return _AA_MAP.get(res_name.strip().upper(), "X")


def extract_chain_sequences(cif_path: Path) -> dict[str, str]:
    """Return {chain_id: sequence} for the first model of an mmCIF file.

    Raises ValueError if the file cannot be parsed.
    """
    parser = MMCIFParser(QUIET=True)
    try:
        structure = parser.get_structure(cif_path.stem, str(cif_path))
    except Exception as exc:  # noqa: BLE001 - the parser raises many exception types
        raise ValueError(f"mmCIF parse failed for {cif_path}: {exc}") from exc

    seqs: dict[str, str] = {}
    for model in structure:
        for chain in model:
            seq = "".join(
                _one_letter(res.get_resname()) for res in chain if res.id[0] == " "
            )
            if seq.replace("X", ""):
                seqs.setdefault(chain.id, seq)
        break
    return seqs


def classify_chains(seqs: dict[str, str]) -> dict[str, str]:
    """Label each chain `peptide`, `likely_antibody`, `mid` or `likely_antigen` by length."""
    out: dict[str, str] = {}
    for cid, s in seqs.items():
        n = len(s)
        if n <= PEPTIDE_MAX:
            out[cid] = "peptide"
        elif n <= ANTIBODY_MAX:
            out[cid] = "likely_antibody"
        elif n <= MID_MAX:
            out[cid] = "mid"
        else:
            out[cid] = "likely_antigen"
    return out


def renumber_cdrs(seqs: dict[str, str]) -> tuple[dict[str, Any], bool, str]:
    """Return (cdrs per chain, applied, reason).

    With ANARCI installed, every chain of 60 to 250 residues is numbered in the
    IMGT scheme and its three CDR sequences are returned. Without ANARCI the
    result is `({}, False, reason)`.
    """
    try:
        from anarci import anarci  # type: ignore
    except Exception as exc:  # noqa: BLE001
        return (
            {},
            False,
            f"ANARCI not importable ({type(exc).__name__}); CDR ranges not computed",
        )

    inputs = [(cid, s) for cid, s in seqs.items() if 60 <= len(s) <= ANTIBODY_MAX]
    if not inputs:
        return {}, True, "no chain in antibody length range"
    numbering, _alignment, _hit = anarci(inputs, scheme="imgt", output=False)
    out: dict[str, Any] = {}
    for (cid, _seq), num in zip(inputs, numbering):
        if not num:
            continue
        cdrs: dict[str, list[str]] = {"CDR1": [], "CDR2": [], "CDR3": []}
        for (pos, _ins), aa in num[0][0]:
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
    """Fraction of equal positions over the first min(len(a), len(b)) positions.

    There is no alignment: two sequences count as identical only when they agree
    position by position. Returns 0.0 if either string is empty.
    """
    if not a or not b:
        return 0.0
    n = min(len(a), len(b))
    return sum(1 for i in range(n) if a[i] == b[i]) / n


def is_duplicate(
    seq: str, kept: list[str], threshold: float
) -> tuple[bool, float, int]:
    """Return (is_duplicate, best identity, index of the best match in `kept`).

    A sequence is a duplicate when its identity to any kept sequence is at or
    above `threshold`. The index is -1 when `kept` is empty.
    """
    best_id, best_idx = 0.0, -1
    for i, k in enumerate(kept):
        ident = hamming_identity(seq, k)
        if ident > best_id:
            best_id, best_idx = ident, i
    return best_id >= threshold, best_id, best_idx


def canonical_record(
    cif_path: Path, entry_meta: dict[str, Any], sha256: str
) -> dict[str, Any]:
    """Build the per-record dict written into `manifest.json`.

    `identity_axis` is the antibody-chain sequences joined by `|` in chain-id
    order; when no chain is labelled `likely_antibody` it is all chains.
    """
    seqs = extract_chain_sequences(cif_path)
    kinds = classify_chains(seqs)
    ab_chains = sorted(c for c, k in kinds.items() if k == "likely_antibody")
    ag_chains = sorted(c for c, k in kinds.items() if k == "likely_antigen")
    cdrs, renum_applied, renum_reason = renumber_cdrs(seqs)
    identity_axis = "|".join(seqs[c] for c in (ab_chains or sorted(seqs)))
    return {
        "pdb_id": entry_meta["pdb_id"],
        "title": entry_meta["title"],
        "deposit_date": entry_meta["deposit_date"],
        "release_date": entry_meta["release_date"],
        "resolution": entry_meta["resolution"],
        "cif_sha256": sha256,
        "chain_lengths": {c: len(s) for c, s in seqs.items()},
        "chain_kinds": kinds,
        "n_chains": len(seqs),
        "antibody_chains": ab_chains,
        "antigen_chains": ag_chains,
        "cdrs": cdrs,
        "renumber_applied": renum_applied,
        "renumber_reason": renum_reason,
        "identity_axis": identity_axis,
        "identity_axis_len": len(identity_axis),
    }
