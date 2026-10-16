"""figS_density plot layer (design E): the four data plots of the plate, at the millimetre coordinates of figs/figS_density.html.

a  bridge draws, interpolant and kernel at u = 0.5, with the gamma curve below;
c  log-density change for contraction and expansion;
d  running means of the two-probe Hutchinson estimate.
Curves are computed here from the equations of Engine/00 Mathematical Foundations sections 7 and 15 and Engine/00 Overview section 6.1; random draws
(bridge paths in a, probes in d) use the fixed seed SEED in the same order as alt/src/figS_density.py, so the data are the same.
Axis labels, equations and in-plot labels that contain mathematics are set in the page with KaTeX; ticks, tick numbers and the legend line samples are here.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_density.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as O  # noqa: E402

SEED = 20261011
OI = O.OI
INK, SUB, LINEC, GRID = "#111111", "#444444", "#222222", "#DADADA"
GRAYPT = "#8A949F"                      # bridge draws and probe runs: neutral data grey of the alt figure
BODY = 6.2

# ---- numbers (computed; same code as the alt script) -----------------------------------------------
I = lambda u: 2.0 * u                       # noqa: E731
gam = lambda u: 1.6 * u * (1.0 - u)         # noqa: E731
assert gam(0.0) == 0.0 and gam(1.0) == 0.0 and abs(gam(0.5) - 0.4) < 1e-15 and abs(I(0.5) - 1.0) < 1e-15
E_ZETA = -0.5
Q_SCORE = I(0.5) + gam(0.5) * E_ZETA
score = -(E_ZETA) / gam(0.5)
assert abs(score - 1.25) < 1e-12 and abs(Q_SCORE - 0.8) < 1e-12
assert abs(-(Q_SCORE - I(0.5)) / gam(0.5) ** 2 - 1.25) < 1e-12
rng = np.random.default_rng(SEED)
zeta = rng.standard_normal(8)
ua = np.linspace(0.0, 1.0, 201)
paths = I(ua)[None, :] + gam(ua)[None, :] * zeta[:, None]
assert np.allclose(paths[:, 0], 0.0) and np.allclose(paths[:, -1], 2.0)
ul = np.linspace(0, 1, 101)
dlog = {}
for beta in (-1.0, 1.0):
    s = solve_ivp(lambda u, y, b=beta: [b * y[0], -b], (0, 1), [1.0, 0.0], t_eval=ul, rtol=1e-10, atol=1e-12)
    dlog[beta] = s.y[1]
    assert abs(s.y[0, -1] - np.exp(beta)) < 1e-8 and abs(s.y[1, -1] + beta) < 1e-8
J = np.array([[2.0, 7.0], [0.0, -1.0]])
xi_a, xi_b = np.array([1.0, 1.0]), np.array([1.0, -1.0])
qa, qb = xi_a @ J @ xi_a, xi_b @ J @ xi_b
assert qa == 8.0 and qb == -6.0 and (qa + qb) / 2 == 1.0 == np.trace(J)
N_PROBE, N_RUNS = 32, 5
probes = rng.choice([-1.0, 1.0], size=(N_RUNS, N_PROBE, 2))
quad = np.einsum("rni,ij,rnj->rn", probes, J, probes)
running = np.cumsum(quad, axis=1) / np.arange(1, N_PROBE + 1)[None, :]
assert set(np.unique(quad)) <= {8.0, -6.0}

# ---- geometry (mm; t = distance from the top edge) -------------------------------------------------
W, H = 178.0, 116.2                       # page: figs/figS_density.html
R2 = 61.5                                 # top of row 2
Yb = lambda t: H - t                      # noqa: E731
AXA = (17.0, Yb(36.5), 58.0, 19.0)        # panel a, state coordinate (top at t = 17.5)
AXG = (17.0, Yb(46.5), 58.0, 7.0)         # panel a, gamma (top at t = 39.5)
AXC = (17.0, Yb(R2 + 43.5), 58.0, 26.0)   # panel c (top at R2 + 17.5)
AXD = (146.0, Yb(R2 + 41.0), 22.0, 26.0)  # panel d (top at R2 + 15)
LEG = (57.0, 62.0, (5.5, 10.0, 14.5))     # legend line samples in a: x0, x1, t of the three rows

fig, cv = new_plot_canvas(W, H)


def style_ax(ax):
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_color(LINEC)
        ax.spines[s_].set_linewidth(0.5)
    ax.patch.set_alpha(0)
    ax.tick_params(width=0.5, length=2.5, labelsize=6.0, colors=INK)


# ================================================================ a
axa = O.mm_axes(fig, *AXA)
style_ax(axa)
for p in paths:
    axa.plot(ua, p, color=GRAYPT, lw=0.6, alpha=0.9, zorder=2)
axa.plot(ua, I(ua), color=OI["blue"], lw=1.0, zorder=3)
qq = np.linspace(0.0, 2.0, 400)
dens = np.exp(-0.5 * ((qq - I(0.5)) / gam(0.5)) ** 2) / (gam(0.5) * np.sqrt(2 * np.pi))
axa.plot([0.5, 0.5], [0.0, 2.0], color=LINEC, lw=0.5, ls=(0, (1, 1.6)), zorder=1)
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
for t_, col_, lw_ in zip(LEG[2], (OI["blue"], GRAYPT, OI["vermillion"]), (1.0, 0.8, 1.0)):
    cv.plot([LEG[0], LEG[1]], [Yb(t_)] * 2, color=col_, lw=lw_, solid_capstyle="butt")
axg = O.mm_axes(fig, *AXG)
style_ax(axg)
axg.plot(ua, gam(ua), color=OI["blue"], lw=1.0)
axg.set_xlim(0, 1)
axg.set_ylim(0, 0.55)
axg.set_yticks([0, 0.4])
axg.set_xticks([0, 0.5, 1])
axg.set_xticklabels(["0", "0.5", "1"])

# ================================================================ c
axc = O.mm_axes(fig, *AXC)
style_ax(axc)
axc.axhline(0, color=GRID, lw=0.75, zorder=0)
axc.plot(ul, dlog[-1.0], color=OI["blue"], lw=1.0)
axc.plot(ul, dlog[1.0], color=OI["vermillion"], lw=1.0, ls=(0, (4, 2)))
axc.set_xlim(0, 1)
axc.set_ylim(-1.35, 1.35)
axc.set_xticks([0, 0.5, 1])
axc.set_xticklabels(["0", "0.5", "1"])
axc.set_yticks([-1, 0, 1])
axc.set_yticklabels(["−1", "0", "1"])

# ================================================================ d
axd = O.mm_axes(fig, *AXD)
style_ax(axd)
nn = np.arange(1, N_PROBE + 1)
for r in running:
    axd.plot(nn, r, color=GRAYPT, lw=0.6, alpha=0.9)
axd.axhline(1.0, color="black", lw=0.6, ls=(0, (4, 2)), zorder=4)
axd.plot([2], [(qa + qb) / 2], marker="*", color=OI["vermillion"], ms=6, mec="white", mew=0.4, zorder=6)
axd.set_xlim(0, N_PROBE + 1)
axd.set_ylim(-6.5, 8.5)
axd.set_xticks([1, 16, 32])
axd.set_yticks([-5, 0, 5])
axd.set_yticklabels(["−5", "0", "5"])

save_plot_layer(fig, "figS_density")
print("score", score, "Q", Q_SCORE, "running[:, -1]", np.round(running[:, -1], 3))
