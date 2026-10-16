"""Plot layer of figS_geom_g (grammar plate, 2026-10-16): geometry and estimators.

a  what the metric does to a step (figS_math_2 c): in the plane of steps (Delta q_1, Delta q_2) the circle of equal Euclidean length through the step
   Delta q = (0.1, 0.2), the ellipse of equal metric length ||Delta q||_G through the same step, and the step arrow; the grid cells are 0.1 x 0.1.
   J_h = diag(2, 1), W = I, tau = 0.1, G = J_h^T W J_h + tau I = diag(4.1, 1.1), ||Delta q||_G^2 = 0.085.
b  running means of xi^T J xi over independent Rademacher probes (figS_density d): five runs of 32 probes, the paired estimate (8 - 6)/2 = 1 at N = 2 and
   the line tr J = 1. J = [[2, 7], [0, -1]]. Same seed and call order as alt/src/figS_density.py, so the runs are the same draws.
The dashed lines of the old plot (circle, tr J) are solid here: dashes mean the full system in this paper (grammar rule 10).
Axis titles, equations and the key are drawn by the page (figs/figS_geom_g.html) at the same millimetre coordinates.
Run from the repo root: py -3 -B manuscript/figures/web/plots/figS_geom_g.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402

SEED = 20261011
OI = S.OI
INK, LINE, RULE, GRID = "#111111", "#222222", "#8A8A8A", "#EEEEEE"       # design E: ink, line, rule, grey fill
TICK = 6.5                                                            # pt: tick labels (floor of the type ladder)
W, H = 178.0, 70.0
# plot boxes: left, top (down from the top), width, height (mm); read by figs/figS_geom_g.html
PA = dict(x=12.5, t=5.0, w=52.0, h=52.0, lim=0.32)
PB = dict(x=110.5, t=5.0, w=37.5, h=52.0)

# ---- numbers (computed and asserted) ----------------------------------------------------------------
Jh = np.diag([2.0, 1.0])
Wm = np.eye(2)
tau = 0.1
G = Jh.T @ Wm @ Jh + tau * np.eye(2)
dstep = np.array([0.1, 0.2])
mlen2 = dstep @ G @ dstep
assert np.allclose(np.diag(G), [4.1, 1.1]) and round(mlen2, 3) == 0.085 and round(np.sqrt(mlen2), 3) == 0.292
th = np.linspace(0, 2 * np.pi, 400)
circ = np.sqrt(dstep @ dstep) * np.c_[np.cos(th), np.sin(th)]
ell = np.sqrt(mlen2) * np.c_[np.cos(th) / np.sqrt(G[0, 0]), np.sin(th) / np.sqrt(G[1, 1])]
assert np.isclose(dstep @ G @ dstep, mlen2)                               # the step lies on the ellipse
assert np.isclose(np.hypot(*dstep), np.hypot(*circ[0]))                   # and on the circle

J = np.array([[2.0, 7.0], [0.0, -1.0]])
xi_a, xi_b = np.array([1.0, 1.0]), np.array([1.0, -1.0])
qa, qb = xi_a @ J @ xi_a, xi_b @ J @ xi_b
assert qa == 8.0 and qb == -6.0 and (qa + qb) / 2 == 1.0 == np.trace(J)
# same draws as alt/src/figS_density.py: eight bridge variables first, then the probes
rng = np.random.default_rng(SEED)
_ = rng.standard_normal(8)
N_PROBE, N_RUNS = 32, 5
probes = rng.choice([-1.0, 1.0], size=(N_RUNS, N_PROBE, 2))
quad = np.einsum("rni,ij,rnj->rn", probes, J, probes)
running = np.cumsum(quad, axis=1) / np.arange(1, N_PROBE + 1)[None, :]
assert set(np.unique(quad)) <= {8.0, -6.0}

fig, cv = new_plot_canvas(W, H)


def axes(p):
    ax = S.mm_axes(fig, p["x"], H - p["t"] - p["h"], p["w"], p["h"])
    ax.tick_params(labelsize=TICK, length=2.0, width=0.5, pad=1.5, colors=INK)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(LINE)
        ax.spines[s].set_linewidth(0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.patch.set_alpha(0)
    return ax


# =========================================================================== a: circle, ellipse and step in the plane of steps
ax = axes(PA)
L = PA["lim"]
for s in ("top", "right"):
    ax.spines[s].set_visible(True)
    ax.spines[s].set_color(LINE)
    ax.spines[s].set_linewidth(0.5)
ticks = [-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3]
labs = ["−0.3", "−0.2", "−0.1", "0", "0.1", "0.2", "0.3"]
ax.set_xlim(-L, L)
ax.set_ylim(-L, L)
ax.set_aspect("equal")
ax.set_xticks(ticks, labs)
ax.set_yticks(ticks, labs)
ax.grid(True, color=GRID, lw=0.4, zorder=0)
ax.set_axisbelow(True)
ax.axhline(0, color=RULE, lw=0.5, zorder=1)
ax.axvline(0, color=RULE, lw=0.5, zorder=1)
ax.plot(circ[:, 0], circ[:, 1], color=OI["blue"], lw=0.9, zorder=3)
ax.plot(ell[:, 0], ell[:, 1], color=OI["vermillion"], lw=1.3, zorder=4)
ax.annotate("", xy=dstep, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>,head_length=0.35,head_width=0.15", color="black", lw=0.9, shrinkA=0, shrinkB=0), zorder=6)

# =========================================================================== b: running means of the two-probe Hutchinson estimate
ax = axes(PB)
nn = np.arange(1, N_PROBE + 1)
for r in running:
    ax.plot(nn, r, color=RULE, lw=0.6, alpha=0.95, zorder=2)
ax.axhline(1.0, color="black", lw=0.7, zorder=4)
ax.plot([2], [(qa + qb) / 2], marker="*", color=OI["vermillion"], ms=7, mec="white", mew=0.4, zorder=6, ls="none")
ax.set_xlim(0, N_PROBE + 1)
ax.set_ylim(-6.5, 8.5)
ax.set_xticks([1, 16, 32])
ax.set_yticks([-5, 0, 5], ["−5", "0", "5"])

matplotlib.rcParams["savefig.dpi"] = 600     # no images here; kept so that a later raster layer cannot fall back to 100 dpi
print(save_plot_layer(fig, "figS_geom_g"))
print("final running means", np.round(running[:, -1], 3))
