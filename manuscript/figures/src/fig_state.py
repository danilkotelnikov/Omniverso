"""Figure 3 (fig_state): the molecular state and the data pipeline.

a  residue packet with the angstrom to nanometre boundary; b  three nested masks;
c  coordinate profiles and dimension counts; d  data pipeline from source bytes to shards.

Every number is computed here from the formulas or read from the repository:
  - 169 = 111 + 37 + 21 and 11 = 3 + 8 from Parameter Lock v2 section 3;
  - dimension counts D = 11 n_e and D = 11 n_e - 3 from Engine/00 Overview section 3.6.
Schematic parts (mask positions on the strip, the example coordinates) are labelled in the caption.
"""
from __future__ import annotations

import ast
import json
import math
from pathlib import Path

from matplotlib.patches import FancyBboxPatch, Rectangle

from omni_style import *  # noqa: F401,F403
import matplotlib._mathtext as _mt  # noqa: E402
_mt.SHRINK_FACTOR = 0.875    # mathtext scripts at 6.125 pt for 7 pt text (default factor 0.7 gives 4.9 pt; Word copy scales by 0.9, scripts about 5.5 pt)

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MODELS_PY = REPO / "code" / "training" / "models.py"

# ---- quantities (computed or read, never typed twice) ---------------------------------------
N_ATOM, N_XYZ, N_CAT, W_LATENT, W_CA = 37, 3, 21, 8, 3
COORD = N_ATOM * N_XYZ                       # 111
ENC_IN = COORD + N_ATOM + N_CAT              # 169
FLOW = W_CA + W_LATENT                       # 11
assert (COORD, ENC_IN, FLOW) == (111, 169, 11)


def d_anchored(n):
    return 11 * n


def d_unanchored(n):
    return 11 * n - 3


assert d_unanchored(130) == 3 * (130 - 1) + 8 * 130 == 1427
assert d_anchored(130) == 1430 and d_anchored(20) == 220 and d_anchored(20) == 20 * FLOW
# nondimensionalisation examples of Engine/00 Overview section 3.7
assert 6 / 3 == 2 and (5 - 3) / 1 == 2

# IMGT regions of the project profile (Engine/08 section 2); CDR3 carries two normalised insertions
# so that the strip has the 130 residues of the registered VHH example.
REGIONS = [("FR1", 26), ("CDR1", 12), ("FR2", 17), ("CDR2", 10), ("FR3", 39), ("CDR3", 13 + 2), ("FR4", 11)]
N_M, N_E, N_D = 130, 20, 12
assert sum(n for _, n in REGIONS) == N_M
START = {}
_acc = 0
for _name, _n in REGIONS:
    START[_name] = _acc
    _acc += _n
# illustrative mask positions: runs of residue indices (0-based), chosen only to give 20 and 12 cells
E_RUNS = [(START["CDR1"] + 3, 5), (START["CDR2"] + 2, 5), (START["CDR3"] - 2, 10)]
D_RUNS = [(START["CDR1"] + 4, 2), (START["CDR2"] + 4, 2), (START["CDR3"], 8)]
_cells = lambda runs: {i for s, n in runs for i in range(s, s + n)}  # noqa: E731
assert len(_cells(E_RUNS)) == N_E and len(_cells(D_RUNS)) == N_D and _cells(D_RUNS) <= _cells(E_RUNS)
assert max(_cells(E_RUNS)) < N_M


assert "111 + 37 + 21" in MODELS_PY.read_text(encoding="utf-8")   # nn.Linear(111 + 37 + 21, width)

TEAL_F, TEAL_E = ROLES["accepted"]
AMB_F, AMB_E = ROLES["optional"]
NEU_F, NEU_E = ROLES["neutral"]
INP_F, INP_E = ROLES["input"]
DASH = (0, (3, 2))

DW = 160.0                       # design width: layout coordinates of the 160 mm drawing
HD = 118.0                       # design height
W, H = W_FULL, round(HD * W_FULL / DW, 2)
fig, cv = new_canvas(W, H, design_width=DW)
LX, RX, CW = 2.0, 83.0, 75.0     # left column x, right column x, column width
TOP = HD - 1.4
PXMM = fig.dpi * MM / (DW / W)   # pixels per design mm


