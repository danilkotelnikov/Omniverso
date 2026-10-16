"""Plot layer of figS_sel_g (grammar prototype, 2026-10-16): selection and transport plate, panels a to d.

a  utility against the weight on world 2: the mean utility and the penalised objective, three marks      (old figS_risk_1 panel c)
b  marginal gain of candidate B against existing coverage S, two targets, open and filled marks           (old figS_risk_2 panel d)
c  the 2 x 2 transport plan with its marginals on the edges (Peyre and Cuturi, Fig 2.5 device)          (old figS_uot_1 panel b)
d  epitope overlap: the 4 + 6 and 6 + 2 residue bars with counts                                         (old figS_uot_2 panel f, bars only)

Numbers, checks and colours are those of figures/alt/src/figS_risk_1.py, figS_risk_2.py, figS_uot_1.py, figS_uot_2.py.
Every panel is a worked example with chosen numbers: the utilities, the coverages, the plan Gamma and the residue counts are
specified, not measured, and the plan is not solver output. Dashed lines are not used (dashed means full-system status).
Colours: Okabe-Ito data colours and design-E hex values only (tints are drawn with alpha, no new hex).
Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_sel_g.py
All geometry in millimetres (t = distance from the top edge); figs/figS_sel_g.html uses the same constants.
"""
from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402

OI = S.OI
BLUE, VERM, GREEN, SKY, ORANGE = OI["blue"], OI["vermillion"], OI["green"], OI["sky"], OI["orange"]
INK, LN, SUB = "#111111", "#222222", "#444444"
GREY_E = "#6B6B6B"
W, H = 178.0, 121.5
Y = lambda t: H - t
BODY, LAB, TICK = 7.0, 6.6, 6.6

# ================================================================ calculations (as in the alt scripts)
# ---- a: two worlds, entropic reweighting (alt/src/figS_risk_1.py)
pi = np.array([0.5, 0.5])
U = np.array([0.9, 0.3])
eta = 2.0
Z = float((pi * np.exp(-eta * U)).sum())
U_ent = -np.log(Z) / eta
nu_star = pi * np.exp(-eta * U) / Z
klf = lambda n, p: float(np.sum(n * np.log(n / p)))
mean_star = float((nu_star * U).sum())
penalty = klf(nu_star, pi) / eta
assert f"{U_ent:.3f}" == "0.515" and [f"{v:.3f}" for v in nu_star] == ["0.231", "0.769"]
assert f"{mean_star:.3f}" == "0.439" and f"{penalty:.3f}" == "0.076" and abs(mean_star + penalty - U_ent) < 1e-12
nu_ex = np.array([0.28, 0.72])
assert f"{klf(nu_ex, pi):.3f}" == "0.100" and f"{float(nu_ex @ U):.3f}" == "0.468"

# ---- b: marginal gain (alt/src/figS_risk_2.py)
P = {"A": np.array([0.8, 0.1]), "B": np.array([0.2, 0.7]), "C": np.array([0.5, 0.5])}
wgt = np.array([1.0, 1.0])
Fcov = lambda s: float(sum(wgt * np.log(1 + sum((P[k] for k in s), np.zeros(2)))))
assert f"{Fcov('B'):.3f}" == "0.713" and f"{Fcov('A'):.3f}" == "0.683" and f"{Fcov('AB') - Fcov('A'):.3f}" == "0.598"
pairs = {"".join(c): Fcov(c) for c in combinations("ABC", 2)}
assert [f"{pairs[k]:.3f}" for k in ("AB", "AC", "BC")] == ["1.281", "1.303", "1.319"]
gain = lambda p_j, s: np.log(1 + p_j / (1 + s))
assert abs(sum(gain(P["B"][j], P["A"][j]) for j in range(2)) - (Fcov("AB") - Fcov("A"))) < 1e-12

# ---- c: 2 x 2 plan (alt/src/figS_uot_1.py)
def kl(u, v):
    u, v = np.asarray(u, float).ravel(), np.asarray(v, float).ravel()
    t = np.where(u > 0, u * np.log(np.where(u > 0, u, 1.0) / v), 0.0)
    return float(np.sum(t - u + v))


