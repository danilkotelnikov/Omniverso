"""Supplementary plate: decoder-aware guidance and the support condition for stochastic correction.

Full-system design (documentation/Engine/00 Overview.md sections 6.4 to 6.6 and
documentation/Engine/00 Mathematical Foundations.md sections 9 and 14).
Every worked number is recomputed here and asserted against the registered value.
178 mm wide, 7 pt text.
"""
import numpy as np
from matplotlib.patches import Rectangle
from scipy.optimize import minimize_scalar

import matplotlib._mathtext as _mt

from omni_style import *

_mt.SHRINK_FACTOR = 0.8      # mathtext scripts at 80 percent of the base size (default 70)
_mt.GROW_FACTOR = 1 / 0.8

H = 146.0
fig, cv = new_canvas(W_FULL, H)
XL, XR = 2.0, 91.0                       # left and right column origins (85 mm columns, 4 mm gutter)
EQ = 7.5                                 # displayed equations
Y0 = H - 1.5
Y1 = Y0 - 40.0
Y2 = Y1 - 57.0
DASH = dict(role="optional", dashed=True)   # full-system component


def head(x, y, letter, title):
    panel_label(cv, letter, x, y)
    panel_title(cv, x + 5, y - 0.4, title)


# ------------------------------------------------------------------ a: the guided step
x0, yt = XL, Y0
head(x0, yt, "a", "A guided step ends in a hard molecular check")
legend_roles(cv, 150, yt - 2.2, [("optional", "full system", True)], size=4.2)
text(cv, x0, yt - 14.0, "Current state", bold=True, ha="left", va="center")
text(cv, x0 + 1, yt - 19.2, r"$\bar q_u$", fs=8, va="center")
nw, gap, nh, ny = 24.0, 5.5, 9.5, yt - 18.0
x_first = 28.0
nodes = [("Clean\nestimate", "shared\nendpoint type"), ("Typed\nutilities", "scaled\nlosses"),
         ("Metric +\nMGDA", "common\ndirection"), ("Trust\nupdate", None), ("Hard\ndecode", "molecular\nchecks")]
xs = [x_first + i * (nw + gap) for i in range(len(nodes))]
arrow(cv, (x0 + 19.5, ny + nh / 2), (xs[0], ny + nh / 2))
for i, (t, sub) in enumerate(nodes):
    box(cv, xs[i], ny, nw, nh, t, bold=True, **DASH)
    if i:
        arrow(cv, (xs[i - 1] + nw, ny + nh / 2), (xs[i], ny + nh / 2))
    if sub:
        text(cv, xs[i] + (0.0 if i == 4 else nw / 2), ny - 1.8, sub, ha="left" if i == 4 else "center", va="top", color=TEXT2)
text(cv, xs[3] + nw / 2, ny - 1.8, r"$h\|w\|_G\leq\Delta_G$", fs=EQ, ha="center", va="top")
rx, rw, rh = xs[4], nw, 6.5
ry = ny - 17.5
box(cv, rx, ry, rw, rh, "Step rejected", role="blocked", dashed=True)
arrow(cv, (rx + nw - 3.5, ny), (rx + nw - 3.5, ry + rh), color=ROLES["blocked"][1])
text(cv, x_first, ry + rh / 2 + 1.9, "Hard construct rules remain outside the optimiser.", va="center")
text(cv, x_first, ry + rh / 2 - 1.9, "A failed molecular check rejects the step.", va="center")

# ------------------------------------------------------------------ b: metric minimum-norm combination
x0, yt = XL, Y1
head(x0, yt, "b", "Metric + MGDA for two objectives")
g1, g2 = np.array([1.0, 0.0]), np.array([0.0, 2.0])      # G = I, so whitened coordinates equal state coordinates
res = minimize_scalar(lambda l: np.sum((l * g1 + (1 - l) * g2) ** 2), bounds=(0, 1), method="bounded",
                      options={"xatol": 1e-10})