def tw(s, **kw):
    """Width of a text string in mm."""
    t = cv.text(0, 0, s, fontsize=kw.pop("fs", FS), **kw)
    w = t.get_window_extent(fig.canvas.get_renderer()).width / PXMM
    t.remove()
    return w


def tx(x, y, s, **kw):
    kw.setdefault("va", "center")
    z = kw.pop("zorder", None)
    t = text(cv, x, y, s, **kw)
    if z is not None:
        t.set_zorder(z)
    return t


def rect(x, y, w, h, fc, ec, lw=0.75, dashed=False, z=2, r=0.0):
    if r:
        p = FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r},rounding_size={r}",
                           fc=fc, ec=ec, lw=lw, ls=DASH if dashed else "-", zorder=z)
    else:
        p = Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, ls=DASH if dashed else "-", zorder=z)
    cv.add_patch(p)
    return p


def head(x, ytop, letter, title):
    panel_label(cv, letter, x, ytop)
    panel_title(cv, x + 5.0, ytop - 0.15, title)


# =============================================================================================
# a  residue packet
# =============================================================================================
def panel_a(x0, yt):
    head(x0, yt, "a", "Residue packet: 169 read, 11 carried")
    s = CW / ENC_IN                           # mm per number: the bar fills the column
    tx(x0, yt - 6.6, "Encoder input, per residue", color=TEXT2)
    # unit boundary: the shards keep angstrom, the model multiplies by 0.1 and works in nanometre
    DY = 7.0                                  # room for the unit-boundary row above the bar
    yu, chh = yt - 12.0, 4.4
    cw1, cw2 = tw("shard: angstrom") + 3.0, tw("model: nanometre") + 3.0
    rect(x0, yu - chh / 2, cw1, chh, NEU_F, NEU_E, r=0.8)
    tx(x0 + cw1 / 2, yu, "shard: angstrom", ha="center")
    xa0 = x0 + cw1 + 0.8
    xa1 = xa0 + 15.0
    wm = tw("× 0.1")
    xm_ = (xa0 + xa1) / 2 - 1.2
    line(cv, (xa0, yu), (xm_ - wm / 2 - 0.6, yu), lw=0.75)
    tx(xm_, yu, "× 0.1", ha="center", bold=True)
    arrow(cv, (xm_ + wm / 2 + 0.6, yu), (xa1, yu), lw=0.75)
    rect(xa1 + 0.8, yu - chh / 2, cw2, chh, NEU_F, NEU_E, r=0.8)
    tx(xa1 + 0.8 + cw2 / 2, yu, "model: nanometre", ha="center")
    line(cv, (x0 + 45.0, yu - chh / 2), (x0 + 45.0, yt - 15.8 - DY + 7.2), lw=0.5)
    yb, hb = yt - 15.8 - DY, 7.2
    gap = 0.5
    xs = x0
    segs = [("atom37 coordinates", f"37 × 3 = {COORD}", COORD),
            ("atom mask", f"{N_ATOM}", N_ATOM),
            ("", f"{N_CAT}", N_CAT)]
    for name, num, n in segs:
        w = n * s
        rect(xs, yb, w - gap, hb, TEAL_F, TEAL_E)
        if name:
            tx(xs + (w - gap) / 2, yb + hb / 2 + 1.65, name, ha="center")
            tx(xs + (w - gap) / 2, yb + hb / 2 - 1.65, num, ha="center", bold=True)
        else:
            tx(xs + (w - gap) / 2, yb + hb / 2, num, ha="center", bold=True)
            xcat = xs + (w - gap) / 2
        xs += w
    x_end = xs
    tx(x_end, yt - 6.6, f"= {ENC_IN}", ha="right", bold=True)
    line(cv, (xcat, yb), (xcat, yb - 1.8), lw=0.5)
    tx(x_end, yb - 3.5, "category", ha="right")
    # flow state: 11 cells
    cw = 3.0
    yc, hc = yt - 26.6 - DY, 4.6
    x_ca = x0 + 2.2
    x_lat = x_ca + W_CA * cw + 5.5
    for i in range(W_CA):
        rect(x_ca + i * cw, yc, cw - 0.4, hc, TEAL_F, TEAL_E)
    for i in range(W_LATENT):
        rect(x_lat + i * cw, yc, cw - 0.4, hc, TEAL_F, TEAL_E)
    xa = x_ca + W_CA * cw / 2 - 0.2
    xl = x_lat + W_LATENT * cw / 2 - 0.2
    tx(xa, yc - 2.5, "C-alpha 3", ha="center")
    tx(xl, yc - 2.5, "latent 8", ha="center")
    tx(x_lat + W_LATENT * cw + 0.8, yc + hc / 2 + 1.7, "Flow state", ha="left", color=TEXT2)
    tx(x_lat + W_LATENT * cw + 0.8, yc + hc / 2 - 1.7, f"= {FLOW}", ha="left", bold=True)
    ya = yb - 0.5
    arrow(cv, (xa, ya), (xa, yc + hc + 0.2))
    arrow(cv, (xl, ya), (xl, yc + hc + 0.2))
    tx(xa + 1.3, (ya + yc + hc) / 2, "atom index 1", ha="left")
    tx(xl + 1.3, (ya + yc + hc) / 2, "encoder", ha="left")
    tx(x0, yc - 7.3, f"Decoder: {N_ATOM} × 3 coordinates, {N_CAT} logits", color=TEXT2)
    return yc - 8.8


