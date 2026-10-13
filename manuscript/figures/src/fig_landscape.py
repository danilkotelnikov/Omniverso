"""Figure 2: published antibody and nanobody generators (Introduction 1.4).

Panels: a timeline by family and first public date; b capability matrix of the 21 antibody and nanobody
generators; c published compute.
Data: manuscript/ledger/landscape.json (read at run time) and the table tab_103_compute in
manuscript/sections/103-generative-protein-models.md (parsed at run time).
"""
import json
import math
import re
import sys
from datetime import date
from pathlib import Path

from matplotlib.patches import Circle, Polygon, Rectangle, Wedge

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omni_style import *  # noqa: E402,F401,F403
from omni_style import FS, GRID, LINE, MM, OI, ROLES, TEXT, TEXT2  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
LAND_PATH = REPO / "manuscript" / "ledger" / "landscape.json"
SEC103 = REPO / "manuscript" / "sections" / "103-generative-protein-models.md"
DATA = json.loads(LAND_PATH.read_text(encoding="utf-8"))

# ================================================================================================
# data
# ================================================================================================
AB = [e for e in DATA if e["family"] == "antibody_generator"]
SP = [e for e in DATA if e["family"] == "structure_prediction"]
PG = [e for e in DATA if e["family"] == "protein_generator"]
assert (len(DATA), len(AB), len(SP), len(PG)) == (35, 21, 8, 6)


def fyear(iso):
    d = date.fromisoformat(iso)
    return d.year + (d.timetuple().tm_yday - 1) / (366 if d.year % 4 == 0 else 365)


# panel b order: first public date ascending, the undated report last within 2025
AB.sort(key=lambda e: e["date_first_public"] or "2025-12-31")
SHORT_AB = {"Absci 2023 zero-shot HER2 design": "Absci 2023", "tFold system (Wu et al.)": "tFold system"}
for i, e in enumerate(AB, 1):
    e["row"] = i
    e["label"] = SHORT_AB.get(e["system"], e["system"]) + (" †" if e["reference_key"] is None else "")
    assert len(e["label"]) <= 20, e["label"]
    # the field named self_proteome_panel must be n/r everywhere (no paper read reports one)
    assert e["self_proteome_panel"] == "n/r", e["system"]
assert [e["system"] for e in AB if e["date_first_public"] is None] == ["JAM-2"]
assert [e["reference_key"] for e in AB if e["system"] == "JAM-2"] == [None]

# marks: "f" filled, "h" half, "e" empty, "n" not reported (text n/r)
MAP_FW = {"generated": "f", "partial": "h", "fixed": "e", "n/r": "n"}
MAP_EP = {"yes": "f", "optional": "h", "no": "e", "n/r": "n"}
MAP_SP = {"self_proteome": "f", "off_target_panel": "h", "pooled_cross_screen": "h", "single_decoy": "h",
          "none_reported": "n"}
MAP_WL = {"yes": "f", "partial": "h", "no": "e"}
MAP_WR = {"yes": "f", "partial": "h", "no": "e", "n/r": "n"}


def fmt_marks(e):
    toks = set(e["formats"])
    assert toks <= {"Fv", "VHH", "scFv", "Fab", "IgG", "VH"}, toks
    return ["f" if "VHH" in toks else "e",
            "f" if toks & {"Fv", "scFv", "Fab"} else "e",
            "f" if "IgG" in toks else "e"]


for e in AB:
    e["marks"] = fmt_marks(e) + [MAP_FW[e["framework_handling"]], MAP_EP[e["epitope_conditioning"]],
                                 MAP_SP[e["specificity_panel"]], MAP_WL[e["wet_lab_validation"]],
                                 MAP_WR[e["weights_released"]]]
# facts the brief asks to be checked against the file
assert not any(e["marks"][5] == "f" for e in AB)                       # no filled self-proteome cell
assert {e["system"] for e in AB if e["marks"][3] == "f"} == {"AbDiffuser", "IgDiff", "TFDesign-sdAb"}
assert {e["system"] for e in AB if e["marks"][3] == "h"} == {"JAM-2", "Ophiuchus-Ab"}
assert {e["system"] for e in AB if e["marks"][5] == "h"} == {"Chai-2", "JAM", "mBER", "BoltzGen", "JAM-2", "Origin-1",
                                                              "Germinal", "RFantibody"}

