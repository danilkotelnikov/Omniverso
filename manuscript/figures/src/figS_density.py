"""Supplementary plate figS_density: bridge noise and score, Fokker-Planck cancellation, divergence and log density,
two-probe Hutchinson trace. 178 x 116 mm, 7 pt text, 8 pt equations.

Curves are computed here from the equations of Engine/00 Mathematical Foundations sections 7 and 15
and Engine/00 Overview section 6.1. Random draws (bridge paths in a, probes in d) use the fixed seed SEED.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

import matplotlib._mathtext as _mt

from omni_style import *  # noqa: F401,F403

_mt.SHRINK_FACTOR = 0.8      # mathtext scripts at 80 percent of the base size
_mt.GROW_FACTOR = 1 / 0.8

SEED = 20261011
REPO = Path(__file__).resolve().parents[3]
MATH = 8.0

# --------------------------------------------------------------------------- numbers (computed)
# a: interpolant I(u) = 2u from q0 = 0 to q1 = 2; gamma(u) = 1.6 u (1 - u), so gamma(0.5) = 0.4
I = lambda u: 2.0 * u                       # noqa: E731
gam = lambda u: 1.6 * u * (1.0 - u)         # noqa: E731
assert gam(0.0) == 0.0 and gam(1.0) == 0.0 and abs(gam(0.5) - 0.4) < 1e-15 and abs(I(0.5) - 1.0) < 1e-15
E_ZETA = -0.5
Q_SCORE = I(0.5) + gam(0.5) * E_ZETA                                    # state where E[zeta | q] = -0.5
score = -(E_ZETA) / gam(0.5)
assert abs(score - 1.25) < 1e-12 and abs(Q_SCORE - 0.8) < 1e-12
assert abs(-(Q_SCORE - I(0.5)) / gam(0.5) ** 2 - 1.25) < 1e-12          # Gaussian kernel score, fixed endpoints
rng = np.random.default_rng(SEED)
zeta = rng.standard_normal(8)               # one bridge variable per path
ua = np.linspace(0.0, 1.0, 201)
paths = I(ua)[None, :] + gam(ua)[None, :] * zeta[:, None]
assert np.allclose(paths[:, 0], 0.0) and np.allclose(paths[:, -1], 2.0)  # gamma vanishes at both ends
# c: dq/du = beta q; log p_u(q_u) - log p_0(q_0) accumulated as -div f = -beta
ul = np.linspace(0, 1, 101)
dlog = {}
for beta in (-1.0, 1.0):
    s = solve_ivp(lambda u, y, b=beta: [b * y[0], -b], (0, 1), [1.0, 0.0], t_eval=ul, rtol=1e-10, atol=1e-12)
    dlog[beta] = s.y[1]
    assert abs(s.y[0, -1] - np.exp(beta)) < 1e-8 and abs(s.y[1, -1] + beta) < 1e-8
# d: Hutchinson example
J = np.array([[2.0, 7.0], [0.0, -1.0]])
xi_a, xi_b = np.array([1.0, 1.0]), np.array([1.0, -1.0])
qa, qb = xi_a @ J @ xi_a, xi_b @ J @ xi_b
assert qa == 8.0 and qb == -6.0 and (qa + qb) / 2 == 1.0 == np.trace(J)
N_PROBE, N_RUNS = 32, 5
probes = rng.choice([-1.0, 1.0], size=(N_RUNS, N_PROBE, 2))             # independent Rademacher probes
quad = np.einsum("rni,ij,rnj->rn", probes, J, probes)
running = np.cumsum(quad, axis=1) / np.arange(1, N_PROBE + 1)[None, :]
assert set(np.unique(quad)) <= {8.0, -6.0}

# --------------------------------------------------------------------------- canvas
H = 116.0
fig, cv = new_canvas(W_FULL, H)
GRAYPT = "#8A949F"
T1 = H - 1.5
T2 = T1 - 60.0
XL, XR = 2.0, 92.0


def head(x, ytop, letter, title):
    panel_label(cv, letter, x, ytop)
    panel_title(cv, x + 5.5, ytop - 0.4, title)


def style_ax(ax):
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_color(LINE)
    ax.patch.set_alpha(0)


# =========================================================================== a
head(XL, T1, "a", "Bridge noise and the score")
text(cv, 4.0, T1 - 6.5, "$\\bar q_u=I(u,q_0,q_1)+\\gamma(u)\\zeta$", fs=MATH)
text(cv, 4.0, T1 - 11.0, "$s(q)=-\\mathrm{E}[\\zeta\\mid q]/\\gamma=1.25$", fs=MATH)
text(cv, 4.0, T1 - 15.5, "$u=0.5$: $\\gamma=0.4$, $\\mathrm{E}[\\zeta\\mid q]=-0.5$", fs=MATH)
axa = mm_axes(fig, 17.0, T1 - 41.5, 58.0, 21.0)
style_ax(axa)
for p in paths:
    axa.plot(ua, p, color=GRAYPT, lw=0.6, alpha=0.9, zorder=2)
axa.plot(ua, I(ua), color=OI["blue"], lw=1.2, zorder=3)
qq = np.linspace(0.0, 2.0, 400)
dens = np.exp(-0.5 * ((qq - I(0.5)) / gam(0.5)) ** 2) / (gam(0.5) * np.sqrt(2 * np.pi))
axa.plot([0.5, 0.5], [0.0, 2.0], color=LINE, lw=0.5, ls=(0, (1, 1.6)), zorder=1)
axa.plot(0.5 + 0.17 * dens / dens.max(), qq, color=OI["vermillion"], lw=1.0, zorder=4)
axa.annotate("", xy=(0.5, Q_SCORE + 0.42), xytext=(0.5, Q_SCORE),
             arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.2", color=OI["vermillion"], lw=1.0,
                             shrinkA=0, shrinkB=0), zorder=6)
axa.plot([0.5], [Q_SCORE], "o", color="black", ms=3.0, zorder=7)
axa.set_xlim(0, 1)
axa.set_ylim(-0.4, 2.4)
axa.set_xticks([0, 0.5, 1])
axa.set_xticklabels([])
axa.set_yticks([0, 1, 2])
axa.set_ylabel("state coordinate", labelpad=2)
axa.text(0.04, 1.95, "kernel at\n$u=0.5$", fontsize=FS, ha="left", va="center", linespacing=1.1)
cv.plot([57.0, 62.0], [T1 - 7.0, T1 - 7.0], color=OI["blue"], lw=1.2, solid_capstyle="butt")
text(cv, 63.5, T1 - 7.0, "interpolant $I$")
cv.plot([57.0, 62.0], [T1 - 11.5, T1 - 11.5], color=GRAYPT, lw=0.8, solid_capstyle="butt")
text(cv, 63.5, T1 - 11.5, "bridge draws")
cv.plot([57.0, 62.0], [T1 - 16.0, T1 - 16.0], color=OI["vermillion"], lw=1.0, solid_capstyle="butt")
text(cv, 63.5, T1 - 16.0, "kernel")
axg = mm_axes(fig, 17.0, T1 - 52.5, 58.0, 8.0)
style_ax(axg)
axg.plot(ua, gam(ua), color=OI["blue"], lw=1.0)
axg.set_xlim(0, 1)
axg.set_ylim(0, 0.55)
axg.set_yticks([0, 0.4])
axg.set_xticks([0, 0.5, 1])
axg.set_xticklabels(["0", "0.5", "1"])
axg.set_xlabel("master time $u$", labelpad=1)
axg.set_ylabel("$\\gamma$", labelpad=2)

# =========================================================================== b
head(XR, T1, "b", "Fokker–Planck cancellation")
BW, BH, GAP = 23.0, 8.0, 6.5
cx = [XR + 1.0 + i * (BW + GAP) for i in range(3)]
y1 = T1 - 16.0            # row-1 box bottom
y2 = T1 - 33.5            # row-2 box bottom
b1 = ["Velocity\nfield", "Transport\nPDE", "Marginal"]
for lab, x in zip(b1, cx):
    box(cv, x, y1, BW, BH, lab, role="neutral")
arrow(cv, (cx[0] + BW, y1 + BH / 2), (cx[1], y1 + BH / 2))
arrow(cv, (cx[1] + BW, y1 + BH / 2), (cx[2], y1 + BH / 2))
text(cv, cx[0] + BW / 2, y1 - 3.2, "$b(u,q)$", fs=MATH, ha="center")
text(cv, cx[1] + BW / 2, y1 - 3.2, "$\\partial_up=-\\nabla\\cdot(bp)$", fs=MATH, ha="center")
text(cv, cx[2] + BW / 2, y1 - 3.2, "$p_u$", fs=MATH, ha="center")
box(cv, cx[0], y2, BW, BH, "Matched\nSDE", role="optional", dashed=True)
box(cv, cx[2], y2, BW, BH, "Same\nmarginal", role="optional", dashed=True)
arrow(cv, (cx[0] + BW, y2 + BH / 2), (cx[2], y2 + BH / 2), dashed=True)
line(cv, (cx[2] + BW / 2, y1 - 6.0), (cx[2] + BW / 2, y2 + BH))   # same marginal as the row-1 marginal
text(cv, cx[0], y2 - 3.4, "$\\mathrm{d}Q=(b+\\epsilon\\nabla\\log p)\\,\\mathrm{d}u+\\sqrt{2\\epsilon}\\,\\mathrm{d}W$", fs=MATH)
text(cv, cx[0], y2 - 8.8, "$-\\nabla\\cdot(\\epsilon\\nabla p)+\\epsilon\\Delta p=0$", fs=MATH)
text(cv, cx[0], y2 - 13.6, "because $(\\nabla\\log p)\\,p=\\nabla p$", fs=MATH, color=TEXT2)
box(cv, XR + 1.0, T1 - 53.5, 4.0, 3.0, role="neutral", radius=0.6, lw=0.75)
text(cv, XR + 6.5, T1 - 52.0, "base model")
box(cv, XR + 28.0, T1 - 53.5, 4.0, 3.0, role="optional", dashed=True, radius=0.6, lw=0.75)
text(cv, XR + 33.5, T1 - 52.0, "full system")

# =========================================================================== c
head(XL, T2, "c", "Divergence and log density")
text(cv, 4.0, T2 - 6.5, "$\\mathrm{d}\\log p/\\mathrm{d}u=-\\mathrm{div}\\,f$", fs=MATH)
text(cv, 4.0, T2 - 11.0, "$\\mathrm{div}\\,f=\\dot t_x\\,\\mathrm{tr}J_x+\\dot t_z\\,\\mathrm{tr}J_z$", fs=MATH)
axc = mm_axes(fig, 17.0, T2 - 45.0, 58.0, 26.0)
style_ax(axc)
axc.axhline(0, color=GRID, lw=0.75, zorder=0)
axc.plot(ul, dlog[-1.0], color=OI["blue"], lw=1.2)
axc.plot(ul, dlog[1.0], color=OI["vermillion"], lw=1.2, ls=(0, (4, 2)))
axc.set_xlim(0, 1)
axc.set_ylim(-1.35, 1.35)
axc.set_xticks([0, 0.5, 1])
axc.set_xticklabels(["0", "0.5", "1"])
axc.set_yticks([-1, 0, 1])
axc.set_yticklabels(["−1", "0", "1"])
axc.set_xlabel("master time $u$", labelpad=1)
axc.set_ylabel("$\\log p_u-\\log p_0$", labelpad=1.5)
axc.text(0.04, 0.93, "contraction, $\\beta=-1$", fontsize=FS, ha="left", va="center")
axc.text(0.04, -0.93, "expansion, $\\beta=1$", fontsize=FS, ha="left", va="center")

# =========================================================================== d
head(XR, T2, "d", "Two-probe Hutchinson trace")
text(cv, XR + 1.0, T2 - 7.5, "Jacobian $J$", bold=True)
mx, my = XR + 25.0, T2 - 8.0           # matrix centre
for sx in (-1, 1):
    xb = mx + sx * 6.3
    line(cv, (xb, my - 4.4), (xb, my + 4.4))
    line(cv, (xb, my + 4.4), (xb - sx * 1.3, my + 4.4))
    line(cv, (xb, my - 4.4), (xb - sx * 1.3, my - 4.4))
for (rr, cc, val) in ((0, 0, "2"), (0, 1, "7"), (1, 0, "0"), (1, 1, "−1")):
    text(cv, mx - 3.0 + cc * 6.0, my + 2.1 - rr * 4.2, val, fs=MATH, ha="center")
text(cv, XR + 1.0, T2 - 18.5, "Probe (1,1)")
text(cv, XR + 1.0, T2 - 22.8, "$\\xi^{\\mathrm{T}}J\\xi=8$", fs=MATH)
text(cv, XR + 22.0, T2 - 18.5, "Probe (1,−1)")
text(cv, XR + 22.0, T2 - 22.8, "$\\xi^{\\mathrm{T}}J\\xi=-6$", fs=MATH)
text(cv, XR + 1.0, T2 - 29.5, "Paired mean", bold=True)
text(cv, XR + 1.0, T2 - 33.8, "$(8-6)/2=1$", fs=MATH)
text(cv, XR + 1.0, T2 - 38.8, "$\\mathrm{E}[\\xi^{\\mathrm{T}}J\\xi]=\\mathrm{tr}(J)=1$", fs=MATH)
text(cv, XR + 1.0, T2 - 52.0, "Finite independent probe averages usually retain sampling variation.")
axd = mm_axes(fig, XR + 59.0, T2 - 41.0, 22.0, 26.0)
style_ax(axd)
nn = np.arange(1, N_PROBE + 1)
for r in running:
    axd.plot(nn, r, color=GRAYPT, lw=0.6, alpha=0.9)
axd.axhline(1.0, color="black", lw=0.8, ls=(0, (4, 2)), zorder=4)
axd.plot([2], [(qa + qb) / 2], marker="*", color=OI["vermillion"], ms=6, mec="white", mew=0.4, zorder=6)
axd.set_xlim(0, N_PROBE + 1)
axd.set_ylim(-6.5, 8.5)
axd.set_xticks([1, 16, 32])
axd.set_yticks([-5, 0, 5])
axd.set_yticklabels(["−5", "0", "5"])
axd.set_xlabel("probes $N$", labelpad=1)
axd.set_ylabel("mean of $\\xi^{\\mathrm{T}}J\\xi$", labelpad=1.5)
text(cv, XR + 81.8, T2 - 41.0 + 26.0 * (1 + 6.5) / 15.0, "$\\mathrm{tr}J$", fs=MATH)

inputs = [str(REPO / p) for p in (
    "documentation/figures/prompts/fig-07-stochastic-density.md",
    "documentation/Engine/00 Mathematical Foundations.md",
    "documentation/Engine/00 Overview.md")]
rec = save(fig, "figS_density", __file__, seed=SEED, inputs=inputs,
           notes="Bridge draws in a and probe draws in d use a recorded seed. Curves computed from the equations.")
print(rec["layout_problems"], rec["outputs"]["png"]["file"])