# =============================================================================================
# b  three masks on one antibody strip (m is the padding mask)
# =============================================================================================
def panel_b(x0, yt):
    head(x0, yt, "b", "Three nested masks (schematic)")
    u = CW / N_M
    ys, hs = yt - 12.8, 4.0
    for name, n in REGIONS:
        x = x0 + START[name] * u
        cdr = name.startswith("CDR")
        rect(x, ys, n * u - 0.3, hs, INP_F if cdr else NEU_F, INP_E if cdr else NEU_E, lw=0.6)
        if cdr:
            tx(x + n * u / 2, ys + hs + 2.0, name, ha="center", color=INP_E)
    tx(x0 + (START["FR3"] + 39 / 2) * u, ys + hs / 2, "framework", ha="center", color=TEXT2)

    def mask_row(y_label, label, runs, face, edge, dashed):
        tx(x0, y_label, label)
        hh = 3.0
        yy = y_label - 2.2 - hh
        if dashed:
            rect(x0, yy, CW, hh, "white", edge, lw=0.75, dashed=True, z=1)
        for s_, n_ in runs:
            rect(x0 + s_ * u, yy, n_ * u, hh, face, edge, lw=0.5, z=3)
        return yy

    mask_row(yt - 17.6, r"$m$  assembled residues: 130", [(0, N_M)], TEAL_E, TEAL_E, False)
    mask_row(yt - 26.2, r"$e$  transported residues: 20", E_RUNS, AMB_E, AMB_E, True)
    yd = mask_row(yt - 34.8, r"$d$  sequence-design residues: 12", D_RUNS, AMB_E, AMB_E, True)
    tx(x0, yd - 3.4, r"$d \preceq e \preceq m$", ha="left")
    tx(x0 + CW, yd - 3.4, "padding lies outside $m$", ha="right", color=TEXT2)
    return yd - 5.4