# ---- compute from the file (antibody generators) -----------------------------------------------
HAS_HOURS = []
AB_C = {}
for e in AB:
    for c in e["compute"]:
        if any(c.get(k) is not None for k in ("gpu_hours_calculated", "gpu_hours_low", "gpu_hours", "gpu_hours_high")):
            HAS_HOURS.append(e["system"])
            AB_C[e["system"]] = c
N_NO_HOURS = len(AB) - len(set(HAS_HOURS))
assert N_NO_HOURS == 16, N_NO_HOURS
assert set(AB_C) == {"IgDiff", "IgGM", "AgForce", "Germinal", "Origin-1"}
assert AB_C["IgGM"]["gpu_hours_calculated"] == 2 * 5 * 24 * 8 and AB_C["IgDiff"]["gpu_hours_calculated"] == 18 * 8
assert AB_C["AgForce"]["gpu_hours_calculated"] == 2

# ---- compute from the table tab_103_compute (parsed at run time) --------------------------------
ROWS = {}
for ln in SEC103.read_text(encoding="utf-8").splitlines():
    if ln.startswith("|") and not ln.startswith("|---"):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == 5:
            ROWS[cells[0]] = cells


def row(prefix):
    hit = [v for k, v in ROWS.items() if k.startswith(prefix)]
    assert len(hit) == 1, (prefix, len(hit))
    return hit[0]


def gpu_hours_from_days(prefix):
    cell = row(prefix)[3]
    m = re.search(r"(\d+) days? on (\d+) (A[\w-]+)", cell)
    days, gpus, card = int(m.group(1)), int(m.group(2)), m.group(3)
    return days * 24 * gpus, card, cell


GH_FRAME, CARD_FRAME, _ = gpu_hours_from_days("FrameFlow")
GH_MULTI, CARD_MULTI, _ = gpu_hours_from_days("MultiFlow")
GH_FOLD, CARD_FOLD, _cell = gpu_hours_from_days("FoldFlow-2")
assert (GH_FRAME, GH_MULTI, GH_FOLD) == (48, 288, 192) and "(192 GPU-hours)" in _cell


def exposures(prefix):
    r = row(prefix)
    m = re.search(r"(\d+) k × (\d+) × (\d+)$", r[3])
    steps, gpus, batch = int(m.group(1)) * 1000, int(m.group(2)), int(m.group(3))
    val = steps * gpus * batch / 1e6
    assert f"{val:.1f}" == r[4].replace(" M", ""), (prefix, val, r[4])
    return val


EXPO = [  # (label, value in millions of sample exposures, calculated from the table)
    ("M_FS, with triangle", exposures("Proteina M_FS, 5 triangle layers")),
    ("M_FS, no triangle", exposures("Proteina M_FS, no triangle layers")),
    ("M_21M", exposures("Proteina M_21M")),
]
EXPO_C = [
    ("Autoencoder, AFDB", exposures("Proteina-Complexa autoencoder, AFDB stage")),
    ("Autoencoder, PDB", exposures("Proteina-Complexa autoencoder, PDB stage")),
    ("Denoiser, pretraining", exposures("Proteina-Complexa denoiser, pretraining")),
    ("Denoiser, fine-tuning", exposures("Proteina-Complexa denoiser, fine-tuning")),
]

# ================================================================================================
# canvas and helpers
# ================================================================================================
H = 170.0
fig, cv = new_canvas(W_FULL, H)
RND = fig.canvas.get_renderer()


def Y(t):
    return H - t


def tw(s, bold=False):
    """Width of a string in mm at the body size."""
    t = cv.text(0, 0, s, fontsize=FS, fontweight="bold" if bold else "normal")
    w = t.get_window_extent(RND).width / fig.dpi / MM
    t.remove()
    return w


BLUE, SKY, GREY = OI["blue"], OI["sky"], "#5D6773"
TEAL_FACE, TEAL_EDGE = ROLES["accepted"]
BAND = "#F3F5F7"


def mark(x, y, state, d=2.5, color=BLUE, lw=0.8, z=4):
    """Circle mark: f filled, h left half filled, e empty (white)."""
    r = d / 2
    if state == "f":
        cv.add_patch(Circle((x, y), r, fc=color, ec=color, lw=lw, zorder=z))
        return
    cv.add_patch(Circle((x, y), r, fc="white", ec=color, lw=lw, zorder=z))
    if state == "h":
        cv.add_patch(Wedge((x, y), r, 90, 270, fc=color, ec=color, lw=lw, zorder=z + 0.1))


