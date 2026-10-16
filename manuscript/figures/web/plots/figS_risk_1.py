"""Plot layer of figS_risk_1 (design E): panel b bars, panel c curves, legend glyphs. Same data as alt/src/figS_risk_1.py.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_risk_1.py
All geometry in millimetres; the page (web/figs/figS_risk_1.html) uses the same numbers."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
from omni_style import OI, despine, mm_axes  # noqa: E402

# ---- calculation (as in alt/src/figS_risk_1.py) ----------------------------------------------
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
assert f"{mean_star:.3f}" == "0.439" and f"{penalty:.3f}" == "0.076"
nu_ex = np.array([0.28, 0.72])
assert f"{klf(nu_ex, pi):.3f}" == "0.100" and f"{float(nu_ex @ U):.3f}" == "0.468"

W, H = 178.0, 90.0
LN, INK = "#222222", "#111111"
GF, GE = "#EEEEEE", "#6B6B6B"
LAB, BODY = 5.8, 6.2
fig, cv = new_plot_canvas(W, H)
T = lambda t: H - t            # distance from the top edge -> canvas y

# ---- b: two worlds ---------------------------------------------------------------------------
BX, BW, BTOP, BH = 11.0, 42.0, 44.0, 34.0
ax = mm_axes(fig, BX, T(BTOP + BH), BW, BH)
xs_ = np.array([0.0, 1.0])
bw_ = 0.32
ax.bar(xs_ - bw_ / 2 - 0.01, pi, bw_, color=GF, ec=GE, lw=0.5, zorder=3)
ax.bar(xs_ + bw_ / 2 + 0.01, nu_star, bw_, color=OI["orange"], ec=LN, lw=0.5, zorder=3)
for x0_, vals in ((-bw_ / 2 - 0.01, pi), (bw_ / 2 + 0.01, nu_star)):
    for j in range(2):
        ax.text(xs_[j] + x0_, vals[j] + 0.03, f"{vals[j]:.3f}", ha="center", va="bottom", fontsize=LAB, color=INK)
ax.set_xlim(-0.55, 1.55)
ax.set_ylim(0, 1.0)
ax.set_xticks(xs_)
ax.set_xticklabels(["", ""])             # the page sets "world j" and "U = ..." with KaTeX
ax.set_yticks([0, 0.5, 1.0])
ax.set_yticklabels(["0", "0.5", "1.0"])
ax.set_ylabel("weight", fontsize=BODY, labelpad=2)
despine(ax)
ax.patch.set_alpha(0)
# legend swatches (labels are in the page)
for k, (fc, ec) in enumerate(((GF, GE), (OI["orange"], LN))):
    cv.add_patch(Rectangle((59.0, T(49.0 + 4.4 * k) - 1.3), 3.2, 2.6, fc=fc, ec=ec, lw=0.5))

# ---- c: penalty and ball cap the shift -------------------------------------------------------
CX, CW, CTOP, CH = 104.0, 69.0, 56.0, 22.0
ax = mm_axes(fig, CX, T(CTOP + CH), CW, CH)
v2 = np.linspace(0.5 + 1e-9, 1 - 1e-9, 400)
nus = np.stack([1 - v2, v2], 1)
mean_u = nus @ U
pen = mean_u + (nus * np.log(nus / pi)).sum(1) / eta
ax.plot(v2, mean_u, color=LN, lw=1.0, ls=(0, (3, 2)), zorder=2)
ax.plot(v2, pen, color=OI["blue"], lw=1.25, zorder=3)
ax.plot([nu_star[1]], [U_ent], "o", color=OI["vermillion"], ms=4.5, zorder=5)
ax.plot([nu_star[1]], [mean_star], "D", color=OI["vermillion"], mfc="white", ms=4.2, zorder=5)
ax.plot([nu_ex[1]], [float(nu_ex @ U)], "s", color=OI["green"], ms=4.2, zorder=5)
ax.set_xlim(0.5, 1.0)
ax.set_ylim(0.25, 0.72)
ax.set_xticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
ax.set_yticks([0.3, 0.5, 0.7])
ax.set_ylabel("utility", fontsize=BODY, labelpad=2)
despine(ax)
ax.patch.set_alpha(0)
# legend glyphs: two columns, three rows (labels are in the page)
LX0, LT0, DX, DY = 100.0, 43.5, 34.0, 3.9
glyphs = [(dict(color=LN, lw=1.0, ls=(0, (3, 2))), 0, 0), (dict(color=OI["blue"], lw=1.25), 0, 1),
          (dict(color=OI["vermillion"], marker="o", ms=4.5), 0, 2),
          (dict(color=OI["vermillion"], marker="D", mfc="white", ms=4.2), 1, 0),
          (dict(color=OI["green"], marker="s", ms=4.2), 1, 1)]
for sty, col, rw in glyphs:
    xx, yy = LX0 + DX * col, T(LT0 + DY * rw)
    if "marker" in sty:
        cv.plot([xx + 2.5], [yy], ls="", **sty)
    else:
        cv.plot([xx, xx + 5], [yy, yy], **sty)

print(save_plot_layer(fig, "figS_risk_1"))
