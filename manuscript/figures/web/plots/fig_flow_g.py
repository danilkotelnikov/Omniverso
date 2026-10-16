"""Plot layer of fig_flow_g (grammar prototype). Panel b only: the (t_x, t_z) square with training times and the three sampling curves.

Same data as fig_flow.py (seed 20261011, Okabe-Ito); markers at u = 0, 0.25, 0.5, 1 on the candidate curve link the square to the frames of panel a.
Run from the repo root: py -3 -B manuscript/figures/web/plots/fig_flow_g.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as S  # noqa: E402

SEED = 20261011
OI = S.OI
GRAYPT = "#8A949F"
W, H = 178.0, 128.0
AX = dict(x=13.0, t=71.0, w=40.0, h=38.0)      # plot box: left, top (down from the top), width, height (mm); read by figs/fig_flow_g.html

tx_cand = lambda u: 2 * u - u ** 2                                   # noqa: E731
tz_cand = lambda u: u ** 2                                           # noqa: E731
tx_ref = lambda u: (1 - 10.0 ** (-2 * u)) / (1 - 10.0 ** (-2))       # noqa: E731
uu = np.linspace(0, 1, 401)
assert abs(tx_cand(0.25) - 0.4375) < 1e-15 and abs(tz_cand(0.25) - 0.0625) < 1e-15
assert abs(tx_cand(0.5) - 0.75) < 1e-15 and abs(tz_cand(0.5) - 0.25) < 1e-15
rng = np.random.default_rng(SEED)
tt = rng.uniform(0.0, 1.0, size=(400, 2))

fig, cv = new_plot_canvas(W, H)
ax = S.mm_axes(fig, AX["x"], H - AX["t"] - AX["h"], AX["w"], AX["h"])
ax.tick_params(labelsize=6.5, length=2.0, width=0.5, pad=1.5)
for s in ("left", "bottom"):
    ax.spines[s].set_color(S.LINE)
    ax.spines[s].set_linewidth(0.5)
ax.patch.set_alpha(0)
ax.scatter(tt[:, 0], tt[:, 1], s=2.0, color=GRAYPT, alpha=0.6, lw=0, zorder=1)
ax.plot(tx_cand(uu), tz_cand(uu), color=OI["blue"], lw=1.0, zorder=4)
ax.plot(tx_ref(uu), tz_cand(uu), color=OI["vermillion"], lw=1.0, ls=(0, (4, 2)), zorder=3)
ax.plot(uu, uu, color="black", lw=0.8, ls=(0, (1, 1.6)), zorder=2)
for u in (0.0, 0.25, 0.5, 1.0):
    ax.plot([tx_cand(u)], [tz_cand(u)], "o", color=OI["blue"], mec="white", mew=0.6, ms=4.2, zorder=6)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
ax.set_yticks([0, 0.5, 1], ["0", "0.5", "1"])
print(save_plot_layer(fig, "fig_flow_g"))