lam = np.array([res.x, 1 - res.x])
w = lam[0] * g1 + lam[1] * g2
assert np.allclose(lam, [0.8, 0.2], atol=1e-6) and np.allclose(w, [0.8, 0.4], atol=1e-6)
assert np.allclose([g1 @ w, g2 @ w, w @ w], 0.8, atol=1e-6)
lam, w = np.round(lam, 4), np.round(w, 4)
ax = mm_axes(fig, x0 + 9, yt - 46, 32, 38.5)
for s in ("left", "bottom"):
    ax.spines[s].set_visible(False)
ax.axhline(0, color=GRID, lw=0.75, zorder=0)
ax.axvline(0, color=GRID, lw=0.75, zorder=0)
ax.plot([g1[0], g2[0]], [g1[1], g2[1]], color=LINE, ls="--", lw=0.75)
ar = lambda v, c, lw=1.2, ls="-": ax.annotate("", xy=v, xytext=(0, 0), arrowprops=dict(
    arrowstyle="-|>", color=c, lw=lw, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=7))
ar(g1, OI["blue"])
ar(g2, OI["vermillion"])
ar(w, OI["green"], lw=1.8)
ar(-w, OI["green"], lw=1.0, ls="--")
sq = 0.09                                                   # right-angle mark at the foot of the perpendicular
n_ = -w / np.linalg.norm(w)                                 # from the foot back towards the origin
u_ = (g1 - w) / np.linalg.norm(g1 - w)                      # along the line of convex combinations
ax.plot(*zip(w + n_ * sq, w + (n_ + u_) * sq, w + u_ * sq), color=LINE, lw=0.75)
ax.text(1.0, -0.12, r"$g_1$", color=OI["blue"], fontsize=8, ha="center", va="top")
ax.text(-0.08, 2.0, r"$g_2$", color=OI["vermillion"], fontsize=8, ha="right", va="center")
ax.text(0.86, 0.50, r"$w$", color=OI["green"], fontsize=8, ha="left", va="bottom")
ax.text(-0.84, -0.46, r"$-w$", color=OI["green"], fontsize=8, ha="right", va="center")
ax.set_xlim(-1.0, 1.3)
ax.set_ylim(-0.6, 2.2)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel("whitened state coordinate 1", labelpad=2)
ax.set_ylabel("whitened state coordinate 2", labelpad=2)
rx = x0 + 51
text(cv, rx, yt - 10, r"$G=I$", fs=EQ)
text(cv, rx, yt - 15.5, rf"$\lambda^*=({lam[0]:.1f},{lam[1]:.1f})$", fs=EQ)
text(cv, rx, yt - 21, r"$w=0.8\,g_1+0.2\,g_2$", fs=EQ)
text(cv, rx, yt - 26.5, rf"$w=({w[0]:.1f},{w[1]:.1f})$", fs=EQ)
text(cv, rx, yt - 32, r"$g_1^\mathsf{T}w=g_2^\mathsf{T}w$", fs=EQ)
text(cv, rx, yt - 37.5, r"$=\|w\|^2=0.8$", fs=EQ)
text(cv, rx, yt - 43, "so $-w$ lowers both\nlosses to first order", va="top", color=TEXT2)
cv.plot([rx, rx + 5], [yt - 53.0, yt - 53.0], color=LINE, ls="--", lw=0.75)
text(cv, rx + 6.5, yt - 53.0, "convex combinations", va="center", color=TEXT2)

# ------------------------------------------------------------------ c: support condition
x0, yt = XR, Y1
head(x0, yt, "c", "Support needed for an importance ratio")
bx, bw, bh = x0 + 17.0, 46.0, 4.2
text(cv, x0 + 1, yt - 9.0, "base support inside proposal support", color=TEXT2)
text(cv, x0 + 1, yt - 25.6, "part of base support outside proposal", color=TEXT2)
cases = [(yt - 15.0, (0.10, 0.90), (0.30, 0.70), "admitted", "accepted"),
         (yt - 31.7, (0.10, 0.62), (0.30, 0.90), "rejected", "blocked")]
