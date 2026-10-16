"""Plot layer of fig_evidence_h (brief H, palette G): how the evaluation is kept fair.

Panel a (records, links, bins) is drawn by the page with the kit; this layer draws the two data panels on one canvas in millimetres:
  b  date matrix: the proposed split by deposit date (one bar cut at T*) and the dates of four published sources, T* as one named rule
  c  pass or fail rule: the exact (Clopper-Pearson) upper bound against the number of failures k of n = 200, the ceiling 0.10,
     a shaded pass zone (k at most 12), the worked case k = 18
Everything is recomputed and asserted here: the dates (ISO parse, order, FoldBench window against T*, Origin-1 against ledger/landscape.json),
the bound (scipy Beta quantile), the largest k that clears the ceiling (12), the worked case (18/200 = 0.09, bound 0.1305, which is above
0.10), and the eight PDB entries of panel a (plots/fig_evidence_h_verify.json written by fig_evidence_h_verify.py, compared with the page).
Colours: palette G through plots/pal.py (indigo = before T* in panel b only, maroon / violet = temporal holdout, palesky = pass zone,
ink = the bound, dark amber = observed rate); no Okabe-Ito colours. Type: 6.55 pt (dates, ticks), the page carries every other word at the same coordinates.

Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_evidence_h.py
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

import numpy as np
from matplotlib.patches import Polygon, Rectangle
from scipy.stats import beta

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))                 # pal.py
sys.path.insert(0, str(HERE.parents[1]))             # plots_common.py (also puts figures/src on sys.path)
from pal import DATA, EDGE, FILL, INK, LINE, RULE, SUB  # noqa: E402
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402

REPO = HERE.parents[4]
LANDSCAPE = REPO / "manuscript" / "ledger" / "landscape.json"
INDIGO, MAROON, BAND = FILL["indigo"], FILL["maroon"], FILL["violet"]   # indigo: before T* (panel b only)
PASS, AMBER = FILL["palesky"], EDGE["apricot"]
TCK = 6.55                                            # pt: dates, ticks, years (matplotlib rounds 6.55 up so that the PDF is not under 6.5)

W, H = 178.0, 151.5
Y = lambda t: H - t                                   # top-down mm -> canvas y
fig, cv = new_plot_canvas(W, H)


def txt(x, t, s, fs=TCK, color=INK, ha="left", va="center", bold=False, **kw):
    return cv.text(x, Y(t), s, fontsize=fs, color=color, ha=ha, va=va, fontweight="bold" if bold else "normal", **kw)


def seg(x0, t0, x1, t1, color=LINE, lw=0.5, ls="-", z=3, cap="butt", alpha=1.0):
    cv.plot([x0, x1], [Y(t0), Y(t1)], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle=cap, dash_capstyle=cap, alpha=alpha)


def mark(x, t, m="o", ms=4.2, color=INDIGO, z=5):
    cv.plot([x], [Y(t)], ls="none", marker=m, ms=ms, color=color, mec="white", mew=0.5, zorder=z)


# ================================================================== b: the date matrix
TB = 75.0                                            # top of the b and c panels
AXT, PITCH, NROW = TB + 10.5, 8.6, 5
BOT = AXT + NROW * PITCH
X0, X1 = 38.0, 106.0                                 # date axis 2021-01-01 to 2027-01-01
iso = dt.date.fromisoformat
D0, D1, TSTAR = dt.date(2021, 1, 1), dt.date(2027, 1, 1), iso("2025-01-01")
xd = lambda d: X0 + (d - D0).days / (D1 - D0).days * (X1 - X0)
XT = xd(TSTAR)
ROWS = [  # kind, end date, start date: the dates of the four published sources as in section 213 and the old notes
    ("open", iso("2021-09-30"), None),               # Fromm et al., training cut-off shared by all tested methods: a limit, start not stated
    ("bar", iso("2024-11-01"), iso("2023-01-13")),   # FoldBench, entries deposited after 2023-01-13 and before 2024-11-01: a window
    ("open", iso("2024-01-01"), None),               # Origin-1, training on entries released before 2024-01-01: a limit, start not stated
    ("open", iso("2025-03-31"), None),               # SNAC-DB, public benchmark of deposits up to 2025-03-31: a limit, start not stated
]
land = {e["system"]: e for e in json.loads(LANDSCAPE.read_text(encoding="utf-8"))}
cut = {c["what"]: c["date"] for c in land["Origin-1"]["cutoff_dates"]}
assert cut["training structures before"] == "2024-01-01" == ROWS[2][1].isoformat()
firsts = [r[2] or r[1] for r in ROWS]
assert firsts == sorted(firsts)
assert ROWS[1][2] < ROWS[1][1] < TSTAR < ROWS[3][1]          # the FoldBench window ends before T*, SNAC-DB reaches past it
assert sum(r[1] >= TSTAR for r in ROWS) == 1                  # only SNAC-DB has a date on or after T*
assert [r[0] for r in ROWS] == ["open", "bar", "open", "open"]
mid = lambda r: AXT + r * PITCH + (4.9 if r == 0 else 5.7)     # mark line of row r (r = 0: the proposed split)
dline = lambda r: AXT + r * PITCH + 2.0                       # date labels of row r, well above the mark line
cv.add_patch(Rectangle((XT, Y(BOT)), X1 - XT, BOT - AXT, fc=BAND, ec="none", zorder=0.5))   # holdout zone
for r in range(1, NROW):
    seg(1.5, AXT + r * PITCH, X1, AXT + r * PITCH, color=RULE, lw=0.3, z=0.8, alpha=0.45)
bh, tip = 3.1, 1.8
m0 = mid(0)
cv.add_patch(Polygon([(X0, Y(m0)), (X0 + tip, Y(m0 - bh)), (XT, Y(m0 - bh)), (XT, Y(m0 + bh)), (X0 + tip, Y(m0 + bh))],
                     closed=True, fc=INDIGO, ec=INDIGO, lw=0.5, zorder=2))
cv.add_patch(Polygon([(XT, Y(m0 - bh)), (X1 - tip, Y(m0 - bh)), (X1, Y(m0)), (X1 - tip, Y(m0 + bh)), (XT, Y(m0 + bh))],
                     closed=True, fc=MAROON, ec=MAROON, lw=0.5, zorder=2))
seg(XT, AXT - 1.2, XT, BOT, color=MAROON, lw=1.2, z=3)
for r_, (kind, d, d0) in enumerate(ROWS, start=1):
    y_ = mid(r_)
    seg(X0, y_, X1, y_, color=RULE, lw=0.35, z=1)
    xe = xd(d)
    if kind == "bar":
        seg(xd(d0), y_, xe, y_, color=INDIGO, lw=2.0, z=4)
        mark(xd(d0), y_)
        mark(xe, y_)
        txt(xd(d0), dline(r_), d0.isoformat(), ha="center")
        txt(XT - 1.0, dline(r_), d.isoformat(), ha="right")
    else:                                                       # a limit: the date is one end, the start is not stated (arrow to the left)
        L = 7.0
        seg(xe - L, y_, xe, y_, color=INDIGO, lw=2.0, z=4)
        mark(xe - L, y_, m="<", ms=5.0)
        mark(xe, y_)
        if d >= TSTAR:
            txt(XT + 1.5, dline(r_), d.isoformat(), ha="left")   # clear of the T* rule
        else:
            txt(xe, dline(r_), d.isoformat(), ha="center")
seg(X0, BOT, X1, BOT, color=LINE, lw=0.5, z=3)
for yr in range(2021, 2028):
    x = xd(dt.date(yr, 1, 1))
    seg(x, BOT, x, BOT + 1.2, color=LINE, lw=0.5)
    if yr < 2027:
        txt(x, BOT + 3.7, str(yr), ha="center")

# ================================================================== c: the exact bound against the number of failures
n, alpha, ceiling, k0, KMAX = 200, 0.05, 0.10, 18, 30
ks = np.arange(0, KMAX + 1)
upper = np.array([beta.ppf(1 - alpha, k + 1, n - k) for k in ks])   # one-sided 95 % Clopper-Pearson upper endpoint
est = ks / n
assert abs(est[k0] - 0.09) < 1e-12 and round(float(upper[k0]), 3) == 0.131 and abs(float(upper[k0]) - 0.1305) < 5e-5
assert est[k0] < ceiling < upper[k0]
K_CLEAR = max(k for k in range(0, 60) if beta.ppf(1 - alpha, k + 1, n - k) <= ceiling)
assert K_CLEAR == 12 and beta.ppf(1 - alpha, 13, 188) <= ceiling < beta.ppf(1 - alpha, 14, 187)   # 12 clears the ceiling, 13 does not
assert est[20] >= ceiling > est[19]                           # the observed rate itself would pass up to k = 19: the bound is the stricter rule
PX, PW, PT, PH, YMAX = 123.0, 52.5, 89.0, BOT - 89.0, 0.21
PB = PT + PH
xk = lambda k: PX + k / KMAX * PW
yr_ = lambda v: PT + PH * (1 - v / YMAX)
cv.add_patch(Rectangle((PX, Y(PB)), xk(K_CLEAR + 0.5) - PX, PB - PT, fc=PASS, ec="none", zorder=0.5))   # pass zone: k = 0 .. 12
seg(xk(K_CLEAR + 0.5), PT, xk(K_CLEAR + 0.5), PB, color=RULE, lw=0.5, ls=(0, (2, 1.5)), z=2)
seg(PX, yr_(ceiling), PX + PW, yr_(ceiling), color=INK, lw=0.7, ls=(0, (4, 2)), z=2)
seg(xk(0), yr_(est[0]), xk(KMAX), yr_(est[KMAX]), color=AMBER, lw=1.0, ls=(0, (1, 1.2)), z=3)
cv.plot([xk(k) for k in ks], [Y(yr_(v)) for v in upper], color=INK, lw=1.0, zorder=4, solid_capstyle="butt")
cv.plot([xk(k) for k in ks], [Y(yr_(v)) for v in upper], ls="none", marker="o", ms=1.9, color=INK, mec="none", zorder=4)
seg(xk(k0), yr_(est[k0]), xk(k0), yr_(upper[k0]), color=INK, lw=0.5, z=5)
mark(xk(k0), yr_(est[k0]), ms=4.6, color=AMBER, z=6)
mark(xk(k0), yr_(upper[k0]), ms=4.6, color=INK, z=6)
seg(PX, PT, PX, PB, color=LINE, lw=0.5)
seg(PX, PB, PX + PW, PB, color=LINE, lw=0.5)
for v in (0, 0.05, 0.10, 0.15, 0.20):
    seg(PX - 1.2, yr_(v), PX, yr_(v), color=LINE, lw=0.5)
    txt(PX - 1.9, yr_(v), "0" if v == 0 else f"{v:.2f}", ha="right")
for k in range(0, KMAX + 1, 6):
    seg(xk(k), PB, xk(k), PB + 1.2, color=LINE, lw=0.5)
    txt(xk(k), PB + 3.7, str(k), ha="center")

# ================================================================== the eight real entries of panel a: checked against the verification record
ver = json.loads((HERE.parent / "fig_evidence_h_verify.json").read_text(encoding="utf-8"))
html = (HERE.parents[1] / "figs" / "fig_evidence_h.html").read_text(encoding="utf-8") if (HERE.parents[1] / "figs" / "fig_evidence_h.html").exists() else ""
assert ver["T_star"] == TSTAR.isoformat()
for r in ver["records"]:
    if html:
        assert re.search(rf"id:\s*'{r['id']}'.*?date:\s*'{r['deposit_date']}'", html), r["id"]
assert [r["id"] for r in ver["records"] if r["after_Tstar"]] == ["9LH2"]

print(json.dumps({"upper12": round(float(upper[12]), 4), "upper13": round(float(upper[13]), 4), "upper18": round(float(upper[k0]), 4),
                  "xT": round(XT, 2), "AXT": AXT, "BOT": BOT, "PT": PT, "PB": PB, "x_pass_edge": round(xk(12.5), 2),
                  "x_k18": round(xk(k0), 2), "y_est18": round(yr_(est[k0]), 2), "y_up18": round(yr_(upper[k0]), 2),
                  "y_ceil": round(yr_(ceiling), 2), "y_up30": round(yr_(upper[30]), 2), "y_est30": round(yr_(est[30]), 2)}))
save_plot_layer(fig, "fig_evidence_h")
