"""fig_system (main Figure 1): the graphical overview of Omniverso (Methods 2.1).

a  the design problem as a schematic (antigen with epitope patch, one VHH domain, one Fv; BioRender art);
b  six design inputs (five reach the generator; the self-proteome regime acts through steering and selection),
   independent evaluation, eight typed outputs;
c  what this work trains (base model, solid outline) and what it specifies (full system, dashed outline).

The parameter counts are read from the expected values of code/training/tests/test_counts.py and asserted
against Parameter Lock v2 (AUTHORITY section 8). Panels a and b are schematics. No random numbers are used.
"""
import re
import sys
from pathlib import Path

import numpy as np
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omni_style import *  # noqa: E402,F401,F403
from omni_style import FS, TEXT2, ROLES, W_FULL  # noqa: E402
from omni_assets import place, load, size_px  # noqa: E402

REPO = Path(__file__).resolve().parents[3]

# ---- numbers (Parameter Lock v2, AUTHORITY section 8) ------------------------------------------
COUNTS_PY = REPO / "code" / "training" / "tests" / "test_counts.py"
_txt = COUNTS_PY.read_text(encoding="utf-8")
ENC, DEC, AE_PARAMS, DN_PARAMS = (int(re.search(rf'"{k}":\s*(\d+)', _txt).group(1))
                                  for k in ("encoder", "decoder", "autoencoder", "denoiser_every_layer"))
assert ENC + DEC == AE_PARAMS == 255_873_676 and DN_PARAMS == 153_102_091

# ---- geometry (mm; t = distance from the top edge) -----------------------------------------------
LX, EDGE_R = 2.0, 176.0
BX = 88.0                       # panel b letter column
T1, H1 = 1.5, 79.0              # row 1: panels a and b
T2 = T1 + H1 + 3.0              # row 2: panel c
H2 = 49.0
H = T2 + H2 + 1.5
fig, cv = new_canvas(W_FULL, H)
R = fig.canvas.get_renderer()
PXMM = fig.dpi * MM


def Y(t):
    return H - t


def tw(s, bold=False):
    t = cv.text(0, 0, s, fontsize=FS, fontweight="bold" if bold else "normal")
    w = t.get_window_extent(R).width / PXMM
    t.remove()
    return w


def pbox(x, y, w, h, role, dashed=False, lw=0.75, radius=1.0):
    face, edge = ROLES[role]
    p = FancyBboxPatch((x + radius, y + radius), w - 2 * radius, h - 2 * radius,
                       boxstyle=f"round,pad={radius},rounding_size={radius}", fc=face, ec=edge, lw=lw,
                       ls=(0, (3, 2)) if dashed else "-", zorder=2)
    cv.add_patch(p)


def block(x, y, w, h, bold_lines, plain_lines, role, dashed=False, pitch=3.0):
    """Box with a bold name (one or more lines) over plain detail lines, centred as one block."""
    pbox(x, y, w, h, role, dashed)
    lines = [(s, True) for s in bold_lines] + [(s, False) for s in plain_lines]
    y0 = y + h / 2 + (len(lines) - 1) * pitch / 2
    for i, (s, b) in enumerate(lines):
        t = cv.text(x + w / 2, y0 - i * pitch, s, fontsize=FS, ha="center", va="center", color=TEXT, zorder=3,
                    fontweight="bold" if b else "normal")
        t._omni_box = (x, y, w, h)


def swatch(x, yc, role, dashed, s=3.4):
    face, edge = ROLES[role]
    cv.add_patch(FancyBboxPatch((x, yc - s / 2), s, s, boxstyle="round,pad=0,rounding_size=0.6", fc=face, ec=edge,
                                lw=0.75, ls=(0, (3, 2)) if dashed else "-", zorder=2))


# =============================================================================================
# a  the design problem (schematic, BioRender art)
# =============================================================================================
panel_label(cv, "a", LX, Y(T1))
panel_title(cv, LX + 5.5, Y(T1 + 0.3), "Design problem: one epitope")


def ya(t):
    return Y(T1 + t)


