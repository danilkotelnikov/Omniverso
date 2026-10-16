"""Plot layer of fig_state_g (grammar rebuild). Panel b: the residue axis of PDB 1MEL chain A (148 sequence positions) with the loop regions to scale,
the observed-coordinate mask read from the deposited entry, and the example masks m, e and d (dashed gaps = positions outside the set).

Data: struct/out/state.masks.json, written by struct/render_fig_state.py from the entry as loaded in ChimeraX (first copy of chain A).
The masks m, e and d are chosen for the illustration with the counts of the manuscript text (130, 20, 12). They are not annotation of 1MEL.
Colours are design-E values only: rose fill for framework, rose edge for the CDR loops (the cx_common colours of the renders), line, full-system edge.
Run from the repo root (after render_fig_state.py and trim.py): py -3 -B manuscript/figures/web/plots/fig_state_g.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402

HERE = Path(__file__).resolve().parent
D = json.loads((HERE.parent / "struct" / "out" / "state.masks.json").read_text(encoding="utf-8"))

# ---- the numbers of the entry and of the text (asserted; they are printed by the render script too) ------------------------------------
C = D["counts"]
assert C == dict(n_seq=148, with_coords=132, occupied=127, zero_occ=5, absent=16, m=130, e=20, d=12), C


def cells(runs):
    return {k for a, b in runs for k in range(a, b + 1)}


OBS, ZERO, ABS = cells(D["occupied"]), cells(D["zero_occupancy"]), cells(D["absent"])
M, E, DD = cells(D["m"]), cells(D["e"]), cells(D["d"])
assert OBS | ZERO | ABS == set(range(1, 149)) and not (OBS & ZERO) and not (OBS & ABS) and not (ZERO & ABS)
assert (len(OBS), len(ZERO), len(ABS), len(M), len(E), len(DD)) == (127, 5, 16, 130, 20, 12) and DD <= E <= M and M <= OBS | ZERO
REG = D["regions"]
CDR_SET = {k for n, (a, b) in REG.items() if n.startswith("H") for k in range(a, b + 1)}

# ---- geometry, mm; top-down t (distance from the top); read by figs/fig_state_g.html ------------------------------------------------------
W, H = 178.0, 104.4
X0, U = 52.0, 0.817                       # left edge of position 1; width of one position
BAR = dict(t=49.0, h=5.0)                 # region bar
ROW_T = [60.4, 74.0, 82.0, 90.0]          # row centres: positive occupancy, m, e, d (the Full system band lies between rows 0 and 1)
ROW_H = 5.0
AXIS_T = 94.2                             # axis line
TICKS = [1, 50, 100, 148]

FR, CDR, EDGE, GAP = "#F6B9C8", "#C24E6E", "#222222", "#555555"   # design-E values only: rose fill, rose edge, line, full-system edge
fig, cv = new_plot_canvas(W, H)
Yb = lambda t: H - t  # noqa: E731  top-down mm -> bottom-up mm


def x_of(k):                              # left edge of position k
    return X0 + (k - 1) * U


def box(a, b, tc, h, fill, ls="-", lw=0.3, ec=EDGE, hatch=None, z=3):
    cv.add_patch(Rectangle((x_of(a), Yb(tc) - h / 2), (b - a + 1) * U, h, fc=fill, ec=ec, lw=lw, ls=ls, hatch=hatch, zorder=z))


def gap(a, b, tc, h):
    box(a, b, tc, h, "white", ls=(0, (2.4, 1.6)), lw=0.45, ec=GAP, z=2)


def filled(runs, tc, h):
    """Solid cells coloured by region: one rectangle per run and region."""
    for a, b in runs:
        k = a
        while k <= b:
            is_cdr = k in CDR_SET
            j = k
            while j + 1 <= b and ((j + 1) in CDR_SET) == is_cdr:
                j += 1
            box(k, j, tc, h, CDR if is_cdr else FR)
            k = j + 1


def complement(have, lo=1, hi=148):
    out, k = [], lo
    while k <= hi:
        if k in have:
            k += 1
            continue
        j = k
        while j + 1 <= hi and (j + 1) not in have:
            j += 1
        out.append([k, j])
        k = j + 1
    return out


# ---- region bar (sequence regions of the domain, positions 1 to 133; 134 to 148 is the end of the chain with no coordinates) -------------
tc = BAR["t"] + BAR["h"] / 2
for name, (a, b) in REG.items():
    box(a, b, tc, BAR["h"], CDR if name.startswith("H") else FR)
gap(134, 148, tc, BAR["h"])

# ---- row 0: positive occupancy in the deposited chain (solid: occupancy above 0; dashed gap: occupancy 0 at positions 73 to 77, or no coordinates) ---
filled(D["occupied"], ROW_T[0], ROW_H)
for a, b in complement(OBS):
    gap(a, b, ROW_T[0], ROW_H)

# ---- rows 1 to 3: the example masks ---------------------------------------------------------------------------------------------------------
for t, runs, members in ((ROW_T[1], D["m"], M), (ROW_T[2], D["e"], E), (ROW_T[3], D["d"], DD)):
    for a, b in complement(members):
        gap(a, b, t, ROW_H)
    filled(runs, t, ROW_H)

# ---- axis -----------------------------------------------------------------------------------------------------------------------------------
cv.plot([x_of(1), x_of(149)], [Yb(AXIS_T)] * 2, color="#222222", lw=0.5, solid_capstyle="butt", zorder=4)
for k in TICKS:
    xm = x_of(k) + U / 2
    cv.plot([xm, xm], [Yb(AXIS_T), Yb(AXIS_T + 1.2)], color="#222222", lw=0.5, solid_capstyle="butt", zorder=4)
print(save_plot_layer(fig, "fig_state_g"))
print("geometry", dict(W=W, H=H, X0=X0, U=U, X1=round(x_of(149), 2), BAR=BAR, ROW_T=ROW_T, AXIS_T=AXIS_T))
