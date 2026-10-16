"""Plot layer of figS_math_3, design E (web kit). Panels a, b and c: the worked-example plots.

Same data and data colours as ../../alt/src/figS_math_3.py (Okabe-Ito; the density profiles of panel a use the design E
indigo tint). All numbers are recomputed and asserted. Axis titles, annotations, equations and panel letters are drawn by
the page (figs/figS_math_3.html) at the same millimetre coordinates.
Run from the repo root: py -3 -B manuscript/figures/web/plots/figS_math_3.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402

OI = S.OI
GRAYPT = "#8A949F"
IND, INDF = "#3C34D6", "#D9DBFB"
W, H = 178.0, 113.0
# plot boxes: left, top (down from the top), width, height (mm); data limits
PA = dict(x=15.0, t=3.0, w=70.0, h=29.0, xl=(-0.32, 1.55), yl=(-0.95, 3.85))
PB1 = dict(x=104.0, t=18.0, w=23.5, h=19.0, xl=(-1.6, 3.6), yl=(-1.0, 3.2))
PB2 = dict(x=148.0, t=18.0, w=27.0, h=19.0, xl=(0.0, 1.0), yl=(-1.3, 2.2))
PC1 = dict(x=13.0, t=69.5, w=25.0, h=22.0, xl=(-0.6, 1.6), yl=(0.0, 100.0))
PC2 = dict(x=50.0, t=69.5, w=35.0, h=22.0, xl=(-0.6, 3.25), yl=(0.0, 1.0 / 0.55))
ARR = dict(arrowstyle="-|>,head_length=0.45,head_width=0.2", lw=0.8, shrinkA=0, shrinkB=0)

# --------------------------------------------------------------------------- numbers (same as the originals)
sol = solve_ivp(lambda u, q: -q, (0, 1), [2.0], rtol=1e-10, atol=1e-12)
assert abs(sol.y[0, -1] - 2 / np.e) < 1e-8 and abs(2 / np.e - 0.7357588823428847) < 1e-15
q0v, q1v = np.array([-1.0, 2.0]), np.array([3.0, 0.0])
qu25 = (1 - 0.25) * q0v + 0.25 * q1v
assert np.allclose(qu25, [0.0, 1.5]) and np.allclose(q1v - q0v, [4.0, -2.0])
alpha = lambda u: u          # noqa: E731
sigma = lambda u: 1 - u      # noqa: E731
Q1G, ZETA = 2.0, -1.0
qg = lambda u: alpha(u) * Q1G + sigma(u) * ZETA   # noqa: E731
assert abs(qg(0.5) - 0.5) < 1e-12 and abs((qg(0.5 + 1e-6) - qg(0.5 - 1e-6)) / 2e-6 - 3.0) < 1e-6
LX, LZ = 30 / 60, 80 / 160
assert LX == 0.5 and LZ == 0.5 and LX + LZ == 1.0

fig, cv = new_plot_canvas(W, H)


def axes(p):
    ax = S.mm_axes(fig, p["x"], H - p["t"] - p["h"], p["w"], p["h"])
    ax.tick_params(labelsize=6.0, length=2.0, width=0.5, pad=1.5)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(S.LINE)
        ax.spines[s].set_linewidth(0.5)
    ax.patch.set_alpha(0)
    ax.set_xlim(*p["xl"])
    ax.set_ylim(*p["yl"])
    return ax


# =========================================================================== a: ODE state and density transport
axa = axes(PA)
ua = np.linspace(0, 1, 200)
for q0 in (1.5, 2.5):
    axa.plot(ua, q0 * np.exp(-ua), color=GRAYPT, lw=0.75)
axa.plot(ua, 2 * np.exp(-ua), color=OI["blue"], lw=1.0)
axa.plot([0, 1], [2, 2 / np.e], "o", color=OI["blue"], ms=3.2, zorder=5)
qg_ = np.linspace(0.0, 3.2, 600)
p0 = lambda q: np.exp(-0.5 * ((q - 2.0) / 0.25) ** 2) / (0.25 * np.sqrt(2 * np.pi))   # noqa: E731
p1 = p0(qg_ * np.e) * np.e
assert abs(np.trapezoid(p0(qg_), qg_) - 1) < 1e-6 and abs(np.trapezoid(p1, qg_) - 1) < 1e-6
assert abs(p1.max() / p0(qg_).max() - np.e) < 1e-3
scale = 0.13 / p0(qg_).max()
for xb, prof, sgn in ((0.0, scale * p0(qg_), -1), (1.0, scale * p1, 1)):
    keep = prof > 0.004
    qq, pp = qg_[keep], prof[keep]
    axa.fill_betweenx(qq, xb, xb + sgn * pp, color=INDF, lw=0, zorder=3)
    axa.plot(xb + sgn * pp, qq, color=IND, lw=0.6, zorder=3)
    axa.plot([xb, xb], [qq.min(), qq.max()], color=IND, lw=0.6, zorder=3)
axa.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
axa.set_yticks([0, 1, 2, 3])

# =========================================================================== b: conditional training paths
axb1 = axes(PB1)
axb1.set_aspect("equal", adjustable="box")
axb1.plot([q0v[0], q1v[0]], [q0v[1], q1v[1]], color=OI["blue"], lw=1.0, zorder=2)
axb1.plot(*zip(q0v, q1v), "o", color=OI["blue"], ms=3.2, zorder=4)
axb1.plot([qu25[0]], [qu25[1]], "o", color="black", ms=3.2, zorder=5)
v = q1v - q0v
axb1.annotate("", xy=qu25 + 0.25 * v, xytext=qu25, arrowprops=dict(color=OI["vermillion"], **ARR), zorder=6)
axb1.set_xticks([-1, 0, 1, 2, 3])
axb1.set_yticks([0, 1, 2])
axb2 = axes(PB2)
axb2.plot(ua, qg(ua), color=OI["blue"], lw=1.0)
axb2.plot([0.5], [qg(0.5)], "o", color="black", ms=3.2, zorder=5)
axb2.annotate("", xy=(0.5 + 0.2, qg(0.5) + 0.6), xytext=(0.5, qg(0.5)), arrowprops=dict(color=OI["vermillion"], **ARR), zorder=6)
axb2.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
axb2.set_yticks([-1, 0, 1, 2])

# =========================================================================== c: block-normalised residual loss
axc1 = axes(PC1)
axc1.bar([0, 1], [30, 80], width=0.62, color=[OI["blue"], OI["vermillion"]])
axc1.set_yticks([0, 40, 80])
axc1.set_xticks([0, 1], ["", ""])
axc1.text(0, 34, "30", ha="center", va="bottom", fontsize=6.2)
axc1.text(1, 84, "80", ha="center", va="bottom", fontsize=6.2)
axc2 = axes(PC2)
axc2.bar([0, 1.25], [LX, LZ], width=0.62, color=[OI["blue"], OI["vermillion"]])
axc2.bar([2.6], [LX], width=0.62, color=OI["blue"])
axc2.bar([2.6], [LZ], width=0.62, bottom=[LX], color=OI["vermillion"])
axc2.set_yticks([0, 0.5, 1], ["0", "0.5", "1"])
axc2.set_xticks([0, 1.25, 2.6], ["", "", ""])
print(save_plot_layer(fig, "figS_math_3"))
