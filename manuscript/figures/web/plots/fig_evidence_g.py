"""Plot layer of fig_evidence_g (grammar G, type ladder of 2026-10-16 evening): the evaluation design drawn as three pictures.

a  the toy component graph: ten records, four link axes A1 to A4 written on the links, three components that each go wholly to one bin
b  a date matrix: the time split of this work (one bar cut at T*) and four published panels, one named vertical rule
c  the exact upper bound against the number of failures, with the ceiling as reference line (worked example)

Data and checks are those of figures/alt/src/fig_evidence.py (ten records; ISO dates, Origin-1 date against landscape.json;
18/200 = 0.09 and Beta^-1(0.95; 19, 182) = 0.1305) and of panel a of figS_ladder (bound against k = 0..30 for n = 200,
12 failures as the largest count that clears the ceiling). Everything is drawn in millimetres on one canvas; the page
(figs/fig_evidence_g.html) carries letters, names, labels with maths and arrows, with the same constants.
Colours: design-E family fills and edges, ink, rule and guide of design_tokens_E.json, Okabe-Ito blue and vermillion; no other hex.
Type in this layer: 7 pt link labels, 6.5 pt dates and ticks (matplotlib renders 6.55 and 7.05 so that the PDF is not under the floor).

Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_evidence_g.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
from scipy.stats import beta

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
INK, LINE, RULE, GUIDE = COL["ink"], COL["line"], COL["rule"], COL["guide"]
GREY, HOLD = FAM["grey"], FAM["violet"]     # grey: training, calibration; violet: temporal holdout and the test bin
LBL, TCK = 7.05, 6.55                         # pt: labels, ticks and dates (ladder: 7 and 6.5)

W, H = 178.0, 126.5
fig, cv = new_plot_canvas(W, H)
Y = lambda t: H - t           # top-down mm -> canvas y


def txt(x, t, s, fs=TCK, color=INK, ha="left", va="center", bold=False, **kw):
    return cv.text(x, Y(t), s, fontsize=fs, color=color, ha=ha, va=va, fontweight="bold" if bold else "normal", **kw)


def seg(x0, t0, x1, t1, color=LINE, lw=0.5, ls="-", z=3, cap="butt", alpha=1.0):
    cv.plot([x0, x1], [Y(t0), Y(t1)], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle=cap, dash_capstyle=cap, alpha=alpha)


def card(x, t, w, h, fam, z=1, lw=0.5):
    r = 1.2
    cv.add_patch(FancyBboxPatch((x + r, Y(t + h) + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r},rounding_size={r}",
                                fc=fam["fill"], ec=fam["edge"], lw=lw, zorder=z))


def dot(x, t, r=2.0, fc=BLUE, ec="white", lw=0.5, z=4):
    cv.add_patch(Circle((x, Y(t)), r, fc=fc, ec=ec, lw=lw, zorder=z))


# ================================================================== a: components (the toy graph of the alt script)
GL = 1.5
A_T0, A_H, A_G = 5.5, 18.0, 4.5
COMP_W, BIN_X, BIN_W = 36.0, 45.5, 24.0
TOP, BOTT = 5.0, 13.4                        # record rows inside a card (top-down mm)
COMPS = [   # records (x, t) and links (i, j, axis): the same ten records and links as the alt script
    ([(5.0, BOTT), (15.0, TOP), (26.0, BOTT), (32.0, TOP)], [(0, 1, "A1"), (1, 2, "A2"), (2, 3, "A3"), (0, 2, "A4")]),
    ([(5.0, TOP), (18.0, BOTT), (31.0, TOP)], [(0, 1, "A4"), (1, 2, "A1"), (0, 2, "A3")]),
    ([(5.0, BOTT), (18.0, TOP), (31.0, BOTT)], [(0, 1, "A3"), (1, 2, "A2"), (0, 2, "A1")]),
]
assert sum(len(d) for d, _ in COMPS) == 10
for i, (nodes, links) in enumerate(COMPS):
    t0 = A_T0 + i * (A_H + A_G)
    card(GL, t0, COMP_W, A_H, GREY)
    for (p, q, ax_) in links:
        (x0, y0), (x1, y1) = nodes[p], nodes[q]
        seg(GL + x0, t0 + y0, GL + x1, t0 + y1, lw=0.8)
    for (p, q, ax_) in links:
        (x0, y0), (x1, y1) = nodes[p], nodes[q]
        cv.text(GL + (x0 + x1) / 2, Y(t0 + (y0 + y1) / 2), ax_, fontsize=LBL, color=INK, ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))
    card(BIN_X, t0, BIN_W, A_H, HOLD if i == 2 else GREY)       # the bin that receives the whole component, with the same records
    for k, (x, y) in enumerate(nodes):
        dot(GL + x, t0 + y)
        dot(BIN_X + 3.8 + k * 5.4, t0 + 12.2)

# ================================================================== b: the date matrix
RCX = 73.5                       # left edge of the right column
AXT, PITCH, NROW = 9.0, 11.5, 5
X0, X1 = 97.0, 172.3             # date axis, 2021-01-01 to 2027-01-01
iso = dt.date.fromisoformat
D0, D1, TSTAR = dt.date(2021, 1, 1), dt.date(2027, 1, 1), iso("2025-01-01")
ND = (D1 - D0).days
xd = lambda d: X0 + (d - D0).days / ND * (X1 - X0)
ROWS = [   # kind, end date, start date (checked below)
    ("pt", iso("2021-09-30"), None),      # Fromm et al.
    ("bar", iso("2024-11-01"), iso("2023-01-13")),   # FoldBench
    ("pt", iso("2024-01-01"), None),      # Origin-1
    ("open", iso("2025-03-31"), None),    # SNAC-DB
]
land = {e["system"]: e for e in json.loads(LANDSCAPE.read_text(encoding="utf-8"))}
cut = {c["what"]: c["date"] for c in land["Origin-1"]["cutoff_dates"]}
assert cut["training structures before"] == "2024-01-01" == ROWS[2][1].isoformat()
keyd = [r[2] or r[1] for r in ROWS]
assert keyd == sorted(keyd)
assert ROWS[1][2] < ROWS[1][1] < TSTAR < ROWS[3][1]
XT = xd(TSTAR)
BOT = AXT + NROW * PITCH
mid = lambda r: AXT + r * PITCH + 6.2        # the mark line of row r (r = 0 is this work)
dline = lambda r: AXT + r * PITCH + 2.3      # the date labels of row r
cv.add_patch(Rectangle((XT, Y(BOT)), X1 - XT, BOT - AXT, fc=HOLD["fill"], ec="none", alpha=0.45, zorder=0.5))   # holdout band
for r in range(1, NROW):
    seg(RCX, AXT + r * PITCH, X1, AXT + r * PITCH, color=RULE, lw=0.3, z=0.8, alpha=0.5)
# this work: the time split as one bar, open at both ends (no first or last date is stated), cut at T*
bh, tip = 3.1, 1.8
m0 = mid(0)
cv.add_patch(Polygon([(X0, Y(m0)), (X0 + tip, Y(m0 - bh)), (XT, Y(m0 - bh)), (XT, Y(m0 + bh)), (X0 + tip, Y(m0 + bh))],
                     closed=True, fc=GREY["fill"], ec=GREY["edge"], lw=0.5, zorder=2))
cv.add_patch(Polygon([(XT, Y(m0 - bh)), (X1 - tip, Y(m0 - bh)), (X1, Y(m0)), (X1 - tip, Y(m0 + bh)), (XT, Y(m0 + bh))],
                     closed=True, fc=HOLD["fill"], ec=HOLD["edge"], lw=0.5, zorder=2))
seg(XT, AXT - 1.0, XT, BOT, color=HOLD["edge"], lw=1.2, z=3)
# published panels: dot = one date, bar = deposit window, arrow = open start
for r_, (kind, d, d0) in enumerate(ROWS, start=1):
    y_ = mid(r_)
    seg(X0, y_, X1, y_, color=RULE, lw=0.35, z=1)
    xe = xd(d)
    if kind == "bar":
        seg(xd(d0), y_, xe, y_, color=BLUE, lw=2.0, z=4)
        for xx in (xd(d0), xe):
            cv.plot([xx], [Y(y_)], ls="none", marker="o", ms=4.0, color=BLUE, mec="white", mew=0.5, zorder=5)
        txt(xd(d0), dline(r_), d0.isoformat(), ha="center")
        txt(XT - 1.0, dline(r_), d.isoformat(), ha="right")
    elif kind == "open":
        L = 9.0
        seg(xe - L, y_, xe, y_, color=BLUE, lw=2.0, z=4)
        cv.plot([xe - L], [Y(y_)], ls="none", marker="<", ms=5.0, color=BLUE, mec=BLUE, mew=0.3, zorder=5)
        cv.plot([xe], [Y(y_)], ls="none", marker="o", ms=4.0, color=BLUE, mec="white", mew=0.5, zorder=5)
        txt(XT + 1.4, dline(r_), d.isoformat(), ha="left")
    else:
        cv.plot([xe], [Y(y_)], ls="none", marker="o", ms=4.0, color=BLUE, mec="white", mew=0.5, zorder=5)
        txt(xe, dline(r_), d.isoformat(), ha="center")
seg(X0, BOT, X1, BOT, color=LINE, lw=0.5, z=3)
for yr in range(2021, 2028):
    x = xd(dt.date(yr, 1, 1))
    seg(x, BOT, x, BOT + 1.2, color=LINE, lw=0.5)
    txt(x, BOT + 3.7, str(yr), ha="center")

# ================================================================== c: the exact bound against the number of failures
n, alpha, ceiling, k0 = 200, 0.05, 0.10, 18
ks = np.arange(0, 31)
upper = np.array([beta.ppf(1 - alpha, k + 1, n - k) for k in ks])
est = ks / n
assert abs(est[k0] - 0.09) < 1e-12 and round(float(upper[k0]), 3) == 0.131 and abs(float(upper[k0]) - 0.1305) < 5e-5
assert upper[k0] > ceiling > est[k0]
K_CLEAR = int(max(k for k in range(0, 60) if beta.ppf(1 - alpha, k + 1, n - k) <= ceiling))
assert K_CLEAR == 12
PX, PW, PT, PH, YMAX = 15.5, 157.0, 75.5, 36.0, 0.21
xk = lambda k: PX + k / 30.0 * PW
yr_ = lambda v: PT + PH * (1 - v / YMAX)          # top-down mm of a rate
PB = PT + PH
cv.plot([xk(0), xk(30)], [Y(yr_(ceiling))] * 2, color=OI["black"], lw=0.6, ls=(0, (4, 2)), zorder=2)
cv.plot([xk(k) for k in ks], [Y(yr_(v)) for v in upper], color=VERM, lw=1.0, zorder=3, solid_capstyle="butt")
cv.plot([xk(k) for k in ks], [Y(yr_(v)) for v in est], color=BLUE, lw=1.0, ls=(0, (1, 1.2)), zorder=3, solid_capstyle="butt")
seg(xk(k0), yr_(est[k0]), xk(k0), PB, color=GUIDE, lw=0.4, z=2)
seg(xk(k0), yr_(est[k0]), xk(k0), yr_(upper[k0]), color=INK, lw=0.5, z=4)
cv.plot([xk(k0)], [Y(yr_(est[k0]))], ls="none", marker="o", ms=4.4, color=BLUE, mec="white", mew=0.5, zorder=6)
cv.plot([xk(k0)], [Y(yr_(upper[k0]))], ls="none", marker="^", ms=5.0, color=VERM, mec="white", mew=0.5, zorder=6)
seg(PX, PT, PX, PB, color=LINE, lw=0.5)
seg(PX, PB, PX + PW, PB, color=LINE, lw=0.5)
for v in (0, 0.05, 0.10, 0.15, 0.20):
    seg(PX - 1.2, yr_(v), PX, yr_(v), color=LINE, lw=0.5)
    txt(PX - 1.9, yr_(v), "0" if v == 0 else f"{v:.2f}", ha="right")
for k in range(0, 31, 6):
    seg(xk(k), PB, xk(k), PB + 1.2, color=LINE, lw=0.5)
    txt(xk(k), PB + 3.8, str(k), ha="center")
print(json.dumps({"upper18": round(float(upper[k0]), 4), "upper30": round(float(upper[30]), 4), "est30": float(est[30]),
                  "PB": PB, "xT": round(XT, 2), "BOT": BOT, "x_est18": round(xk(k0), 2), "y_est18": round(yr_(est[k0]), 2),
                  "y_up18": round(yr_(upper[k0]), 2), "y_ceil": round(yr_(ceiling), 2)}))
save_plot_layer(fig, "fig_evidence_g")
