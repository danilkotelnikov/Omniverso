"""Plot layer of figS_uot_1 (design E): panel b (plan matrix and marginals) and panel c (objective terms).
Same data as alt/src/figS_uot_1.py. Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_uot_1.py
All geometry in millimetres; the page (web/figs/figS_uot_1.html) uses the same numbers."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
from omni_style import OI, despine, mm_axes  # noqa: E402


def kl(u, v):
    """Generalised KL, sum(u log(u/v) - u + v), with 0 log 0 = 0."""
    u, v = np.asarray(u, float).ravel(), np.asarray(v, float).ravel()
    t = np.where(u > 0, u * np.log(np.where(u > 0, u, 1.0) / v), 0.0)
    return float(np.sum(t - u + v))


mu_R = mu_E = np.array([0.5, 0.5])
C = np.array([[0.0, 2.0], [2.0, 0.0]])
G = np.array([[0.4, 0.0], [0.0, 0.3]])
rho, eps = 1.0, 0.1
row, col = G.sum(1), G.sum(0)
kl_row, kl_col = kl(row, mu_R), kl(col, mu_E)
kl_ref = kl(G, np.outer(mu_R, mu_E))
cost = float((G * C).sum())
terms = [("cost", cost), ("row KL", rho * kl_row), ("column KL", rho * kl_col), ("entropic", eps * kl_ref)]
total = sum(v for _, v in terms)
assert np.allclose(row, [0.4, 0.3]) and np.allclose(col, [0.4, 0.3])
assert f"{kl_row:.5f}" == "0.05749" and f"{kl_ref:.4f}" == "0.5427"
assert [f"{v:.5f}" for _, v in terms] == ["0.00000", "0.05749", "0.05749", "0.05427"]
assert f"{total:.5f}" == "0.16926"
mass = float(G.sum())
assert abs(mass - 0.7) < 1e-12 and abs((1 - row.sum()) - 0.3) < 1e-12

W, H = 178.0, 100.5
LN, INK = "#222222", "#111111"
BODY, LAB = 6.2, 5.8
fig, cv = new_plot_canvas(W, H)
T = lambda t: H - t            # distance from the top edge -> canvas y

# ---- b: plan matrix, row and column marginals ---------------------------------------------------
cell, gx, gt = 9.0, 20.0, 62.9
for i in range(2):
    for j in range(2):
        v = G[i, j]
        a = 0.6 * v / 0.4
        face = tuple(1 - a * (1 - c) for c in (0.0, 0.447, 0.698))     # white -> Okabe-Ito blue
        cv.add_patch(Rectangle((gx + j * cell, T(gt + (i + 1) * cell)), cell, cell, fc=face, ec=LN, lw=0.5, zorder=2))
        cv.text(gx + j * cell + cell / 2, T(gt + i * cell + 3.0), f"{v:.1f}", ha="center", va="center", fontsize=BODY,
                fontweight="bold", color=INK, zorder=4)
        cv.text(gx + j * cell + cell / 2, T(gt + i * cell + 6.6), f"C={C[i, j]:.0f}", ha="center", va="center", fontsize=BODY,
                color="#444444", zorder=4)
rx, rs = gx + 2 * cell + 5, 30.0
for i in range(2):
    yc = T(gt + i * cell + cell / 2)
    cv.add_patch(Rectangle((rx, yc - 2.2), rs * mu_R[i], 4.4, fc="white", ec=LN, lw=0.5, zorder=2))
    cv.add_patch(Rectangle((rx, yc - 2.2), rs * row[i], 4.4, fc=OI["blue"], ec=OI["blue"], lw=0.5, zorder=3))
    cv.text(rx + rs * 0.5 + 1.5, yc, f"{row[i]:.1f}", ha="left", va="center", fontsize=BODY, color=INK)
cs, ctop = 14.0, gt + 2 * cell + 2.0
for j in range(2):
    xc = gx + j * cell + cell / 2
    cv.add_patch(Rectangle((xc - 2.2, T(ctop + cs * mu_E[j])), 4.4, cs * mu_E[j], fc="white", ec=LN, lw=0.5, zorder=2))
    cv.add_patch(Rectangle((xc - 2.2, T(ctop + cs * col[j])), 4.4, cs * col[j], fc=OI["blue"], ec=OI["blue"], lw=0.5, zorder=3))
    cv.text(xc, T(ctop + cs * 0.5 + 2.4), f"{col[j]:.1f}", ha="center", va="center", fontsize=BODY, color=INK)

# ---- c: objective decomposition -------------------------------------------------------------------
CX, CW, CTOP, CH = 111.0, 52.0, 61.0, 24.0
ax = mm_axes(fig, CX, T(CTOP + CH), CW, CH)
labels = ["cost", "row KL", "column KL", "entropic", "total"]
starts, lens, run = [], [], 0.0
for _, v in terms:
    starts.append(run)
    lens.append(v)
    run += v
starts.append(0.0)
lens.append(total)
ypos = np.arange(5)[::-1]
for k in range(5):
    colr = OI["blue"] if k == 4 else OI["sky"]
    ax.barh(ypos[k], lens[k], left=starts[k], height=0.62, color=colr, ec=LN, lw=0.5, zorder=3)
    ax.text(starts[k] + lens[k] + 0.004, ypos[k], f"{lens[k]:.5f}", va="center", ha="left", fontsize=LAB, color=INK)
for k in range(3):
    ax.plot([starts[k] + lens[k]] * 2, [ypos[k] - 0.31, ypos[k + 1] + 0.31], color=LN, lw=0.5, zorder=2)
ax.plot([total, total], [ypos[3] - 0.31, ypos[4] + 0.31], color=LN, lw=0.5, zorder=2)
ax.set_yticks(ypos)
ax.set_yticklabels(labels)
ax.set_xlim(0, 0.2)
ax.set_xticks([0, 0.05, 0.10, 0.15, 0.20])
ax.set_xticklabels(["0", "0.05", "0.10", "0.15", "0.20"])
ax.set_ylim(-0.6, 4.6)
ax.set_xlabel("dimensionless objective contribution", fontsize=BODY, labelpad=2)
despine(ax)
ax.patch.set_alpha(0)

print(save_plot_layer(fig, "figS_uot_1"))
