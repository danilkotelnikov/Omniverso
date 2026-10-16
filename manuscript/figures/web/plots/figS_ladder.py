"""figS_ladder plot layer (design E): the two data plots of the plate, drawn at the millimetre coordinates of figs/figS_ladder.html.

a  one-sided exact (Clopper-Pearson) upper endpoint against the ceiling, n = 200, alpha = 0.05;
b  capital path E_t = product of the factors 1.2, 0.8, 1.1.
Both curves are computed here, never typed in (same code and values as alt/src/figS_ladder.py). Text that contains mathematics (axis labels,
tick labels with indices, the estimate label) is set in the page with KaTeX; plain numbers and words stay here.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_ladder.py
"""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as O  # noqa: E402

W, H = 178.0, 55.0                         # mm, page: figs/figS_ladder.html
OI = O.OI
INK, SUB, LINEC, GRID = "#111111", "#444444", "#222222", "#DADADA"
BODY = 6.2

# geometry shared with the page (mm; AX_*: bottom-left corner and size of the axes, y from the bottom edge)
A_X, A_Y, A_W, A_H = 14.5, H - 41.0, 66.0, 34.0         # panel a axes (top at t = 7)
B_X, B_Y, B_W, B_H = 103.0, H - 31.0, 40.0, 20.0        # panel b axes (top at t = 11)

fig, cv = new_plot_canvas(W, H)


def clean(ax):
    ax.set_facecolor("none")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(LINEC)
        ax.spines[s].set_linewidth(0.5)
    ax.tick_params(width=0.5, length=2.5, labelsize=6.0, colors=INK)


# ================================================================== a: worked decision
n, alpha, ceiling, k0 = 200, 0.05, 0.10, 18
ks = np.arange(0, 31)
upper = np.array([beta.ppf(1 - alpha, k + 1, n - k) for k in ks])
est = ks / n
assert abs(est[k0] - 0.09) < 1e-12 and round(upper[k0], 3) == 0.131
K_CLEAR = int(max(k for k in range(0, 60) if beta.ppf(1 - alpha, k + 1, n - k) <= ceiling))
assert K_CLEAR == 12                                                    # stated in the caption
ax = O.mm_axes(fig, A_X, A_Y, A_W, A_H)
clean(ax)
ax.plot(ks, upper, color=OI["vermillion"], lw=1.0, solid_capstyle="butt")
ax.plot(ks, est, color=OI["blue"], lw=1.0, ls=(0, (1, 1.2)), solid_capstyle="butt")
ax.axhline(ceiling, color=OI["black"], lw=0.6, ls=(0, (4, 2)))
ax.plot([k0, k0], [est[k0], upper[k0]], color=SUB, lw=0.5)
ax.plot([k0], [est[k0]], marker="o", ms=3.8, color=OI["blue"], mec="white", mew=0.4, zorder=5)
ax.plot([k0], [upper[k0]], marker="^", ms=4.4, color=OI["vermillion"], mec="white", mew=0.4, zorder=5)
ax.set_xlim(0, 30)
ax.set_ylim(0, 0.2)
ax.set_xticks([0, 10, 20, 30])
ax.set_yticks([0, 0.1, 0.2])
ax.set_yticklabels(["0", "0.10", "0.20"])
ax.set_ylabel("failure rate", labelpad=1.5, fontsize=BODY, color=INK)
ax.text(0.6, 0.107, "ceiling 0.10", fontsize=BODY, color=INK, va="bottom")
ax.text(0.8, 0.168, "upper endpoint", fontsize=BODY, color=OI["vermillion"], va="center", fontweight="bold")
ax.text(k0 + 0.9, est[k0] - 0.004, "0.09", fontsize=BODY, color=OI["blue"], ha="left", va="top")
ax.text(k0 - 0.9, upper[k0] + 0.005, "0.131", fontsize=BODY, color=OI["vermillion"], ha="right", va="bottom")

# ================================================================== b: sequential trace
factors = [1.2, 0.8, 1.1]
cap = np.cumprod([1.0] + factors)
assert abs(cap[3] - 1.056) < 1e-12 and abs(cap[2] - 0.96) < 1e-12
ax2 = O.mm_axes(fig, B_X, B_Y, B_W, B_H)
clean(ax2)
ax2.axhline(1.0, color=GRID, lw=0.8, zorder=0)
ax2.plot([0, 1, 2, 3], cap, color=OI["vermillion"], lw=1.0, marker="o", ms=3.6, mec="white", mew=0.4)
ax2.set_xlim(-0.35, 3.45)
ax2.set_ylim(0.8, 1.4)
ax2.set_xticks([0, 1, 2, 3])
ax2.set_xticklabels([])                                                 # t = 0 ... 3 with e_t: KaTeX in the page
ax2.set_yticks([0.8, 1.0, 1.2])
ax2.set_yticklabels(["0.8", "1.0", "1.2"])
for t_, off, va in ((1, 0.045, "bottom"), (2, -0.045, "top"), (3, 0.045, "bottom")):
    lab = f"{cap[t_]:.3f}" if t_ == 3 else f"{cap[t_]:g}"
    ax2.text(t_, cap[t_] + off, lab, fontsize=BODY, color=OI["vermillion"], ha="center", va=va)

save_plot_layer(fig, "figS_ladder")
print("K_CLEAR", K_CLEAR, "upper[18]", round(float(upper[k0]), 4), "cap", [round(float(c), 4) for c in cap])