for yr, (r0, r1), (k0, k1), status, role in cases:
    yk = yr - 6.0
    for (a, b), y, lab, rl in [((r0, r1), yr, "proposal R", "neutral"), ((k0, k1), yk, "base K", "input")]:
        fc, ec = ROLES[rl]
        cv.add_patch(Rectangle((bx + a * bw, y), (b - a) * bw, bh, fc=fc, ec=ec, lw=0.75, zorder=2))
        text(cv, x0 + 15.0, y + bh / 2, lab, ha="right", va="center")
    if k1 > r1:                                              # base mass without proposal support
        fc, ec = ROLES["blocked"]
        cv.add_patch(Rectangle((bx + r1 * bw, yk), (k1 - r1) * bw, bh, fc=fc, ec=ec, lw=0.75, zorder=3, hatch="////"))
    box(cv, x0 + 69, yk - 0.2, 16, 8.0, status, role=role)
text(cv, bx + (r1 + k1) / 2 * bw, yt - 41.8, "no proposal support", ha="center", va="center", color=ROLES["blocked"][1])
arrow(cv, (bx, yt - 46.0), (bx + bw, yt - 46.0))
text(cv, bx + bw + 2.0, yt - 46.0, "next state $q_j$", ha="left", va="center", color=TEXT2)
text(cv, x0 + 1, yt - 52.0, r"$\mathsf{K}_j(q,\cdot)\ll\mathsf{R}_j(q,\cdot)$", fs=EQ)
text(cv, x0 + 44, yt - 52.0, r"$\omega_j=\Psi_j\,\mathrm{d}\mathsf{K}_j/\mathrm{d}\mathsf{R}_j$", fs=EQ)

# ------------------------------------------------------------------ d: effective sample size
x0, yt = XL, Y2
head(x0, yt, "d", "Concentrated weights shrink the effective sample size")
ess = lambda wt: 1.0 / np.sum(np.asarray(wt) ** 2)
cases = [("Equal weights", np.array([0.25] * 4), OI["blue"]),
         ("Concentrated weights", np.array([0.85, 0.05, 0.05, 0.05]), OI["vermillion"])]
assert abs(ess(cases[0][1]) - 4.0) < 1e-12 and f"{ess(cases[0][1]):.2f}" == "4.00"
assert f"{ess(cases[1][1]):.2f}" == "1.37" and abs(ess(cases[1][1]) - 1 / 0.73) < 1e-9
for i, (lab, wt, col) in enumerate(cases):
    axx = x0 + 13 + i * 46
    ax = mm_axes(fig, axx, yt - 40, 33, 22)
    despine(ax)
    ax.bar(range(1, 5), wt, color=col, width=0.62)
    for k, v in enumerate(wt, 1):
        ax.text(k, v + 0.03, f"{v:.2f}", ha="center", va="bottom", fontsize=FS)
    ax.set_ylim(0, 1.15)
    ax.set_xlim(0.4, 4.6)
    ax.set_yticks([])
    ax.set_xticks(range(1, 5))
    ax.set_xlabel("particle $k$", labelpad=2)
    if i == 0:
        ax.set_ylabel("normalised\nparticle weight", labelpad=3)
    text(cv, axx + 16.5, yt - 8.5, lab, bold=True, ha="center")
    text(cv, axx + 16.5, yt - 13.0, f"ESS = {ess(wt):.2f}", ha="center", color=col, bold=True)
tx = x0 + 104
text(cv, tx, yt - 10, r"$\mathrm{ESS}=1/\sum_k\bar w_k^2$", fs=9)
text(cv, tx, yt - 17, r"$1/(4\times0.25^2)=4.00$", fs=EQ)
text(cv, tx, yt - 22.5, r"$1/(0.85^2+3\times0.05^2)=1/0.73\approx1.37$", fs=EQ)
text(cv, tx, yt - 28.5, "Four stored particles carry about 1.37\nequally weighted trajectories in the\nsecond cloud.", va="top", color=TEXT2)
text(cv, tx, yt - 40.0, "ESS is a diagnostic, not an error budget.", va="top", color=TEXT2)

rec = save(fig, "figS_guidance", __file__, seed=None,
           inputs=[str(Path(__file__).resolve().parents[3] / "documentation" / "Engine" / "00 Overview.md"),
                   str(Path(__file__).resolve().parents[3] / "documentation" / "Engine" / "00 Mathematical Foundations.md")],
           notes="Full-system design. Literal arithmetic examples recomputed from the formulas; panels a and c are schematics.")
print(rec["layout_problems"], rec["size_mm"], rec["outputs"]["png"]["file"])