class Art:
    """A placed asset with the map from asset pixels to canvas millimetres."""

    def __init__(self, name, cx, cy, k, flip=False, rot=0):
        self.pw, self.ph = size_px(name)
        self.cx, self.cy, self.k, self.flip, self.rot = cx, cy, k, flip, rot
        w, h = self.pw * k, self.ph * k
        self.ext = place(cv, name, cx - w / 2, cy - h / 2, w, rotate=rot, flip=flip, zorder=2)

    def pt(self, px, py):
        u, v = (px - self.pw / 2) * self.k, -(py - self.ph / 2) * self.k
        if self.flip:
            u = -u
        th = np.radians(self.rot)
        return (self.cx + u * np.cos(th) - v * np.sin(th), self.cy + u * np.sin(th) + v * np.cos(th))


def loop_tips(name, peaks):
    """Asset pixel (x, top row) of the CDR loops: the highest opaque pixel above each given column."""
    al = load(name)[..., 3] > 0
    top = np.where(al.any(axis=0), al.argmax(axis=0), 10 ** 6)
    return [(px, int(top[px])) for px in peaks]


ant_pw, ant_ph = size_px("antigen_epitope")
ant_w = 32.0
KA = ant_w / ant_pw                                  # mm per pixel of the antigen art
ant_h = ant_ph * KA
KD = 0.0185                                          # mm per pixel of the domain art (one scale for all domains)

SX0 = 42.0                                           # left edge of the CDR label column
LAB_W = tw("CDR-H3")
ART_X0 = SX0 + LAB_W + 3.4                           # left face of the domain art

# VHH, rotated so that its loops face left, towards the antigen
vp_w, vp_h = size_px("vhh_domain")
vhh_cy = ya(12.5 + vp_w * KD / 2)
vhh = Art("vhh_domain", ART_X0 + vp_h * KD / 2, vhh_cy, KD, rot=90)
# Fv, mirrored and then rotated, so that VH is on top and the loops of both domains face left
fp_w, fp_h = size_px("fv_domains")
fv_cy = ya(33.0 + fp_w * KD / 2)
fv = Art("fv_domains", ART_X0 + fp_h * KD / 2, fv_cy, KD, flip=True, rot=90)
text(cv, SX0, ya(9.6), "VHH, one domain", bold=True)
text(cv, SX0, ya(30.0), "Fv, VH and VL domains", bold=True)

# antigen, patch side to the right
ant_cy = (vhh_cy + fv_cy) / 2 + 0.5
ant = Art("antigen_epitope", LX + ant_w / 2, ant_cy, KA)
text(cv, LX + 0.5, ya(10.2), "Antigen", bold=True)

# CDR labels at the loop heights
groups = [
    ("CDR-H", vhh, loop_tips("vhh_domain", [141, 366, 626])),
    ("CDR-H", fv, loop_tips("fv_domains", [443, 556, 696])),
    ("CDR-L", fv, loop_tips("fv_domains", [980, 1119, 1232])),
]
mid_y = []
LPITCH = 3.2                                          # label pitch; the loops are closer, so leaders fan out
for prefix, art, tips in groups:
    pts = sorted((art.pt(*p) for p in tips), key=lambda q: -q[1])      # top to bottom
    ymid = pts[1][1]
    for n, (px_, py_) in enumerate(pts, 1):
        lab = f"{prefix}{n}"
        yl = ymid + (1 - (n - 1)) * LPITCH
        text(cv, SX0, yl, lab, color=ROLES["input"][1])
        line(cv, (SX0 + tw(lab) + 0.8, yl), (px_ - 0.2, py_), lw=0.4, color=ROLES["input"][1])
    mid_y.append(ymid)

# epitope patch: amber pixels of the antigen art
ra = load("antigen_epitope")
amb = (ra[..., 0].astype(int) > 200) & (ra[..., 1].astype(int) > 130) & (ra[..., 1].astype(int) < 190) & \
      (ra[..., 2].astype(int) < 110) & (ra[..., 3] > 0)
ays, axs = np.where(amb)
p_top, p_bot = ays.min(), ays.max()


def patch_edge(frac):
    row = int(p_top + frac * (p_bot - p_top))
    xs_ = axs[np.abs(ays - row) <= 3]
    return ant.pt(xs_.max(), row)


# interface marks: double arrows between the epitope patch and the loops of each binder
for frac, y_lab in zip((0.12, 0.5, 0.88), mid_y):
    x1, y1 = patch_edge(frac)
    arrow(cv, (x1 + 0.9, y1), (SX0 - 1.2, y_lab), style="<|-|>", head=3.4, lw=0.7)

