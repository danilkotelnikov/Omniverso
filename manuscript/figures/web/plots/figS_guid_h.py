"""Plot layer of figS_guid_h (palette G, grammar H, 2026-10-16 night): directions, steps and weights. It absorbs the old figS_geom.

Four toy panels in a 2 x 2 grid, all with chosen numbers (status: illustration). Words, titles and keys are page text (figs/figS_guid_h.html);
this file draws the pictures and stores their anchors in the SVG (<script id="geom">).

a  two losses, one step. Two loss landscapes on a latent plane (whitened state coordinates, G = I): f1 = 1/2[(x+1)^2 + y^2], f2 = 1/2 x^2 + (y+1)^2.
   Both have the value of the registered example at the current point q = (0, 0): grad f1 = g1 = (1, 0), grad f2 = g2 = (0, 2). The contours are chosen
   (the manuscript fixes only the gradients). The minimum-norm combination w = 0.8 g1 + 0.2 g2 = (0.8, 0.4) (right angle to the segment g1 g2), and the step -w.
b  equal cost is not equal length. Plane of steps (dq1, dq2): the circle of equal Euclidean length through dq = (0.1, 0.2) and the ellipse of equal regularised
   metric length, G = J_h^T W J_h + tau I = diag(4.1, 1.1) (J_h = diag(2, 1), W = I, tau = 0.1), ||dq||_G^2 = 0.085. Grid cells 0.1 x 0.1.
c  support. Two cases of a base kernel density K_j(q, .) and a proposal density R_j(q, .) over the next state (raised-cosine bumps with compact support):
   admitted (R 0.10 to 0.90, K 0.30 to 0.70, K inside R) and rejected (R 0.10 to 0.62, K 0.30 to 0.90, base mass 0.62 to 0.90 outside R: hatched).
d  weights as bars sorted by size: equal (0.25 x 4, effective sample size 4.00) and concentrated (0.85, 0.05, 0.05, 0.05; 1/0.73 = 1.37).
All numbers of the old plates figS_guid_g and figS_geom_g are kept and re-asserted below. Colours: palette G only (plots/pal.py).
Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_guid_h.py
Geometry in millimetres; local card coordinates (lx, lt) = (x right, t down from the top edge of the card), cards at the page positions in PX.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib as mpl
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle, Wedge
from scipy.optimize import minimize_scalar

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402,F401  (sets Arial and the SVG text mode)
from pal import EDGE, FILL, INK, LINE, RULE, SUB, mix  # noqa: E402

TICK = 6.5                                              # pt: tick labels (floor of the type ladder)
W, H = 178.0, 165.0
CW, CH, CARD_T = 86.0, 60.0, 9.0                        # card width and height; header above the card
PX = {"a": (1.5, 0.0), "b": (90.5, 0.0), "c": (1.5, 81.0), "d": (90.5, 81.0)}     # page position (x, t) of each panel block
Y = lambda t: H - t                                     # noqa: E731  top-down mm -> canvas y


def L(panel, lx, lt):
    """Local card coordinates -> canvas mm (x, y up)."""
    x0, t0 = PX[panel]
    return (x0 + lx, Y(t0 + CARD_T + lt))


def T(panel, lx, lt):
    """Local card coordinates -> page mm (x, t down)."""
    x0, t0 = PX[panel]
    return (round(x0 + lx, 3), round(t0 + CARD_T + lt, 3))


MAR = EDGE["maroon"]
GRID = mix("#FFFFFF", RULE, 0.12)                       # hairline grid: a tint of the palette rule colour
fig, cv = new_plot_canvas(W, H)
geom = dict(W=W, H=H, CW=CW, CH=CH, CARD_T=CARD_T, PX=PX)


def arrow(p0, p1, color, lw=1.2, ms=7.0, z=4, open_head=False, head=(0.62, 0.26)):
    cv.add_patch(FancyArrowPatch(p0, p1, arrowstyle=f"-|>,head_length={head[0]},head_width={head[1]}", mutation_scale=ms, lw=lw, ec=color,
                                 fc="white" if open_head else color, shrinkA=0, shrinkB=0, zorder=z, joinstyle="miter"))


def hatch(pts, color=MAR, spacing=1.15, lw=0.45, z=2.5):
    """Vector hatching (45 degrees) clipped to a polygon in mm: no pattern fill, so the PDF keeps vector graphics."""
    pts = np.asarray(pts, float)
    clip = Polygon(pts, closed=True, transform=cv.transData)
    x0, y0 = pts.min(0)
    x1, y1 = pts.max(0)
    for c0 in np.arange(x0 - (y1 - y0), x1, spacing):
        ln, = cv.plot([c0, c0 + (y1 - y0)], [y0, y1], color=color, lw=lw, solid_capstyle="butt", zorder=z)
        ln.set_clip_path(clip)


# ================================================================================ a: two losses, one step
g1, g2 = np.array([1.0, 0.0]), np.array([0.0, 2.0])      # G = I: whitened coordinates are the state coordinates
res = minimize_scalar(lambda l: np.sum((l * g1 + (1 - l) * g2) ** 2), bounds=(0, 1), method="bounded", options={"xatol": 1e-10})
lam = np.array([res.x, 1 - res.x])
w = lam[0] * g1 + lam[1] * g2
assert np.allclose(lam, [0.8, 0.2], atol=1e-6) and np.allclose(w, [0.8, 0.4], atol=1e-6)
assert np.allclose([g1 @ w, g2 @ w, w @ w], 0.8, atol=1e-6)
assert abs(w @ (g1 - g2)) < 1e-6                         # w is perpendicular to the segment g1 g2: the right angle
w = np.round(w, 4)
f1 = lambda q: 0.5 * ((q[0] + 1.0) ** 2 + q[1] ** 2)     # noqa: E731  chosen loss 1: circles around (-1, 0)
f2 = lambda q: 0.5 * q[0] ** 2 + (q[1] + 1.0) ** 2        # noqa: E731  chosen loss 2: ellipses around (0, -1)
grad = lambda f, q, e=1e-6: np.array([(f(q + e * np.eye(2)[i]) - f(q - e * np.eye(2)[i])) / (2 * e) for i in range(2)])   # noqa: E731
q0 = np.zeros(2)
assert np.allclose(grad(f1, q0), g1, atol=1e-6) and np.allclose(grad(f2, q0), g2, atol=1e-6)    # the contours reproduce the registered gradients
q1 = q0 - w                                              # one full step along -w
assert f1(q1) < f1(q0) and f2(q1) < f2(q0)               # both losses fall (here exactly, not only to first order)
LV1, LV2 = [0.5, 0.05], [1.0, 0.15]            # contour levels: the outermost passes through q0
assert abs(f1(q0) - LV1[0]) < 1e-12 and abs(f2(q0) - LV2[0]) < 1e-12
assert LV1[0] > f1(q1) > LV1[1] and LV2[0] > f2(q1) > LV2[1]     # the step ends inside the outer ring of each loss (and outside the inner one)

SA = 10.5                                                # mm per unit
OA = (28.0, 24.4)                                        # local origin (lx, lt) of q0
PA = lambda x, y: L("a", OA[0] + x * SA, OA[1] - y * SA)  # noqa: E731
G1C, G2C = EDGE["green"], EDGE["purple"]                 # loss 1 green, loss 2 purple (dark tones); pale fills below
for lv, al in zip(LV1, (0.55, 0.6)):
    r = np.sqrt(2 * lv) * SA
    cv.add_patch(Ellipse(PA(-1, 0), 2 * r, 2 * r, fc=FILL["palemint"], ec="none", alpha=al, zorder=1))
for lv, al in zip(LV2, (0.55, 0.6)):
    cv.add_patch(Ellipse(PA(0, -1), 2 * np.sqrt(2 * lv) * SA, 2 * np.sqrt(lv) * SA, fc=FILL["palelilac"], ec="none", alpha=al, zorder=1))
for lv in LV1:
    r = np.sqrt(2 * lv) * SA
    cv.add_patch(Ellipse(PA(-1, 0), 2 * r, 2 * r, fc="none", ec=G1C, lw=0.6, zorder=2))
for lv in LV2:
    cv.add_patch(Ellipse(PA(0, -1), 2 * np.sqrt(2 * lv) * SA, 2 * np.sqrt(lv) * SA, fc="none", ec=G2C, lw=0.6, zorder=2))
cv.plot(*zip(PA(*g1), PA(*g2)), color=LINE, lw=0.8, ls=(0, (1, 1.7)), zorder=3)                 # all convex combinations of g1 and g2
arrow(PA(0, 0), PA(*g1), G1C, lw=1.1)
arrow(PA(0, 0), PA(*g2), G2C, lw=1.1)
arrow(PA(0, 0), PA(*w), INK, lw=0.9, z=5)
arrow(PA(0, 0), PA(*(-w)), INK, lw=2.0, ms=8.0, z=6, head=(0.6, 0.3))                            # the step: -w
sq = 0.15                                                # right-angle mark at the foot of the perpendicular
n_ = -w / np.linalg.norm(w)
u_ = (g1 - w) / np.linalg.norm(g1 - w)
cv.plot(*zip(*[PA(*(w + n_ * sq)), PA(*(w + (n_ + u_) * sq)), PA(*(w + u_ * sq))]), color=LINE, lw=0.5, zorder=5)
cv.add_patch(Circle(PA(0, 0), 0.9, fc=INK, ec="white", lw=0.4, zorder=7))                       # current state
cv.add_patch(Circle(PA(*(-w)), 0.95, fc="white", ec=INK, lw=0.9, zorder=7))                     # state after the step
geom["a"] = dict(SA=SA, O=OA, g1=T("a", OA[0] + SA * g1[0], OA[1] - SA * g1[1]), g2=T("a", OA[0] + SA * g2[0], OA[1] - SA * g2[1]),
                 w=T("a", OA[0] + SA * w[0], OA[1] - SA * w[1]), mw=T("a", OA[0] - SA * w[0], OA[1] + SA * w[1]), q0=T("a", *OA),
                 c1=T("a", OA[0] - SA, OA[1]), c2=T("a", OA[0], OA[1] + SA))

# ================================================================================ b: equal cost is not equal length
Jh, Wm, tau = np.diag([2.0, 1.0]), np.eye(2), 0.1
Gm = Jh.T @ Wm @ Jh + tau * np.eye(2)
dstep = np.array([0.1, 0.2])
mlen2 = dstep @ Gm @ dstep
assert np.allclose(np.diag(Gm), [4.1, 1.1]) and round(mlen2, 3) == 0.085 and round(np.sqrt(mlen2), 3) == 0.292
th = np.linspace(0, 2 * np.pi, 400)
rc = float(np.hypot(*dstep))                             # circle radius (0.2236)
ex, ey = np.sqrt(mlen2) / np.sqrt(Gm[0, 0]), np.sqrt(mlen2) / np.sqrt(Gm[1, 1])      # ellipse half-axes (0.144, 0.278)
assert np.isclose(dstep @ Gm @ dstep, mlen2) and np.isclose(np.hypot(*dstep), rc)       # the step lies on the ellipse and on the circle
assert ex < rc < ey                                      # along dq1 the ellipse is inside the circle, along dq2 outside
LIM = 0.32
SB = 44.0 / (2 * LIM)                                    # mm per unit
OB = (30.5, 25.0)                                        # local origin (lx, lt) of dq = 0
PB = lambda x, y: L("b", OB[0] + x * SB, OB[1] - y * SB)  # noqa: E731
x0, y0 = PB(-LIM, -LIM)
x1, y1 = PB(LIM, LIM)
for k in np.arange(-0.3, 0.31, 0.1):
    cv.plot([PB(k, -LIM)[0]] * 2, [y0, y1], color=GRID, lw=0.4, zorder=0)
    cv.plot([x0, x1], [PB(-LIM, k)[1]] * 2, color=GRID, lw=0.4, zorder=0)
cv.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=LINE, lw=0.5, zorder=3))
cv.plot([x0, x1], [PB(0, 0)[1]] * 2, color=RULE, lw=0.5, zorder=1)
cv.plot([PB(0, 0)[0]] * 2, [y0, y1], color=RULE, lw=0.5, zorder=1)
for k, lab in ((-0.2, "−0.2"), (0.0, "0"), (0.2, "0.2")):
    cv.plot([PB(k, -LIM)[0]] * 2, [y0, y0 - 1.1], color=LINE, lw=0.5, zorder=3)
    cv.plot([x0, x0 - 1.1], [PB(-LIM, k)[1]] * 2, color=LINE, lw=0.5, zorder=3)
    cv.text(PB(k, -LIM)[0], y0 - 1.5, lab, fontsize=TICK, ha="center", va="top", color=INK)
    cv.text(x0 - 1.6, PB(-LIM, k)[1], lab, fontsize=TICK, ha="right", va="center", color=INK)
cv.add_patch(Ellipse(PB(0, 0), 2 * ex * SB, 2 * ey * SB, fc=FILL["violet"], ec="none", alpha=0.55, zorder=1))
cv.add_patch(Circle(PB(0, 0), rc * SB, fc="none", ec=RULE, lw=1.0, zorder=3))
cv.add_patch(Ellipse(PB(0, 0), 2 * ex * SB, 2 * ey * SB, fc="none", ec=MAR, lw=1.5, zorder=4))
# pointers from the two ellipse vertices on the axes to the labels at the right of the box (the sensitive axis dq1, the less sensitive axis dq2)
LEAD_X = PB(LIM, 0)[0] + 1.3
cv.plot([PB(ex, 0)[0], LEAD_X], [PB(0, 0)[1]] * 2, color=MAR, lw=0.8, solid_capstyle="butt", zorder=6)
cv.plot([PB(0, ey)[0], LEAD_X], [PB(0, ey)[1]] * 2, color=MAR, lw=0.8, solid_capstyle="butt", zorder=6)
for vx_, vy_ in ((ex, 0.0), (0.0, ey)):
    cv.add_patch(Circle(PB(vx_, vy_), 0.8, fc=MAR, ec="white", lw=0.4, zorder=7))
arrow(PB(0, 0), PB(*dstep), INK, lw=1.1, z=7)
cv.add_patch(Circle(PB(*dstep), 0.85, fc=INK, ec="white", lw=0.4, zorder=8))
geom["b"] = dict(SB=SB, O=OB, lim=LIM, rc=round(rc, 4), ex=round(ex, 4), ey=round(ey, 4), step=T("b", OB[0] + SB * dstep[0], OB[1] - SB * dstep[1]),
                 vx=T("b", OB[0] + SB * ex, OB[1]), vy=T("b", OB[0], OB[1] - SB * ey), box=[T("b", OB[0] - SB * LIM, OB[1] - SB * LIM), T("b", OB[0] + SB * LIM, OB[1] + SB * LIM)],
                 cx=T("b", OB[0] + SB * rc, OB[1]), cy=T("b", OB[0], OB[1] - SB * rc))

# ================================================================================ c: support
hann = lambda x, a, b: np.where((x >= a) & (x <= b), (1 - np.cos(2 * np.pi * (x - a) / (b - a))) / (b - a), 0.0)   # noqa: E731  area 1, support [a, b]
xs = np.linspace(0, 1, 1601)
CASES = [dict(name="admitted", R=(0.10, 0.90), K=(0.30, 0.70), base=27.5), dict(name="rejected", R=(0.10, 0.62), K=(0.30, 0.90), base=45.5)]
HS = 2.4                                                 # mm per unit of density (the tallest bump, 5.0, is 12 mm)
XC0, XCW = 5.0, 56.0                                     # local x of u = 0 and width of the axis (mm)
for c in CASES:
    (ra, rb), (ka, kb) = c["R"], c["K"]
    assert abs(np.trapezoid(hann(xs, ra, rb), xs) - 1) < 1e-3 and abs(np.trapezoid(hann(xs, ka, kb), xs) - 1) < 1e-3
    outside = np.trapezoid(np.where(xs > rb, hann(xs, ka, kb), 0), xs)
    c["outside"] = float(outside)
assert CASES[0]["R"][0] <= CASES[0]["K"][0] and CASES[0]["K"][1] <= CASES[0]["R"][1] and CASES[0]["outside"] == 0.0     # admitted: support of K inside R
assert CASES[1]["K"][1] > CASES[1]["R"][1] and CASES[1]["outside"] > 0.3                                                 # rejected: K sticks out of R
MAR_F, K_F, K_E = FILL["palepink"], FILL["palesky"], EDGE["indigo"]
for c in CASES:
    (ra, rb), (ka, kb), bt = c["R"], c["K"], c["base"]
    X = lambda u: L("c", XC0 + u * XCW, bt)[0]            # noqa: E731
    yb = L("c", 0, bt)[1]
    yK, yR = yb + HS * hann(xs, ka, kb), yb + HS * hann(xs, ra, rb)
    xx = np.array([X(u) for u in xs])
    inR = xs <= rb + 1e-12
    m = (xs >= ka) & (xs <= kb)
    cv.fill_between(xx[m & inR], yb, yK[m & inR], fc=K_F, ec="none", zorder=1)            # base kernel mass inside the proposal support
    m2 = m & (xs >= rb)
    if m2.any():                                                                          # base mass outside the proposal support: hatched
        poly = np.c_[np.r_[xx[m2], xx[m2][::-1]], np.r_[yK[m2], np.full(m2.sum(), yb)]]
        cv.add_patch(Polygon(poly, closed=True, fc=MAR_F, ec="none", lw=0.0, zorder=2))
        hatch(poly)
        cv.plot(xx[m2], yK[m2], color=MAR, lw=0.9, zorder=4)
    cv.plot(xx[m & inR], yK[m & inR], color=K_E, lw=1.0, zorder=4)
    cv.plot([X(0), X(1)], [yb, yb], color=RULE, lw=0.4, zorder=3)
    cv.plot(xx, yR, color=INK, lw=0.9, ls=(0, (3.0, 2.0)), zorder=5)                     # the guide R: dashed (designed), zero outside its support
    # supports as bars under the axis: proposal dashed white, base kernel solid
    cv.add_patch(Rectangle((X(ra), yb - 2.9), X(rb) - X(ra), 1.3, fc="white", ec=INK, lw=0.6, ls=(0, (2.0, 1.4)), zorder=3))
    cv.add_patch(Rectangle((X(ka), yb - 4.7), X(min(kb, rb) if c["outside"] else kb) - X(ka), 1.3, fc=K_F, ec=K_E, lw=0.6, zorder=3))
    if c["outside"]:
        cv.add_patch(Rectangle((X(rb), yb - 4.7), X(kb) - X(rb), 1.3, fc=MAR_F, ec=MAR, lw=0.6, zorder=3))
        hatch([(X(rb), yb - 4.7), (X(kb), yb - 4.7), (X(kb), yb - 3.4), (X(rb), yb - 3.4)], z=3.5)
        cv.plot([X(rb)] * 2, [yb - 5.2, yK[np.argmin(np.abs(xs - rb))] + 0.6], color=MAR, lw=0.5, ls=(0, (1.2, 1.2)), zorder=4)   # the edge of the proposal support
    c["xs"] = [T("c", XC0 + u * XCW, bt) for u in (ra, rb, ka, kb)]
ax_t = 53.4                                              # next-state axis arrow
arrow(L("c", XC0, ax_t), L("c", XC0 + XCW, ax_t), LINE, lw=0.6, ms=5.5)
geom["c"] = dict(XC0=XC0, XCW=XCW, HS=HS, cases=[dict(name=c["name"], base=c["base"], R=c["R"], K=c["K"], outside=round(c["outside"], 4), pk=T("c", XC0 + 0.5 * (c["K"][0] + c["K"][1]) * XCW, c["base"] - HS * 2 / (c["K"][1] - c["K"][0])),
                                                    pr=T("c", XC0 + (c["R"][0] + 0.2) * XCW, c["base"] - HS * float(hann(np.array([c["R"][0] + 0.2]), *c["R"])[0]))) for c in CASES], ax_t=ax_t)

# ================================================================================ d: weights as sorted bars
ess = lambda wt: 1.0 / np.sum(np.asarray(wt) ** 2)       # noqa: E731
EQ_W, CON_W = np.array([0.25] * 4), np.array([0.85, 0.05, 0.05, 0.05])
assert abs(ess(EQ_W) - 4.0) < 1e-12 and f"{ess(EQ_W):.2f}" == "4.00" and abs(np.sum(EQ_W ** 2) - 0.25) < 1e-12
assert f"{ess(CON_W):.2f}" == "1.37" and abs(ess(CON_W) - 1 / 0.73) < 1e-9 and abs(np.sum(CON_W ** 2) - 0.73) < 1e-12
assert abs(CON_W[0] / CON_W[1] - 17.0) < 1e-9            # bar height ratio 0.85 : 0.05 (the disc area ratio of the old plate)
assert abs(EQ_W.sum() - 1) < 1e-12 and abs(CON_W.sum() - 1) < 1e-12 and list(CON_W) == sorted(CON_W, reverse=True)
BWD, PITCH, BH = 5.8, 8.0, 22.5                          # bar width, pitch (mm); height of weight 1.0
GX = {"eq": 11.5, "con": 53.0}                            # local x of the left edge of the first bar slot of each group
BASE_T = 31.5                                            # baseline (local t)
DISC_T, DISC_R = 42.8, 2.5
bars = {}
for key, wts in (("eq", EQ_W), ("con", CON_W)):
    gx = GX[key]
    xb = L("d", gx - 1.6, BASE_T)[0]
    cv.plot([L("d", gx - 1.6, BASE_T)[0], L("d", gx - 1.6 + 4 * PITCH + 1.0, BASE_T)[0]], [L("d", 0, BASE_T)[1]] * 2, color=LINE, lw=0.5, zorder=3)
    cv.plot([xb, xb], [L("d", 0, BASE_T)[1], L("d", 0, BASE_T - BH)[1]], color=LINE, lw=0.5, zorder=3)
    for v in (0.0, 0.5, 1.0):
        cv.plot([xb, xb - 1.1], [L("d", 0, BASE_T - BH * v)[1]] * 2, color=LINE, lw=0.5, zorder=3)
        cv.text(xb - 1.6, L("d", 0, BASE_T - BH * v)[1], f"{v:g}", fontsize=TICK, ha="right", va="center", color=INK)
    bars[key] = []
    for k, v in enumerate(wts):
        cxl = gx + PITCH * k + BWD / 2
        cv.add_patch(Rectangle((L("d", cxl - BWD / 2, 0)[0], L("d", 0, BASE_T)[1]), BWD, BH * v, fc=FILL["palelilac"], ec=EDGE["palelilac"], lw=0.7, zorder=2))
        bars[key].append(dict(c=T("d", cxl, BASE_T), top=T("d", cxl, BASE_T - BH * v), v=float(v)))
    # discs: how many particles count (ESS of N = 4); a disc is filled by the part of the effective sample size that falls on it
    e = ess(wts)
    for k in range(4):
        frac = float(np.clip(e - k, 0, 1))
        cx_, cy_ = L("d", gx + PITCH * k + BWD / 2, DISC_T)
        cv.add_patch(Circle((cx_, cy_), DISC_R, fc="white", ec=EDGE["palelilac"], lw=0.7, zorder=2))
        if frac >= 0.999:
            cv.add_patch(Circle((cx_, cy_), DISC_R, fc=FILL["palelilac"], ec=EDGE["palelilac"], lw=0.7, zorder=3))
        elif frac > 0:                                  # partly filled: a pie wedge from 12 o'clock clockwise, so its AREA is frac of the disc
            cv.add_patch(Wedge((cx_, cy_), DISC_R, 90.0 - 360.0 * frac, 90.0, fc=FILL["palelilac"], ec=EDGE["palelilac"], lw=0.7, zorder=3))
    assert abs(sum(float(np.clip(e - k, 0, 1)) for k in range(4)) - e) < 1e-12      # the filled areas of the four discs add up to the effective sample size
    bars[key].append(dict(ess=round(float(e), 4)))
geom["d"] = dict(BWD=BWD, PITCH=PITCH, BH=BH, GX=GX, BASE_T=BASE_T, DISC_T=DISC_T, DISC_R=DISC_R, bars=bars)

# ================================================================================ key swatches (static keys; the words are page text)
# a: right column, swatches at lx 47 to 52
KA = dict(x0=47.0, x1=52.0, tx=54.0, rows=dict(A=4.2, B=16.4, C=26.2, D=34.6))
arrow(L("a", KA["x0"], KA["rows"]["A"] + 0.7), L("a", KA["x1"], KA["rows"]["A"] + 0.7), G1C, lw=1.0, ms=5.5)
arrow(L("a", KA["x0"], KA["rows"]["A"] + 3.0), L("a", KA["x1"], KA["rows"]["A"] + 3.0), G2C, lw=1.0, ms=5.5)
arrow(L("a", KA["x0"], KA["rows"]["B"] + 0.8), L("a", KA["x1"], KA["rows"]["B"] + 0.8), INK, lw=0.9, ms=5.5)
cv.plot([L("a", KA["x0"], KA["rows"]["B"] + 3.2)[0], L("a", KA["x1"], KA["rows"]["B"] + 3.2)[0]], [L("a", 0, KA["rows"]["B"] + 3.2)[1]] * 2, color=LINE, lw=0.8, ls=(0, (1, 1.7)))
arrow(L("a", KA["x0"], KA["rows"]["C"] + 1.0), L("a", KA["x1"], KA["rows"]["C"] + 1.0), INK, lw=2.0, ms=8.0, head=(0.6, 0.3))
for r_ in (2.6, 1.7, 0.8):
    cv.add_patch(Circle(L("a", 49.5, KA["rows"]["D"] + 1.3), r_, fc="none", ec=INK, lw=0.5, zorder=3))
geom["a"]["key"] = KA
# b: right column, swatches at lx 55 to 59.5
KB = dict(x0=55.0, x1=59.5, tx=61.0, rows=dict(circ=33.8, ell=40.8, step=47.8))
cv.plot([L("b", KB["x0"], 0)[0], L("b", KB["x1"], 0)[0]], [L("b", 0, KB["rows"]["circ"] + 1.7)[1]] * 2, color=RULE, lw=1.0)
cv.add_patch(Rectangle(L("b", KB["x0"], KB["rows"]["ell"] + 3.0), KB["x1"] - KB["x0"], 2.4, fc=FILL["violet"], ec="none", alpha=0.55, zorder=1))
cv.plot([L("b", KB["x0"], 0)[0], L("b", KB["x1"], 0)[0]], [L("b", 0, KB["rows"]["ell"] + 1.8)[1]] * 2, color=MAR, lw=1.5)
arrow(L("b", KB["x0"], KB["rows"]["step"] + 1.7), L("b", KB["x1"], KB["rows"]["step"] + 1.7), INK, lw=1.0, ms=5.5)
geom["b"]["key"] = KB
# c: one key row at the bottom of the card
KC = dict(t=57.0, sx=(2.0, 28.5, 49.0), sw=5.2, sh=2.6)
yk = L("c", 0, KC["t"] - KC["sh"] / 2 + KC["sh"])[1]
cv.add_patch(Rectangle((L("c", KC["sx"][0], 0)[0], yk), KC["sw"], KC["sh"], fc=K_F, ec=K_E, lw=0.7, zorder=3))
cv.add_patch(Rectangle((L("c", KC["sx"][1], 0)[0], yk), KC["sw"], KC["sh"], fc="white", ec=INK, lw=0.7, ls=(0, (2.0, 1.4)), zorder=3))
cv.add_patch(Rectangle((L("c", KC["sx"][2], 0)[0], yk), KC["sw"], KC["sh"], fc=MAR_F, ec=MAR, lw=0.7, zorder=3))
hatch([(L("c", KC["sx"][2], 0)[0], yk), (L("c", KC["sx"][2], 0)[0] + KC["sw"], yk), (L("c", KC["sx"][2], 0)[0] + KC["sw"], yk + KC["sh"]), (L("c", KC["sx"][2], 0)[0], yk + KC["sh"])], z=3.5)
geom["c"]["key"] = KC
# d: digits under the bars
for key_ in ("eq", "con"):
    for k_, b_ in enumerate(bars[key_][:4]):
        cv.text(L("d", 0, 0)[0] + b_["c"][0] - PX["d"][0], L("d", 0, BASE_T + 2.7)[1], str(k_ + 1), fontsize=TICK, ha="center", va="center", color=INK)

# ================================================================================ carried over from figS_geom_g panel b (retired from the plate; see tables/figS_geom.md)
# Hutchinson running means: same seed and call order as alt/src/figS_density.py (eight bridge variables first, then the probes). Nothing is drawn.
SEED = 20261011
J = np.array([[2.0, 7.0], [0.0, -1.0]])
xi_a, xi_b = np.array([1.0, 1.0]), np.array([1.0, -1.0])
qa, qb = xi_a @ J @ xi_a, xi_b @ J @ xi_b
assert qa == 8.0 and qb == -6.0 and (qa + qb) / 2 == 1.0 == np.trace(J)
rng = np.random.default_rng(SEED)
_ = rng.standard_normal(8)
probes = rng.choice([-1.0, 1.0], size=(5, 32, 2))
quad = np.einsum("rni,ij,rnj->rn", probes, J, probes)
running = np.cumsum(quad, axis=1) / np.arange(1, 33)[None, :]
assert set(np.unique(quad)) <= {8.0, -6.0}
assert np.allclose(quad, 1.0 + 7.0 * probes[..., 0] * probes[..., 1])          # xi^T J xi = tr J + 7 s with s = xi_1 xi_2 = +-1: mean 1, variance 49
assert abs(np.var([8.0, -6.0]) - 49.0) < 1e-12
print("hutchinson running means at N = 1, 2, 4, 8, 16, 32 (five runs):")
for n_ in (1, 2, 4, 8, 16, 32):
    print(n_, np.round(running[:, n_ - 1], 3).tolist())

# ---------------------------------------------------------------------------------------------------------- write
mpl.rcParams["savefig.dpi"] = 600
out = save_plot_layer(fig, "figS_guid_h")
txt = out.read_text(encoding="utf-8")
k = txt.rfind("</svg>")
out.write_text(txt[:k] + '<script type="application/json" id="geom">' + json.dumps(geom) + "</script>\n" + txt[k:], encoding="utf-8")
print(out)
print("a: lambda", np.round(lam, 4), "w", w, "f1(q0, q1)", round(f1(q0), 3), round(f1(q1), 3), "f2(q0, q1)", round(f2(q0), 3), round(f2(q1), 3))
print("b: circle r", round(rc, 4), "ellipse half-axes", round(ex, 4), round(ey, 4), "||dq||_G", round(float(np.sqrt(mlen2)), 4))
print("c: base mass outside R", [round(c["outside"], 4) for c in CASES])
print("d: ESS", round(float(ess(EQ_W)), 2), round(float(ess(CON_W)), 2))
