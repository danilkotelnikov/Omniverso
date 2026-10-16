"""Plot layer of figS_guidance (design E): the metric + MGDA vector plot (a), the hatched part of the support bars (b),
the two weight bar charts (c). Same data and checks as figures/alt/src/figS_guidance.py; the page (figs/figS_guidance.html)
carries letters, equations, bars, status boxes and labels.

Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_guidance.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
import matplotlib as mpl
import matplotlib._mathtext as _mt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402  (also puts figures/src on sys.path)
import omni_style as O  # noqa: E402

_mt.SHRINK_FACTOR = 0.8      # mathtext scripts at 80 percent of the base size (default 70)
_mt.GROW_FACTOR = 1 / 0.8
OI = O.OI
TOK = json.loads((Path(__file__).resolve().parents[2] / "src" / "design_tokens_E.json").read_text(encoding="utf-8"))
FAM = TOK["color"]["family"]
LINE, RULE = TOK["color"]["line"], TOK["color"]["rule"]

W, H = 178.0, 101.468
fig, cv = new_plot_canvas(W, H)
Y = lambda t: H - t
EQ, BODY, TICK = 7.5, 6.2, 6.0
TC = 57.0                    # top of panel c


# ------------------------------------------------------------------ a: metric minimum-norm combination
g1, g2 = np.array([1.0, 0.0]), np.array([0.0, 2.0])      # G = I, so whitened coordinates equal state coordinates
res = minimize_scalar(lambda l: np.sum((l * g1 + (1 - l) * g2) ** 2), bounds=(0, 1), method="bounded", options={"xatol": 1e-10})
lam = np.array([res.x, 1 - res.x])
w = lam[0] * g1 + lam[1] * g2
assert np.allclose(lam, [0.8, 0.2], atol=1e-6) and np.allclose(w, [0.8, 0.4], atol=1e-6)
assert np.allclose([g1 @ w, g2 @ w, w @ w], 0.8, atol=1e-6)
w = np.round(w, 4)
ax = O.mm_axes(fig, 11.5, Y(7 + 36), 31, 36)
ax.patch.set_alpha(0)
for s in ("left", "bottom", "top", "right"):
    ax.spines[s].set_visible(False)
ax.axhline(0, color=RULE, lw=0.4, zorder=0)
ax.axvline(0, color=RULE, lw=0.4, zorder=0)
ax.plot([g1[0], g2[0]], [g1[1], g2[1]], color=LINE, ls="--", lw=0.6)
ar = lambda v, c, lw=0.8, ls="-": ax.annotate("", xy=v, xytext=(0, 0), arrowprops=dict(
    arrowstyle="-|>", color=c, lw=lw, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=6))
ar(g1, OI["blue"])
ar(g2, OI["vermillion"])
ar(w, OI["green"], lw=1.0)
ar(-w, OI["green"], lw=0.8, ls="--")
sq = 0.09                                                   # right-angle mark at the foot of the perpendicular
n_ = -w / np.linalg.norm(w)
u_ = (g1 - w) / np.linalg.norm(g1 - w)
ax.plot(*zip(w + n_ * sq, w + (n_ + u_) * sq, w + u_ * sq), color=LINE, lw=0.5)
ax.text(1.0, -0.12, r"$g_1$", color=OI["blue"], fontsize=EQ, ha="center", va="top")
ax.text(-0.08, 2.0, r"$g_2$", color=OI["vermillion"], fontsize=EQ, ha="right", va="center")
ax.text(0.86, 0.50, r"$w$", color=OI["green"], fontsize=EQ, ha="left", va="bottom")
ax.text(-0.84, -0.46, r"$-w$", color=OI["green"], fontsize=EQ, ha="right", va="center")
ax.set_xlim(-1.0, 1.3)
ax.set_ylim(-0.6, 2.2)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel("whitened state coordinate 1", labelpad=2, fontsize=BODY)
ax.set_ylabel("whitened state coordinate 2", labelpad=2, fontsize=BODY)
RX = 51.5
cv.plot([RX, RX + 5], [Y(48.5)] * 2, color=LINE, ls="--", lw=0.6)          # key of the dashed line (label in the page)

# ------------------------------------------------------------------ b: part of the base support outside the proposal
BX, BW, BH = 110.0, 42.0, 4.2
r1, k1, tk = 0.62, 0.90, 32.6                 # second case: proposal end, base end, top of the base bar
ro, ed = FAM["rose"]["fill"], FAM["rose"]["edge"]
fillp = Rectangle((BX + r1 * BW, Y(tk + BH)), (k1 - r1) * BW, BH, fc=ro, ec=ed, lw=0.5, zorder=3)
fillp.set_gid("hatch-fill")
cv.add_patch(fillp)
with mpl.rc_context({"hatch.linewidth": 0.4}):
    hp = Rectangle((BX + r1 * BW, Y(tk + BH)), (k1 - r1) * BW, BH, fc="none", ec=ed, lw=0.5, zorder=3.1, hatch="//////")
hp.set_gid("hatch")
cv.add_patch(hp)

# ------------------------------------------------------------------ c: effective sample size
ess = lambda wt: 1.0 / np.sum(np.asarray(wt) ** 2)
cases = [("Equal weights", np.array([0.25] * 4), OI["blue"]),
         ("Concentrated weights", np.array([0.85, 0.05, 0.05, 0.05]), OI["vermillion"])]
assert abs(ess(cases[0][1]) - 4.0) < 1e-12 and f"{ess(cases[0][1]):.2f}" == "4.00"
assert f"{ess(cases[1][1]):.2f}" == "1.37" and abs(ess(cases[1][1]) - 1 / 0.73) < 1e-9
for i, (lab, wt, col) in enumerate(cases):
    axx = 14.5 + i * 46
    ax = O.mm_axes(fig, axx, Y(TC + 36), 33, 22)
    ax.patch.set_alpha(0)
    O.despine(ax)
    ax.tick_params(length=2.0, width=0.5, labelsize=TICK, pad=1.5)
    for s in ("left", "bottom"):
        ax.spines[s].set_linewidth(0.5)
    ax.bar(range(1, 5), wt, color=col, width=0.62)
    for k, v in enumerate(wt, 1):
        ax.text(k, v + 0.03, f"{v:.2f}", ha="center", va="bottom", fontsize=BODY)
    ax.set_ylim(0, 1.15)
    ax.set_xlim(0.4, 4.6)
    ax.set_yticks([])
    ax.set_xticks(range(1, 5))
    if i == 0:
        ax.set_ylabel("normalised\nparticle weight", labelpad=3, fontsize=BODY)

save_plot_layer(fig, "figS_guidance")
