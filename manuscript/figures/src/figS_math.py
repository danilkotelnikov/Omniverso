"""Supplementary plate figS_math: worked examples that fix the notation.

Six panels (a to f), 178 x 168 mm, two columns, 7 pt text, 8 pt equations.
Every derived value is recomputed here and asserted against the number printed in the figure.
"""
import numpy as np
from matplotlib.patches import Rectangle
from scipy.stats import norm

import matplotlib._mathtext as _mt

from omni_style import *

_mt.SHRINK_FACTOR = 0.8      # mathtext scripts at 80 percent of the base size (default 70)
_mt.GROW_FACTOR = 1 / 0.8

EQ = 8.0                      # equation size, pt
H = 170.0
fig, cv = new_canvas(W_FULL, H)
XL, XR = 2.0, 92.0
TOP = [168.5, 112.5, 56.5]


def head(x, y, letter, title):
    panel_label(cv, letter, x, y)
    panel_title(cv, x + 5.5, y - 0.4, title)


def lay(parts, xc, yb, fs=12.0, gap=1.8):
    """Place math pieces left to right on one baseline, centred on xc; return (x0, x1, ybot, ytop) per piece."""
    r = fig.canvas.get_renderer()
    inv = cv.transData.inverted()
    items = []
    for s in parts:
        t = cv.text(0, yb, s, fontsize=fs, ha="left", va="baseline", color=TEXT)
        bb = t.get_window_extent(r)
        (a, b), (c, d) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
        items.append((t, c - a, b, d))
    x = xc - (sum(w for _, w, _, _ in items) + gap * (len(items) - 1)) / 2
    out = []
    for t, w, b, d in items:
        t.set_x(x)
        out.append((x, x + w, b, d))
        x += w + gap
    return out


# ------------------------------------------------------------------ a: anatomy of a counting formula
x0, yt = XL, TOP[0]
head(x0, yt, "a", "Anatomy of a counting formula")
n_e = 20
mask = np.r_[np.ones(n_e), np.zeros(5)]            # record: 20 selected positions, then padding
assert mask[:n_e].sum() == n_e
yb = yt - 22.5
p = lay([r"$n_e$", r"$=$", r"$\sum_{i=1}^{L_{\max}}$", r"$e_{\mathrm{res},i}$", r"$=$", r"$20$"], x0 + 41, yb, fs=11)
cx = [(a + b) / 2 for a, b, _, _ in p]
for k, s, below in [(0, "transported-\nresidue count", False), (3, "binary residue\nswitch", False),
                    (2, "sum over\npadded record", True), (5, "example\ncount", True)]:
    a, b, lo, hi = p[k]
    if below:
        line(cv, (cx[k], lo - 0.6), (cx[k], lo - 3.2))
        text(cv, cx[k], lo - 3.8, s, ha="center", va="top", color=TEXT2)
    else:
        line(cv, (cx[k], hi + 0.6), (cx[k], hi + 3.2))
        text(cv, cx[k], hi + 3.8, s, ha="center", va="bottom", color=TEXT2)
cw, ys = 2.7, yt - 47
sx = x0 + 3
for i, v in enumerate(mask):
    face, edge = ROLES["accepted" if v else "neutral"]
    cv.add_patch(Rectangle((sx + i * cw, ys), cw, 3.4, fc=face, ec=edge, lw=0.5))
for j in range(3):
    cv.plot([sx + len(mask) * cw + 1.8 + j * 1.6], [ys + 1.7], "o", ms=1.2, color=LINE)
text(cv, sx, ys + 6.0, "the padded record, one switch per position", va="center", color=TEXT2)
line(cv, (sx, ys - 1.4), (sx + n_e * cw, ys - 1.4))
text(cv, sx + n_e * cw / 2, ys - 2.4, "20 switches set to 1: add them", ha="center", va="top")
line(cv, (sx + n_e * cw + 0.5, ys - 1.4), (sx + len(mask) * cw, ys - 1.4), color=ROLES["neutral"][1])
text(cv, sx + (n_e + 2.5) * cw, ys - 2.4, "padding", ha="center", va="top", color=TEXT2)

# ------------------------------------------------------------------ b: scalar, vector, matrix, tensor
x0, yt = XR, TOP[0]
head(x0, yt, "b", "Shape tells how values are organised")
rng = np.random.RandomState(3)
marks = rng.rand(20, 10) < 0.10                    # schematic contact marks
rows = [  # name, description, equation, centre y
    ("Scalar", "one value", r"$u\in\mathbb{R}$", yt - 9.5),
    ("Vector", "one C$\\alpha$ position", r"$x_i\in\mathbb{R}^3$", yt - 19),
    ("Matrix", "contact table", r"$C\in\mathbb{R}^{20\times10}$", yt - 33.5),
    ("Tensor", "padded batch", r"$X\in\mathbb{R}^{B\times L_{\max}\times3}$", yt - 46.5),
]
ox = x0 + 9
for name, desc, eq, yc in rows:
    text(cv, x0 + 24, yc + 1.9, name, bold=True)
    text(cv, x0 + 24, yc - 1.9, desc, color=TEXT2)
    text(cv, x0 + 50, yc, eq, fs=EQ)