# =============================================================================================
# c  two coordinate profiles, dimension counts
# =============================================================================================
def panel_c(x0, yt):
    head(x0, yt, "c", "Coordinate profiles and dimension count")
    bw, bh = 36.0, 42.0
    top = yt - 5.4
    bl, br = x0, x0 + CW - bw
    for bx in (bl, br):
        rect(bx, top - bh, bw, bh, AMB_F, AMB_E, dashed=True, r=1.5)
    # ---- unanchored: three positions on one axis, centroid subtracted
    tx(bl + 1.6, top - 2.4, "Unanchored", bold=True)
    tx(bl + 1.6, top - 5.7, "centroid removed", color=TEXT2)

    def X(p):
        return bl + 4.5 + (p + 4.0) / 12.0 * 24.0

    y1, y2 = top - 13.4, top - 25.0
    for yy, pts in ((y1, (1, 4, 7)), (y2, (-3, 0, 3))):
        line(cv, (X(-4), yy), (X(8), yy), lw=0.6, zorder=3, color=AMB_E)
        for p in pts:
            cv.plot([X(p)], [yy], "o", ms=3.2, color=AMB_E, zorder=4)
            tx(X(p), yy - 2.8, f"{p}".replace("-", "−"), ha="center")
        tx(X(8) + 1.0, yy, "Å", ha="left")
    tx(X(4), y1 + 3.0, "centroid 4", ha="center", color=TEXT2)
    arrow(cv, (X(4), y1 - 4.8), (X(4), y2 + 1.8), lw=0.75, zorder=3)
    tx(X(4) + 1.3, (y1 + y2) / 2 - 0.4, "−4", ha="left")
    tx(bl + 1.6, top - 32.4, r"$D = 11\,n_e - 3$", ha="left")
    tx(bl + 1.6, top - 35.9, r"$n_e = 130$: 1,427", ha="left")
    tx(bl + 1.6, top - 39.4, r"only if $e = m$", ha="left", color=TEXT2)
    # ---- anchored: a registered frame keeps the relative pose
    tx(br + 1.6, top - 2.4, "Anchored", bold=True)
    tx(br + 1.6, top - 5.7, "context frame kept", color=TEXT2)
    ox, oy = br + 9.5, top - 20.5
    th = math.radians(22)
    ex, ey = math.cos(th), math.sin(th)
    L1, L2 = 12.5, 9.5
    arrow(cv, (ox, oy), (ox + L1 * ex, oy + L1 * ey), lw=0.9, color=AMB_E, head=4, zorder=3)
    arrow(cv, (ox, oy), (ox - L2 * ey, oy + L2 * ex), lw=0.9, color=AMB_E, head=4, zorder=3)
    cv.plot([ox], [oy], "o", ms=3.4, color=TEXT, zorder=5)
    tx(ox + 1.0, oy - 2.4, r"$a_c$", ha="left")
    tx(ox + L1 * ex + 0.6, oy + L1 * ey + 0.3, r"$R_c$", ha="left")
    for k, (px, py) in enumerate(((br + 29.0, top - 12.0), (br + 32.0, top - 17.2), (br + 26.5, top - 21.2))):
        cv.plot([px], [py], "o", ms=3.2, color=AMB_E, zorder=4)
        if k == 2:
            tx(px + 1.1, py - 1.8, r"$x_i$", ha="left")
    tx(br + 1.6, top - 27.3, r"$y_i = R_c^{T}(x_i - a_c)$", ha="left")
    tx(br + 1.6, top - 32.4, r"$D = 11\,n_e$", ha="left")
    tx(br + 1.6, top - 35.9, r"$n_e = 130$: 1,430", ha="left")
    tx(br + 1.6, top - 39.4, r"$n_e = 20$: 220", ha="left")
    # nondimensionalisation strip
    ys = top - bh - 2.2 - 5.0
    rect(x0, ys, CW, 5.0, AMB_F, AMB_E, dashed=True, r=1.2)
    tx(x0 + CW / 2, ys + 2.5, "dimensionless: 6 Å ÷ 3 Å = 2 and (5 − 3) ÷ 1 = 2", ha="center")
    return ys - 0.5


