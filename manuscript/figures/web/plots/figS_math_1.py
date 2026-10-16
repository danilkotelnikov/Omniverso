"""Plot layer of figS_math_1, design E (web kit). Panel c only: probability mass (bars) and density (area under a curve).

Same data and data colours as ../../alt/src/figS_math_1.py (Okabe-Ito). Axis titles, tick letters a and b, value
captions, the equations and the panel letters are drawn by the page (figs/figS_math_1.html) at the same millimetre
coordinates. Run from the repo root: py -3 -B manuscript/figures/web/plots/figS_math_1.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402

OI = S.OI
W, H = 178.0, 111.0
# plot boxes: left, top (down from the top of the figure), width, height (mm); limits in data units
P1 = dict(x=26.0, t=75.0, w=36.0, h=19.0, xl=(-0.6, 2.6), yl=(0.0, 0.9))
P2 = dict(x=112.0, t=75.0, w=50.0, h=19.0, xl=(-3.5, 3.5), yl=(0.0, 0.45))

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
    ax.set_yticks([])
    return ax


# probability mass of one amino-acid position
P = {"Ser": 0.7, "Gly": 0.2, "Ala": 0.1}
assert abs(sum(P.values()) - 1) < 1e-12
ax = axes(P1)
ax.bar(range(3), list(P.values()), color=OI["blue"], width=0.62)
for i, v in enumerate(P.values()):
    ax.text(i, v + 0.03, f"{v:.1f}", ha="center", va="bottom", fontsize=6.2)
ax.set_xticks(range(3), list(P))

# density and the area between a and b
a_, b_ = -1.0, 1.25
q = np.linspace(-3.2, 3.2, 400)
ax2 = axes(P2)
ax2.plot(q, norm.pdf(q), color=OI["black"], lw=1.0)
m = (q >= a_) & (q <= b_)
ax2.fill_between(q[m], norm.pdf(q[m]), color=OI["sky"], alpha=0.55, lw=0)
for v in (a_, b_):
    ax2.plot([v, v], [0, norm.pdf(v)], color=OI["black"], lw=0.5)
ax2.set_xticks([a_, b_], ["", ""])
print(save_plot_layer(fig, "figS_math_1"))
