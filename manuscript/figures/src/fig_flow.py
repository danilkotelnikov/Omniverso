"""Figure 4 (fig_flow): conditional flow matching with two block clocks, and the autoencoder split.

Every plotted curve is computed here from the equations of Engine/00 Mathematical Foundations
sections 2 to 5 and Engine/01 section 3. The only random numbers are the uniform training times of
panel d (an illustrative random draw, seed SEED). Run from this folder: py -3 fig_flow.py
"""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from omni_style import *  # noqa: F401,F403
import matplotlib._mathtext as _mt  # noqa: E402
_mt.SHRINK_FACTOR = 0.875    # mathtext scripts at 6.125 pt for 7 pt text (default factor 0.7 gives 4.9 pt; Word copy scales by 0.9, scripts about 5.5 pt)
import omni_style as S

SEED = 20261011
REPO = Path(__file__).resolve().parents[3]

# --------------------------------------------------------------------------- numbers (computed)
# a: dq/du = -q, q0 = 2
sol = solve_ivp(lambda u, q: -q, (0, 1), [2.0], rtol=1e-10, atol=1e-12)
assert abs(sol.y[0, -1] - 2 / np.e) < 1e-8 and abs(2 / np.e - 0.7357588823428847) < 1e-15
# b: paired linear path and Gaussian conditional path (Math Foundations 3.3, Overview 4.5)
q0v, q1v = np.array([-1.0, 2.0]), np.array([3.0, 0.0])
qu25 = (1 - 0.25) * q0v + 0.25 * q1v
assert np.allclose(qu25, [0.0, 1.5]) and np.allclose(q1v - q0v, [4.0, -2.0])
alpha = lambda u: u          # noqa: E731
sigma = lambda u: 1 - u      # noqa: E731
Q1G, ZETA = 2.0, -1.0
qg = lambda u: alpha(u) * Q1G + sigma(u) * ZETA   # noqa: E731
assert abs(qg(0.5) - 0.5) < 1e-12 and abs((qg(0.5 + 1e-6) - qg(0.5 - 1e-6)) / 2e-6 - 3.0) < 1e-6
# c: block-normalised loss (Overview 4.7)
LX, LZ = 30 / 60, 80 / 160
assert LX == 0.5 and LZ == 0.5 and LX + LZ == 1.0
# d: schedules (Engine/01 section 3, three registered curves)
tx_cand = lambda u: 2 * u - u ** 2                                   # noqa: E731
tz_cand = lambda u: u ** 2                                           # noqa: E731
tx_ref = lambda u: (1 - 10.0 ** (-2 * u)) / (1 - 10.0 ** (-2))       # noqa: E731
uu = np.linspace(0, 1, 401)
for f in (tx_cand, tz_cand, tx_ref):
    assert abs(f(0.0)) < 1e-15 and abs(f(1.0) - 1) < 1e-15 and np.all(np.diff(f(uu)) >= 0)
assert np.all(tx_cand(uu) >= tz_cand(uu) - 1e-15) and np.all(tx_ref(uu) >= tz_cand(uu) - 1e-15)
assert abs(tx_cand(0.25) - 0.4375) < 1e-15 and abs(tz_cand(0.25) - 0.0625) < 1e-15
assert abs((2 - 2 * 0.25) - 1.5) < 1e-15 and abs(2 * 0.25 - 0.5) < 1e-15   # dot t_x, dot t_z at u = 0.25
rng = np.random.default_rng(SEED)
N_SIM = 400
tt = rng.uniform(0.0, 1.0, size=(N_SIM, 2))     # (t_x, t_z) drawn independently and uniformly

# --------------------------------------------------------------------------- canvas
H = 164.5
fig, cv = new_canvas(W_FULL, H)
GRAYPT = "#8A949F"
XL, XR = 2.0, 92.0          # left and right column origins (mm); each column is 84 mm wide
XE = 176.0                  # right edge of the content
MATH = 7.0                  # equation size = body size; scripts 6.125 pt through SHRINK_FACTOR 0.875
T = lambda t: H - t         # noqa: E731  top-down millimetres -> canvas millimetres