fc, ec = ROLES["input"]
cv.add_patch(Rectangle((ox - 1.8, rows[0][3] - 1.8), 3.6, 3.6, fc=fc, ec=ec, lw=0.75))
for i in range(3):
    cv.add_patch(Rectangle((ox - 1.8, rows[1][3] + 4.5 - 3.0 * i - 3.0), 3.6, 3.0, fc=fc, ec=ec, lw=0.75))
cs = 0.62
mx, my = ox - 5 * cs, rows[2][3] - 10 * cs
for i in range(20):
    for j in range(10):
        on = marks[i, j]
        cv.add_patch(Rectangle((mx + j * cs, my + (19 - i) * cs), cs, cs, fc=ec if on else fc, ec="white", lw=0.25))
cv.add_patch(Rectangle((mx, my), 10 * cs, 20 * cs, fc="none", ec=ec, lw=0.75))
for k in (2, 1, 0):                                 # three sheets, each L_max rows by 3 columns
    sx_, sy_ = ox - 3.5 + k * 1.2, rows[3][3] - 5 - k * 1.2
    cv.add_patch(Rectangle((sx_, sy_), 5.2, 10, fc=fc if k else ROLES["learned"][0], ec=ec, lw=0.75, zorder=2 + (2 - k)))
for c_ in (1, 2):
    line(cv, (sx_ + c_ * 5.2 / 3, sy_), (sx_ + c_ * 5.2 / 3, sy_ + 10), lw=0.5, zorder=6)

# ------------------------------------------------------------------ c: probability mass and density
x0, yt = XL, TOP[1]
head(x0, yt, "c", "Probability mass and density")
P = {"Ser": 0.7, "Gly": 0.2, "Ala": 0.1}
assert abs(sum(P.values()) - 1) < 1e-12
text(cv, x0 + 15, yt - 8.5, "Discrete", bold=True, ha="center")
text(cv, x0 + 56, yt - 8.5, "Continuous", bold=True, ha="center")
ax = mm_axes(fig, x0 + 9, yt - 33, 21, 19)
despine(ax)
ax.bar(range(3), list(P.values()), color=OI["blue"], width=0.62)
for i, v in enumerate(P.values()):
    ax.text(i, v + 0.03, f"{v:.1f}", ha="center", va="bottom", fontsize=FS)
ax.set_xticks(range(3), list(P))
ax.set_yticks([])
ax.set_ylim(0, 0.9)
ax.set_xlabel("amino-acid identity", labelpad=2)
ax.set_ylabel("probability mass", labelpad=2)
a_, b_ = -1.0, 1.25
q = np.linspace(-3.2, 3.2, 400)
ax2 = mm_axes(fig, x0 + 46, yt - 33, 30, 19)
despine(ax2)
ax2.plot(q, norm.pdf(q), color=OI["black"], lw=1.0)
m = (q >= a_) & (q <= b_)
ax2.fill_between(q[m], norm.pdf(q[m]), color=OI["sky"], alpha=0.55, lw=0)
for v in (a_, b_):
    ax2.plot([v, v], [0, norm.pdf(v)], color=OI["black"], lw=0.5)
ax2.set_xticks([a_, b_], ["$a$", "$b$"])
ax2.set_yticks([])
ax2.set_ylim(0, 0.45)
ax2.set_xlabel("dimensionless coordinate $q$", labelpad=2)
ax2.set_ylabel("density per unit $q$", labelpad=2)
ax2.text(0.1, 0.15, "area", fontsize=FS, ha="center", color=OI["black"])
text(cv, x0 + 2, yt - 44.5, r"$\sum_s P(s\mid c_{\mathrm{gen}})=1$", fs=EQ)
text(cv, x0 + 2, yt - 51.5, r"$P(a\leq q\leq b\mid c_{\mathrm{gen}})=\int_a^b p(q\mid c_{\mathrm{gen}})\,\mathrm{d}q$", fs=EQ)

