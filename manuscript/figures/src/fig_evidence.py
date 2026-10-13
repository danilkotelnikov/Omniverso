"""fig_evidence (main Figure 8): evaluation design and evidence.

Brief: manuscript/ledger/fig_evidence-brief.md (layout intent); text: manuscript/sections/213-evaluation-design.md and
supplement S3 (manuscript/sections/s03-evidence-gates.md). Drawn at the final size, 178 mm wide, in millimetres.

Quantities computed or asserted here, never typed twice:
  - panel b dates: parsed as ISO dates; the Origin-1 training cut-off is checked against
    manuscript/ledger/landscape.json; the other three come from table tab_213_panels of section 213;
  - panel e: 18 / 200 = 0.09 and the one-sided 95 % exact upper bound Beta^-1(0.95; 19, 182) = 0.1305, 0.131.
Panels a and d are schematics. Panel e is a worked example, not a result.
Run with --draft to write a quick preview PNG to the scratch directory instead of the final files.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

from matplotlib.patches import FancyBboxPatch, Rectangle
from scipy.stats import beta

from omni_style import *  # noqa: F401,F403
import matplotlib._mathtext as _mt  # noqa: E402
_mt.SHRINK_FACTOR = 0.875    # mathtext scripts at 6.125 pt for 7 pt text (default factor 0.7 gives 4.9 pt; Word copy scales by 0.9, scripts about 5.5 pt)

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LANDSCAPE = REPO / "manuscript" / "ledger" / "landscape.json"
DRAFT = str(REPO / "manuscript" / "figures" / "out" / "fig_evidence_draft.png")
plt.rcParams["mathtext.cal"] = "Arial:italic"      # \mathcal letters as italic: the sans font has no script face

# ---------------------------------------------------------------- layout (mm, final size)
XL, CW = 1.5, 85.0
XR = XL + CW + 5.0
R1, R2, R3 = 47.0, 53.0, 54.5
GAP = 5.0
H = 1.5 + R1 + GAP + R2 + GAP + R3 + 1.8
Y1 = H - 1.5
Y2 = Y1 - R1 - GAP
Y3 = Y2 - R2 - GAP
fig, cv = new_canvas(W_FULL, H)
LH = 2.95                                   # line pitch of 7 pt text with line spacing 1.15

TEAL_E = ROLES["accepted"][1]
AMBER_E, AMBER_F = ROLES["optional"][1], ROLES["optional"][0]
BLUE, VERM = OI["blue"], OI["vermillion"]


# ---------------------------------------------------------------- helpers
def head(x, y, letter, title):
    panel_label(cv, letter, x, y)
    cv.text(x + 5, y - 0.4, title, fontsize=FS_HEAD, fontweight="bold", ha="left", va="top", color=TEXT)


def node(x, y, w, h, title, sub="", role="optional", dashed=True, lw=0.75):
    """Box with a bold title and normal sub-lines, both centred; overflow is checked by save()."""
    box(cv, x, y, w, h, role=role, dashed=dashed, lw=lw)
    nt, ns = title.count("\n") + 1, (sub.count("\n") + 1 if sub else 0)
    top = y + h / 2 + (nt + ns) * LH / 2
    t1 = cv.text(x + w / 2, top, title, fontsize=FS, fontweight="bold", ha="center", va="top", color=TEXT,
                 linespacing=1.15, zorder=3)
    t1._omni_box = (x, y, w, h)
    if sub:
        t2 = cv.text(x + w / 2, top - nt * LH - 0.1, sub, fontsize=FS, ha="center", va="top", color=TEXT2,
                     linespacing=1.15, zorder=3)
        t2._omni_box = (x, y, w, h)


def cell(x, y, w, h, s, ha="left", color=TEXT, bold=False, pad=1.2):
    """Single- or multi-line text inside a cell, overflow-checked."""
    tx = {"left": x + pad, "center": x + w / 2}[ha]
    t = cv.text(tx, y + h / 2, s, fontsize=FS, ha=ha, va="center", color=color, linespacing=1.15,
                fontweight="bold" if bold else "normal", zorder=3)
    t._omni_box = (x, y, w, h)
    return t


STYLE = {"A1": "-", "A2": (0, (3.2, 2)), "A3": (0, (1, 1.8)), "A4": (0, (4.2, 1.5, 1, 1.5))}

# ================================================================== a: four leakage axes
head(XL, Y1, "a", "Four axes join records into components")
ch, cg = 5.6, 1.2
gy = Y1 - 6.0
comp_w = 36.0
comps = [  # dots (x, y) in the component box, edges (i, j, axis)
    ([(4, 1.7), (13, 3.8), (22, 1.7), (31, 3.8)], [(0, 1, "A1"), (1, 2, "A2"), (2, 3, "A3"), (0, 2, "A4")]),
    ([(5, 3.6), (17, 1.7), (29, 3.6)], [(0, 1, "A4"), (1, 2, "A1"), (0, 2, "A3")]),
    ([(5, 1.7), (17, 3.8), (29, 1.7)], [(0, 1, "A3"), (1, 2, "A2"), (0, 2, "A1")]),
]
assert sum(len(d) for d, _ in comps) == 10
for i, ((dots, edges), b) in enumerate(zip(comps, ["Training", "Calibration", "Test"])):
    yb = gy - ch - i * (ch + cg)
    box(cv, XL, yb, comp_w, ch, role="neutral", lw=0.6)
    for (p, q, ax_) in edges:
        (x0, y0), (x1, y1) = dots[p], dots[q]
        cv.plot([XL + x0, XL + x1], [yb + y0, yb + y1], color=LINE, lw=1.0, ls=STYLE[ax_], zorder=3,
                solid_capstyle="butt", dash_capstyle="butt")
    for (x0, y0) in dots:
        cv.plot([XL + x0], [yb + y0], marker="o", ms=3.8, color=ROLES["input"][1], mec="white", mew=0.5,
                zorder=4, ls="none")
    arrow(cv, (XL + comp_w, yb + ch / 2), (XL + 54.0, yb + ch / 2), head=3.5)
    box(cv, XL + 54.0, yb, CW - 54.0, ch, b, role="neutral", bold=True)
gbot = gy - 3 * ch - 2 * cg
text(cv, XL + CW / 2, gbot - 3.0, "Component goes wholly to one bin.", ha="center", bold=True)
keys = [("A1", "antigen sequence", "identity \u2265 40%, coverage \u2265 80%"),
        ("A2", "antigen structure", "TM-score \u2265 0.50, coverage \u2265 80%"),
        ("A3", "epitope residues", "Jaccard \u2265 0.30 on 4.5 \u00c5 contacts"),
        ("A4", "CDR-H3", "identity \u2265 80%, coverage \u2265 80%")]
ky0 = gbot - 8.6
for i, (ax_, name, thr) in enumerate(keys):
    ky = ky0 - i * 3.7
    cv.plot([XL + 0.3, XL + 7.0], [ky, ky], color=LINE, lw=1.0, ls=STYLE[ax_], solid_capstyle="butt",
            dash_capstyle="butt")
    text(cv, XL + 9.0, ky, ax_, bold=True)
    text(cv, XL + 14.0, ky, name)
    text(cv, XL + 38.0, ky, thr)
A_BOTTOM = ky0 - 3 * 3.7 - 1.6

# ================================================================== b: temporal holdout against published cut-offs
head(XR, Y1, "b", "Published panels sit on different dates")
D0, D1, TSTAR = dt.date(2021, 1, 1), dt.date(2026, 1, 1), dt.date.fromisoformat("2025-01-01")
BX0, BX1 = XR + 32.0, XR + 83.0


def bx(d):
    return BX0 + (d - D0).days / (D1 - D0).days * (BX1 - BX0)


iso = dt.date.fromisoformat
# dates of table tab_213_panels in section 213 (same order as the table, in time order of the first date)
ROWS = [
    dict(name="Fromm et al.", kind="pt", d=iso("2021-09-30"), l2="training cut-off, all methods: 2021-09-30"),
    dict(name="FoldBench", kind="bar", d0=iso("2023-01-13"), d=iso("2024-11-01"),
         l2="target deposit window: 2023-01-13 to 2024-11-01"),
    dict(name="Origin-1", kind="pt", d=iso("2024-01-01"), l2="training entries released before 2024-01-01"),
    dict(name="SNAC-DB", kind="open", d=iso("2025-03-31"), l2="public benchmark deposits up to 2025-03-31"),
]
land = {e["system"]: e for e in json.loads(LANDSCAPE.read_text(encoding="utf-8"))}
cut = {c["what"]: c["date"] for c in land["Origin-1"]["cutoff_dates"]}
assert cut["training structures before"] == "2024-01-01" == ROWS[2]["d"].isoformat()
key = [r.get("d0", r["d"]) for r in ROWS]
assert key == sorted(key)
assert ROWS[1]["d0"] < ROWS[1]["d"] < TSTAR < ROWS[3]["d"]

PITCH_B = 7.4
rows_top = Y1 - 8.6
rows_bot = rows_top - PITCH_B * len(ROWS)
axis_y = rows_bot - 0.2
cv.add_patch(Rectangle((bx(TSTAR), axis_y), BX1 - bx(TSTAR), rows_top - axis_y + 0.8, fc=AMBER_F, ec="none", zorder=0.3))
cv.plot([bx(TSTAR)] * 2, [axis_y, rows_top + 0.8], color=AMBER_E, lw=2.0, solid_capstyle="butt", zorder=1.5)
text(cv, XR + CW, Y1 - 5.8, "T* = 2025-01-01", ha="right", bold=True)
text(cv, (bx(TSTAR) + BX1) / 2 + 1.4, rows_top - 0.6, "temporal holdout", ha="center", va="top", color=AMBER_E,
     bold=True, rot=90)
yy = rows_top
for r in ROWS:
    y1 = yy - 1.9
    text(cv, XR + 0.3, y1, r["name"], bold=True)
    text(cv, XR + 0.3, y1 - LH, r["l2"], color=TEXT2)
    cv.plot([BX0, BX1], [y1, y1], color=GRID, lw=0.5, zorder=0.6)
    xe = bx(r["d"])
    if r["kind"] == "bar":
        cv.plot([bx(r["d0"]), xe], [y1, y1], color=BLUE, lw=2.4, solid_capstyle="butt", zorder=4)
        cv.plot([bx(r["d0"]), xe], [y1, y1], ls="none", marker="o", ms=4.0, color=BLUE, mec="white", mew=0.5, zorder=5)
    elif r["kind"] == "open":
        cv.plot([xe - 9.0, xe], [y1, y1], color=BLUE, lw=2.4, solid_capstyle="butt", zorder=4)
        cv.plot([xe - 9.0], [y1], ls="none", marker="<", ms=5.0, color=BLUE, mec=BLUE, mew=0.3, zorder=5)
        cv.plot([xe], [y1], ls="none", marker="o", ms=4.0, color=BLUE, mec="white", mew=0.5, zorder=5)
    else:
        cv.plot([xe], [y1], ls="none", marker="o", ms=4.0, color=BLUE, mec="white", mew=0.5, zorder=5)
    yy -= PITCH_B
line(cv, (BX0, axis_y), (BX1, axis_y), color=LINE, lw=0.75)
for yr in range(2021, 2027):
    xt = bx(dt.date(yr, 1, 1))
    line(cv, (xt, axis_y), (xt, axis_y - 1.3), color=LINE, lw=0.75)
    text(cv, xt, axis_y - 3.3, str(yr), ha="center", fs=FS_TICK)
text(cv, (BX0 + BX1) / 2, axis_y - 6.4, "Calendar year", ha="center")
B_BOTTOM = axis_y - 7.8

# ================================================================== c: what a comparison must name
head(XL, Y2, "c", "A published number comes with its protocol")
cols = [(XL, 26.0), (XL + 27.0, 34.0), (XL + 62.0, 23.0)]
hh = 4.6
hy = Y2 - 5.4 - hh
for (cx, cw), (t_, role) in zip(cols, [("Item", "neutral"), ("Published number", "input"), ("This work", "neutral")]):
    box(cv, cx, hy, cw, hh, role=role, lw=0.75)
    cell(cx, hy, cw, hh, t_, ha="center", bold=True)
table = [
    ("Target set", "targets and selection rule", "none"),
    ("Cut-off date", "test and training cut-offs", "T* = 2025-01-01"),
    ("Designs per target", "generated and scored", "none"),
    ("Judge model", "model, version, cut-off", "none"),
    ("Success definition", "metric, threshold, unit", "none"),
]
rp, rh = 5.2, 4.5
ry = hy - 1.0
for i, row in enumerate(table):
    yb = ry - i * rp - rh
    for j, ((cx, cw), s_) in enumerate(zip(cols, row)):
        if j == 0:
            cell(cx, yb, cw, rh, s_, bold=True, pad=0.3)
        else:
            box(cv, cx, yb, cw, rh, role="input" if j == 1 else "neutral", lw=0.5)
            cell(cx, yb, cw, rh, s_)
by = ry - 5 * rp + (rp - rh) - 1.8
node(XL, by - 8.4, CW, 8.4, "Panels are not matched.", "No claim of equal accuracy or superiority.", role="neutral",
     dashed=False, lw=1.8)
text(cv, XL + 0.3, by - 11.8, "A difference in any item is stated beside the number.", color=TEXT2)
C_BOTTOM = by - 13.4

# ================================================================== d: six validation levels
head(XR, Y2, "d", "A claim needs its matching level")
RAIL = XR + 0.8
BX_ = XR + 3.4
NW = 20.0
TX_ = XR + 26.0
levels = [   # bottom to top: name, evidence, base-model coverage, role, dashed
    ("Algebra", "derivations and numerical fixtures", "shapes, masks, units, parameter counts", "accepted", False),
    ("Component", "cluster-disjoint examples, named gates", "", "optional", True),
    ("Interface", "cross-module fixtures", "in part: shard reader", "accepted", False),
    ("System", "replayed campaign, complete artefacts", "in part: resume, run record", "accepted", False),
    ("External", "independent complexes, panels, assay units", "", "optional", True),
    ("Experimental", "predeclared laboratory protocols", "not in this work", "neutral", True),
]
RH, DG = 5.8, 0.55


def bracket(y_top, y_bot):
    line(cv, (RAIL, y_top), (RAIL, y_bot), color=LINE, lw=0.9)
    line(cv, (RAIL, y_top), (RAIL + 1.5, y_top), color=LINE, lw=0.9)
    line(cv, (RAIL, y_bot), (RAIL + 1.5, y_bot), color=LINE, lw=0.9)


yy = Y2 - 4.8
text(cv, BX_, yy - 1.2, "experimental release", color=TEXT2, bold=True)
yy -= 3.0
exp_top = yy
layout = {5: (yy - RH, RH)}
yy -= RH + DG
exp_bot = yy + DG
text(cv, BX_, yy - 1.2, "computational nomination", color=TEXT2, bold=True)
yy -= 3.2
nom_top = yy + 0.2
for idx in (4, 3, 2, 1, 0):
    layout[idx] = (yy - RH, RH)
    yy -= RH + DG
nom_bot = layout[0][0]
bracket(exp_top, exp_bot)
bracket(nom_top, nom_bot)
for idx, (name, unit, status, role, dashed) in enumerate(levels):
    yb, h = layout[idx]
    face, edge = ROLES[role]
    patch = box(cv, BX_, yb, NW, h, role=role, dashed=dashed, lw=1.1 if role == "accepted" else 0.9)
    t = cv.text(BX_ + NW / 2, yb + h / 2, name, fontsize=FS, fontweight="bold", ha="center", va="center", color=TEXT,
                zorder=3)
    t._omni_box = (BX_, yb, NW, h)
    area = (BX_, yb - 0.3, XR + CW - BX_, h + 0.6)
    if status:
        t1 = cv.text(TX_, yb + h / 2 + 0.2, unit, fontsize=FS, ha="left", va="bottom", color=TEXT, zorder=3)
        t2 = cv.text(TX_, yb + h / 2 - 0.2, status, fontsize=FS, ha="left", va="top", zorder=3,
                     color=edge if role != "neutral" else TEXT2, fontweight="bold")
        for t_ in (t1, t2):
            t_._omni_box = area
    else:
        t1 = cv.text(TX_, yb + h / 2, unit, fontsize=FS, ha="left", va="center", color=TEXT, zorder=3)
        t1._omni_box = area
ly = nom_bot - 3.0
for x0, role, dsh, lab in ((BX_, "accepted", False, "base model"), (BX_ + 28.0, "optional", True, "full system")):
    face, edge = ROLES[role]
    cv.add_patch(FancyBboxPatch((x0, ly - 1.6), 3.2, 3.2, boxstyle="round,pad=0,rounding_size=0.6", fc=face, ec=edge,
                                lw=0.9, ls=(0, (3, 2)) if dsh else "-"))
    text(cv, x0 + 4.6, ly, lab)
D_BOTTOM = ly - 1.8

# ================================================================== e: a fixed-horizon evidence record
head(XL, Y3, "e", "The record is fixed before any outcome")
tiles = [(r"$\mathcal{P}_k$", "population,\nsampling rule"), (r"$\mathcal{U}_k$", "independent\nunit"),
         (r"$n_k$", "committed\ncount"), (r"$T_k$", "statistic"),
         (r"$I_k$", "interval\nmethod"), (r"$\alpha_k$", "error level"),
         (r"$\tau_k$", "threshold,\ndirection"), (r"$\mathcal{M}_{\mathrm{mult},k}$", "multiplicity\nrule")]
TW, th, tg = 20.5, 9.6, 1.0
ty0 = Y3 - 5.4
for i, (sym, words) in enumerate(tiles):
    tx = XL + (i % 4) * (TW + tg)
    tyb = ty0 - th - (i // 4) * (th + tg)
    node(tx, tyb, TW, th, sym, words, role="neutral", dashed=False)
ty_end = ty0 - 2 * th - tg

n_fail, n_dom, alpha, ceiling = 18, 200, 0.05, 0.10
est = n_fail / n_dom
ub = float(beta.ppf(1 - alpha, n_fail + 1, n_dom - n_fail))
assert abs(est - 0.09) < 1e-12 and round(ub, 3) == 0.131 and ub > ceiling > est
NL0, NL1 = XL + 5.0, XL + 70.0


def nx(v):
    return NL0 + v / 0.20 * (NL1 - NL0)


nl_y = ty_end - 12.8
line(cv, (NL0, nl_y), (NL1, nl_y), color=LINE, lw=0.75)
for v in (0, 0.05, 0.10, 0.15, 0.20):
    line(cv, (nx(v), nl_y), (nx(v), nl_y - 1.3), color=LINE, lw=0.75)
    text(cv, nx(v), nl_y - 3.3, "0" if v == 0 else f"{v:.2f}", ha="center", fs=FS_TICK)
text(cv, (NL0 + NL1) / 2, nl_y - 6.3, "Failure rate (proportion of domains)", ha="center")
cv.plot([nx(ceiling)] * 2, [nl_y, nl_y + 10.0], color=OI["black"], lw=0.9, ls=(0, (4, 2)), zorder=2)
text(cv, nx(ceiling) + 1.2, nl_y + 8.6, "ceiling 0.10", ha="left")
cv.plot([nx(est), nx(ub)], [nl_y, nl_y], color=TEXT2, lw=0.8, zorder=3)
cv.plot([nx(est)], [nl_y], ls="none", marker="o", ms=4.6, color=BLUE, mec="white", mew=0.5, zorder=5)
cv.plot([nx(ub)], [nl_y], ls="none", marker="^", ms=5.0, color=VERM, mec="white", mew=0.5, zorder=5)
text(cv, nx(est) - 2.0, nl_y + 5.0, "point estimate 0.09\n18 failures in 200 domains", ha="right", color=BLUE)
text(cv, nx(ub) + 1.8, nl_y + 3.4, "one-sided 95% exact\nupper bound 0.131", ha="left", color=VERM)
vy = nl_y - 8.9
node(XL, vy - 7.2, CW, 7.2, "Upper bound above ceiling: gate fails.",
     "Beta quantile 0.95, parameters 19 and 182", role="neutral", dashed=False, lw=1.4)
E_BOTTOM = vy - 7.2

# ================================================================== f: the claim boundary
head(XR, Y3, "f", "Proxies rank or quarantine; no assay claims")
MID = XR + CW / 2
colw = 41.0
text(cv, MID, Y3 - 6.4, "claim boundary", ha="center", bold=True)
fy = Y3 - 8.4
box(cv, XR, fy - 5.6, colw, 5.6, "Computational proxies", role="optional", dashed=True, bold=True)
box(cv, XR + CW - colw, fy - 5.6, colw, 5.6, "Assay-family claims", role="neutral", dashed=True, bold=True)
text(cv, XR + 0.3, fy - 9.6, "rank or quarantine\ninside endpoint scope", color=TEXT2)
text(cv, XR + CW - colw + 0.3, fy - 9.6, "none made in this work", color=TEXT2)
left_items = ["pose score", "contact calibration", "humanness score", "predicted MHC-II rank",
              "generic polyreactivity prediction"]
right_items = ["binding", "affinity", "specificity", "immunogenicity", "aggregation", "developability"]
PITCH = 3.9
iy0 = fy - 15.4
for k, s_ in enumerate(left_items):
    text(cv, XR + 0.8, iy0 - k * PITCH, s_)
for k, s_ in enumerate(right_items):
    text(cv, XR + CW - colw + 0.8, iy0 - k * PITCH, s_)
f_items_bot = iy0 - 5 * PITCH - 2.0
line(cv, (MID, Y3 - 8.4), (MID, f_items_bot), color=TEXT, lw=2.4)
box(cv, XR, f_items_bot - 6.2, CW, 5.4, "Computational results only. No wet-lab step.", role="neutral", dashed=False,
    bold=True)
F_BOTTOM = f_items_bot - 6.2

print("used heights (mm): a", round(Y1 - A_BOTTOM, 1), "b", round(Y1 - B_BOTTOM, 1), "c", round(Y2 - C_BOTTOM, 1),
      "d", round(Y2 - D_BOTTOM, 1), "e", round(Y3 - E_BOTTOM, 1), "f", round(Y3 - F_BOTTOM, 1), "| H", round(H, 1),
      "| row heights", R1, R2, R3)

if "--draft" in sys.argv:
    for p_ in check(fig):
        print("PROBLEM:", p_)
    fig.savefig(DRAFT, dpi=230)
    raise SystemExit(0)
rec = save(fig, "fig_evidence", __file__, seed=None, inputs=[str(LANDSCAPE)],
           notes="Schematic of the evaluation design; panel e is a calculated worked example; "
                 "panel b plots dates reported by the sources.")
print(rec["size_mm"], rec["layout_problems"])