def head(x, t, letter, title):
    panel_label(cv, letter, x, T(t))
    panel_title(cv, x + 5.5, T(t + 0.4), title)


def style_ax(ax):
    ax.tick_params(labelsize=FS_TICK, length=2.0, width=0.5, pad=1.5)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(LINE)
        ax.spines[s].set_linewidth(0.5)
    ax.patch.set_alpha(0)


def axes_t(x, t_top, w, h):
    """mm_axes with the top edge given top-down."""
    ax = mm_axes(fig, x, T(t_top + h), w, h)
    style_ax(ax)
    return ax


def xl(ax, s):
    ax.set_xlabel(s, fontsize=FS, labelpad=2.5)


def yl(ax, s):
    ax.set_ylabel(s, fontsize=FS, labelpad=1.5)


ARR = dict(arrowstyle="-|>,head_length=0.45,head_width=0.2", lw=0.9, shrinkA=0, shrinkB=0)

# =========================================================================== a
RA = 1.5
head(XL, RA, "a", "ODE state and density transport")
axa = axes_t(15.0, RA + 8.0, 70.0, 29.0)
ua = np.linspace(0, 1, 200)
for q0 in (1.5, 2.5):
    axa.plot(ua, q0 * np.exp(-ua), color=GRAYPT, lw=0.75)
axa.plot(ua, 2 * np.exp(-ua), color=OI["blue"], lw=1.3)
axa.plot([0, 1], [2, 2 / np.e], "o", color=OI["blue"], ms=3.2, zorder=5)
# density profiles: p0 = N(2, 0.25^2); p_u(q) = p0(q e^u) e^u from the change of variables
qg_ = np.linspace(0.0, 3.2, 600)
p0 = lambda q: np.exp(-0.5 * ((q - 2.0) / 0.25) ** 2) / (0.25 * np.sqrt(2 * np.pi))   # noqa: E731
p1 = p0(qg_ * np.e) * np.e
assert abs(np.trapezoid(p0(qg_), qg_) - 1) < 1e-6 and abs(np.trapezoid(p1, qg_) - 1) < 1e-6
assert abs(p1.max() / p0(qg_).max() - np.e) < 1e-3
scale = 0.13 / p0(qg_).max()
for xb, prof, sgn in ((0.0, scale * p0(qg_), -1), (1.0, scale * p1, 1)):
    keep = prof > 0.004
    qq, pp = qg_[keep], prof[keep]
    axa.fill_betweenx(qq, xb, xb + sgn * pp, color=ROLES["input"][0], lw=0, zorder=3)
    axa.plot(xb + sgn * pp, qq, color=ROLES["input"][1], lw=0.75, zorder=3)
    axa.plot([xb, xb], [qq.min(), qq.max()], color=ROLES["input"][1], lw=0.75, zorder=3)
axa.set_xlim(-0.32, 1.55)
axa.set_ylim(-0.95, 3.85)
axa.set_xticks([0, 0.5, 1])
axa.set_xticklabels(["0", "0.5", "1"])
axa.set_yticks([0, 1, 2, 3])
xl(axa, "master time $u$")
yl(axa, "state $q$")
axa.text(-0.27, 3.45, "initial crowd $p_0$", fontsize=FS, ha="left", va="center")
axa.text(1.53, 3.45, "$p_1$ contracted by $e^{-1}$", fontsize=FS, ha="right", va="center")
axa.text(-0.17, 2.0, "$q_0$", fontsize=MATH, ha="right", va="center")
axa.text(1.40, 0.73, "$q_1$", fontsize=MATH, ha="left", va="center")
axa.text(0.5, -0.5, "$\\mathrm{d}q/\\mathrm{d}u=-q$,  $q_0=2$,  $q_1=2/e\\approx0.736$", fontsize=MATH,
         ha="center", va="center")