def diamond(x, y, d=3.0, fc=TEAL_EDGE, ec=TEAL_EDGE, z=4):
    r = d / 2
    cv.add_patch(Polygon([(x - r, y), (x, y + r), (x + r, y), (x, y - r)], fc=fc, ec=ec, lw=0.8, zorder=z))


def lab(x, y, s, ha="left", va="center", color=TEXT, bold=False, bg=None):
    kw = {"bbox": {"fc": bg, "ec": "none", "pad": 0.25}} if bg else {}
    return cv.text(x, y, s, fontsize=FS, ha=ha, va=va, color=color, fontweight="bold" if bold else "normal",
                   linespacing=1.15, zorder=5, **kw)


LX = 2.0
# ================================================================================================
# a  timeline by family
# ================================================================================================
panel_label(cv, "a", LX, Y(1.0))
panel_title(cv, LX + 5.5, Y(1.2), "Published systems by family and first public date")

T0, T1 = 2021.0, 2026.7
AX0, AX1 = 27.0, 173.0
xt = lambda t: AX0 + (t - T0) / (T1 - T0) * (AX1 - AX0)

LANE_STRUCT = (6.5, 18.5)
LANE_PROT = (18.5, 30.5)
LANE_AB_TOP = 30.5
DIA = 2.5          # antibody mark diameter
PITCH = 2.7        # swarm row pitch

# swarm of the antibody lane (greedy rows; the number is written to the right of each mark)
items = []
for e in AB:
    if e["date_first_public"] is None:
        continue
    items.append((e["row"], xt(fyear(e["date_first_public"])), tw(str(e["row"]))))
rows_end, ab_row = [], {}
for key, x, lw in sorted(items, key=lambda t: t[1]):
    for r, end in enumerate(rows_end):
        if end <= x - DIA / 2:
            ab_row[key], rows_end[r] = r, x + DIA / 2 + 0.6 + lw + 0.9
            break
    else:
        ab_row[key] = len(rows_end)
        rows_end.append(x + DIA / 2 + 0.6 + lw + 0.9)
n_sw = len(rows_end)
JAM2_ROW = n_sw                                    # the undated report sits in its own row
LANE_AB = (LANE_AB_TOP, LANE_AB_TOP + 2.4 + (n_sw + 1) * PITCH + 0.4)
AXIS_Y = LANE_AB[1] + 0.5

# lane bands, lane names, year grid
for (a0, a1), name, shade in [(LANE_STRUCT, "Structure\nprediction", True), (LANE_PROT, "Protein\ngenerators", False),
                              (LANE_AB, "Antibody and\nnanobody\ngenerators", True)]:
    if shade:
        cv.add_patch(Rectangle((LX, Y(a1)), AX1 + 1.5 - LX, a1 - a0, fc=BAND, ec="none", zorder=0))
    cv.text(LX, Y((a0 + a1) / 2), name, fontsize=FS, ha="left", va="center", color=TEXT, linespacing=1.15)
for yr in range(2021, 2027):
    x = xt(yr)
    line(cv, (x, Y(LANE_STRUCT[0])), (x, Y(AXIS_Y)), color=GRID, lw=0.5, zorder=0.5)
    line(cv, (x, Y(AXIS_Y)), (x, Y(AXIS_Y) - 1.1), lw=0.75)
    lab(x, Y(AXIS_Y + 3.2), str(yr), ha="center")
line(cv, (AX0, Y(AXIS_Y)), (AX1, Y(AXIS_Y)), lw=0.75)

# structure prediction and protein generators: one line each, labels alternate above and below
SHORT_NONAB = {"AlphaFold 2": "AF2", "AlphaFold-Multimer": "AF-M", "IgFold": "IgFold",
               "ABodyBuilder2 (ImmuneBuilder)": "ABB2", "AlphaFold 3": "AF3", "Chai-1": "Chai-1", "Boltz-1": "Boltz-1",
               "Boltz-2": "Boltz-2", "RFdiffusion": "RFdiffusion", "Chroma": "Chroma", "FrameFlow": "FrameFlow",
               "Proteina": "Proteina", "La-Proteina": "La-Proteina", "Proteina-Complexa": "Complexa"}