# ------------------------------------------------------------------ d: derivative and chain rule
x0, yt = XR, TOP[1]
head(x0, yt, "d", "Derivative and chain rule")
f = lambda x: x ** 2
q0, dq = 3.0, 0.01
slope = (f(q0 + 1e-6) - f(q0 - 1e-6)) / 2e-6
assert round(slope, 3) == 6.0 and round(slope * dq, 4) == 0.06
ax = mm_axes(fig, x0 + 6, yt - 23, 26, 15)
despine(ax)
xs = np.linspace(0, 4, 100)
ax.plot(xs, f(xs), color=OI["blue"])
xt = np.array([2.0, 4.0])
ax.plot(xt, f(q0) + slope * (xt - q0), color=OI["vermillion"], ls="--", lw=1.0)
ax.plot([q0], [f(q0)], "o", color=OI["black"], ms=3)
ax.set_xticks([q0], ["3"])
ax.set_yticks([])
ax.set_xlim(0, 4)
ax.set_ylim(0, 16.5)
ax.set_xlabel("state coordinate $q$", labelpad=1)
ax.set_ylabel("$f(q)$", labelpad=2)
text(cv, x0 + 38, yt - 8.5, "toy penalty $f(q)=q^2$", color=TEXT2)
text(cv, x0 + 38, yt - 12.5, "tangent at $q=3$", color=OI["vermillion"])
text(cv, x0 + 38, yt - 17, r"$\mathrm{d}f/\mathrm{d}q=6$", fs=EQ)
text(cv, x0 + 38, yt - 21.5, r"$\Delta q=0.01$", fs=EQ)
text(cv, x0 + 38, yt - 26, r"$\Rightarrow\Delta f\approx0.06$", fs=EQ)
nx, nw, nh, ny = [x0, x0 + 31, x0 + 62], 22, 7.0, yt - 39
for i, s in enumerate(["State $q$", "Decoded\nfeatures", "Loss $L(h)$"]):
    box(cv, nx[i], ny, nw, nh, s, role="neutral", fs=FS)
for i in range(2):
    arrow(cv, (nx[i] + nw, ny + nh * 0.7), (nx[i + 1], ny + nh * 0.7))
    arrow(cv, (nx[i + 1], ny + nh * 0.3), (nx[i] + nw, ny + nh * 0.3), dashed=True)
text(cv, x0, ny - 3.2, "solid: values forward; dashed: gradients back", color=TEXT2)
text(cv, x0, ny - 8.2, r"$\nabla_q[L\circ h](q)=J_h(q)^\mathsf{T}\nabla_hL(h(q))$", fs=EQ)
text(cv, x0, ny - 14.2, r"$h=2q,\ L=h^2\ \Rightarrow\ \mathrm{d}(L\circ h)/\mathrm{d}q=8q$", fs=EQ)
qq = 1.7                                            # chain rule check on the scalar example
assert abs(2 * (2 * (2 * qq)) - 8 * qq) < 1e-12

# ------------------------------------------------------------------ e: decoder Jacobian
x0, yt = XL, TOP[2]
head(x0, yt, "e", "Decoder Jacobian as a sensitivity table")
J = np.diag([2.0, 1.0])
dqv = np.array([0.1, 0.1])
out = J @ dqv
assert np.allclose(out, [0.2, 0.1])
cell = 6.5
ty = yt - 19.5
text(cv, x0 + 2, yt - 8.5, r"$h(\bar q+\Delta q)-h(\bar q)\approx J_h\Delta q$", fs=EQ)


def table(x, y, vals, fmt, rowlab=None, collab=None, role="learned", scale=None):
    face, edge = ROLES[role]
    nr, nc = vals.shape
    for i in range(nr):
        for j in range(nc):
            v = vals[i, j]
            a_f = 0.0 if scale is None else 0.5 * abs(v) / scale
            cv.add_patch(Rectangle((x + j * cell, y - (i + 1) * cell), cell, cell, fc=face, ec=edge, lw=0.75))
            if a_f:
                cv.add_patch(Rectangle((x + j * cell, y - (i + 1) * cell), cell, cell, fc=edge, ec="none", alpha=a_f, zorder=1.5))
            cv.text(x + (j + 0.5) * cell, y - (i + 0.5) * cell, fmt(v), fontsize=FS, ha="center", va="center", zorder=3)
    if rowlab:
        for i, s in enumerate(rowlab):
            cv.text(x - 1.0, y - (i + 0.5) * cell, s, fontsize=FS, ha="right", va="center")
    if collab:
        for j, s in enumerate(collab):
            cv.text(x + (j + 0.5) * cell, y + 1.0, s, fontsize=FS, ha="center", va="bottom")