# =========================================================================== b
head(XR, RA, "b", "Conditional training paths")
yb = RA + 8.2
text(cv, XR + 1.0, T(yb), "paired linear path", bold=True)
text(cv, XR + 1.0, T(yb + 4.0), "$q_u=(1-u)q_0+uq_1$", fs=MATH)
text(cv, XR + 1.0, T(yb + 8.0), "$q_0=(-1,2),\\ q_1=(3,0)$", fs=MATH)
text(cv, XR + 44.0, T(yb), "Gaussian conditional path", bold=True)
text(cv, XR + 44.0, T(yb + 4.0), "$q_u=\\alpha(u)q_1+\\sigma(u)\\zeta$", fs=MATH)
text(cv, XR + 44.0, T(yb + 8.0), "$\\alpha=u,\\ \\sigma=1-u$", fs=MATH)
# b1: 2-D plane with equal scales
axb1 = axes_t(XR + 12.0, RA + 18.0, 23.5, 19.0)
axb1.set_xlim(-1.6, 3.6)
axb1.set_ylim(-1.0, 3.2)
axb1.set_aspect("equal", adjustable="box")
axb1.plot([q0v[0], q1v[0]], [q0v[1], q1v[1]], color=OI["blue"], lw=1.0, zorder=2)
axb1.plot(*zip(q0v, q1v), "o", color=OI["blue"], ms=3.2, zorder=4)
axb1.plot([qu25[0]], [qu25[1]], "o", color="black", ms=3.2, zorder=5)
v = q1v - q0v
tip = qu25 + 0.25 * v                      # arrow drawn as v times 0.25
axb1.annotate("", xy=tip, xytext=qu25, arrowprops=dict(color=OI["vermillion"], **ARR), zorder=6)
axb1.text(-1.0, 2.55, "$q_0$", fontsize=MATH, ha="center", va="center")
axb1.text(3.0, -0.55, "$q_1$", fontsize=MATH, ha="center", va="center")
axb1.text(-0.35, 0.95, "$q_u$", fontsize=MATH, ha="center", va="center")
axb1.text(3.55, 2.2, "$v_{\\mathrm{target}}$\n$=(4,-2)$", fontsize=MATH, ha="right", va="center",
          linespacing=1.1)
axb1.set_xticks([-1, 0, 1, 2, 3])
axb1.set_yticks([0, 1, 2])
xl(axb1, "coordinate 1")
yl(axb1, "coordinate 2")
# b2: 1-D Gaussian path against u
axb2 = axes_t(XR + 56.0, RA + 18.0, 27.0, 19.0)
axb2.plot(ua, qg(ua), color=OI["blue"], lw=1.0)
axb2.plot([0.5], [qg(0.5)], "o", color="black", ms=3.2, zorder=5)
axb2.annotate("", xy=(0.5 + 0.2, qg(0.5) + 0.6), xytext=(0.5, qg(0.5)),
              arrowprops=dict(color=OI["vermillion"], **ARR), zorder=6)
axb2.set_xlim(0, 1)
axb2.set_ylim(-1.3, 2.2)
axb2.set_xticks([0, 0.5, 1])
axb2.set_xticklabels(["0", "0.5", "1"])
axb2.set_yticks([-1, 0, 1, 2])
xl(axb2, "master time $u$")
yl(axb2, "$q_u$")
axb2.text(0.07, 1.85, "$q_1=2,\\ \\zeta=-1$", fontsize=MATH, ha="left", va="center")
axb2.text(0.99, -0.95, "$\\mathrm{d}q_u/\\mathrm{d}u=3$", fontsize=MATH, ha="right", va="center")