# epitope patch label above the art, with a vertical leader to the patch
px_, py_ = patch_edge(0.0)
text(cv, px_ - 1.0, ya(8.2), "epitope patch", ha="center", color=TEXT)
line(cv, (px_ - 1.0, ya(10.0)), (px_ - 1.0, py_ - 0.6), lw=0.5, color=TEXT, zorder=4)
text(cv, LX + 0.5, ya(66.0), "Schematic. Double arrows:", color=TEXT2)
text(cv, LX + 0.5, ya(69.4), "interface of loops and patch", color=TEXT2)

# =============================================================================================
# b  six design inputs: five reach the generator, the self-proteome regime acts through steering and selection
# =============================================================================================
panel_label(cv, "b", BX, Y(T1))
panel_title(cv, BX + 5.5, Y(T1 + 0.3), "Six design inputs, typed outputs")
bx0, bx1 = BX + 0.5, EDGE_R
bw = bx1 - bx0
PITCH = 4.0
dash_c = ROLES["optional"][1]
GAP = 3.6


def frame(x, w, t_top, heading, items, ncol):
    rows = -(-len(items) // ncol)
    h = 6.2 + (rows - 1) * PITCH + 2.6
    pbox(x, Y(T1 + t_top + h), w, h, "optional", dashed=True)
    text(cv, x + 2.0, Y(T1 + t_top + 2.5), heading, bold=True)
    colw = (w - 2.0) / ncol
    for k, s_ in enumerate(items):
        r_, c_ = divmod(k, ncol)
        text(cv, x + 2.0 + c_ * colw, Y(T1 + t_top + 6.4 + r_ * PITCH), s_)
    return Y(T1 + t_top + h), Y(T1 + t_top), h


GEN_IN = ["antigen", "topology", "physicochemistry", "surroundings", "paratope shape"]
OUTPUTS = ["pose score", "epitope metrics", "pair binding probability", "affinity value",
           "generic polyspecificity", "named off-target result", "chemical liability", "predicted MHC-II load"]
wL, gC = 55.0, 3.5
wR = bw - wL - gC
xR = bx0 + wL + gC
t_in = 7.0
in_bot, in_top, in_h = frame(bx0, wL, t_in, "Five inputs to the generator", GEN_IN, 2)
block(xR, in_bot, wR, in_h, ["Self-proteome", "regime"], [], "optional", dashed=True, pitch=3.5)
band_h = 9.0
t_mid = t_in + in_h + GAP
ym = Y(T1 + t_mid + band_h)
block(bx0, ym, wL, band_h, ["Generator, decoder"], ["unconditional"], "accepted", pitch=3.5)
block(xR, ym, wR, band_h, ["Steering and", "selection"], [], "optional", dashed=True, pitch=3.5)
t_ev = t_mid + band_h + GAP
ye = Y(T1 + t_ev + band_h)
block(bx0, ye, bw, band_h, ["Independent evaluation"], ["of each decoded proposal"], "optional", dashed=True, pitch=3.5)
t_out = t_ev + band_h + GAP
out_bot, out_top, out_h = frame(bx0, bw, t_out, "Eight typed outputs; none converts into another", OUTPUTS, 2)
t_key = t_out + out_h + GAP
assert t_key + 1.8 <= H1 + 0.5, (t_key, H1)

gcx, rcx = bx0 + wL / 2, xR + wR / 2
arrow(cv, (gcx, in_bot), (gcx, ym + band_h), dashed=True, color=dash_c, head=3.6)           # five inputs -> generator
arrow(cv, (rcx, in_bot), (rcx, ym + band_h), dashed=True, color=dash_c, head=3.6)           # regime -> steering, selection
arrow(cv, (xR, ym + band_h / 2), (bx0 + wL, ym + band_h / 2), dashed=True, color=dash_c, head=3.6)  # steering -> generator
arrow(cv, (gcx, ym), (gcx, ye + band_h), dashed=True, color=dash_c, head=3.6)               # generator -> evaluation
arrow(cv, (rcx, ye + band_h), (rcx, ym), dashed=True, color=dash_c, head=3.6)               # evaluation -> selection
arrow(cv, (bx0 + bw / 2, ye), (bx0 + bw / 2, out_top), dashed=True, color=dash_c, head=3.6)  # evaluation -> outputs

yk = Y(T1 + t_key)
swatch(bx0, yk, "accepted", False)
text(cv, bx0 + 5.0, yk, "base model")
swatch(bx0 + 5.0 + tw("base model") + 6.0, yk, "optional", True)
text(cv, bx0 + 10.0 + tw("base model") + 6.0, yk, "full system")

# =============================================================================================
# c  what this work trains and what it specifies
# =============================================================================================
panel_label(cv, "c", LX, Y(T2))
panel_title(cv, LX + 5.5, Y(T2 + 0.3), "Base-model implementation and full-system design")
span = EDGE_R - LX

swatch(LX, Y(T2 + 9.0), "accepted", False)
text(cv, LX + 5.0, Y(T2 + 9.0), "Base model", bold=True)
text(cv, LX + 5.0 + tw("Base model", True) + 1.6, Y(T2 + 9.0), "Training from random initialisation; unconditional task")
gA = 6.0
wA = (span - 2 * gA) / 3
hA = 10.0
yA = Y(T2 + 12.0 + hA)
A = [(["Data"], ["structure shards"]),
     (["Autoencoder"], [f"{AE_PARAMS:,} parameters"]),
     (["Denoiser"], [f"{DN_PARAMS:,} parameters"])]
for i, (b_, p_) in enumerate(A):
    x = LX + i * (wA + gA)
    block(x, yA, wA, hA, b_, p_, "accepted", pitch=3.4)
    if i:
        arrow(cv, (x - gA + 0.3, yA + hA / 2), (x - 0.3, yA + hA / 2), head=3.6)

swatch(LX, Y(T2 + 27.6), "optional", True)
text(cv, LX + 5.0, Y(T2 + 27.6), "Full system", bold=True)
text(cv, LX + 5.0 + tw("Full system", True) + 1.6, Y(T2 + 27.6), "modules specified in this work")
gB = 4.0
wB = (span - 5 * gB) / 6
hB = 15.5
yB = Y(T2 + 30.6 + hB)
B = [(["Generation", "conditioning"], ["five inputs"]),
     (["Steering"], ["guidance, SMC"]),
     (["Maturation"], ["edits within a", "mutation budget"]),
     (["Judging"], ["co-folding", "ensemble and", "off-target panel"]),
     (["Liability", "channels"], ["chemical, MHC-II,", "glycan"]),
     (["Portfolio", "selection"], ["fixed-size set", "of N binders"])]
for i, (b_, p_) in enumerate(B):
    x = LX + i * (wB + gB)
    block(x, yB, wB, hB, b_, p_, "optional", dashed=True)
    if i:
        arrow(cv, (x - gB + 0.3, yB + hB / 2), (x - 0.3, yB + hB / 2), dashed=True, color=dash_c, head=3.2)
assert T2 + 30.6 + hB <= T2 + H2, (T2 + 30.6 + hB, T2 + H2)

# =============================================================================================
# diagnostics: overlapping texts (the save() checks do not test these)
# =============================================================================================
import matplotlib.text as mtext  # noqa: E402

fig.canvas.draw()
items = [(t, t.get_window_extent(R)) for t in fig.findobj(mtext.Text) if t.get_text().strip() and t.get_visible()]
bad = []
for i in range(len(items)):
    for j in range(i + 1, len(items)):
        a, b = items[i][1], items[j][1]
        if a.x0 < b.x1 - 0.5 and b.x0 < a.x1 - 0.5 and a.y0 < b.y1 - 0.5 and b.y0 < a.y1 - 0.5:
            bad.append((items[i][0].get_text()[:25], items[j][0].get_text()[:25]))
print("text overlaps:", bad)
print("H =", H)

rec = save(fig, "fig_system", __file__, seed=None,
           inputs=[str(COUNTS_PY), str(Path(__file__).resolve().parents[1] / "assets" / "biorender" / "PROVENANCE.json")],
           notes="Schematic panels a and b (third-party art, see assets/biorender/PROVENANCE.json); parameter counts from Lock v2.")
print(rec["layout_problems"], rec["size_mm"])
