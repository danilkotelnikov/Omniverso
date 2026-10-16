"""Plot layer of figS_prob_g (grammar plate, 2026-10-16): probability on the path.

One computed toy runs through the plate: the ODE dq/du = -q with the initial crowd p_0 = N(2, 0.25^2) (figS_math_3 a), and the bridge of
figS_density a (interpolant I(u) = 2u, gamma(u) = 1.6 u (1 - u), eight draws, seed 20261011). All panels share the state axis q and the
master time axis u.
  a  discrete mass (0.7, 0.2, 0.1) against the density p_0 of the toy: the shaded area between a = 1.5 and b = 2.5 is a probability (figS_math_1 c)
  b  density p_u(q) = p_0(q e^u) e^u as a heat map with the ODE paths q_0 = 1.5, 2, 2.5 on it (figS_math_3 a)
  c  the Gaussian kernel N(I(u), gamma(u)^2) of the bridge as a heat map on the same canvas, with the draws, the kernel at u = 0.5 and the score arrow (figS_density a)
Axis titles, equations, key and in-figure words are drawn by the page (figs/figS_prob_g.html) at the same millimetre coordinates.
Colours: design-E values (ink, line, rule, indigo family) and Okabe-Ito data colours only. Tick labels 6.5 pt, other plot text 7 pt (type ladder of 2026-10-16 evening).
Run from the repo root: py -3 -B manuscript/figures/web/plots/figS_prob_g.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np
from scipy.special import ndtr
import matplotlib.patheffects as pe
from matplotlib.colors import LinearSegmentedColormap, PowerNorm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402

SEED = 20261011
OI = S.OI
INK, LINE, RULE = "#111111", "#222222", "#8A8A8A"           # design E: ink, line, rule
IND_FILL, IND_EDGE = "#D8DAFA", "#3B33D4"                  # density colour map (data colour, fixed: one digit off the design-E indigo so palette remaps leave it alone)
TICK, TXT = 6.5, 7.0                                       # pt: tick labels (floor), plot labels
W, H = 178.0, 61.0
QL = (-0.4, 3.0)                                           # state axis shared by a (right tile), b and c
# plot boxes: left, top (down from the top), width, height (mm); read by figs/figS_prob_g.html
MT, MH = 12.5, 36.0
DA = dict(x=9.5, t=MT, w=17.0, h=MH)                       # a: discrete mass
CA = dict(x=33.0, t=MT, w=17.0, h=MH)                      # a: continuous density (q vertical)
BA = dict(x=63.5, t=MT, w=50.0, h=MH)                      # b: ODE density
CB = dict(x=128.0, t=MT, w=48.5, h=MH)                     # c: bridge kernel
GS = dict(x=128.0, t=4.0, w=48.5, h=6.2)                   # c: gamma strip

# ---- numbers (computed and asserted) ----------------------------------------------------------------
P = {"Ser": 0.7, "Gly": 0.2, "Ala": 0.1}
assert abs(sum(P.values()) - 1) < 1e-12
MU0, SD0 = 2.0, 0.25
p0 = lambda q: np.exp(-0.5 * ((q - MU0) / SD0) ** 2) / (SD0 * np.sqrt(2 * np.pi))          # noqa: E731
pu = lambda q, u: p0(q * np.exp(u)) * np.exp(u)                                           # noqa: E731  change of variables for dq/du = -q
A_, B_ = 1.5, 2.5                                  # interval of panel a = the ODE paths q_0 = 1.5 and 2.5 of panel b
qq = np.linspace(QL[0], QL[1], 4000)
assert abs(np.trapezoid(pu(qq, 1.0), qq) - 1) < 1e-6 and abs(pu(qq, 1.0).max() / p0(qq).max() - np.e) < 1e-3
mass_ab = float(ndtr((B_ - MU0) / SD0) - ndtr((A_ - MU0) / SD0))
assert abs(np.trapezoid(p0(qq[(qq >= A_) & (qq <= B_)]), qq[(qq >= A_) & (qq <= B_)]) - mass_ab) < 1e-3
VMAX = np.e * p0(MU0)                              # peak of p_1: the top of the colour scale in b and c
I = lambda u: 2.0 * u                              # noqa: E731
gam = lambda u: 1.6 * u * (1.0 - u)                # noqa: E731
assert gam(0.0) == 0.0 and gam(1.0) == 0.0 and abs(gam(0.5) - 0.4) < 1e-15 and abs(I(0.5) - 1.0) < 1e-15
E_ZETA = -0.5
Q_SCORE = I(0.5) + gam(0.5) * E_ZETA
assert abs(-(E_ZETA) / gam(0.5) - 1.25) < 1e-12 and abs(Q_SCORE - 0.8) < 1e-12
rng = np.random.default_rng(SEED)
zeta = rng.standard_normal(8)
ua = np.linspace(0.0, 1.0, 201)
paths = I(ua)[None, :] + gam(ua)[None, :] * zeta[:, None]
assert np.allclose(paths[:, 0], 0.0) and np.allclose(paths[:, -1], 2.0)

CM = LinearSegmentedColormap.from_list("ind", ["#FFFFFF", IND_FILL, IND_EDGE])
NORM = PowerNorm(gamma=0.5, vmin=0, vmax=VMAX)      # one colour scale in b and c (power 0.5 of the density); the page key says low to high
CASE = lambda lw: [pe.withStroke(linewidth=lw + 1.6, foreground="white")]                # noqa: E731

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


def heat(ax, fn, nx=1180, ny=960):
    """Density image over (u, q), mass per pixel divided by the pixel height, so that thin ribbons stay continuous."""
    u = np.linspace(0, 1, nx)
    edges = np.linspace(QL[0], QL[1], ny + 1)
    Z = fn(u, edges)
    ax.imshow(Z, extent=(0, 1, QL[0], QL[1]), origin="lower", aspect="auto", cmap=CM, norm=NORM, interpolation="nearest", zorder=0)


# =========================================================================== a, left tile: discrete mass
ax = axes(DA)
ax.bar(range(3), list(P.values()), color=OI["blue"], width=0.62)
for i, v in enumerate(P.values()):
    ax.text(i, v + 0.03, f"{v:.1f}", ha="center", va="bottom", fontsize=TXT, color=INK)
ax.set_xticks(range(3), list(P))
ax.set_yticks([])
ax.set_xlim(-0.6, 2.6)
ax.set_ylim(0, 0.9)

# =========================================================================== a, right tile: density of the toy, q vertical
ax = axes(CA)
dq = p0(qq)
ax.plot(dq, qq, color="black", lw=1.0, zorder=3)
m = (qq >= A_) & (qq <= B_)
ax.fill_betweenx(qq[m], 0, dq[m], color=OI["sky"], alpha=0.55, lw=0, zorder=2)
for v in (A_, B_):
    ax.plot([0, p0(v)], [v, v], color="black", lw=0.5, zorder=3)
ax.set_xlim(0, 1.9)
ax.set_ylim(*QL)
ax.set_xticks([])
ax.set_yticks([A_, B_], ["$a$", "$b$"])

# =========================================================================== b: ODE density as a heat map, with the paths on it
ax = axes(BA)


def f_ode(u, edges):
    # point density at the pixel centre (the ribbon is wider than a pixel everywhere)
    qc = 0.5 * (edges[:-1] + edges[1:])
    return pu(qc[:, None], u[None, :])


heat(ax, f_ode)
for q0 in (A_, B_):
    ax.plot(ua, q0 * np.exp(-ua), color=RULE, lw=0.8, path_effects=CASE(0.8), zorder=3)
ax.plot(ua, 2 * np.exp(-ua), color=OI["blue"], lw=1.0, path_effects=CASE(1.0), zorder=4)
ax.plot([0, 1], [2, 2 / np.e], "o", color=OI["blue"], ms=3.2, mec="white", mew=0.5, zorder=6, clip_on=False)
ax.set_xlim(0, 1)
ax.set_ylim(*QL)
ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
ax.set_yticks([0, 1, A_, 2, B_, 3], ["0", "1", "$a$", "2", "$b$", "3"])

# =========================================================================== c: bridge kernel as a heat map on the same canvas
ax = axes(CB)


def f_bridge(u, edges):
    g = np.maximum(gam(u), 1e-9)[None, :]
    mu = I(u)[None, :]
    return (ndtr((edges[1:, None] - mu) / g) - ndtr((edges[:-1, None] - mu) / g)) / np.diff(edges)[:, None]


heat(ax, f_bridge)
for p in paths:
    ax.plot(ua, p, color=RULE, lw=0.5, alpha=0.95, zorder=2)
ax.plot(ua, I(ua), color=OI["blue"], lw=1.0, path_effects=CASE(1.0), zorder=3)
qk = np.linspace(0.0, 2.0, 400)
dens = np.exp(-0.5 * ((qk - I(0.5)) / gam(0.5)) ** 2) / (gam(0.5) * np.sqrt(2 * np.pi))
ax.plot([0.5, 0.5], [0.0, 2.0], color=LINE, lw=0.5, ls=(0, (1, 1.6)), zorder=2)
ax.plot(0.5 + 0.17 * dens / dens.max(), qk, color=OI["vermillion"], lw=1.0, path_effects=CASE(1.0), zorder=4)
ax.annotate("", xy=(0.5, Q_SCORE + 0.42), xytext=(0.5, Q_SCORE),
            arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.2", color=OI["vermillion"], lw=1.0, shrinkA=0, shrinkB=0), zorder=6)
ax.plot([0.5], [Q_SCORE], "o", color="black", ms=3.0, mec="white", mew=0.4, zorder=7)
ax.set_xlim(0, 1)
ax.set_ylim(*QL)
ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
ax.set_yticks([0, 1, 2, 3])

ax = axes(GS)
ax.plot(ua, gam(ua), color=OI["blue"], lw=1.0)
ax.set_xlim(0, 1)
ax.set_ylim(0, 0.55)
ax.set_xticks([0, 0.5, 1], ["", "", ""])
ax.set_yticks([0, 0.4], ["0", "0.4"])

matplotlib.rcParams["savefig.dpi"] = 600         # the heat maps are embedded as images: rasterise them at 600 dpi (vector parts are not affected)
print(save_plot_layer(fig, "figS_prob_g"))
print("mass a..b", round(mass_ab, 4), "vmax", round(VMAX, 3), "draws end", np.round(zeta, 2))