# =========================================================================== c
RC = 48.5
head(XL, RC, "c", "Block-normalised residual loss")
text(cv, XL + 2.0, T(RC + 7.0), "$L_{\\mathrm{block}}=\\lambda_x\\Vert r_x\\Vert^2/d_x+\\lambda_z\\Vert r_z\\Vert^2/(8n_e)$", fs=MATH)
text(cv, XL + 2.0, T(RC + 11.4), "Each term is a mean squared error over its own block.")
cx_, cz_ = OI["blue"], OI["vermillion"]
axc1 = axes_t(13.0, RC + 21.0, 25.0, 16.0)
axc1.bar([0, 1], [30, 80], width=0.62, color=[cx_, cz_])
axc1.set_xlim(-0.6, 1.6)
axc1.set_ylim(0, 100)
axc1.set_yticks([0, 40, 80])
axc1.set_xticks([0, 1])
axc1.set_xticklabels(["$r_x$", "$r_z$"], fontsize=FS)
axc1.text(0, 34, "30", ha="center", va="bottom", fontsize=FS)
axc1.text(1, 84, "80", ha="center", va="bottom", fontsize=FS)
axc1.set_ylabel("$\\Vert r\\Vert^2$", fontsize=FS, labelpad=1.5)
axc1.set_title("sum of squares", fontsize=FS, pad=2.0, loc="left")
axc2 = axes_t(50.0, RC + 21.0, 35.0, 16.0)
axc2.bar([0, 1.25], [LX, LZ], width=0.62, color=[cx_, cz_])
axc2.bar([2.6], [LX], width=0.62, color=cx_)
axc2.bar([2.6], [LZ], width=0.62, bottom=[LX], color=cz_)
axc2.set_xlim(-0.6, 3.25)
axc2.set_ylim(0, 1.0 / 0.55)
axc2.set_yticks([0, 0.5, 1])
axc2.set_yticklabels(["0", "0.5", "1"])
axc2.set_xticks([0, 1.25, 2.6])
axc2.set_xticklabels(["$r_x$", "$r_z$", "total"], fontsize=FS)
axc2.text(0, 0.54, "30/60\n$=0.5$", ha="center", va="bottom", fontsize=FS, linespacing=1.1)
axc2.text(1.25, 0.54, "80/160\n$=0.5$", ha="center", va="bottom", fontsize=FS, linespacing=1.1)
axc2.text(2.6, 1.04, "$0.5+0.5$\n$=1$", ha="center", va="bottom", fontsize=FS, linespacing=1.1)
axc2.set_title("divided by block size", fontsize=FS, pad=2.0, loc="left")
text(cv, XL + 2.0, T(RC + 44.5), "$r_x$ coordinate block, $d_x=60$.  $r_z$ latent block, $8n_e=160$.")

