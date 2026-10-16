"""Plot layer of fig_arch_h (palette G): the pair-distance tile of the toy frame in the denoiser row. No Omniverso output is drawn here.

Tile: C-alpha distances of the noisy frame at t_x = 0.4375 on the straight path from Gaussian noise to the C-alpha atoms of PDB 1MEL chain A
(VHH, 132 residues numbered 2 to 133). Same rule, seed and scale as the render struct/render_assets.py, group series, layer t1 (x_t = (1 - t) noise + t x_1,
numpy default_rng(7), noise = N(0, 1) times 10 angstrom, x_1 centred on its mean), so the tile is the distance map of the frame drawn next to it.
Each distance goes to the nearest of the 30 centres 1 to 30 angstrom, as the denoiser does (code/training/models.py, FlowDenoiser). Three classes:
up to 8.5 angstrom (indigo), 8.5 to 16.5 angstrom (pale lilac), beyond (white). Colours: RAMP of plots/pal.py (white, palelilac, indigo).

Run from the repo root: py -3 -B manuscript/figures/web/plots/fig_arch_h.py   (reads 1MEL.pdb from the scratch folder, downloads it from files.rcsb.org once)
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

import numpy as np
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MPath

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from pal import EDGE, FILL, INK, RAMP  # noqa: E402
from plots_common import PLOTS, new_plot_canvas  # noqa: E402

W, H = 178.0, 163.0                                  # page size, mm (read by figs/fig_arch_h.html)
TILE = dict(x=13.5, t=75.5, s=13.0)                  # pair-distance tile: left, top (top-down), side (mm); same numbers in the page
T_FRAME, SEED, SIGMA_A = 0.4375, 7, 10.0
SCRATCH = Path("C:/Users/danil/omniverso-work/scratch/webfig/fig_arch_g")
WHITE = "#FFFFFF"


def load_chain_a_ca():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    f = SCRATCH / "1MEL.pdb"
    if not f.exists():
        urllib.request.urlretrieve("https://files.rcsb.org/download/1MEL.pdb", f)
    ca = {}
    for ln in f.read_text().splitlines():
        if ln.startswith("ATOM") and ln[21] == "A" and ln[12:16].strip() == "CA" and ln[16] in " A":
            ca[(int(ln[22:26]), ln[26])] = np.array([float(ln[30:38]), float(ln[38:46]), float(ln[46:54])])
    keys = sorted(ca)
    return np.array([ca[k] for k in keys]), keys


def frame_bins(ca):
    x1 = ca - ca.mean(0)
    eps = np.random.default_rng(SEED).normal(size=x1.shape) * SIGMA_A
    x = (1 - T_FRAME) * eps + T_FRAME * x1
    d = np.sqrt(((x[:, None] - x[None]) ** 2).sum(-1))
    return np.clip(np.ceil(d - 1.5), 0, 29).astype(int)          # index of the nearest centre among 1..30 (midpoints 1.5, 2.5, ...)


def cells(cv, cls2d, colours, x, t, w, h, base):
    """Cells of a class matrix in the box (x, t, w, h) (top-down mm): base fill, then one compound path per class (horizontal runs merged)."""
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
    cv.add_patch(Rectangle((x, H - t - h), w, h, fill=False, ec=INK, lw=0.5, zorder=4))


if __name__ == "__main__":
    ca, keys = load_chain_a_ca()
    assert len(ca) == 132 and keys[0][0] == 2 and keys[-1][0] == 133, (len(ca), keys[0], keys[-1])
    bins = frame_bins(ca)
    cls = np.where(bins <= 7, 2, np.where(bins <= 15, 1, 0))                # bin index 0 = centre 1 A: index <= 7 is up to 8.5 A, <= 15 up to 16.5 A
    print("residues", len(ca), "numbers", keys[0][0], "to", keys[-1][0], "share near / mid / far:",
          round((cls == 2).mean(), 3), round((cls == 1).mean(), 3), round((cls == 0).mean(), 3))
    fig, cv = new_plot_canvas(W, H)
    cv.set_xlim(0, W)
    cv.set_ylim(0, H)
    cells(cv, cls, {1: RAMP[1], 2: RAMP[2]}, TILE["x"], TILE["t"], TILE["s"], TILE["s"], WHITE)
    out = PLOTS / "fig_arch_h.svg"
    fig.savefig(out, format="svg", transparent=True)
    print(out)
