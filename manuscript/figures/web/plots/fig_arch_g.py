"""Plot layer of fig_arch_g (grammar rebuild): the real-data glyphs, drawn as vector cells in design-E colours only. No Omniverso output is drawn here.

1. Input strip (panel a): the atom37 packet of the first 11 residues of PDB 1MEL chain A (VHH), 169 numbers per residue:
   111 centred coordinates in nm (37 atom slots x 3), 37 atom-mask entries, 21 category entries (one-hot). Centred on the centroid of all
   present atoms of the whole chain A (all 132 residues, not the drawn slice), angstrom x 0.1. Slot order and category order are the AlphaFold ones (atom37: N, CA, C, CB, O, ...;
   category: ARNDCQEGHILKMFPSTWYV, 20 = unknown); the shards fix only the C-alpha at slot 1 and categories 0 to 20.
   Colour classes: coordinate block rose where the atom is absent (value 0), deep rose for a positive value, grey for a negative value;
   mask and category blocks grey, dark cell = 1.
2. Pair-distance tile (panel b): C-alpha distances of the noisy frame at t_x = 0.4375 of the straight path from Gaussian noise to the
   C-alpha atoms of 1MEL chain A (same rule and seed as struct/render_assets.py group series: x_t = (1 - t) noise + t x_1, seed 7,
   sigma = std of the centred structure), binned to the nearest of the 30 centres 1 to 30 angstrom, as the denoiser does.
   Three classes: up to 8.5 angstrom (violet), up to 16.5 angstrom (pale violet), beyond (white).

Cells are merged into one compound path per colour class (no seams). The PDB file is read from files.rcsb.org with urllib into scratch
(scratch/webfig/fig_arch_g/1MEL.pdb). Run from the repo root: py -3 -B manuscript/figures/web/plots/fig_arch_g.py
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

import numpy as np
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MPath

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import PLOTS, new_plot_canvas  # noqa: E402

W, H = 178.0, 125.5                                  # page size, mm (read by figs/fig_arch_g.html)
N_COL, PITCH = 11, 1.8                               # residues drawn, column pitch (mm)
PK = dict(x=42.5, t=7.0, gap=0.6)                    # packet: left edge and top (top-down mm), gap between the three blocks
hs = lambda c: 0.75 * np.sqrt(c)                     # noqa: E731  glyph height (mm) from channel count: schematic, same rule as the page
TILE = dict(x=35.0, t=36.2, s=21.0)                  # pair-distance tile: left, top, side (mm)
T_FRAME = 0.4375                                     # t_x of the frame (series t1)
SEED = 7
SCRATCH = Path("C:/Users/danil/omniverso-work/scratch/webfig/fig_arch_g")
# design-E values only
ROSE, ROSE_E, VIO, VIO_E = "#F6B9C8", "#C24E6E", "#D8C4F2", "#7B4FC4"
GREY, GREY_E, FULL_E, EDGE, WHITE = "#EEEEEE", "#6B6B6B", "#555555", "#444444", "#FFFFFF"

ATOM37 = ["N", "CA", "C", "CB", "O", "CG", "CG1", "CG2", "OG", "OG1", "SG", "CD", "CD1", "CD2", "ND1", "ND2", "OD1", "OD2", "SD", "CE", "CE1", "CE2",
          "CE3", "NE", "NE1", "NE2", "OE1", "OE2", "CH2", "NH1", "NH2", "OH", "CZ", "CZ2", "CZ3", "NZ", "OXT"]
RESTYPES = "ARNDCQEGHILKMFPSTWYV"
THREE = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
         "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V"}


def load_chain_a():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    f = SCRATCH / "1MEL.pdb"
    if not f.exists():
        urllib.request.urlretrieve("https://files.rcsb.org/download/1MEL.pdb", f)
    res = {}
    for ln in f.read_text().splitlines():
        if ln.startswith("ATOM") and ln[21] == "A":
            key = (int(ln[22:26]), ln[26])
            res.setdefault(key, {"name": ln[17:20], "atoms": {}})["atoms"][ln[12:16].strip()] = np.array([float(ln[30:38]), float(ln[38:46]), float(ln[46:54])])
    return [res[k] for k in sorted(res)], sorted(res)


def packet(residues):
    n = len(residues)
    atom37 = np.zeros((n, 37, 3))
    mask = np.zeros((n, 37), bool)
    cat = np.zeros((n, 21), int)
    for i, r in enumerate(residues):
        for a, xyz in r["atoms"].items():
            if a in ATOM37:
                atom37[i, ATOM37.index(a)] = xyz
                mask[i, ATOM37.index(a)] = True
        cat[i, RESTYPES.index(THREE[r["name"]])] = 1
    centroid = atom37[mask].mean(0)
    atom37 = np.where(mask[..., None], atom37 - centroid, 0.0) * 0.1          # angstrom to nm, absent atoms are zero
    return atom37, mask, cat


def frame_distances(residues):
    ca = np.array([r["atoms"]["CA"] for r in residues])
    x1 = ca - ca.mean(0)
    sigma = float(x1.std())
    eps = np.random.default_rng(SEED).normal(size=x1.shape) * sigma
    x = (1 - T_FRAME) * eps + T_FRAME * x1
    d = np.sqrt(((x[:, None] - x[None]) ** 2).sum(-1))
    return np.clip(np.ceil(d - 1.5), 0, 29).astype(int), sigma                 # nearest of the centres 1 to 30 (midpoints 1.5, 2.5, ...)


def cells(cv, cls2d, colours, x, t, w, h, base):
    """Cells of a class matrix (rows x cols) in the box (x, t, w, h) (top-down mm): base fill, then one compound path per class (horizontal runs merged)."""
    nr, nc = cls2d.shape
    cw, ch = w / nc, h / nr
    cv.add_patch(Rectangle((x, H - t - h), w, h, fc=base, ec="none", lw=0, zorder=2))
    for k, col in colours.items():
        verts, codes = [], []
        for r in range(nr):
            row = cls2d[r] == k
            c = 0
            while c < nc:
                if row[c]:
                    c0 = c
                    while c < nc and row[c]:
                        c += 1
                    x0, x1, y1, y0 = x + c0 * cw, x + c * cw, H - (t + r * ch), H - (t + (r + 1) * ch)
                    verts += [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
                    codes += [MPath.MOVETO, MPath.LINETO, MPath.LINETO, MPath.LINETO, MPath.CLOSEPOLY]
                else:
                    c += 1
        if verts:
            cv.add_patch(PathPatch(MPath(verts, codes), fc=col, ec="none", lw=0, zorder=3))
    cv.add_patch(Rectangle((x, H - t - h), w, h, fill=False, ec=EDGE, lw=0.4, zorder=4))


if __name__ == "__main__":
    residues, keys = load_chain_a()
    assert len(residues) == 132 and keys[0][0] == 2, (len(residues), keys[0])
    atom37, mask, cat = (a[:N_COL] for a in packet(residues))                 # centred on the whole chain, then the first N_COL residues are drawn
    assert np.abs(atom37).max() < 4.0
    seq = "".join(THREE[r["name"]] for r in residues)
    print("chain A residues", len(residues), "first", seq[:N_COL], "numbers", keys[0][0], "to", keys[N_COL - 1][0])

    fig, cv = new_plot_canvas(W, H)
    cv.set_xlim(0, W)
    cv.set_ylim(0, H)
    w, t0 = N_COL * PITCH, PK["t"]
    coord = atom37.reshape(N_COL, 111).T                                        # 111 rows: atom slot major, then x y z
    cls = np.where(coord > 0, 1, np.where(coord < 0, 2, 0))                     # 0 absent atom, 1 positive, 2 negative
    cells(cv, cls, {1: ROSE_E, 2: GREY_E}, PK["x"], t0, w, hs(111), ROSE)
    t0 += hs(111) + PK["gap"]
    cells(cv, mask.T.astype(int), {1: FULL_E}, PK["x"], t0, w, hs(37), GREY)
    t0 += hs(37) + PK["gap"]
    cells(cv, cat.T, {1: FULL_E}, PK["x"], t0, w, hs(21), GREY)
    print("packet bottom (top-down mm)", round(t0 + hs(21), 2), "centre", round((PK["t"] + t0 + hs(21)) / 2, 2))

    bins, sigma = frame_distances(residues)
    d_cls = np.where(bins <= 7, 2, np.where(bins <= 15, 1, 0))                  # centre index 0 = 1 A: bin <= 7 is up to 8.5 A, <= 15 up to 16.5 A
    print("noise sigma (A)", round(sigma, 2), "tile", bins.shape, "share of cells <= 8.5 A, 8.5 to 16.5 A:", round((d_cls == 2).mean(), 3), round((d_cls == 1).mean(), 3))
    cells(cv, d_cls, {1: VIO, 2: VIO_E}, TILE["x"], TILE["t"], TILE["s"], TILE["s"], WHITE)
    out = PLOTS / "fig_arch_g.svg"
    fig.savefig(out, format="svg", transparent=True)
    print(out)