# =========================================================================== d
head(XR, RC, "d", "Training times and sampling curve")
axd = axes_t(XR + 11.0, RC + 8.0, 29.0, 29.0)
axd.scatter(tt[:, 0], tt[:, 1], s=2.0, color=GRAYPT, alpha=0.6, lw=0, zorder=1)
axd.plot(tx_cand(uu), tz_cand(uu), color=OI["blue"], lw=1.3, zorder=4)
axd.plot(tx_ref(uu), tz_cand(uu), color=OI["vermillion"], lw=1.0, ls=(0, (4, 2)), zorder=3)
axd.plot(uu, uu, color="black", lw=0.8, ls=(0, (1, 1.6)), zorder=2)
axd.plot([tx_cand(0.25)], [tz_cand(0.25)], "o", color=OI["blue"], mec="white", mew=0.6, ms=4.2, zorder=6)
axd.set_xlim(0, 1)
axd.set_ylim(0, 1)
axd.set_xticks([0, 0.5, 1])
axd.set_xticklabels(["0", "0.5", "1"])
axd.set_yticks([0, 0.5, 1])
axd.set_yticklabels(["0", "0.5", "1"])
xl(axd, "coordinate time $t_x$")
yl(axd, "latent time $t_z$")
# legend (right column)
lx = XR + 48.0
ly = RC + 10.0
cv.scatter([lx + 1.0, lx + 3.2, lx + 2.1], [T(ly) + 0.6, T(ly) - 0.5, T(ly) + 0.5], s=2.0, color=GRAYPT, lw=0)
text(cv, lx + 7.5, T(ly), "training times:")
text(cv, lx + 7.5, T(ly + 3.5), "uniform, $n=400$")
yy = ly + 9.5
cv.plot([lx, lx + 6.0], [T(yy), T(yy)], color=OI["blue"], lw=1.3, solid_capstyle="butt")
text(cv, lx + 7.5, T(yy), "sampling, candidate")
text(cv, lx + 7.5, T(yy + 4.6), "$t_x=2u-u^2,\\ t_z=u^2$", fs=MATH)
yy += 10.5
cv.plot([lx, lx + 6.0], [T(yy), T(yy)], color=OI["vermillion"], lw=1.0, ls=(0, (4, 2)), solid_capstyle="butt")
text(cv, lx + 7.5, T(yy), "sampling, reference")
yy += 5.0
cv.plot([lx, lx + 6.0], [T(yy), T(yy)], color="black", lw=0.8, ls=(0, (1, 1.6)), solid_capstyle="butt")
text(cv, lx + 7.5, T(yy), "equal clock")
yy += 6.2
cv.plot([lx + 3.0], [T(yy)], "o", color=OI["blue"], mec="white", mew=0.6, ms=4.2)
text(cv, lx + 7.5, T(yy), "$u=0.25$:")
text(cv, lx + 7.5, T(yy + 4.6), "$\\dot t_x=1.5,\\ \\dot t_z=0.5$", fs=MATH)

# =========================================================================== e
RE = 99.0
head(XL, RE, "e", "Training and sampling use the field differently")
BH = 9.5
CW = 32.0
cols = [24.0, 64.0, 104.0, 144.0]
t_tr, t_sm = RE + 7.0, RE + 22.0          # box tops
text(cv, XL, T(t_tr + BH / 2), "TRAIN", bold=True)
text(cv, XL, T(t_sm + BH / 2), "SAMPLE", bold=True)
tr = [("Endpoint + path", cols[0]), ("Target velocity", cols[1]), ("Regress\nfield $f_\\theta$", cols[2])]
sm = [("$q_0\\sim p_0$", cols[1]), ("Integrate\n$f_\\theta$", cols[2]), ("Endpoint $q_1$", cols[3])]
for label, x in tr:
    box(cv, x, T(t_tr + BH), CW, BH, label, role="learned")
for label, x in sm:
    box(cv, x, T(t_sm + BH), CW, BH, label, role="optional", dashed=True)
for i in range(2):
    arrow(cv, (tr[i][1] + CW, T(t_tr + BH / 2)), (tr[i + 1][1], T(t_tr + BH / 2)))
    arrow(cv, (sm[i][1] + CW, T(t_sm + BH / 2)), (sm[i + 1][1], T(t_sm + BH / 2)), dashed=True)
xm = cols[2] + CW / 2
arrow(cv, (xm, T(t_tr + BH)), (xm, T(t_sm)), dashed=True)
text(cv, xm + 2.0, T((t_tr + BH + t_sm) / 2), "frozen field")
legend_roles(cv, cols[3] + 1.0, T(t_tr + 2.4), [("learned", "base model", False), ("optional", "full system", True)],
             dy=-5.0, size=3.6)

# =========================================================================== f
RF = 136.0
head(XL, RF, "f", "The autoencoder splits each residue into explicit and latent parts")
tM = RF + 13.0
tB = tM + 9.5
tD = (tM + tB) / 2
BHf = 7.8


