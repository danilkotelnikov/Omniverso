"""Plot layer of figS_prob_h (palette G, grammar H, 2026-10-16 night): probability in three pictures, with a visible crowd.

One computed toy runs through the plate (all numbers and laws are those of plots/figS_prob_g.py, assertions kept):
  a  chance as area. Left: the toy amino-acid chances 0.7, 0.2, 0.1 as bars. Right: the density p_0 = N(2, 0.25^2) of one coordinate q, with the
     40-dot crowd drawn inside it (each dot stands for 2.5 % of the chance) and the shaded area between a = 1.5 and b = 2.5 (0.9545; 38 of 40 dots).
  b  the same 40 dots slide along dq/du = -q: the crowd at u = 0, 0.5, 1 as small strips over the density p_u(q) = p_0(q e^u) e^u (heat map),
     with the paths of three dots (starting near 1.5, 2 and 2.5: the dots nearest to them); every strip is centred on its time line.
  c  the noise bridge N(I(u), gamma(u)^2), I(u) = 2u, gamma(u) = 1.6 u (1 - u): density heat map, eight balanced sample paths (zeta_k = Phi^-1((k - 0.5)/8),
     symmetric, so their mean is the straight mean path), the mean path, the bell at u = 0.5 over the full height of the plot.
Dots are the quantile points ((i + 0.5)/40 of p_0): a stratified sample, so that the crowd reproduces the density without sampling noise.
Plot style of the author's own paper (NanoDeNovo Figs 1 and 4): boxed axes, light grid, boxed legend.
Words, titles, equations and the key texts are drawn by the page (figs/figS_prob_h.html) at the geometry stored in this SVG (<script id="geom">).
Colours: palette G only (plots/pal.py): rose = a sample (binder residue coordinate); palelilac, its dark edge and the RAMP = density and chance; ink = mean path.
Type: tick labels 6.5 pt, plot text 7 pt.
Run from the repo root: py -3 -B manuscript/figures/web/plots/figS_prob_h.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
import matplotlib.patheffects as pe
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, PowerNorm
from matplotlib.patches import Rectangle
from scipy.special import ndtr, ndtri

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402
from pal import EDGE, FILL, INK, LINE, RAMP, mix  # noqa: E402

TICK, TXT = 6.5, 7.0                                   # pt: tick labels (floor), plot labels
W, H = 178.0, 89.4                                     # mm
ROSE, ROSE_D = FILL["rose"], EDGE["rose"]
LIL, LIL_D = FILL["palelilac"], EDGE["palelilac"]

# ---- geometry (mm; t = distance of the top edge from the top of the figure); the page reads it from the SVG ----------------------------------
QMIN, QMAX = -0.22, 3.0                                # state axis shared by a (right tile), b and c
PT, PH = 18.0, 54.0                                    # top and height of the three plot boxes
SQ = PH / (QMAX - QMIN)                                # mm per unit of q
A1 = dict(x=10.0, t=25.5, w=16.0, h=14.0)              # a: bars of the discrete chances
A2 = dict(x=33.2, t=PT, w=21.5, h=PH)                  # a: density and crowd (spine at x)
B = dict(x=63.0, t=PT, w=66.0, h=PH)                   # b: crowd and density along the path
C = dict(x=141.0, t=PT, w=34.5, h=PH)                  # c: noise bridge
BU = (-0.09, 1.12)                                     # u range of the axes of b (strips at 0 and 1 sit on the edge of the heat map)
CU = (-0.03, 1.03)
RENDER = dict(x=4.2, t=48.4, w=20.5)                   # the 1MEL VHH pointer (placed by the page)
KEY = dict(t1=58.4, t2=61.7, t3=65.0, t4=68.3, tc=PT + PH + 11.4)   # key rows (centre lines) of b (inside the plot) and the haze key of c (below it)

# ---- numbers (computed and asserted) --------------------------------------------------------------------------------------------------------
P = {"Serine": 0.7, "Glycine": 0.2, "Alanine": 0.1}
assert abs(sum(P.values()) - 1) < 1e-12
MU0, SD0 = 2.0, 0.25
p0 = lambda q: np.exp(-0.5 * ((q - MU0) / SD0) ** 2) / (SD0 * np.sqrt(2 * np.pi))          # noqa: E731
pu = lambda q, u: p0(q * np.exp(u)) * np.exp(u)                                           # noqa: E731  change of variables for dq/du = -q
A_, B_ = 1.5, 2.5                                      # interval of panel a (two standard deviations either side of the mean)
qq = np.linspace(QMIN, QMAX, 4000)
assert abs(np.trapezoid(pu(qq, 1.0), qq) - 1) < 1e-6 and abs(pu(qq, 1.0).max() / p0(qq).max() - np.e) < 1e-3
mass_ab = float(ndtr((B_ - MU0) / SD0) - ndtr((A_ - MU0) / SD0))
m_ab = (qq >= A_) & (qq <= B_)
assert abs(np.trapezoid(p0(qq[m_ab]), qq[m_ab]) - mass_ab) < 1e-3 and abs(mass_ab - 0.9545) < 1e-4
VMAX = np.e * p0(MU0)                                  # peak of p_1: the top of the colour scale in b and c
I = lambda u: 2.0 * u                                  # noqa: E731
gam = lambda u: 1.6 * u * (1.0 - u)                    # noqa: E731
assert gam(0.0) == 0.0 and gam(1.0) == 0.0 and abs(gam(0.5) - 0.4) < 1e-15 and abs(I(0.5) - 1.0) < 1e-15
E_ZETA = -0.5
Q_SCORE = I(0.5) + gam(0.5) * E_ZETA
assert abs(-(E_ZETA) / gam(0.5) - 1.25) < 1e-12 and abs(Q_SCORE - 0.8) < 1e-12      # score s_0.5(0.8) = 1.25 (not drawn here; tables/figS_prob.md)
zeta = ndtri((np.arange(1, 9) - 0.5) / 8)                # balanced draws: the eight quantile points of the standard normal (symmetric, mean 0 exactly)
assert abs(zeta.sum()) < 1e-12 and np.allclose(zeta, -zeta[::-1]) and abs(np.sqrt((zeta ** 2).mean()) - 0.9225) < 1e-3   # rms 0.92 of the unit width
ua = np.linspace(0.0, 1.0, 201)
paths = I(ua)[None, :] + gam(ua)[None, :] * zeta[:, None]
assert np.allclose(paths[:, 0], 0.0) and np.allclose(paths[:, -1], 2.0) and np.allclose(paths.mean(axis=0), I(ua))      # the mean of the draws is the straight mean path

# the crowd: N dots at the quantile points of p_0 (each dot = 1/N of the chance)
N = 40
q0 = MU0 + SD0 * ndtri((np.arange(N) + 0.5) / N)
inside = (q0 >= A_) & (q0 <= B_)
assert N == 40 and int(inside.sum()) == 38 and abs(inside.mean() - mass_ab) < 0.01     # 38 of 40 dots between a and b (0.95), area 0.9545
FOLLOW = [int(np.argmin(np.abs(q0 - v))) for v in (A_, MU0, B_)]                    # the three dots whose paths are drawn: nearest to a, 2, b
assert max(abs(q0[i] - v) for i, v in zip(FOLLOW, (A_, MU0, B_))) < 0.07
DOT, DOT_F = 0.75, 1.35                                 # dot diameters, mm (crowd, followed)
GAP = 0.08                                              # extra centre distance between two dots, mm

CM = LinearSegmentedColormap.from_list("ramp", RAMP)
NORM = PowerNorm(gamma=0.5, vmin=0, vmax=VMAX)         # one colour scale in b and c (power 0.5 of the density); the page key says darker = more crowded
CASE = lambda lw: [pe.withStroke(linewidth=lw + 1.6, foreground="white")]                # noqa: E731

fig, cv = new_plot_canvas(W, H)


GRID = mix(INK, "#FFFFFF", 0.86)                       # light grid, as in the author's plots (NanoDeNovo Figs 1 and 4): a function, it reads the values


def axes(p, grid="y"):
    """A boxed plot with a light grid at the major ticks (the author's plot style); grid: 'y', 'x', 'xy' or ''."""
    ax = S.mm_axes(fig, p["x"], H - p["t"] - p["h"], p["w"], p["h"])
    ax.tick_params(labelsize=TICK, length=2.0, width=0.5, pad=1.5, colors=INK)
    for sp in ("left", "bottom", "top", "right"):
        ax.spines[sp].set_visible(True)
        ax.spines[sp].set_color(LINE)
        ax.spines[sp].set_linewidth(0.5)
    ax.patch.set_alpha(0)
    ax.set_axisbelow(False)
    if grid:
        ax.grid(True, axis="both" if grid == "xy" else grid, color=GRID, lw=0.4, zorder=0.6)
    return ax


def swarm(y, d, first=(), hug=False, step=0.04):
    """Beeswarm offsets (mm) for dots at vertical positions y (mm) with centre distance d.
    first: indices pinned at offset 0; hug: dots pile on one side of the axis (offset at least d/2).
    Centred swarm: the smallest feasible |offset| wins; when both sides are free the side with fewer dots so far wins, so the strip is symmetric about its time line."""
    y = np.asarray(y, float)
    x = np.full(len(y), np.nan)
    order = list(first) + [int(i) for i in np.argsort(np.abs(y - np.median(y))) if int(i) not in first]
    done = []
    cnt = [0, 0]
    free = lambda c, i: all((c - x[j]) ** 2 + (y[i] - y[j]) ** 2 >= d * d - 1e-9 for j in done)   # noqa: E731
    for i in order:
        if i in first:
            x[i] = 0.0
        elif hug:
            x[i] = next(d / 2 + step * k for k in range(4000) if free(d / 2 + step * k, i))
        else:
            for k in range(3000):
                ok = [c for c in ((0.0,) if k == 0 else (step * k, -step * k)) if free(c, i)]
                if ok:
                    x[i] = ok[0] if len(ok) == 1 else (ok[0] if cnt[0] <= cnt[1] else ok[1])
                    if x[i] != 0:
                        cnt[0 if x[i] > 0 else 1] += 1
                    break
        done.append(i)
    return x


def heat(ax, fn, nx=1200, ny=1000):
    """Density image over (u, q): mass per pixel divided by the pixel height, so that thin ribbons stay continuous."""
    u = np.linspace(0, 1, nx)
    edges = np.linspace(QMIN, QMAX, ny + 1)
    ax.imshow(fn(u, edges), extent=(0, 1, QMIN, QMAX), origin="lower", aspect="auto", cmap=CM, norm=NORM, interpolation="nearest", zorder=0)


def qticks(ax):
    ax.set_yticks([0, 1, A_, 2, B_, 3], ["0", "1", "1.5", "2", "2.5", "3"])


def sct(ax, x, y, d, fc, ec, lw, z):
    ax.scatter(x, y, s=(d / 25.4 * 72) ** 2, facecolors=fc, edgecolors=ec, linewidths=lw, zorder=z, clip_on=False)


# =========================================================================== a, left: the discrete chances (horizontal bars)
ax = axes(A1, "x")
ys = np.arange(3)[::-1]
ax.barh(ys, list(P.values()), color=LIL, edgecolor=LIL_D, linewidth=0.5, height=0.72)
for yv, v in zip(ys, P.values()):
    ax.text(v + 0.03, yv, f"{v:.1f}", ha="left", va="center", fontsize=TXT, color=INK)
ax.set_yticks(ys, list(P))
ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
ax.set_xlim(0, 1.0)
ax.set_ylim(-0.55, 2.55)
ax.tick_params(axis="y", length=0, pad=2.0, labelsize=TICK)

# =========================================================================== a, right: the density of one coordinate, the crowd inside it
ax = axes(A2, "y")
ymm = (q0 - QMIN) * SQ                                  # dot heights in mm from the bottom of the plot box
xs = swarm(ymm, DOT + GAP, hug=True)
env = float(xs.max() + (DOT + GAP) / 2)                # the stack reaches this far from the axis (mm)
kd = env / p0(MU0)                                      # mm per unit of density: the curve is the outline of the crowd
dens = kd * p0(qq)
ax.set_xlim(0, A2["w"])
ax.set_ylim(QMIN, QMAX)
ax.fill_betweenx(qq[m_ab], 0, dens[m_ab], color=LIL, lw=0, zorder=1)
for v in (A_, B_):
    ax.plot([0, A2["w"]], [v, v], color=INK, lw=0.4, ls=(0, (1, 1.6)), zorder=2)
ax.plot(dens, qq, color=LIL_D, lw=1.0, zorder=3)
sct(ax, xs, q0, DOT, ROSE, "white", 0.3, 4)
ax.set_xticks([])
qticks(ax)

# =========================================================================== b: the crowd slides along dq/du = -q, the density follows
ax = axB = axes(B, "y")
mm_u = B["w"] / (BU[1] - BU[0])                         # mm per unit of u


def f_ode(u, edges):
    qc = 0.5 * (edges[:-1] + edges[1:])
    return pu(qc[:, None], u[None, :])


heat(ax, f_ode)
ax.set_xlim(*BU)
ax.set_ylim(QMIN, QMAX)
for u in (0.0, 0.5, 1.0):
    ax.plot([u, u], [QMIN, QMAX], color=INK, lw=0.3, ls=(0, (1, 2.2)), alpha=0.55, zorder=1)
for i in FOLLOW:
    ax.plot(ua, q0[i] * np.exp(-ua), color=ROSE_D, lw=0.85, path_effects=CASE(0.85), zorder=3)
for u in (0.0, 0.5, 1.0):
    qu = q0 * np.exp(-u)
    xo = swarm(qu * SQ, DOT + GAP, first=FOLLOW) / mm_u
    others = np.array([k for k in range(N) if k not in FOLLOW])
    sct(ax, u + xo[others], qu[others], DOT, ROSE, "white", 0.3, 4)
    sct(ax, [u] * 3, qu[FOLLOW], DOT_F, ROSE_D, INK, 0.5, 5)
ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
qticks(ax)

# =========================================================================== c: the noise bridge
ax = axes(C, "xy")
mm_uc = C["w"] / (CU[1] - CU[0])


def f_bridge(u, edges):
    g = np.maximum(gam(u), 1e-9)[None, :]
    mu = I(u)[None, :]
    return (ndtr((edges[1:, None] - mu) / g) - ndtr((edges[:-1, None] - mu) / g)) / np.diff(edges)[:, None]


heat(ax, f_bridge)
ax.set_xlim(*CU)
ax.set_ylim(QMIN, QMAX)
for p in paths:
    ax.plot(ua, p, color=ROSE, lw=0.55, alpha=1.0, zorder=2)
ax.plot(ua, I(ua), color=INK, lw=1.1, path_effects=CASE(1.1), zorder=3)
qk = np.linspace(QMIN, 2.6, 800)                        # the bell runs from the bottom of the plot to q = 2.6, where it is zero (4 widths above its centre): the tails reach the baseline u = 0.5 at both ends
bell = np.exp(-0.5 * ((qk - I(0.5)) / gam(0.5)) ** 2)
BELL_W = 0.2                                            # u-width of the bell at its peak
ax.plot([0.5, 0.5], [qk[0], qk[-1]], color=INK, lw=0.4, ls=(0, (1, 1.6)), zorder=2)
ax.plot(0.5 + BELL_W * bell, qk, color=LIL_D, lw=1.0, path_effects=CASE(1.0), zorder=4)
ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
ax.set_yticks([0, 1, 2, 3])

# =========================================================================== static key of b, inside the plot (white state space below the lowest path)
from matplotlib.lines import Line2D  # noqa: E402
T = cv.transData                                       # millimetre transform of the canvas, used for artists that live in the axes of b (so they sit above its image)
Y = lambda t: H - t                                    # noqa: E731
KX = B["x"] + 2.4                                      # key column
NSTEP, BW = 40, 8.0
BOXW = 39.0
axB.add_patch(Rectangle((KX - 1.6, Y(KEY["t4"] + 2.6)), BOXW, KEY["t4"] - KEY["t1"] + 5.2, fc="white", ec=INK, lw=0.4, transform=T, clip_on=False, zorder=9))   # boxed legend, as in the author's plots


def ramp(host, x0, t, z):
    """The colour bar of the heat maps (40 vector steps, as a gradient would be rasterised by the PDF printer)."""
    for i in range(NSTEP):
        host.add_patch(Rectangle((x0 + i * BW / NSTEP, Y(t + 1.2)), BW / NSTEP + 0.03, 2.4, fc=CM((i + 0.5) / NSTEP), ec="none", lw=0, transform=T, clip_on=False, zorder=z))
    host.add_patch(Rectangle((x0, Y(t + 1.2)), BW, 2.4, fc="none", ec=INK, lw=0.35, transform=T, clip_on=False, zorder=z + 1))


ramp(axB, KX, KEY["t1"], 10)
axB.scatter([KX + 1.5], [Y(KEY["t2"])], s=(DOT / 25.4 * 72) ** 2, facecolors=ROSE, edgecolors="white", linewidths=0.3, zorder=11, transform=T, clip_on=False)
axB.add_line(Line2D([KX, KX + 7.0], [Y(KEY["t3"])] * 2, color=ROSE_D, lw=0.85, solid_capstyle="butt", transform=T, clip_on=False, zorder=10))
axB.scatter([KX + 3.5], [Y(KEY["t3"])], s=(DOT_F / 25.4 * 72) ** 2, facecolors=ROSE_D, edgecolors=INK, linewidths=0.5, zorder=11, transform=T, clip_on=False)
KC = C["x"] - 4.2                                      # haze key of c, below the plot: the same colour bar as in b
ramp(cv, KC, KEY["tc"], 3)
axB.set_xlim(*BU)
axB.set_ylim(QMIN, QMAX)

top_i = int(np.argmax(paths[:, 60]))                          # the highest sample path at u = 0.3 (index 60 of 201): target of the leader of the label "sample path"
geom = dict(W=W, H=H, QMIN=QMIN, QMAX=QMAX, PT=PT, PH=PH, A1=A1, A2=A2, B=B, C=C, BU=BU, CU=CU, RENDER=RENDER, KEY=KEY, KX=KX, KC=KC, BW=BW,
            BELL_W=BELL_W, mass_ab=round(mass_ab, 4), n_inside=int(inside.sum()), N=N, follow_q0=[round(float(q0[i]), 3) for i in FOLLOW],
            env_a=round(env, 2), c_sample=[0.3, round(float(paths[top_i, 60]), 3)])
matplotlib.rcParams["savefig.dpi"] = 600                # the heat maps are embedded as images: rasterise them at 600 dpi (vector parts are not affected)
out = save_plot_layer(fig, "figS_prob_h")
txt = out.read_text(encoding="utf-8")
k = txt.rfind("</svg>")
out.write_text(txt[:k] + '<script type="application/json" id="geom">' + json.dumps(geom) + "</script>\n" + txt[k:], encoding="utf-8")
print(out)
print("mass a..b", round(mass_ab, 4), "inside", int(inside.sum()), "of", N, "vmax", round(VMAX, 3), "followed q0", geom["follow_q0"], "env", geom["env_a"], "mm")