PLACE = {"AF2": ("up", "center"), "AF-M": ("dn", "center"), "IgFold": ("up", "center"), "ABB2": ("dn", "center"),
         "AF3": ("up", "center"), "Chai-1": ("dn", "center"), "Boltz-1": ("up", "center"), "Boltz-2": ("dn", "center"),
         "RFdiffusion": ("up", "right"), "FrameFlow": ("dn", "center"), "Chroma": ("up", "left"),
         "Proteina": ("up", "center"), "La-Proteina": ("dn", "center"), "Complexa": ("up", "center")}
assert {SHORT_NONAB[e["system"]] for e in SP + PG} == set(PLACE)
for lane, ents, color, bg in [(LANE_STRUCT, SP, GREY, BAND), (LANE_PROT, PG, SKY, "white")]:
    yc = (lane[0] + lane[1]) / 2
    line(cv, (AX0, Y(yc)), (AX1, Y(yc)), color="#B5BCC4", lw=0.6, zorder=1)
    for e in ents:
        x = xt(fyear(e["date_first_public"]))
        s_ = SHORT_NONAB[e["system"]]
        side, al = PLACE[s_]
        cv.add_patch(Circle((x, Y(yc)), 0.95, fc=color, ec=color, zorder=3))
        dy = -3.1 if side == "up" else 3.1
        ox = {"center": 0.0, "right": 1.0, "left": -1.0}[al]
        lab(x + ox, Y(yc + dy), s_, ha=al, bg=bg)

# antibody lane
x_first = None
for e in AB:
    if e["date_first_public"] is None:
        continue
    x = xt(fyear(e["date_first_public"]))
    x_first = x if x_first is None else x_first
    y = LANE_AB_TOP + 2.4 + ab_row[e["row"]] * PITCH
    mark(x, Y(y), e["marks"][6], d=DIA)
    lab(x + DIA / 2 + 0.6, Y(y), str(e["row"]), bg=BAND)
# JAM-2: no date; dashed span over 2025, mark at mid-year, labelled undated
j = next(e for e in AB if e["system"] == "JAM-2")
yj = LANE_AB_TOP + 2.4 + JAM2_ROW * PITCH
line(cv, (xt(2025.0), Y(yj)), (xt(2026.0), Y(yj)), dashed=True, lw=0.8, color=BLUE)
for xx in (xt(2025.0), xt(2026.0)):
    line(cv, (xx, Y(yj) - 0.9), (xx, Y(yj) + 0.9), lw=0.8, color=BLUE)
mark(xt(2025.5), Y(yj), j["marks"][6], d=DIA)
lab(xt(2025.5) + DIA / 2 + 0.6, Y(yj), f"{j['row']} †", bg=BAND)
lab(xt(2025.0) - 1.2, Y(yj), "undated, 2025", ha="right", bg=BAND)
# key for the antibody lane (empty area at the left of the lane)
kx, ky = AX0 + 1.5, LANE_AB_TOP + 2.4
assert kx + tw("Numbers: rows of b") < x_first - DIA / 2 - 1.0
lab(kx, Y(ky), "Numbers: rows of b", color=TEXT2)
lab(kx, Y(ky + PITCH + 0.4), "Laboratory test:", color=TEXT2)
for i, (st, s_) in enumerate([("f", "yes"), ("h", "partial"), ("e", "no")]):
    yy = ky + 2 * PITCH + 1.2 + i * PITCH
    mark(kx + 1.25, Y(yy), st, d=DIA)
    lab(kx + 3.4, Y(yy), s_)

# ================================================================================================
# b  capability matrix
# ================================================================================================
R2 = AXIS_Y + 6.0
panel_label(cv, "b", LX, Y(R2))
panel_title(cv, LX + 5.5, Y(R2 + 0.3), "Reported capabilities of 21 generators")

CW = 6.0                      # cell width
RP = 3.1                      # row pitch
MX0 = 27.5
GAP = 1.6
col_x = [MX0 + i * CW + (GAP if i >= 3 else 0) for i in range(8)]
col_c = [x + CW / 2 for x in col_x]
HEADS = ["VHH", "Fv, scFv,\nFab", "IgG", "Free\nframework", "Epitope\nconditioning", "Self-proteome\npanel",
         "Wet-lab\nvalidation", "Weights\nreleased"]
M_TOP = R2 + 22.5             # top of the first row (from the figure top)
m_right = col_x[-1] + CW
for xc, h in zip(col_c, HEADS):
    cv.text(xc, Y(M_TOP - 1.0), h, fontsize=FS, rotation=90, ha="center", va="bottom", color=TEXT,
            linespacing=1.0, multialignment="left")