def bt(tc, h):      # bottom-left y (canvas) of a box centred at top-down tc
    return T(tc + h / 2)


box(cv, 2.0, bt(tM, 12.0), 28.0, 12.0, "Residue packet\n169 numbers", role="neutral")
box(cv, 40.0, bt(tM, 12.0), 24.0, 12.0, "Encoder\n12 blocks", role="learned")
box(cv, 74.0, bt(tM, BHf), 28.0, BHf, "latent $z$\n8 numbers", role="neutral")
box(cv, 74.0, bt(tB, BHf), 28.0, BHf, "C$_\\alpha$ position\n3 numbers", role="neutral")
box(cv, 112.0, bt(tD, 12.0), 26.0, 12.0, "Decoder\n12 blocks", role="learned")
box(cv, 148.0, bt(tM, BHf), 28.0, BHf, "Atom37\n37 × 3 numbers", role="neutral")
box(cv, 148.0, bt(tB, BHf), 28.0, BHf, "Residue logits\n21 numbers", role="neutral")
arrow(cv, (30.0, T(tM)), (40.0, T(tM)))
arrow(cv, (64.0, T(tM)), (74.0, T(tM)))
# bypass: the C-alpha position is read from the input and skips the encoder
line(cv, (16.0, T(tM + 6.0)), (16.0, T(tB)))
arrow(cv, (16.0, T(tB)), (74.0, T(tB)))
text(cv, 18.5, T(tB + 3.4), "copied from the input", color=TEXT2)
# merge into the flow state, then decode
XBR = 107.0
line(cv, (102.0, T(tM)), (XBR, T(tM)))
line(cv, (102.0, T(tB)), (XBR, T(tB)))
line(cv, (XBR, T(tB)), (XBR, T(tM)))
arrow(cv, (XBR, T(tD)), (112.0, T(tD)))
text(cv, 104.5, T(tM - 6.8), "flow state: 11 numbers", color=TEXT2, ha="center")
# fork from the decoder
XFK = 143.0
line(cv, (138.0, T(tD)), (XFK, T(tD)))
line(cv, (XFK, T(tB)), (XFK, T(tM)))
arrow(cv, (XFK, T(tM)), (148.0, T(tM)))
arrow(cv, (XFK, T(tB)), (148.0, T(tB)))
F_BOTTOM = tB + BHf / 2 + 0.5
assert F_BOTTOM <= H - 1.0, (F_BOTTOM, H)


# --------------------------------------------------------------------------- overlap check
def text_overlaps(fig, pad=0.3):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    items = []
    for t in fig.findobj(matplotlib.text.Text):
        s = t.get_text().strip()
        if s and t.get_visible():
            items.append((s.replace("\n", " ")[:28], t.get_window_extent(r)))
    out = []
    for (s1, b1), (s2, b2) in itertools.combinations(items, 2):
        if b1.x0 < b2.x1 - pad and b2.x0 < b1.x1 - pad and b1.y0 < b2.y1 - pad and b2.y0 < b1.y1 - pad:
            out.append(f"text overlap: {s1!r} / {s2!r}")
    return out


import matplotlib.text  # noqa: E402

ov = text_overlaps(fig)
for o in ov:
    print("CHECK:", o.encode("ascii", "replace").decode())

inputs = [str(REPO / p) for p in (
    "documentation/figures/prompts/fig-05-flow-training.md",
    "documentation/figures/prompts/fig-06-decoder.md",
    "documentation/Engine/01 Generative Substrate.md",
    "documentation/Engine/00 Overview.md",
    "documentation/Engine/00 Mathematical Foundations.md",
    "documentation/Engine/11 Parameter Lock v2.md")]
rec = save(fig, "fig_flow", __file__, seed=SEED, inputs=inputs,
           notes="Panel d points are an illustrative uniform random draw (seed recorded). All curves computed from the equations.")
print(rec["layout_problems"], rec["outputs"]["png"]["file"])
