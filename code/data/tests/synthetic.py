"""Deterministic synthetic structures and an offline stand-in for the RCSB endpoints.

A synthetic entry has three chains in the shape of an antibody-antigen complex:
heavy chain H (120 residues), light chain L (110) and an antigen A (default 520
residues). Sequences come from a seeded generator. Coordinates are a C-alpha
trace: a compact random walk (`globule`) or an alpha-helix-like spiral (`rod`).
Each residue is written with N, CA and C atoms, which is all the package reads.

No function here opens a socket. `FakeRcsb` replaces `lib.pdb_fetch._http_get`.
"""

from __future__ import annotations

import gzip
import json
import math
import random
from dataclasses import dataclass, field

AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"
THREE = {
    "A": "ALA",
    "C": "CYS",
    "D": "ASP",
    "E": "GLU",
    "F": "PHE",
    "G": "GLY",
    "H": "HIS",
    "I": "ILE",
    "K": "LYS",
    "L": "LEU",
    "M": "MET",
    "N": "ASN",
    "P": "PRO",
    "Q": "GLN",
    "R": "ARG",
    "S": "SER",
    "T": "THR",
    "V": "VAL",
    "W": "TRP",
    "Y": "TYR",
}

Coord = tuple[float, float, float]


def random_sequence(rng: random.Random, n: int) -> str:
    return "".join(rng.choice(AMINO_ACIDS) for _ in range(n))


def globule(n: int, seed: int, radius: float = 14.0) -> list[Coord]:
    """Random walk with 3.8 A steps confined to a ball: a compact fold."""
    rng = random.Random(seed)
    pos = (0.0, 0.0, 0.0)
    out: list[Coord] = []
    for _ in range(n):
        while True:
            v = [rng.gauss(0, 1) for _ in range(3)]
            norm = math.sqrt(sum(c * c for c in v))
            new = tuple(p + 3.8 * c / norm for p, c in zip(pos, v))
            if math.sqrt(sum(c * c for c in new)) <= radius:
                break
        pos = new
        out.append(pos)
    return out


def rod(n: int) -> list[Coord]:
    """Alpha-helix-like spiral (radius 2.3 A, rise 1.5 A, 100 degrees per residue)."""
    return [
        (
            2.3 * math.cos(math.radians(100 * i)),
            2.3 * math.sin(math.radians(100 * i)),
            1.5 * i,
        )
        for i in range(n)
    ]


@dataclass
class Entry:
    pdb_id: str
    deposit_date: str
    resolution: float | None
    chains: dict[str, tuple[str, list[Coord]]]
    title: str = "synthetic antibody-antigen complex"
    non_standard: dict[str, str] = field(
        default_factory=dict
    )  # chain id -> HETATM residue name

    def cif_text(self) -> str:
        cols = (
            "group_PDB id type_symbol label_atom_id label_alt_id label_comp_id label_asym_id "
            "label_entity_id label_seq_id pdbx_PDB_ins_code Cartn_x Cartn_y Cartn_z occupancy "
            "B_iso_or_equiv auth_seq_id auth_asym_id pdbx_PDB_model_num"
        ).split()
        lines = [f"data_{self.pdb_id}", "#", "loop_"] + [
            f"_atom_site.{c}" for c in cols
        ]
        serial = 0
        for chain_id, (seq, coords) in self.chains.items():
            for i, (aa, (x, y, z)) in enumerate(zip(seq, coords), 1):
                for name, element, dx in (
                    ("N", "N", -1.3),
                    ("CA", "C", 0.0),
                    ("C", "C", 1.3),
                ):
                    serial += 1
                    lines.append(
                        f"ATOM {serial} {element} {name} . {THREE[aa]} {chain_id} 1 {i} ? "
                        f"{x + dx:.3f} {y:.3f} {z:.3f} 1.00 20.00 {i} {chain_id} 1"
                    )
        for chain_id, resname in self.non_standard.items():
            serial += 1
            lines.append(
                f"HETATM {serial} C C1 . {resname} {chain_id} 2 . ? 0.000 0.000 0.000 "
                f"1.00 20.00 1 {chain_id} 1"
            )
        return "\n".join(lines) + "\n"

    def metadata(self) -> dict:
        """The subset of the RCSB core-entry JSON that `fetch_entry_metadata` reads."""
        return {
            "rcsb_accession_info": {
                "deposit_date": f"{self.deposit_date}T00:00:00+0000",
                "initial_release_date": f"{self.deposit_date}T00:00:00+0000",
            },
            "rcsb_entry_info": {
                "resolution_combined": [self.resolution]
                if self.resolution is not None
                else []
            },
            "struct": {"title": self.title},
        }

    def renamed(self, pdb_id: str, deposit_date: str) -> "Entry":
        """Same chains and coordinates under another id and date (a planted duplicate)."""
        return Entry(pdb_id, deposit_date, self.resolution, self.chains, self.title)


def make_complex(
    pdb_id: str,
    seed: int,
    deposit_date: str,
    *,
    antigen_shape: str = "globule",
    antigen_len: int = 520,
    resolution: float | None = 2.0,
) -> Entry:
    rng = random.Random(seed)
    antigen = (
        rod(antigen_len)
        if antigen_shape == "rod"
        else globule(antigen_len, seed * 10 + 3, 25.0)
    )
    return Entry(
        pdb_id,
        deposit_date,
        resolution,
        {
            "H": (random_sequence(rng, 120), globule(120, seed * 10 + 1)),
            "L": (random_sequence(rng, 110), globule(110, seed * 10 + 2)),
            "A": (random_sequence(rng, antigen_len), antigen),
        },
    )


class FakeRcsb:
    """Drop-in for `pdb_fetch._http_get` that serves synthetic entries.

    Records every URL in `calls`. An unknown id raises `FetchError` like an HTTP 404.
    """

    def __init__(self, entries: list[Entry], entry_api: str, files_base: str):
        self.by_id = {e.pdb_id.upper(): e for e in entries}
        self.entry_api, self.files_base = entry_api, files_base
        self.calls: list[str] = []

    def __call__(self, url: str, **_kwargs) -> bytes:
        from lib.pdb_fetch import FetchError

        self.calls.append(url)
        if url.startswith(self.entry_api + "/"):
            pid, kind = url.rsplit("/", 1)[1].upper(), "meta"
        elif url.startswith(self.files_base + "/"):
            pid, kind = url.rsplit("/", 1)[1].removesuffix(".cif.gz").upper(), "cif"
        else:
            raise FetchError(f"unexpected URL {url}")
        if pid not in self.by_id:
            raise FetchError(f"HTTP 404 on {url}")
        entry = self.by_id[pid]
        return (
            json.dumps(entry.metadata()).encode()
            if kind == "meta"
            else gzip.compress(entry.cif_text().encode())
        )