bx0, bx1 = col_x[0] + 0.6, col_x[2] + CW - 0.6
by = M_TOP - 1.0 - 11.6
line(cv, (bx0, Y(by)), (bx1, Y(by)), lw=0.6)
line(cv, (bx0, Y(by)), (bx0, Y(by) - 1.0), lw=0.6)
line(cv, (bx1, Y(by)), (bx1, Y(by) - 1.0), lw=0.6)
lab((bx0 + bx1) / 2, Y(by - 2.2), "Format", ha="center")
for i, e in enumerate(AB):
    yc = M_TOP + (i + 0.5) * RP
    if i % 2 == 0:
        cv.add_patch(Rectangle((LX, Y(yc + RP / 2)), m_right + 0.8 - LX, RP, fc=BAND, ec="none", zorder=0))
    lab(LX + 3.8, Y(yc), str(e["row"]), ha="right", color=TEXT2)
    lab(LX + 5.0, Y(yc), e["label"])
    for xc, st in zip(col_c, e["marks"]):
        if st == "n":
            lab(xc, Y(yc), "n/r", ha="center", color=TEXT2)
        else:
            mark(xc, Y(yc), st, d=2.6)
M_BOT = M_TOP + 21 * RP
line(cv, (LX, Y(M_BOT)), (m_right + 0.8, Y(M_BOT)), lw=0.5, color=LINE)
ly = M_BOT + 3.6
x = LX + 0.6
for st, s_ in [("f", "yes"), ("h", "partial"), ("e", "no")]:
    mark(x + 1.3, Y(ly), st, d=2.6)
    lab(x + 3.3, Y(ly), s_)
    x += 3.3 + tw(s_) + 3.2
lab(x, Y(ly), "n/r", color=TEXT2)
lab(x + tw("n/r") + 1.2, Y(ly), "not reported")
note_lines = ["Half, by column: partly generated; optional; narrower",
              "counter-screen; expression only; partial release.",
              "† Technical report without registry identifier."]
for k, s_ in enumerate(note_lines):
    assert LX + 0.6 + tw(s_) < 86.0, s_
    lab(LX + 0.6, Y(ly + 3.9 + k * 3.3), s_, color=TEXT2)
B_BOTTOM = ly + 3.9 + 2 * 3.3 + 1.6

# ================================================================================================
# c  published compute
# ================================================================================================
CX = 90.0
panel_label(cv, "c", CX, Y(R2))
panel_title(cv, CX + 5.5, Y(R2 + 0.3), "Published compute")
LBL_R = CX + 29.0             # right edge of row labels
PX0, PX1 = CX + 31.0, 173.0   # axis x range, mm
CP = 3.3                      # row pitch
GG = 0.6                      # extra space before a group header


def lx(v, lo, hi):
    return PX0 + (math.log10(v) - lo) / (hi - lo) * (PX1 - PX0)


class Cursor:
    """Hands out row centres from the top (mm), with a small gap before each group header."""

    def __init__(self, y):
        self.y0 = self.y = y
        self.first = True

    def line(self, header=False):
        if header and not self.first:
            self.y += GG
        self.first = False
        yc = self.y + CP / 2
        self.y += CP
        return yc


def axis_block(y_top, y_bot, lo, hi, ticks, title, first_header):
    """Gridlines, bottom axis with ticks, and the axis title on the first header line (right aligned)."""
    for t in ticks:
        xx = lx(t, lo, hi)
        line(cv, (xx, Y(y_top)), (xx, Y(y_bot)), color=GRID, lw=0.5, zorder=0.5)
        line(cv, (xx, Y(y_bot)), (xx, Y(y_bot) - 1.1), lw=0.75)
        lab(xx, Y(y_bot + 2.9), f"{t:,}", ha="center")
    line(cv, (PX0, Y(y_bot)), (PX1, Y(y_bot)), lw=0.75)
    assert CX + tw(first_header, bold=True) + 2.0 < PX1 + 1.0 - tw(title)
    lab(PX1 + 1.0, Y(y_top + CP / 2), title, ha="right", color=TEXT2, bg="white")


def val_text(x_mark, y, s_):
    """Value beside a single mark: to the right if it fits inside the axis, else to the left."""
    if x_mark + 1.9 + tw(s_) <= PX1 + 1.0:
        lab(x_mark + 1.9, Y(y), s_, bg="white")
    else:
        lab(x_mark - 1.9, Y(y), s_, ha="right", bg="white")