mu_R = mu_E = np.array([0.5, 0.5])
C = np.array([[0.0, 2.0], [2.0, 0.0]])
G = np.array([[0.4, 0.0], [0.0, 0.3]])
row, col = G.sum(1), G.sum(0)
assert np.allclose(row, [0.4, 0.3]) and np.allclose(col, [0.4, 0.3])
assert f"{kl(row, mu_R):.5f}" == "0.05749"
assert abs(float(G.sum()) - 0.7) < 1e-12 and abs((1 - row.sum()) - 0.3) < 1e-12

# ---- d: epitope sets (alt/src/figS_uot_2.py)
n_ov, n_ep_only, n_ct_only = 6, 4, 2
n_epi, n_con = n_ov + n_ep_only, n_ov + n_ct_only
assert (n_epi, n_con) == (10, 8)

fig, cv = new_plot_canvas(W, H)


def style_axes(ax):
    ax.tick_params(labelsize=TICK, length=2.0, width=0.5, pad=1.5, color=LN, labelcolor=INK)     # design-E line and ink, no other hex
    for s in ("left", "bottom"):
        ax.spines[s].set_color(LN)
        ax.spines[s].set_linewidth(0.5)
    ax.patch.set_alpha(0)


# ================================================================ a: utility against the weight on world 2
A = dict(x=16.5, t=9.0, w=67.0, h=34.0)             # axes box (left, top, width, height), mm; read by the page
AXLIM, AYLIM = (0.5, 1.0), (0.25, 0.72)
ax = S.mm_axes(fig, A["x"], H - A["t"] - A["h"], A["w"], A["h"])
style_axes(ax)
v2 = np.linspace(0.5 + 1e-9, 1 - 1e-9, 400)
nus = np.stack([1 - v2, v2], 1)
mean_u = nus @ U
pen = mean_u + (nus * np.log(nus / pi)).sum(1) / eta
ax.plot(v2, mean_u, color=GREY_E, lw=1.0, zorder=2)
ax.plot(v2, pen, color=BLUE, lw=1.4, zorder=3)
ax.plot([nu_star[1]], [U_ent], "o", color=VERM, ms=4.8, mec="white", mew=0.5, zorder=5)
ax.plot([nu_star[1]], [mean_star], "D", color=VERM, mfc="white", mew=1.1, ms=4.4, zorder=5)
ax.plot([nu_ex[1]], [float(nu_ex @ U)], "s", color=GREEN, ms=4.4, mec="white", mew=0.5, zorder=5)
ax.set_xlim(*AXLIM)
ax.set_ylim(*AYLIM)
ax.set_xticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
ax.set_yticks([0.3, 0.5, 0.7])

# ================================================================ b: marginal gain against coverage
B = dict(x=106.5, t=9.0, w=66.0, h=34.0)
BXLIM, BYLIM = (0.0, 1.4), (0.0, 0.6)
ax = S.mm_axes(fig, B["x"], H - B["t"] - B["h"], B["w"], B["h"])
style_axes(ax)
s_ = np.linspace(0, 1.4, 200)
for j, c_ in enumerate((BLUE, VERM)):
    ax.plot(s_, gain(P["B"][j], s_), color=c_, lw=1.4, zorder=3)
    ax.plot([0], [gain(P["B"][j], 0)], "o", color=c_, mfc="white", mew=1.2, ms=5.2, zorder=5, clip_on=False)
    ax.plot([P["A"][j]], [gain(P["B"][j], P["A"][j])], "o", color=c_, ms=5.2, mec="white", mew=0.5, zorder=5)
ax.set_xlim(*BXLIM)
ax.set_ylim(*BYLIM)
ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4])
ax.set_xticklabels(["0", "0.2", "0.4", "0.6", "0.8", "1.0", "1.2", "1.4"])
ax.set_yticks([0, 0.2, 0.4, 0.6])
ax.set_yticklabels(["0", "0.2", "0.4", "0.6"])
# key glyphs of the two kinds of mark (grey: they stand for both targets); the words are page text
KB = dict(x=B["x"] + 0.56 / 1.4 * B["w"], t1=B["t"] + (0.6 - 0.565) / 0.6 * B["h"], t2=B["t"] + (0.6 - 0.495) / 0.6 * B["h"])
cv.plot([KB["x"]], [Y(KB["t1"])], "o", color=GREY_E, mfc="white", mew=1.2, ms=5.2, ls="")
cv.plot([KB["x"]], [Y(KB["t2"])], "o", color=GREY_E, ms=5.2, mec="white", mew=0.5, ls="")

