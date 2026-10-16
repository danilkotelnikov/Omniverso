"""Plot layer of fig_modules_1_h (palette G). Data: the contact table of PDB 1MEL, VHH chain A against lysozyme chain L, typed by PDBe Arpeggio
(tables/fig_modules_1_contacts.csv, made by scratch/contacts_table.py from scratch/arp_out/1MEL_AL_H.json). Nothing here is model output.

a  typed contact profile in the style of Fig. 7E of NanoDeNovo: columns are the 18 VHH residues that touch the antigen, grouped under a CDR strip in three shades
   of the binder family (H1 pale, H2 rose, H3 dark; the same shades as the loops of the 3D render); rows are the 24 lysozyme residues that they touch; one tile per
   residue pair with a heavy-atom distance of at most 4.5 angstrom (55 pairs). Tile colour and letter = interaction type reported by Arpeggio
   (h hydrogen bond, p polar contact, w weak hydrogen bond, c carbonyl contact, phi hydrophobic, pi aromatic or ring contact); a pair with several types is a split
   tile (vertical stripes in key order, letters on the stripes when two types fit); a pair with no specific type is a cream tile. A star marks a hydrogen
   bond in which one atom is a backbone N or O (atom names of the Arpeggio table). Static key (nine swatches) in the right column; its text is in the page.
b  Interface-JEPA (section 207): an antibody lane (residues 1 to 133, full variable domain) and an antigen lane (lysozyme residues 1 to 129) with dashed gaps at
   the interface units of 1MEL, and the pair tile (antibody residues against antigen residues, the contact indicator of 1MEL) with two cards behind it.

Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_modules_1_h.py
The page figs/fig_modules_1_h.html repeats the layout constants printed at the end.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

from matplotlib.patches import Polygon, Rectangle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402,F401  (sets the Arial rcParams)
from pal import FILL, INK, mix  # noqa: E402

ROWS = list(csv.DictReader(open(HERE.parent / "tables" / "fig_modules_1_contacts.csv", encoding="utf-8")))
assert len(ROWS) == 55
THREE = lambda s: s[:3].capitalize() + s[3:]                          # noqa: E731  ILE29 -> Ile29

# ----------------------------------------------------------------------------------------------------------------- layout (mm, t = down from the top)
W, H = 178.0, 168.6
GL, GR = 1.5, 176.5
T = lambda t: H - t                                                   # noqa: E731
CW, CH, GG = 4.2, 3.0, 1.8                                             # tile cell width and height, gap between the CDR groups
X0, T0 = 15.0, 30.0                                                    # top-left corner of the grid
# type, code, fill, text colour (key order). Codes are lower case so that they are not read as one-letter residue codes.
TYPES = [("hbond", "h", FILL["indigo"], "#FFFFFF"), ("polar", "p", FILL["maroon"], "#FFFFFF"), ("weakhb", "w", FILL["violet"], INK),
         ("carbonyl", "c", FILL["palesky"], INK), ("hydrophobic", "φ", FILL["green"], INK), ("ring", "π", FILL["palelilac"], INK)]
SPEC = {k: (code, fc, tc) for k, code, fc, tc in TYPES}
CREAM = FILL["grey"]
GRID = mix(INK, "#FFFFFF", 0.86)
SHADE = {"H1": (FILL["palepink"], INK), "H2": (FILL["rose"], INK), "H3": ("#7E2F2F", "#FFFFFF")}   # CDR shades: fill, text (H3 as in fig_state_h)
LAB = 6.5

cols = sorted({(int(r["vhh_num"]), r["cdr"], r["vhh_res"]) for r in ROWS})
rows = sorted({(int(r["lys_num"]), r["lys_res"]) for r in ROWS})
assert (len(cols), len(rows)) == (18, 24)
groups = ["H1", "H2", "H3"]
colx, x = {}, X0
for g in groups:
    for n, c, _ in [c for c in cols if c[1] == g]:
        colx[n] = x
        x += CW
    x += GG
GX1 = x - GG                                                            # right edge of the grid
rowt = {n: T0 + i * CH for i, (n, _) in enumerate(rows)}
GT1 = T0 + len(rows) * CH                                               # bottom edge of the grid

fig, cv = new_plot_canvas(W, H)
cv.set_xlim(0, W)
cv.set_ylim(0, H)


def rect(x, t, w, h, fc="none", ec="none", lw=0.0, ls="-", z=2):
    cv.add_patch(Rectangle((x, T(t + h)), w, h, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))


def text(x, t, s, fs=LAB, ha="center", va="center", color=INK, bold=False, rot=0):
    cv.text(x, T(t), s, fontsize=fs, ha=ha, va=va, color=color, fontweight="bold" if bold else "normal", rotation=rot, zorder=6)


def star(cx, ct, r=0.68, fc="#FFFFFF", ec="none", lw=0.0):
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), T(ct) + rr * math.sin(a)))
    cv.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=7))


def tile(x, t, kinds, backbone=False):
    """One tile of the profile or one key swatch. kinds = types in key order; [] = cream tile (contact, no specific type); backbone = star for a backbone atom in the bond."""
    w, h = CW - 0.5, CH - 0.5
    x, t = x + 0.25, t + 0.25
    if not kinds:
        rect(x, t, w, h, fc=CREAM, ec=INK, lw=0.4, z=3)
        return
    n = len(kinds)
    for i, k in enumerate(kinds):
        rect(x + i * w / n, t, w / n, h, fc=SPEC[k][1], ec="none", z=3)
    rect(x, t, w, h, ec=INK, lw=0.4, z=4)
    for i in range(1, n):
        cv.plot([x + i * w / n] * 2, [T(t), T(t + h)], color=INK, lw=0.4, zorder=4, solid_capstyle="butt")
    for i, k in enumerate(kinds):
        code, fc, tc = SPEC[k]
        cx = x + (i + 0.5) * w / n
        if n == 1:
            text(cx, t + h / 2 + 0.05, code, fs=7, color=tc, bold=True)
            if backbone and k == "hbond":
                star(x + w - 0.8, t + 0.8)
        elif n == 2:                                                      # a letter fits on a stripe of 1.85 mm; the star takes the place of the hydrogen-bond letter
            if backbone and k == "hbond":
                star(cx, t + h / 2, r=0.8)
            else:
                text(cx, t + h / 2 + 0.05, code, fs=LAB, color=tc, bold=True)


# ================================================================================================================= a: the typed contact profile
for g in groups:                                                         # faint cell grid under the tiles
    gx = [colx[n] for n, c, _ in cols if c == g]
    x0, x1 = min(gx), max(gx) + CW
    for i in range(round((x1 - x0) / CW) + 1):
        cv.plot([x0 + i * CW] * 2, [T(T0), T(GT1)], color=GRID, lw=0.35, zorder=1, solid_capstyle="butt")
    for i in range(len(rows) + 1):
        cv.plot([x0, x1], [T(T0 + i * CH)] * 2, color=GRID, lw=0.35, zorder=1, solid_capstyle="butt")

for r in ROWS:                                                           # tiles
    kinds = [k for k, *_ in TYPES if k in r["display_types"].split(";")]
    tile(colx[int(r["vhh_num"])], rowt[int(r["lys_num"])], kinds, backbone=(r["hbond_backbone"] == "yes"))

STRIP_T, STRIP_H = 14.6, 6.2                                              # CDR strip above the columns: name and span on two lines
SPAN = {"H1": "26–32", "H2": "52–57", "H3": "99–122"}      # sequence index of chain A = deposited numbering, struct/ASSETS.md
for g in groups:
    gx = [colx[n] for n, c, _ in cols if c == g]
    x0, x1 = min(gx), max(gx) + CW
    fc, tc = SHADE[g]
    rect(x0, STRIP_T, x1 - x0, STRIP_H, fc=fc, ec=INK, lw=0.5, z=3)
    text((x0 + x1) / 2, STRIP_T + 2.1, f"CDR-{g}", fs=7, bold=True, color=tc)
    text((x0 + x1) / 2, STRIP_T + 4.7, SPAN[g], fs=LAB, color=tc)
for n, c, name in cols:                                                  # column labels, reading upward, first letter next to the grid
    text(colx[n] + CW / 2, T0 - 0.9, THREE(name), va="bottom", rot=90)
for n, name in rows:                                                     # row labels
    text(X0 - 1.0, rowt[n] + CH / 2 + 0.05, THREE(name), ha="right")

# static key swatches (labels are in the page): column 0 holds five, column 1 four
KEY = dict(x=99.5, t=76.6, dx=41.5, dy=4.9)
SW = [(["hbond"], False, 0, 0), (["polar"], False, 0, 1), (["weakhb"], False, 0, 2), (["carbonyl"], False, 0, 3), (["hydrophobic"], False, 0, 4),
      (["ring"], False, 1, 0), ([], False, 1, 1), (["hbond", "hydrophobic"], False, 1, 2), (["hbond"], True, 1, 3)]
for kinds, bb, c, r_ in SW:
    tile(KEY["x"] + c * KEY["dx"], KEY["t"] + r_ * KEY["dy"], kinds, backbone=bb)

# ================================================================================================================= b: Interface-JEPA lanes and the pair tile
# Section 207 (Interface-JEPA): the context holds antibody and antigen residues; the target is a pair tensor over antibody and antigen residues (full variable
# domain of the antibody). The strips and the tile are drawn from the 1MEL entry: antibody axis 1 to 133, antigen axis 1 to 129; the dashed gaps mark the units
# at the interface of this complex (the residues of the contact table), merged where they are at most two residues apart and drawn at least 1 mm wide.
B = 109.8                                                                 # top of panel b
SX0, SX1 = 10.0, 46.0                                                    # strip x range
ROWA, ROWG, SH = B + 16.6, B + 24.9, 4.2                                  # centres of the antibody strip and the antigen strip, strip height
AB_AX, AG_AX = (0.5, 133.5), (0.5, 129.5)
nb = sorted({int(r["vhh_num"]) for r in ROWS})
nl = sorted({int(r["lys_num"]) for r in ROWS})


def groups_of(nums, gap=2):
    out, cur = [], [nums[0]]
    for n in nums[1:]:
        if n - cur[-1] <= gap:
            cur.append(n)
        else:
            out.append((cur[0], cur[-1]))
            cur = [n]
    out.append((cur[0], cur[-1]))
    return out


def lane(tc, ax, nums):
    f = lambda r: SX0 + (r - ax[0]) / (ax[1] - ax[0]) * (SX1 - SX0)      # noqa: E731
    rect(SX0, tc - SH / 2, SX1 - SX0, SH, fc="#FFFFFF", ec=INK, lw=0.5, z=2)
    for a, b in groups_of(nums):
        w = max(f(b + 0.5) - f(a - 0.5), 1.0)
        c = (f(a - 0.5) + f(b + 0.5)) / 2
        rect(c - w / 2, tc - SH / 2 - 0.4, w, SH + 0.8, fc="#FFFFFF", ec=INK, lw=0.6, ls=(0, (2.0, 1.2)), z=3)


lane(ROWA, AB_AX, nb)
lane(ROWG, AG_AX, nl)

# the pair tile: antibody residues (x) against antigen residues (y), the contact indicator of 1MEL; two cards behind it stand for the channels of the target
TX, TT, TW, TH_ = 14.0, B + 33.6, 12.0, 12.0
for k in (2, 1):
    rect(TX + k * 0.9, TT - k * 0.9, TW, TH_, fc=FILL["palelilac"], ec=INK, lw=0.5, z=2)
rect(TX, TT, TW, TH_, fc=FILL["palelilac"], ec=INK, lw=0.5, z=3)
for r in ROWS:
    x = TX + (int(r["vhh_num"]) - AB_AX[0]) / (AB_AX[1] - AB_AX[0]) * TW
    t = TT + (int(r["lys_num"]) - AG_AX[0]) / (AG_AX[1] - AG_AX[0]) * TH_
    rect(x - 0.25, t - 0.25, 0.5, 0.5, fc=FILL["indigo"], z=4)

print(json.dumps(dict(
    grid=dict(x0=X0, x1=round(GX1, 2), t0=T0, t1=round(GT1, 2), cw=CW, ch=CH, gap=GG), strip=dict(t=STRIP_T, h=STRIP_H),
    key=KEY, strips=dict(x0=SX0, x1=SX1, rowA=ROWA, rowG=ROWG, h=SH), pair_tile=dict(x=TX, t=TT, w=TW, h=TH_), B=B, n_cols=len(cols), n_rows=len(rows), n_tiles=len(ROWS), H=H,
    cdr_x={g: [round(min(colx[n] for n, c, _ in cols if c == g), 2), round(max(colx[n] for n, c, _ in cols if c == g) + CW, 2)] for g in groups})))
print(save_plot_layer(fig, "fig_modules_1_h"))