def header(y, s_, color=TEXT):
    lab(CX, Y(y), s_, bold=True, color=color, bg="white")


def rlabel(y, s_):
    lab(LBL_R, Y(y), s_, ha="right")


def range_row(y, lo, hi, a, b, txt_lo, txt_hi, fc, ec):
    xa, xb = lx(lo, a, b), lx(hi, a, b)
    cv.add_patch(Rectangle((xa, Y(y) - 0.9), xb - xa, 1.8, fc=fc, ec=ec, lw=0.9, zorder=4))
    lab(xa - 1.5, Y(y), txt_lo, ha="right", bg="white")
    lab(xb + 1.5, Y(y), txt_hi, ha="left", bg="white")


# ---- c1  GPU-hours ----------------------------------------------------------------------------
LO1, HI1 = 0, 4
cur = Cursor(R2 + 6.5)
H1 = "Training, protein generators"
header(cur.line(True), H1)
for name, card, gh in [("FrameFlow", CARD_FRAME, GH_FRAME), ("MultiFlow", CARD_MULTI, GH_MULTI),
                       ("FoldFlow-2", CARD_FOLD, GH_FOLD)]:
    y = cur.line()
    rlabel(y, f"{name}, {card.split('-')[0]}")
    mark(lx(gh, LO1, HI1), Y(y), "f", d=2.4, color=SKY)
    val_text(lx(gh, LO1, HI1), y, f"{gh:,}")
header(cur.line(True), "Training, antibody generators")
for name in ["IgDiff", "IgGM", "AgForce"]:         # order of panel b (first public date)
    c = AB_C[name]
    v = c["gpu_hours_calculated"]
    y = cur.line()
    rlabel(y, f"{name}, {c['hardware']}")
    mark(lx(v, LO1, HI1), Y(y), "f", d=2.4, color=BLUE)
    val_text(lx(v, LO1, HI1), y, f"{v:,}")
header(cur.line(True), "Inference, antibody generators")
g = AB_C["Germinal"]
y = cur.line()
rlabel(y, f"Germinal, {g['hardware']}")
range_row(y, g["gpu_hours_low"], g["gpu_hours_high"], LO1, HI1, f"{g['gpu_hours_low']:,}",
          f"{g['gpu_hours_high']:,}", BLUE, BLUE)
o = AB_C["Origin-1"]
y = cur.line()
rlabel(y, f"Origin-1, {o['hardware']}")
mark(lx(o["gpu_hours"], LO1, HI1), Y(y), "f", d=2.4, color=BLUE)
val_text(lx(o["gpu_hours"], LO1, HI1), y, f"about {o['gpu_hours']:,}")
yb1 = cur.y + 0.4
axis_block(cur.y0, yb1, LO1, HI1, [1, 10, 100, 1000, 10000], "GPU-hours, log scale", H1)

# ---- c2  training sample exposures -----------------------------------------------------------
LO2, HI2 = 0, 3.2
cur = Cursor(yb1 + 8.0)
H2 = "Proteina"
header(cur.line(True), H2)
for name, v in EXPO:
    y = cur.line()
    rlabel(y, name)
    mark(lx(v, LO2, HI2), Y(y), "f", d=2.4, color=SKY)
    val_text(lx(v, LO2, HI2), y, f"{v:.1f}")
header(cur.line(True), "Proteina-Complexa")
for name, v in EXPO_C:
    y = cur.line()
    rlabel(y, name)
    mark(lx(v, LO2, HI2), Y(y), "f", d=2.4, color=SKY)
    val_text(lx(v, LO2, HI2), y, f"{v:.1f}")
yb2 = cur.y + 0.4
axis_block(cur.y0, yb2, LO2, HI2, [1, 10, 100, 1000], "Million samples, log scale", H2)
C_BOTTOM = yb2 + 5.0
print("a axis", round(AXIS_Y, 1), "b bottom", round(B_BOTTOM, 1), "c bottom", round(C_BOTTOM, 1), "canvas", H,
      "swarm rows", n_sw)

rec = save(fig, "fig_landscape", __file__, seed=None, inputs=[str(LAND_PATH), str(SEC103)],
           notes="Published systems only; no plan rows.")
print(rec["layout_problems"], rec["size_mm"])
