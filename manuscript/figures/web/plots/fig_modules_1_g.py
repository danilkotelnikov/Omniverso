"""Plot layer of fig_modules_1_g (grammar rebuild). Computed from the deposited coordinates of PDB 1MEL and from the equations; nothing here is model output.

a  residue-distance map: minimum heavy-atom distance of every VHH residue (chain A, columns) to every lysozyme residue (chain L, rows),
   native contacts (distance <= 4.5 angstrom) in the dark tone, epitope residues as a comb on the antigen axis, columns of the three
   illustrative target blocks (CDR-H1, H2, H3, by sequence index) tinted in their block colours
b  the same antibody-residue axis as two strips (visible context with dashed gaps where units are masked; the masked native target as
   coloured blocks) and two latent glyphs (predicted, dashed; target, solid) with one row per block in the block colour
c  one guided step drawn twice on the same toy (decoder metric G, trust region, utility contours): an increment inside the trust region
   (alpha = 1) and an increment that the cap shortens to the boundary (alpha < 1). The black arrow is the capped guidance increment
   h kappa alpha d of section 208 only; the grey arrow is an illustrative base drift h f_theta, drawn separately and not added to it
d  eight weighted particles before and after a deterministic midpoint resampling illustration (disc area = weight, lines = ancestors)

Colours are design-E values (family fill and edge, ink, rule grey) and Okabe-Ito sky blue and blue; text and ticks are 6.5 pt or more.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_modules_1_g.py
The page figs/fig_modules_1_g.html repeats the layout constants printed at the end.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402,F401  (sets the Arial rcParams)
from Bio.PDB.MMCIFParser import MMCIFParser  # noqa: E402

# ----------------------------------------------------------------------------------------------------------------- data (1MEL)
REPO = Path(__file__).resolve().parents[4]
CIFS = [REPO / "manuscript" / "figures" / "assets" / "pdb" / "1MEL.cif", Path("C:/Users/danil/Downloads/ChimeraX/PDB/1mel.cif")]
CIF = next(p for p in CIFS if p.exists())                              # RCSB entry 1MEL as cached by ChimeraX (assets/pdb holds C-alpha files only)
CUT = 4.5                                                              # contact and epitope threshold, angstrom (struct/ASSETS.md)
CDR = {"H1": (26, 32), "H2": (52, 57), "H3": (99, 122)}                # VHH chain A, sequence index = deposited numbering for this chain (struct/ASSETS.md)
BLOCK = {"H1": "#56B4E9", "H2": "#7B4FC4", "H3": "#0072B2"}            # one colour per target block: Okabe-Ito sky blue, design-E violet edge, Okabe-Ito blue (same in the render script)
APR, APR_E, GREY_F, GREY_E, INK, SUB, RULE = "#F8CC98", "#C9772A", "#EEEEEE", "#6B6B6B", "#111111", "#444444", "#8A8A8A"
TICK = 6.5


def residues(chain):
    out = []
    for r in chain:
        if r.id[0] != " ":
            continue
        out.append((r.id[1], np.array([a.coord for a in r if a.element != "H"])))
    return out


m = MMCIFParser(QUIET=True).get_structure("1mel", str(CIF))[0]
ab, ag = residues(m["A"]), residues(m["L"])
ab_n, ag_n = [n for n, _ in ab], [n for n, _ in ag]
D = np.array([[np.linalg.norm(xl[:, None] - xa[None], axis=2).min() for _, xa in ab] for _, xl in ag])   # rows: lysozyme residues, columns: VHH residues
assert D.shape == (len(ag), len(ab)) == (127, 132)
CONTACT = D <= CUT
epitope = [ag_n[j] for j in np.where(CONTACT.any(1))[0]]
paratope = [ab_n[i] for i in np.where(CONTACT.any(0))[0]]
assert len(epitope) == 24, len(epitope)                                # struct/ASSETS.md: 24 residues by C-alpha count
assert all(any(a <= p <= b for a, b in CDR.values()) for p in paratope)  # every contacting VHH residue lies in one of the three loops

# ----------------------------------------------------------------------------------------------------------------- layout (mm, t = down from the top)
DY = 9.0                                                                # shift of panels b to d: room for the status band under panel a
W, H = 178.0, 149.0
GL, GR = 1.5, 176.5
fig, cv = new_plot_canvas(W, H)
T = lambda t: H - t                                                     # noqa: E731
MAP = dict(x=24.0, t=7.0, w=66.0, h=47.0)
R0, R1 = 1.5, 133.5                                                     # residue axis of the VHH: cell of residue r spans r - 0.5 .. r + 0.5
X = lambda r: MAP["x"] + (r - R0) / (R1 - R0) * MAP["w"]                # noqa: E731
YJ = lambda j: MAP["t"] + (j - 0.5) / 127 * MAP["h"]                    # noqa: E731  (row of lysozyme residue j, 1 at the top)
ROW1, ROW2, RH = 58.4 + DY, 69.4 + DY, 6.0                                         # strips b: top of the context row and of the target row, height
TILE_H, TILE_W, TILE_X = 9.6, 14.0, 138.0
TILE1, TILE2 = ROW1 + RH / 2 - TILE_H / 2, ROW2 + RH / 2 - TILE_H / 2
KEY = dict(x=53.6, t=10.6, w=16.0, h=2.0)                               # colour key inside the white upper middle of the map


def rect(x, t, w, h, fc="none", ec="none", lw=0.0, ls="-", z=2, alpha=1.0):
    p = Rectangle((x, T(t + h)), w, h, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z, alpha=alpha)
    cv.add_patch(p)
    return p


def seg(x0, t0, x1, t1, color=INK, lw=0.4, ls="-", z=4):
    cv.plot([x0, x1], [T(t0), T(t1)], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")


# ================================================================================================================= a: the map
VMAX = 20.0
rgb_mid, rgb_dark = np.array(to_rgb(APR)), np.array(to_rgb(APR_E))
img = np.zeros(D.shape + (4,))
img[..., :3] = rgb_mid
img[..., 3] = np.where(~CONTACT, np.clip(1.0 - (D - CUT) / (VMAX - CUT), 0, 1) ** 0.8, 1.0)
img[CONTACT, :3] = rgb_dark
for k, (a, b) in CDR.items():                                           # column tint of the target blocks, under the map
    rect(X(a - 0.5), MAP["t"], X(b + 0.5) - X(a - 0.5), MAP["h"], fc=BLOCK[k], alpha=0.16, z=1)
UP = 6
cv.imshow(np.kron(img, np.ones((UP, UP, 1))), extent=(X(R0), X(R1), T(MAP["t"] + MAP["h"]), T(MAP["t"])), origin="upper",
          interpolation="nearest", zorder=2, aspect="auto")
cv.set_xlim(0, W)
cv.set_ylim(0, H)
rect(MAP["x"], MAP["t"], MAP["w"], MAP["h"], ec=RULE, lw=0.4, z=3)
NK = 40                                                                 # key drawn as 40 vector cells (a raster of 16 mm would count as a small render)
for i in range(NK):
    v0, v1 = i * VMAX / NK, (i + 1) * VMAX / NK
    a_ = 1.0 if v1 <= CUT + 1e-9 else float(np.clip(1.0 - ((v0 + v1) / 2 - CUT) / (VMAX - CUT), 0, 1) ** 0.8)
    rect(KEY["x"] + v0 / VMAX * KEY["w"], KEY["t"], (v1 - v0) / VMAX * KEY["w"] + 0.02, KEY["h"], fc=APR_E if v1 <= CUT + 1e-9 else APR, alpha=a_, z=3)
rect(KEY["x"], KEY["t"], KEY["w"], KEY["h"], ec=RULE, lw=0.35, z=4)
for v in (CUT, VMAX):
    seg(KEY["x"] + v / VMAX * KEY["w"], KEY["t"] + KEY["h"], KEY["x"] + v / VMAX * KEY["w"], KEY["t"] + KEY["h"] + 0.8, color=RULE, lw=0.35)
for k, (a, b) in CDR.items():                                           # block bar above the map
    rect(X(a - 0.5), MAP["t"] - 1.6, X(b + 0.5) - X(a - 0.5), 1.0, fc=BLOCK[k], z=3)
for n in epitope:                                                       # epitope comb on the antigen axis
    seg(MAP["x"] - 2.8, YJ(n), MAP["x"] - 0.8, YJ(n), color=APR_E, lw=0.34, z=4)
for v in (50, 100):                                                     # ticks of the antigen axis
    seg(MAP["x"] - 4.0, YJ(v), MAP["x"] - 3.2, YJ(v), color=RULE, lw=0.4)
    cv.text(MAP["x"] - 4.6, T(YJ(v)), str(v), fontsize=TICK, ha="right", va="center", color=INK)

# ================================================================================================================= b: strips and latents
# row 1: visible context, grey strip with dashed gaps (masked units) where the target blocks are
rect(X(R0), ROW1, X(R1) - X(R0), RH, fc=GREY_F, ec=GREY_E, lw=0.4, z=2)
for k, (a, b) in CDR.items():
    rect(X(a - 0.5), ROW1 - 0.3, X(b + 0.5) - X(a - 0.5), RH + 0.6, fc="white", ec=SUB, lw=0.5, ls=(0, (4.0, 2.5)), z=3)
# row 2: the masked native target, coloured blocks at the same residues
rect(X(R0), ROW2, X(R1) - X(R0), RH, fc="none", ec=RULE, lw=0.4, z=2)
for k, (a, b) in CDR.items():
    rect(X(a - 0.5), ROW2, X(b + 0.5) - X(a - 0.5), RH, fc=BLOCK[k], z=3)
for v in (50, 100):                                                     # shared residue axis, ticks under the target strip
    seg(X(v), ROW2 + RH, X(v), ROW2 + RH + 0.9, color=RULE, lw=0.4)
    cv.text(X(v), T(ROW2 + RH + 3.0), str(v), fontsize=TICK, ha="center", va="center", color=INK)
seg(X(R0), ROW2 + RH + 0.45, X(R1), ROW2 + RH + 0.45, color=RULE, lw=0.4)


def latent(t0, predicted):
    rh, gap = 2.8, 0.6
    for i, k in enumerate(CDR):
        t = t0 + i * (rh + gap)
        if predicted:
            rect(TILE_X, t, TILE_W, rh, fc="white", ec=BLOCK[k], lw=0.8, ls=(0, (2.6, 1.6)), z=3)
        else:
            rect(TILE_X, t, TILE_W, rh, fc=BLOCK[k], z=3)
        for c in range(1, 7):                                            # cell dividers: a latent row is a short vector, not a number
            seg(TILE_X + c * TILE_W / 7, t, TILE_X + c * TILE_W / 7, t + rh, color=BLOCK[k] if predicted else "white", lw=0.3, z=4)


latent(TILE1, True)
latent(TILE2, False)

# ================================================================================================================= c, d: three equal frames
FR_T, FR_H, FR_W = 88.0 + DY, 31.0, 56.0
FRX = [GL, GL + FR_W + 3.25, GL + 2 * (FR_W + 3.25)]
Y0 = T(FR_T + FR_H)                                                     # canvas y of the bottom edge of the frames
BASE_GREY = RULE
DISC_F, DISC_E = GREY_F, GREY_E                                         # particles are neutral grey (apricot means epitope)


def arrow(p0, p1, color=INK, lw=0.7, ls="-", z=6, head=3.4):
    """Arrow between two canvas points (x right, y up, mm); head size in points."""
    a = FancyArrowPatch(p0, p1, arrowstyle=f"-|>,head_length={head * 0.5},head_width={head * 0.26}", lw=lw, color=color, ls=ls, zorder=z,
                        shrinkA=0, shrinkB=0, mutation_scale=2.0, capstyle="butt", joinstyle="miter")
    cv.add_patch(a)


# ---- toy of c (in-frame millimetres, y up): utility U, decoder metric G, trust region of radius 1 in the G-norm
def rot(a):
    return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


q_u = np.array([16.0, 11.0])                                           # state at master time u
q_star = np.array([43.0, 23.0])                                        # peak of the toy utility
Ru, Su = rot(np.deg2rad(32.0)), np.array([14.0, 6.0])                  # contour orientation and half-widths of the toy utility
Sigma_inv = Ru @ np.diag(1.0 / Su ** 2) @ Ru.T
U = lambda q: np.exp(-0.5 * np.einsum("...i,ij,...j->...", q - q_star, Sigma_inv, q - q_star))   # noqa: E731
gradU = lambda q: -U(q) * (Sigma_inv @ (q - q_star))                   # noqa: E731
ANG_G, GA, GB = 28.0, 14.0, 4.6                                          # decoder metric G = E diag(1/a^2, 1/b^2) E^T: soft direction along E[:, 0]
Eg = rot(np.deg2rad(ANG_G))
G = Eg @ np.diag([1.0 / GA ** 2, 1.0 / GB ** 2]) @ Eg.T
gn = lambda v: float(np.sqrt(v @ G @ v))                               # noqa: E731
d_dir = np.linalg.solve(G, gradU(q_u))                                 # preconditioned ascent direction d = G^-1 grad U
d_dir = d_dir / gn(d_dir)                                              # unit length in the G-norm
base_step = np.array([11.5, -2.0])                                     # h f_theta, the base-model step (grey)
alpha_of = lambda raw: min(1.0, 1.0 / raw)                              # noqa: E731  alpha = min(1, trust radius / norm of the increment), epsilon neglected


def sketch_c(fx, raw):
    ox, oy = fx, Y0
    P = lambda q: (ox + q[0], oy + q[1])                                # noqa: E731
    gx, gy = np.meshgrid(np.linspace(0.8, FR_W - 0.8, 200), np.linspace(0.8, FR_H - 0.8, 120))
    cv.contour(ox + gx, oy + gy, U(np.stack([gx, gy], axis=-1)), levels=[0.1, 0.3, 0.55, 0.8], colors=RULE, linewidths=0.35, alpha=0.7, zorder=2)
    cv.add_patch(Ellipse(P(q_u), 2 * GA, 2 * GB, angle=ANG_G, fc="none", ec=INK, lw=0.5, ls=(0, (4.0, 2.5)), zorder=4))
    inc = d_dir * raw                                                   # uncapped increment, G-norm = raw
    alpha = alpha_of(raw)
    tip = q_u + alpha * inc
    if alpha < 1.0:
        arrow(P(q_u), P(q_u + inc), color=INK, lw=0.6, ls=(0, (3.4, 2.0)), z=5, head=2.4)
    arrow(P(q_u), P(q_u + base_step), color=BASE_GREY, lw=1.1, z=6)
    arrow(P(q_u), P(tip), color=INK, lw=1.1, z=7)
    cv.plot([ox + q_u[0]], [oy + q_u[1]], "o", ms=3.6, color=INK, mec="white", mew=0.5, zorder=8)
    return alpha, tip, q_u + inc


alpha_a, tip_a, full_a = sketch_c(FRX[0], 0.72)
alpha_b, tip_b, full_b = sketch_c(FRX[1], 1.75)
assert alpha_a == 1.0 and 0.5 < alpha_b < 0.65
assert abs(gn(tip_b - q_u) - 1.0) < 1e-9                                # the capped increment ends on the boundary of the trust region
assert all(0 < v[0] < FR_W and 0 < v[1] < FR_H for v in (tip_a, tip_b, full_b, q_u + base_step))

# ---- d: eight particles before and after a deterministic midpoint resampling illustration (offset 0.5, not a random draw)
w = np.array([0.50, 0.04, 0.02, 0.28, 0.03, 0.06, 0.04, 0.03])
assert abs(w.sum() - 1.0) < 1e-12
ess = 1.0 / np.sum(w ** 2)
assert ess < len(w) / 2                                                 # the trigger of section 208: ESS below N_p / 2
anc = np.searchsorted(np.cumsum(w), (np.arange(len(w)) + 0.5) / len(w))   # midpoints (k + 0.5) / N_p against the cumulative weights: deterministic, an illustration
n_off = np.bincount(anc, minlength=len(w))
assert n_off.sum() == len(w) and n_off.max() >= 3
FD = FRX[2]
c_l, c_r = FD + 17.0, FD + FR_W - 15.0
row_t = lambda i: FR_T + 7.0 + i * 3.3                                   # noqa: E731
RMAX = 1.6
r_eq = RMAX * np.sqrt((1 / len(w)) / w.max())
for i in range(len(w)):
    cv.add_patch(Circle((c_l, T(row_t(i))), RMAX * np.sqrt(w[i] / w.max()), fc=DISC_F, ec=DISC_E, lw=0.4, zorder=5))
    cv.add_patch(Circle((c_r, T(row_t(i))), r_eq, fc=DISC_F, ec=DISC_E, lw=0.4, zorder=5))
for k, a in enumerate(anc):
    arrow((c_l + RMAX * np.sqrt(w[a] / w.max()) + 0.5, T(row_t(a))), (c_r - r_eq - 0.5, T(row_t(k))), color=SUB, lw=0.4, z=4, head=2.4)

# ---- frames of c and d (rounded, hairline) and the swatches of the legends under them (text is in the page)
for fx in FRX:
    cv.add_patch(FancyBboxPatch((fx + 1.2, Y0 + 1.2), FR_W - 2.4, FR_H - 2.4, boxstyle="round,pad=1.2,rounding_size=1.2", fc="none", ec=RULE, lw=0.5, zorder=1))
LEG_T, LEG_DT = 122.0 + DY, 3.4
leg_y = lambda i: T(LEG_T + i * LEG_DT)                                 # noqa: E731
for fx, rows in ((FRX[0], ("base", "inc", "ell")), (FRX[1], ("base", "inc", "unc", "ell"))):
    for i, kind in enumerate(rows):
        y, x0, x1 = leg_y(i), fx + 1.5, fx + 8.0
        if kind == "base":
            arrow((x0, y), (x1, y), color=BASE_GREY, lw=1.1)
        elif kind == "inc":
            arrow((x0, y), (x1, y), color=INK, lw=1.1)
        elif kind == "unc":
            arrow((x0, y), (x1, y), color=INK, lw=0.6, ls=(0, (3.4, 2.0)), head=2.4)
        else:
            cv.add_patch(Ellipse(((x0 + x1) / 2, y), 6.5, 2.4, fc="none", ec=INK, lw=0.5, ls=(0, (4.0, 2.5)), zorder=4))
cv.add_patch(Circle((FRX[2] + 4.7, leg_y(0)), 1.3, fc=DISC_F, ec=DISC_E, lw=0.4, zorder=5))
arrow((FRX[2] + 1.5, leg_y(1)), (FRX[2] + 8.0, leg_y(1)), color=SUB, lw=0.4, head=2.4)

print(json.dumps(dict(
    map=MAP, rows=dict(row1=ROW1, row2=ROW2, h=RH), tile=dict(x=TILE_X, w=TILE_W, t1=TILE1, t2=TILE2, h=TILE_H), frames=dict(t=FR_T, h=FR_H, w=FR_W, x=FRX),
    cdr_x={k: [round(X(a - 0.5), 2), round(X(b + 0.5), 2)] for k, (a, b) in CDR.items()}, x_ticks={v: round(X(v), 2) for v in (50, 100)},
    epitope_n=len(epitope), paratope_n=len(paratope), contact_pairs=int(CONTACT.sum()), alpha_b=round(float(alpha_b), 3), ess=round(float(ess), 2),
    offspring=n_off.tolist(), q_u=q_u.tolist(), tip_a=tip_a.tolist(), tip_b=tip_b.tolist(), full_b=full_b.tolist(),
    particle_rows=[round(row_t(i), 2) for i in range(len(w))], c_l=c_l, c_r=c_r)))
print(save_plot_layer(fig, "fig_modules_1_g"))
