"""Plot layer of fig_evidence (design E): record components with their four linking axes (a), the date axis of the
published panels (b), the number line of the fixed-horizon record (d). Same data and checks as
figures/alt/src/fig_evidence.py; the page (figs/fig_evidence.html) carries letters, bins, arrows, the level ladder (c)
and all labels.

Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_evidence.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

from scipy.stats import beta
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402  (also puts figures/src on sys.path)
import omni_style as O  # noqa: E402

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]
TOK = json.loads((HERE.parents[2] / "src" / "design_tokens_E.json").read_text(encoding="utf-8"))
FAM, COL = TOK["color"]["family"], TOK["color"]
LANDSCAPE = REPO / "manuscript" / "ledger" / "landscape.json"
OI = O.OI
BLUE, VERM = OI["blue"], OI["vermillion"]
LINE, RULE, SUB = COL["line"], COL["rule"], COL["sub"]
BODY, TITLE_PT, TICK = 6.2, 6.8, 6.0

W, H = 178.0, 143.802
fig, cv = new_plot_canvas(W, H)
Y = lambda t: H - t
XL, CW = 3.0, 83.25
XR = XL + CW + 6.0                      # 92.25


def axes_style(ax):
    ax.patch.set_alpha(0)
    ax.tick_params(length=2.0, width=0.5, labelsize=TICK, pad=1.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_linewidth(0.5)
    ax.set_yticks([])


STYLE = {"A1": "-", "A2": (0, (3.2, 2)), "A3": (0, (1, 1.8)), "A4": (0, (4.2, 1.5, 1, 1.5))}

# ================================================================== a: four leakage axes
RH, RG, GY, COMP_W = 7.0, 1.6, 5.0, 36.0
S = RH / 5.6                                            # dots of the alt layout were drawn for 5.6 mm rows
comps = [
    ([(4, 1.7), (13, 3.8), (22, 1.7), (31, 3.8)], [(0, 1, "A1"), (1, 2, "A2"), (2, 3, "A3"), (0, 2, "A4")]),
    ([(5, 3.6), (17, 1.7), (29, 3.6)], [(0, 1, "A4"), (1, 2, "A1"), (0, 2, "A3")]),
    ([(5, 1.7), (17, 3.8), (29, 1.7)], [(0, 1, "A3"), (1, 2, "A2"), (0, 2, "A1")]),
]
assert sum(len(dd) for dd, _ in comps) == 10
for i, (dots, edges) in enumerate(comps):
    yb = Y(GY + i * (RH + RG) + RH)
    box = FancyBboxPatch((XL + 0.6, yb + 0.6), COMP_W - 1.2, RH - 1.2, boxstyle="round,pad=0.6,rounding_size=0.6",
                         fc=FAM["grey"]["fill"], ec=FAM["grey"]["edge"], lw=0.5, zorder=2)
    box.set_gid(f"component-{i + 1}")
    cv.add_patch(box)
    for (p, q, ax_) in edges:
        (x0, y0), (x1, y1) = dots[p], dots[q]
        cv.plot([XL + x0, XL + x1], [yb + y0 * S, yb + y1 * S], color=LINE, lw=1.0, ls=STYLE[ax_], zorder=3,
                solid_capstyle="butt", dash_capstyle="butt")
    for (x0, y0) in dots:
        cv.plot([XL + x0], [yb + y0 * S], marker="o", ms=3.8, color=BLUE, mec="white", mew=0.5, zorder=4, ls="none")
KEY_T0 = GY + 3 * RH + 2 * RG + 3.4 + 5.8                # first key row (centre line)
for i, ax_ in enumerate(["A1", "A2", "A3", "A4"]):
    ky = Y(KEY_T0 + i * 3.9)
    cv.plot([XL + 0.3, XL + 7.0], [ky, ky], color=LINE, lw=1.0, ls=STYLE[ax_], solid_capstyle="butt", dash_capstyle="butt")

# ================================================================== b: temporal holdout against published cut-offs
iso = dt.date.fromisoformat
D0, D1, TSTAR = dt.date(2021, 1, 1), dt.date(2026, 1, 1), iso("2025-01-01")
ND = (D1 - D0).days
day = lambda dd: (dd - D0).days
ROWS = [
    dict(kind="pt", d=iso("2021-09-30")),                                   # Fromm et al., training cut-off
    dict(kind="bar", d0=iso("2023-01-13"), d=iso("2024-11-01")),            # FoldBench, deposit window
    dict(kind="pt", d=iso("2024-01-01")),                                   # Origin-1, training entries before
    dict(kind="open", d=iso("2025-03-31")),                                 # SNAC-DB, deposits up to
]
land = {e["system"]: e for e in json.loads(LANDSCAPE.read_text(encoding="utf-8"))}
cut = {c["what"]: c["date"] for c in land["Origin-1"]["cutoff_dates"]}
assert cut["training structures before"] == "2024-01-01" == ROWS[2]["d"].isoformat()
keyd = [r.get("d0", r["d"]) for r in ROWS]
assert keyd == sorted(keyd)
assert ROWS[1]["d0"] < ROWS[1]["d"] < TSTAR < ROWS[3]["d"]
PITCH, AXT = 8.6, 8.0
AXL, AXW = XR + 1.0, CW - 3.5
ax = O.mm_axes(fig, AXL, Y(AXT + 4 * PITCH), AXW, 4 * PITCH)
axes_style(ax)
ax.set_xlim(0, ND)
ax.set_ylim(4, 0)
ap = FAM["apricot"]
ax.axvspan(day(TSTAR), ND, color=ap["fill"], lw=0, zorder=0.3)
ax.axvline(day(TSTAR), color=ap["edge"], lw=1.2, zorder=1.5)
ax.text((day(TSTAR) + ND) / 2, 2.0, "temporal holdout", ha="center", va="center", rotation=90, color=ap["edge"],
        fontsize=TITLE_PT, fontweight="bold")
OPEN_DAYS = 9.0 / AXW * ND                                  # length of the open-ended arrow (9 mm)
for r_, r in enumerate(ROWS):
    y = r_ + 6.6 / PITCH
    ax.plot([0, ND], [y, y], color=RULE, lw=0.4, zorder=0.6)
    xe = day(r["d"])
    if r["kind"] == "bar":
        ax.plot([day(r["d0"]), xe], [y, y], color=BLUE, lw=2.0, solid_capstyle="butt", zorder=4)
        ax.plot([day(r["d0"]), xe], [y, y], ls="none", marker="o", ms=4.0, color=BLUE, mec="white", mew=0.5, zorder=5)
    elif r["kind"] == "open":
        ax.plot([xe - OPEN_DAYS, xe], [y, y], color=BLUE, lw=2.0, solid_capstyle="butt", zorder=4)
        ax.plot([xe - OPEN_DAYS], [y], ls="none", marker="<", ms=5.0, color=BLUE, mec=BLUE, mew=0.3, zorder=5)
        ax.plot([xe], [y], ls="none", marker="o", ms=4.0, color=BLUE, mec="white", mew=0.5, zorder=5)
    else:
        ax.plot([xe], [y], ls="none", marker="o", ms=4.0, color=BLUE, mec="white", mew=0.5, zorder=5)
ax.set_xticks([day(dt.date(yr, 1, 1)) for yr in range(2021, 2027)])
ax.set_xticklabels([str(yr) for yr in range(2021, 2027)])
ax.set_xlabel("Calendar year", fontsize=BODY, labelpad=2)

# ================================================================== d: a fixed-horizon evidence record (the number line)
n_fail, n_dom, alpha, ceiling = 18, 200, 0.05, 0.10
est = n_fail / n_dom
ub = float(beta.ppf(1 - alpha, n_fail + 1, n_dom - n_fail))
assert abs(est - 0.09) < 1e-12 and round(ub, 3) == 0.131 and ub > ceiling > est
NL0, NLW, AXH = XR + 8.0, 70.0, 15.0
T_AXIS = 93.0
ax2 = O.mm_axes(fig, NL0, Y(T_AXIS), NLW, AXH)
axes_style(ax2)
ax2.set_xlim(0, 0.20)
ax2.set_ylim(0, 1)
ax2.set_xticks([0, 0.05, 0.10, 0.15, 0.20])
ax2.set_xticklabels(["0", "0.05", "0.10", "0.15", "0.20"])
ax2.set_xlabel("Failure rate (proportion of domains)", fontsize=BODY, labelpad=2)
ax2.plot([ceiling] * 2, [0, 12.0 / AXH], color=OI["black"], lw=0.6, ls=(0, (4, 2)), zorder=2)
ax2.plot([est, ub], [0, 0], color=SUB, lw=0.8, zorder=3, clip_on=False)
ax2.plot([est], [0], ls="none", marker="o", ms=4.6, color=BLUE, mec="white", mew=0.5, zorder=5, clip_on=False)
ax2.plot([ub], [0], ls="none", marker="^", ms=5.0, color=VERM, mec="white", mew=0.5, zorder=5, clip_on=False)
print(json.dumps({"est": est, "ub": round(ub, 4), "nx_est": round(NL0 + est / 0.20 * NLW, 2), "nx_ceiling": round(NL0 + ceiling / 0.20 * NLW, 2),
                  "nx_ub": round(NL0 + ub / 0.20 * NLW, 2), "key_t0": KEY_T0}))
save_plot_layer(fig, "fig_evidence")
