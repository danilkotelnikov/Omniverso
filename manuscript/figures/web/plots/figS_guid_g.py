"""Plot layer of figS_guid_g (grammar prototype, 2026-10-16): guidance plate, panels a to c.

a  the minimum-norm convex combination of two loss gradients (geometry with a right angle; legend with arrow swatches under it)
b  support bars of the base kernel K and the proposal kernel R, one case admitted and one rejected
c  a particle set drawn as discs: row = particle, column = weight set, disc AREA = normalised weight

Numbers and checks are those of figures/alt/src/figS_guidance.py. Worked examples with chosen numbers, nothing measured.
Colours: Okabe-Ito data colours and design-E family hex values only (tints are drawn with alpha, no new hex).
Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_guid_g.py
All geometry in millimetres (t = distance from the top edge); figs/figS_guid_g.html uses the same constants.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import matplotlib as mpl
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402

OI = S.OI
BLUE, VERM, GREEN = OI["blue"], OI["vermillion"], OI["green"]
LINE, RULE = "#222222", "#8A8A8A"               # design E: line, rule
GREY_F, GREY_E = "#EEEEEE", "#6B6B6B"           # family grey
IND_F, IND_E = "#D9DBFB", "#3C34D6"             # family indigo (base kernel K: the base model's transition)
ROSE_F, ROSE_E = "#F6B9C8", "#C24E6E"           # family rose (base mass outside the proposal support)
W, H = 178.0, 87.5
Y = lambda t: H - t                              # top-down mm -> canvas y


# ------------------------------------------------------------------ checks (as in the alt script)
g1, g2 = np.array([1.0, 0.0]), np.array([0.0, 2.0])      # G = I, so whitened coordinates equal state coordinates
res = minimize_scalar(lambda l: np.sum((l * g1 + (1 - l) * g2) ** 2), bounds=(0, 1), method="bounded", options={"xatol": 1e-10})
lam = np.array([res.x, 1 - res.x])
w = lam[0] * g1 + lam[1] * g2
assert np.allclose(lam, [0.8, 0.2], atol=1e-6) and np.allclose(w, [0.8, 0.4], atol=1e-6)
assert np.allclose([g1 @ w, g2 @ w, w @ w], 0.8, atol=1e-6)
assert abs(w @ (g1 - g2)) < 1e-6                         # w is perpendicular to the segment g1 g2: the right angle of panel a
w = np.round(w, 4)
ess = lambda wt: 1.0 / np.sum(np.asarray(wt) ** 2)
EQ_W, CON_W = np.array([0.25] * 4), np.array([0.85, 0.05, 0.05, 0.05])
assert abs(ess(EQ_W) - 4.0) < 1e-12 and f"{ess(EQ_W):.2f}" == "4.00"
assert f"{ess(CON_W):.2f}" == "1.37" and abs(ess(CON_W) - 1 / 0.73) < 1e-9

fig, cv = new_plot_canvas(W, H)


def arrow(p0, p1, color, lw=1.2, open_head=False, ms=7.0, z=4):
    """Straight arrow in canvas mm; an open head (white fill) marks a direction that is derived, not stored."""
    cv.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>,head_length=0.62,head_width=0.26", mutation_scale=ms, lw=lw, ec=color,
                                 fc="white" if open_head else color, shrinkA=0, shrinkB=0, zorder=z, joinstyle="miter"))


# ------------------------------------------------------------------ a: geometry
SA, OX, OT = 17.5, 23.4, 44.5                    # mm per unit, origin x and t of panel a (read by the page)
P = lambda x, y: (OX + x * SA, Y(OT - y * SA))   # data -> canvas mm
cv.plot(*zip(P(-1.15, 0), P(1.5, 0)), color=RULE, lw=0.4, zorder=1)
cv.plot(*zip(P(0, -0.55), P(0, 2.15)), color=RULE, lw=0.4, zorder=1)
cv.plot(*zip(P(*g1), P(*g2)), color=LINE, lw=0.9, ls=(0, (1, 1.6)), zorder=2)          # convex combinations: dotted
arrow(P(0, 0), P(*g1), BLUE)
arrow(P(0, 0), P(*g2), VERM)
arrow(P(0, 0), P(*w), GREEN, lw=1.6)
arrow(P(0, 0), P(*(-w)), GREEN, lw=1.1, open_head=True)
sq = 0.11                                         # right-angle mark at the foot of the perpendicular
n_ = -w / np.linalg.norm(w)
u_ = (g1 - w) / np.linalg.norm(g1 - w)
cv.plot(*zip(*[P(*(w + n_ * sq)), P(*(w + (n_ + u_) * sq)), P(*(w + u_ * sq))]), color=LINE, lw=0.5, zorder=5)
print("a anchors (x, t): origin", (OX, OT), "g1", (round(OX + SA, 2), OT), "g2", (OX, round(OT - 2 * SA, 2)),
      "w", (round(OX + 0.8 * SA, 2), round(OT - 0.4 * SA, 2)), "-w", (round(OX - 0.8 * SA, 2), round(OT + 0.4 * SA, 2)))

# legend with arrow swatches, directly under the panel (words are page text)
LG1, LG2, LGX2 = 58.3, 63.8, 34.3                 # rows (t) and second column (x)
arrow((3.3, Y(LG1 - 0.8)), (8.6, Y(LG1 - 0.8)), BLUE, lw=1.0, ms=5.5)
arrow((3.3, Y(LG1 + 0.8)), (8.6, Y(LG1 + 0.8)), VERM, lw=1.0, ms=5.5)
arrow((LGX2, Y(LG1)), (LGX2 + 5.3, Y(LG1)), GREEN, lw=1.4, ms=5.5)
cv.plot([3.3, 8.6], [Y(LG2)] * 2, color=LINE, lw=0.9, ls=(0, (1, 1.6)))
arrow((LGX2, Y(LG2)), (LGX2 + 5.3, Y(LG2)), GREEN, lw=1.0, open_head=True, ms=5.5)

# ------------------------------------------------------------------ b: support bars
BX0, BW, BH, BG = 76.0, 31.0, 9.0, 3.3            # bar axis: left end and width; bar height; gap between the two bars of a case
cases = [(9.0, (0.10, 0.90), (0.30, 0.70), None), (37.0, (0.10, 0.62), (0.30, 0.90), 0.62)]   # top of the proposal bar, R, K, proposal end
for t0, (r0, r1), (k0, k1), cut in cases:
    tr, tk = t0, t0 + BH + BG
    cv.add_patch(Rectangle((BX0 + r0 * BW, Y(tr + BH)), (r1 - r0) * BW, BH, fc=GREY_F, ec=GREY_E, lw=0.6, zorder=2))
    kend = k1 if cut is None else cut
    cv.add_patch(Rectangle((BX0 + k0 * BW, Y(tk + BH)), (kend - k0) * BW, BH, fc=IND_F, ec=IND_E, lw=0.6, zorder=2))
    if cut is not None:                            # base mass without proposal support: hatched, so the state is not colour only
        cv.add_patch(Rectangle((BX0 + cut * BW, Y(tk + BH)), (k1 - cut) * BW, BH, fc=ROSE_F, ec=ROSE_E, lw=0.6, zorder=3))
        with mpl.rc_context({"hatch.linewidth": 0.4}):
            cv.add_patch(Rectangle((BX0 + cut * BW, Y(tk + BH)), (k1 - cut) * BW, BH, fc="none", ec=ROSE_E, lw=0.6, zorder=3.1, hatch="//////"))
AXT = 65.2                                         # axis arrow "next state"
arrow((BX0, Y(AXT)), (BX0 + BW, Y(AXT)), LINE, lw=0.6, ms=5.5)

# ------------------------------------------------------------------ c: particle set as discs (area proportional to weight)
R0 = 3.1                                           # radius of a disc of weight 0.25, mm
CX = [142.5, 162.0]                                # column centres
RT = [21.5, 34.5, 47.5, 60.5]                      # row centres (t)
rad = lambda wt: R0 * np.sqrt(wt / 0.25)
assert abs(np.pi * rad(0.85) ** 2 / (np.pi * rad(0.05) ** 2) - 17.0) < 1e-9          # area ratio 0.85 : 0.05
fill = (*mpl.colors.to_rgb(BLUE), 0.5)             # one hue for the same four particles; only the weights change
for cx, wts in ((CX[0], EQ_W), (CX[1], CON_W)):
    for t, wt in zip(RT, wts):
        cv.add_patch(Circle((cx, Y(t)), rad(wt), fc=fill, ec=BLUE, lw=0.6, zorder=2))
print("c radii (mm):", {v: round(float(rad(v)), 2) for v in (0.25, 0.85, 0.05)})

print(save_plot_layer(fig, "figS_guid_g"))
