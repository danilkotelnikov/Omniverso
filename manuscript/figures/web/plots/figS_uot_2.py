"""Plot layer of figS_uot_2 (design E): panel e (mass correction curve) and panel f (interface art, epitope bars).
Same data as alt/src/figS_uot_2.py; the art is omni_art.interface_contact with palette E.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_uot_2.py
All geometry in millimetres; the page (web/figs/figS_uot_2.html) uses the same numbers. Anchors of the art are printed."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
from omni_style import OI, despine, mm_axes  # noqa: E402
import omni_art as A  # noqa: E402
from omni_diagram import Diagram  # noqa: E402

SRC = HERE.parents[2] / "src"
tokens_E = json.loads((SRC / "design_tokens_E.json").read_text(encoding="utf-8"))

# ---- calculation (as in alt/src/figS_uot_2.py) -----------------------------------------------
eps = 0.1
corr = lambda m_a, m_b, e=eps: e / 2 * (m_a - m_b) ** 2
assert abs(corr(1.0, 0.8) - 0.002) < 1e-12
n_ov, n_ep_only, n_ct_only = 6, 4, 2
n_epi, n_con = n_ov + n_ep_only, n_ov + n_ct_only         # 10 and 8
prec, cov = n_ov / n_con, n_ov / n_epi
f1 = 2 * n_ov / (2 * n_ov + n_ep_only + n_ct_only)
assert abs(f1 - 2 * prec * cov / (prec + cov)) < 1e-12 and f"{f1:.3f}" == "0.667"
assert (prec, cov) == (0.75, 0.6)

W, H = 178.0, 105.0
LN, INK = "#222222", "#111111"
BODY = 6.2
fig, cv = new_plot_canvas(W, H)
d = Diagram(cv, tokens_E)
A.use_palette("E")
T = lambda t: H - t            # distance from the top edge -> canvas y

# ---- e: mass correction ---------------------------------------------------------------------------
EX, EW, ETOP, EH = 110.0, 63.0, 8.0, 36.0
ax = mm_axes(fig, EX, T(ETOP + EH), EW, EH)
m_b = np.linspace(0.4, 1.6, 241)
ax.plot(m_b, corr(1.0, m_b), color=OI["blue"], lw=1.25)
ax.plot([0.8], [corr(1.0, 0.8)], "o", color=OI["vermillion"], ms=4.5, zorder=4, clip_on=False)
ax.set_xlim(0.4, 1.6)
ax.set_ylim(0, 0.02)
ax.set_xticks([0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6])
ax.set_yticks([0, 0.01, 0.02])
ax.set_yticklabels(["0", "0.01", "0.02"])
ax.set_ylabel("correction", fontsize=BODY, labelpad=2)
despine(ax)
ax.patch.set_alpha(0)
px, pt = EX + (0.8 - 0.4) / 1.2 * EW, ETOP + EH - 0.002 / 0.02 * EH
print("e point x, t:", round(px, 2), round(pt, 2))

# ---- f: interface art and epitope bars ---------------------------------------------------------
F0 = 67.5
AX0, AW = 18.0, 46.0
ART_H = A.ASPECT["interface_contact"] * AW
A_TOP = F0 + 4.0
cap = {}                                              # read the epitope patch and the fit of the art (private helpers of omni_art)
_fit0, _items0 = A._fit, A._antigen_items
A._fit = lambda *a, **k: (lambda r: (cap.__setitem__("f", r[1]), r)[1])(_fit0(*a, **k))
A._antigen_items = lambda *a, **k: (lambda r: (cap.__setitem__("patch", r[1]), r)[1])(_items0(*a, **k))
anch = A.interface_contact(d, AX0, T(A_TOP + ART_H), AW)
A._fit, A._antigen_items = _fit0, _items0
ep = cap["f"](__import__("numpy").array(A._rep(cap["patch"])))
anch["epitope"] = (float(ep[0]), float(ep[1]))
pb = cap["patch"].bounds
pa, pc = cap["f"](__import__("numpy").array([pb[0], pb[1]])), cap["f"](__import__("numpy").array([pb[2], pb[3]]))
print("epitope patch bbox x:", round(float(pa[0]), 2), round(float(pc[0]), 2), "t:", round(H - float(pc[1]), 2), round(H - float(pa[1]), 2))
print("art box t", A_TOP, "to", round(A_TOP + ART_H, 2), "anchors (x, t):",
      {k: (round(v[0], 2), round(H - v[1], 2)) for k, v in anch.items()})
u, bx, bar_h = 6.0, 74.0, 4.6
t_b1, t_b2 = F0 + 9.5, F0 + 20.0
segs = [(bx, n_ep_only, OI["sky"], t_b1), (bx + u * n_ep_only, n_ov, OI["green"], t_b1),
        (bx + u * n_ep_only, n_ov, OI["green"], t_b2), (bx + u * (n_ep_only + n_ov), n_ct_only, OI["orange"], t_b2)]
for x_, n_, c_, t_ in segs:
    cv.add_patch(Rectangle((x_, T(t_ + bar_h)), u * n_, bar_h, fc=c_, ec=LN, lw=0.5, zorder=2))
    cv.text(x_ + u * n_ / 2, T(t_ + bar_h / 2), str(n_), ha="center", va="center", fontsize=BODY, fontweight="bold",
            color=INK, zorder=4)
for k, c_ in enumerate((OI["green"], OI["sky"], OI["orange"])):                 # legend swatches; labels are in the page
    cv.add_patch(Rectangle((152, T(F0 + 9.2 + 3.8 * k + 1.4)), 2.8, 2.8, fc=c_, ec=LN, lw=0.5))

print(save_plot_layer(fig, "figS_uot_2"))