# =============================================================================================
# d  data pipeline  ending in the shard reader
# =============================================================================================
def panel_d(x0, yt):
    head(x0, yt, "d", "Data pipeline: source bytes to shards")
    nw, nh = 27.5, 4.6
    ax_ = x0 + nw + 3.0
    steps = [
        ("Number + QC", ["IMGT numbering, structure QC"], False),
        ("Contacts", ["4.5 Å antibody–antigen rule"], False),
        ("Leakage groups", ["A1 antigen sequence", "A2 antigen structure", "A3 contact-set overlap", "A4 CDR-H3 sequence"], False),
        ("Temporal holdout", ["deposited on or after", "T* = 2025-01-01"], False),
        ("Freeze splits", ["split list, hashed"], False),
        ("Pack shards", ["packed shards + manifest"], False),
        ("Shard reader", ["checks hashes, shapes, types"], True),
    ]
    pitch = 7.0
    y_src = yt - 6.9
    tx(x0 + nw / 2, y_src, "Source bytes", ha="center", color=TEXT2)
    tx(ax_, y_src, "admitted at D0: checksum, licence", ha="left", color=TEXT2)
    y = y_src - 6.6
    centres = []
    prev_half = 0.0
    for k, (name, ann, impl) in enumerate(steps):
        half = max(nh / 2, len(ann) * 3.3 / 2)
        if k:
            y -= max(pitch, prev_half + half + 1.1)
        centres.append(y)
        prev_half = half
        box(cv, x0, y - nh / 2, nw, nh, name, role="accepted" if impl else "optional", dashed=not impl, bold=True)
        for j, a in enumerate(ann):
            tx(ax_, y + (len(ann) - 1) * 1.65 - j * 3.3, a, ha="left")
    xm = x0 + nw / 2
    arrow(cv, (xm, y_src - 1.9), (xm, centres[0] + nh / 2), lw=0.75)
    for ya, yb_ in zip(centres[:-1], centres[1:]):
        arrow(cv, (xm, ya - nh / 2), (xm, yb_ + nh / 2), lw=0.75)
    return centres[-1] - nh / 2


# ---- legend -------------------------------------------------------------------------------
def legend(x0, y):
    rect(x0, y - 1.7, 5.0, 3.4, TEAL_F, TEAL_E, r=0.6)
    tx(x0 + 6.5, y, "base model")
    xb = x0 + 6.5 + tw("base model") + 5.0
    rect(xb, y - 1.7, 5.0, 3.4, AMB_F, AMB_E, dashed=True, r=0.6)
    tx(xb + 6.5, y, "full system")


# ---- layout: two columns, two rows (a b / c d) ---------------------------------------------
ya_ = panel_a(LX, TOP)
yb_ = panel_b(RX, TOP)
T2 = min(ya_, yb_) - 3.0
yc_ = panel_c(LX, T2)
yd_ = panel_d(RX, T2)
legend(LX, yc_ - 5.0)
print("design bottoms: a", round(ya_, 1), "b", round(yb_, 1), "c", round(yc_, 1), "d", round(yd_, 1), "HD", HD)


def overlaps(fig, pad=3.0):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    items = []
    for t in fig.findobj(matplotlib.text.Text):
        s = t.get_text().strip()
        if s and t.get_visible():
            items.append((s, t.get_window_extent(r)))
    out = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i][1], items[j][1]
            if a.x0 < b.x1 - pad and b.x0 < a.x1 - pad and a.y0 < b.y1 - pad and b.y0 < a.y1 - pad:
                out.append((items[i][0], items[j][0]))
    return out


DOC = REPO / "documentation"
INPUTS = [str(p) for p in (MODELS_PY, DOC / "Engine" / "11 Parameter Lock v2.md",
                           DOC / "Engine" / "00 Overview.md", DOC / "Engine" / "08 Immunoglobulin Contract and Nanobody Constraints.md",
                           DOC / "Data pre- and postprocessing" / "00 Preprocessing contract.md",
                           DOC / "Data curation & availability" / "00 Dataset Registry.md",
                           DOC / "figures" / "prompts" / "fig-04-state-coordinates.md",
                           DOC / "figures" / "prompts" / "fig-15-data-execution.md")]

if __name__ == "__main__":
    for a, b in overlaps(fig):
        print("TEXT OVERLAP:", repr(a), repr(b))
    rec = save(fig, "fig_state", __file__, seed=0, inputs=INPUTS)
    print(rec["layout_problems"])