tx = x0 + 15
table(tx, ty, J, lambda v: f"{v:.0f}", rowlab=["$h_1$", "$h_2$"], collab=["$q_1$", "$q_2$"], scale=2.0)
text(cv, tx + cell, ty + 5.4, "state input", ha="center", color=TEXT2)
text(cv, x0 + 1, ty - cell, "decoded\nfeature", ha="left", color=TEXT2)
text(cv, tx + cell, ty - 2 * cell - 2.6, r"$J_h$", ha="center", fs=EQ)
vx = tx + 2 * cell + 8
text(cv, vx - 4, ty - cell, r"$\times$", ha="center", fs=EQ + 1)
table(vx, ty, dqv[:, None], lambda v: f"{v:.1f}", role="input")
text(cv, vx + cell / 2, ty - 2 * cell - 2.6, r"$\Delta q$", ha="center", fs=EQ)
ox_ = vx + cell + 8
text(cv, ox_ - 4, ty - cell, r"$=$", ha="center", fs=EQ + 1)
table(ox_, ty, out[:, None], lambda v: f"{v:.1f}", role="neutral")
text(cv, ox_ + cell / 2, ty - 2 * cell - 2.6, r"$J_h\Delta q$", ha="center", fs=EQ)
ex = ox_ + cell + 5
text(cv, ex, ty - 3, r"$J_h=\mathrm{diag}(2,1)$", fs=EQ)
text(cv, ex, ty - 8.5, r"$\Delta q=(0.1,0.1)$", fs=EQ)
text(cv, ex, ty - 14, r"$J_h\Delta q=(0.2,0.1)$", fs=EQ)
text(cv, x0 + 2, ty - 2 * cell - 7.5, "The first state direction moves its decoded\nfeature twice as strongly.", color=TEXT2, va="top")

# ------------------------------------------------------------------ f: pullback metric
x0, yt = XR, TOP[2]
head(x0, yt, "f", "Decoder metric and local step cost")
W_ = np.eye(2)
tau = 0.1
G = J.T @ W_ @ J + tau * np.eye(2)
dstep = np.array([0.1, 0.2])
mlen2 = dstep @ G @ dstep
assert np.allclose(np.diag(G), [4.1, 1.1]) and round(mlen2, 3) == 0.085 and round(np.sqrt(mlen2), 3) == 0.292
th = np.linspace(0, 2 * np.pi, 200)
circ = np.sqrt(dstep @ dstep) * np.c_[np.cos(th), np.sin(th)]
ell = np.sqrt(mlen2) * np.c_[np.cos(th) / np.sqrt(G[0, 0]), np.sin(th) / np.sqrt(G[1, 1])]
ax = mm_axes(fig, x0 + 7, yt - 37, 31, 31)
for s in ("left", "bottom"):
    ax.spines[s].set_visible(False)
ax.axhline(0, color=GRID, lw=0.75, zorder=0)
ax.axvline(0, color=GRID, lw=0.75, zorder=0)
ax.plot(circ[:, 0], circ[:, 1], color=OI["blue"], ls="--", lw=1.0)
ax.plot(ell[:, 0], ell[:, 1], color=OI["vermillion"], lw=1.0)
ax.annotate("", xy=dstep, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=OI["black"], lw=1.0, shrinkA=0, shrinkB=0))
ax.text(0.108, 0.07, r"$\Delta q$", fontsize=FS, ha="left", va="center")
ax.set_xlim(-0.32, 0.32)
ax.set_ylim(-0.32, 0.32)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel(r"$\Delta q_1$", labelpad=0)
ax.set_ylabel(r"$\Delta q_2$", labelpad=0)
lx = x0 + 44
cv.plot([lx, lx + 5], [yt - 10, yt - 10], color=OI["blue"], ls="--", lw=1.0)
text(cv, lx + 6.5, yt - 10, "equal Euclidean\nsteps", va="center")
cv.plot([lx, lx + 5], [yt - 18, yt - 18], color=OI["vermillion"], lw=1.0)
text(cv, lx + 6.5, yt - 18, "equal decoded-\nfeature cost", va="center")
text(cv, lx, yt - 26, r"$G=J_h^\mathsf{T}WJ_h+\tau I$", fs=EQ)
text(cv, lx, yt - 31.5, r"$G=\mathrm{diag}(4.1,1.1)$", fs=EQ)
text(cv, lx, yt - 37, r"$\|\Delta q\|_G\approx0.292$", fs=EQ)
text(cv, x0, yt - 44.5, r"$J_h=\mathrm{diag}(2,1),\ W=I,\ \tau=0.1,\ \Delta q=(0.1,0.2)$", fs=EQ)
text(cv, x0, yt - 50.5, r"$\|\Delta q\|_G=\sqrt{4.1(0.1)^2+1.1(0.2)^2}=\sqrt{0.085}$", fs=EQ)

rec = save(fig, "figS_math", __file__, seed=3,
           inputs=[str(Path(__file__).resolve().parents[3] / "documentation" / "Engine" / "00 Overview.md")],
           notes="Worked examples; all values recomputed from the formulas and asserted. Contact marks use seed 3 and are schematic.")
print(rec["layout_problems"], rec["outputs"]["png"]["file"])
