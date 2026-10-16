"""Plot layer of figS_risk_2 (design E): panel d (marginal gain curves). Same data as alt/src/figS_risk_2.py.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_risk_2.py
All geometry in millimetres; the page (web/figs/figS_risk_2.html) uses the same numbers."""
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))
import numpy as np  # noqa: E402
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
from omni_style import OI, despine, mm_axes  # noqa: E402

# ---- calculation (as in alt/src/figS_risk_2.py) ----------------------------------------------
P = {"A": np.array([0.8, 0.1]), "B": np.array([0.2, 0.7]), "C": np.array([0.5, 0.5])}
w = np.array([1.0, 1.0])
Fcov = lambda s: float(sum(w * np.log(1 + sum((P[k] for k in s), np.zeros(2)))))
assert f"{Fcov('B'):.3f}" == "0.713" and f"{Fcov('A'):.3f}" == "0.683"
assert f"{Fcov('AB') - Fcov('A'):.3f}" == "0.598"
pairs = {"".join(c): Fcov(c) for c in combinations("ABC", 2)}
assert [f"{pairs[k]:.3f}" for k in ("AB", "AC", "BC")] == ["1.281", "1.303", "1.319"]
gain = lambda p_j, S: np.log(1 + p_j / (1 + S))
assert abs(sum(gain(P["B"][j], P["A"][j]) for j in range(2)) - (Fcov("AB") - Fcov("A"))) < 1e-12

W, H = 178.0, 97.5
BODY = 6.2
fig, cv = new_plot_canvas(W, H)
T = lambda t: H - t            # distance from the top edge -> canvas y

AX, AW, ATOP, AH = 13.0, 68.0, 12.0, 25.0
ax = mm_axes(fig, AX, T(ATOP + AH), AW, AH)
S = np.linspace(0, 1.4, 200)
for j, (c_, nm) in enumerate(((OI["blue"], "Target 1"), (OI["vermillion"], "Target 2"))):
    ax.plot(S, gain(P["B"][j], S), color=c_, lw=1.25, ls="-" if j == 0 else (0, (4, 2)))
    ax.plot([0], [gain(P["B"][j], 0)], "o", color=c_, mfc="white", ms=4.5, zorder=4, clip_on=False)
    ax.plot([P["A"][j]], [gain(P["B"][j], P["A"][j])], "o", color=c_, ms=4.5, zorder=4)
    ax.text(1.4, gain(P["B"][j], 1.4) + 0.025, nm, color=c_, ha="right", va="bottom", fontsize=BODY)
ax.set_xlim(0, 1.4)
ax.set_ylim(0, 0.6)
ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4])
ax.set_xticklabels(["0", "0.2", "0.4", "0.6", "0.8", "1.0", "1.2", "1.4"])
ax.set_yticks([0, 0.2, 0.4, 0.6])
ax.set_yticklabels(["0", "0.2", "0.4", "0.6"])
ax.set_ylabel("gain of B", fontsize=BODY, labelpad=2)
despine(ax)
ax.patch.set_alpha(0)

print(save_plot_layer(fig, "figS_risk_2"))
