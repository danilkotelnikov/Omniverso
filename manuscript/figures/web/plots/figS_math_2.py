"""Plot layer of figS_math_2, design E (web kit). Panel a: f(q) = q^2 with its tangent; panel c: step ellipse and circle.

Same data and data colours as ../../alt/src/figS_math_2.py (Okabe-Ito, values recomputed and asserted). Axis titles, the
key, the equations and the panel letters are drawn by the page (figs/figS_math_2.html) at the same millimetre
coordinates. Run from the repo root: py -3 -B manuscript/figures/web/plots/figS_math_2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402

OI = S.OI
W, H = 178.0, 114.0
PA = dict(x=9.0, t=4.0, w=27.0, h=17.0)         # panel a plot box: left, top (down from the top), width, height (mm)
PC = dict(x=11.0, t=73.0, w=34.0, h=34.0)       # panel c plot box (square, limits -0.32 to 0.32)

fig, cv = new_plot_canvas(W, H)


def axes(p):
    ax = S.mm_axes(fig, p["x"], H - p["t"] - p["h"], p["w"], p["h"])
    ax.tick_params(labelsize=6.0, length=2.0, width=0.5, pad=1.5)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(S.LINE)
        ax.spines[s].set_linewidth(0.5)
    ax.patch.set_alpha(0)
    return ax


# ---- a: derivative of f(q) = q^2 at q = 3
f = lambda x: x ** 2        # noqa: E731
q0, dq = 3.0, 0.01
slope = (f(q0 + 1e-6) - f(q0 - 1e-6)) / 2e-6
assert round(slope, 3) == 6.0 and round(slope * dq, 4) == 0.06
ax = axes(PA)
xs = np.linspace(0, 4, 100)
ax.plot(xs, f(xs), color=OI["blue"], lw=1.0)
xt = np.array([2.0, 4.0])
ax.plot(xt, f(q0) + slope * (xt - q0), color=OI["vermillion"], ls="--", lw=1.0)
ax.plot([q0], [f(q0)], "o", color=OI["black"], ms=3)
ax.set_xticks([q0], ["3"])
ax.set_yticks([])
ax.set_xlim(0, 4)
ax.set_ylim(0, 16.5)

# ---- c: pullback metric G = J^T W J + tau I, circle of equal Euclidean steps, ellipse of equal metric length
J = np.diag([2.0, 1.0])
W_ = np.eye(2)
tau = 0.1
G = J.T @ W_ @ J + tau * np.eye(2)
dstep = np.array([0.1, 0.2])
mlen2 = dstep @ G @ dstep
assert np.allclose(np.diag(G), [4.1, 1.1]) and round(mlen2, 3) == 0.085 and round(np.sqrt(mlen2), 3) == 0.292
th = np.linspace(0, 2 * np.pi, 200)
circ = np.sqrt(dstep @ dstep) * np.c_[np.cos(th), np.sin(th)]
ell = np.sqrt(mlen2) * np.c_[np.cos(th) / np.sqrt(G[0, 0]), np.sin(th) / np.sqrt(G[1, 1])]
ax = S.mm_axes(fig, PC["x"], H - PC["t"] - PC["h"], PC["w"], PC["h"])
ax.patch.set_alpha(0)
for s in ("left", "bottom", "top", "right"):
    ax.spines[s].set_visible(False)
ax.axhline(0, color=S.GRID, lw=0.5, zorder=0)
ax.axvline(0, color=S.GRID, lw=0.5, zorder=0)
ax.plot(circ[:, 0], circ[:, 1], color=OI["blue"], ls="--", lw=1.0)
ax.plot(ell[:, 0], ell[:, 1], color=OI["vermillion"], lw=1.0)
ax.annotate("", xy=dstep, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>,head_length=0.35,head_width=0.15", color=OI["black"],
                                                          lw=0.8, shrinkA=0, shrinkB=0))
ax.set_xlim(-0.32, 0.32)
ax.set_ylim(-0.32, 0.32)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
print(save_plot_layer(fig, "figS_math_2"))