# ================================================================ c: 2 x 2 plan with the marginals on the edges
CELL, XM, TM, SC, BAR = 14.0, 25.0, 82.0, 28.0, 7.0   # cell, matrix top-left (x, t), mm of bar per unit mass, bar thickness
for i in range(2):
    for j in range(2):
        v = G[i, j]
        cv.add_patch(Rectangle((XM + j * CELL, Y(TM + (i + 1) * CELL)), CELL, CELL, fc=(*[0.0, 0.447, 0.698], 0.6 * v / 0.4), ec=LN, lw=0.6, zorder=2))
        cv.text(XM + j * CELL + CELL / 2, Y(TM + i * CELL + 5.2), f"{v:.1f}", ha="center", va="center", fontsize=BODY, fontweight="bold",
                color=INK, zorder=4)
        cv.text(XM + j * CELL + CELL / 2, Y(TM + i * CELL + 9.6), f"C = {C[i, j]:.0f}", ha="center", va="center", fontsize=LAB,
                color=SUB, zorder=4)
for j in range(2):                                    # column marginals on the top edge (measure E)
    xc = XM + j * CELL + CELL / 2
    cv.add_patch(Rectangle((xc - BAR / 2, Y(TM)), BAR, SC * mu_E[j], fc="white", ec=LN, lw=0.6, zorder=2))
    cv.add_patch(Rectangle((xc - BAR / 2, Y(TM)), BAR, SC * col[j], fc=BLUE, ec=LN, lw=0.6, zorder=3))
    cv.text(xc, Y(TM - SC * col[j] / 2), f"{col[j]:.1f}", ha="center", va="center", fontsize=BODY, color="white", fontweight="bold", zorder=4)
for i in range(2):                                    # row marginals on the left edge (measure R)
    yc = TM + i * CELL + CELL / 2
    cv.add_patch(Rectangle((XM - SC * mu_R[i], Y(yc + BAR / 2)), SC * mu_R[i], BAR, fc="white", ec=LN, lw=0.6, zorder=2))
    cv.add_patch(Rectangle((XM - SC * row[i], Y(yc + BAR / 2)), SC * row[i], BAR, fc=BLUE, ec=LN, lw=0.6, zorder=3))
    cv.text(XM - SC * row[i] / 2, Y(yc), f"{row[i]:.1f}", ha="center", va="center", fontsize=BODY, color="white", fontweight="bold", zorder=4)
# key swatches (words are page text): outline = reference, blue = plan marginal
KX, KT1, KT2 = 59.0, 87.0, 93.0
cv.add_patch(Rectangle((KX, Y(KT1 + 1.9)), 3.8, 3.8, fc="white", ec=LN, lw=0.6))
cv.add_patch(Rectangle((KX, Y(KT2 + 1.9)), 3.8, 3.8, fc=BLUE, ec=LN, lw=0.6))

# ================================================================ d: epitope bars (6 residues overlap), u mm per residue
DX0, DU, DBH = 94.0, 6.5, 11.0
D1T, D2T = 70.0, 92.0                                  # tops of the two bars (t)
segs = [(DX0, n_ep_only, SKY, D1T), (DX0 + DU * n_ep_only, n_ov, GREEN, D1T),
        (DX0 + DU * n_ep_only, n_ov, GREEN, D2T), (DX0 + DU * (n_ep_only + n_ov), n_ct_only, ORANGE, D2T)]
for x_, n_, c_, t_ in segs:
    cv.add_patch(Rectangle((x_, Y(t_ + DBH)), DU * n_, DBH, fc=c_, ec=LN, lw=0.6, zorder=2))
    cv.text(x_ + DU * n_ / 2, Y(t_ + DBH / 2), str(n_), ha="center", va="center", fontsize=BODY, fontweight="bold", color=INK, zorder=4)
LGT = 107.5                                            # legend row (t); swatches 3.8 mm, words are page text
LGX = [94.0, 118.0, 148.0]
for x_, c_ in zip(LGX, (GREEN, SKY, ORANGE)):
    cv.add_patch(Rectangle((x_, Y(LGT + 1.9)), 3.8, 3.8, fc=c_, ec=LN, lw=0.5))

print("a box", A, "b box", B, "key glyph rows t:", round(KB["t1"], 2), round(KB["t2"], 2), "x:", round(KB["x"], 2))
print(save_plot_layer(fig, "figS_sel_g"))
