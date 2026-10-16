"""fig_landscape plot layer (design E): published antibody and nanobody generators (Introduction 1.4).

Three data graphics, all matplotlib, one transparent layer of the figure size:
a  timeline by family and first public date; b  capability matrix of the 21 generators; c  published compute in GPU-hours.
Data, ordering, marks and colours (Okabe-Ito) are those of alt/src/fig_landscape.py: manuscript/ledger/landscape.json and the table
tab_103_compute of manuscript/sections/103-generative-protein-models.md, both read at run time. The page (figs/fig_landscape.html) adds the
panel letters with the laboratory and computer markers, the legend texts, the notes and two annotations; it takes their positions from the JSON
printed at the end (LEG, mm, x from the left and t from the top edge). Panel titles are not drawn.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_landscape.py
"""
import json
import math
import re
import sys
from datetime import date
from pathlib import Path

from matplotlib.patches import Circle, Rectangle, Wedge

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as O  # noqa: E402

REPO = Path(__file__).resolve().parents[4]
LAND_PATH = REPO / "manuscript" / "ledger" / "landscape.json"
SEC103 = REPO / "manuscript" / "sections" / "103-generative-protein-models.md"
DATA = json.loads(LAND_PATH.read_text(encoding="utf-8"))
TOK = json.loads((Path(__file__).resolve().parents[2] / "src" / "design_tokens_E.json").read_text(encoding="utf-8"))

# ================================================================================================
# data (as in the alt script)
# ================================================================================================
AB = [e for e in DATA if e["family"] == "antibody_generator"]
SP = [e for e in DATA if e["family"] == "structure_prediction"]
PG = [e for e in DATA if e["family"] == "protein_generator"]
assert (len(DATA), len(AB), len(SP), len(PG)) == (35, 21, 8, 6)


def fyear(iso):
    dd = date.fromisoformat(iso)
    return dd.year + (dd.timetuple().tm_yday - 1) / (366 if dd.year % 4 == 0 else 365)


AB.sort(key=lambda e: e["date_first_public"] or "2025-12-31")
SHORT_AB = {"Absci 2023 zero-shot HER2 design": "Absci 2023", "tFold system (Wu et al.)": "tFold system"}
for i, e in enumerate(AB, 1):
    e["row"] = i
    e["label"] = SHORT_AB.get(e["system"], e["system"]) + (" †" if e["reference_key"] is None else "")
    assert len(e["label"]) <= 20, e["label"]
    assert e["self_proteome_panel"] == "n/r", e["system"]
assert [e["system"] for e in AB if e["date_first_public"] is None] == ["JAM-2"]
assert [e["reference_key"] for e in AB if e["system"] == "JAM-2"] == [None]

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
assert not any(e["marks"][5] == "f" for e in AB)
assert {e["system"] for e in AB if e["marks"][3] == "f"} == {"AbDiffuser", "IgDiff", "TFDesign-sdAb"}
assert {e["system"] for e in AB if e["marks"][3] == "h"} == {"JAM-2", "Ophiuchus-Ab"}
assert {e["system"] for e in AB if e["marks"][5] == "h"} == {"Chai-2", "JAM", "mBER", "BoltzGen", "JAM-2", "Origin-1",
                                                              "Germinal", "RFantibody"}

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

# ================================================================================================
# canvas and helpers. Layout is in mm from the top edge (t); the canvas is drawn 170 mm high and cropped to the used height at the end.
# ================================================================================================
W, H0 = 178.0, 170.0
fig, cv = new_plot_canvas(W, H0)
RND = fig.canvas.get_renderer()
INK, SUB = TOK["color"]["ink"], TOK["color"]["sub"]
BODY, TICK = 6.2, 6.0
GRID, BAND = "#DADADA", "#F3F3F3"
BLUE, SKY = O.OI["blue"], O.OI["sky"]
GREYPT = TOK["color"]["family"]["grey"]["edge"]
LINEC = TOK["color"]["line"]
DASH = tuple(TOK["geometry"]["dash"])
LEG = {}                                   # positions handed to the page


def Y(t):
    return H0 - t


def tw(s, bold=False, fs=BODY):
    """Width of a string in mm."""
    t = cv.text(0, 0, s, fontsize=fs, fontweight="bold" if bold else "normal")
    w = t.get_window_extent(RND).width / fig.dpi / O.MM
    t.remove()
    return w


def hline(p0, p1, dashed=False, lw=0.5, color=LINEC, zorder=1):
    cv.plot([p0[0], p1[0]], [p0[1], p1[1]], color=color, lw=lw, ls=(0, DASH) if dashed else "-",
            solid_capstyle="butt", zorder=zorder)


def lab(x, y, s, ha="left", va="center", color=INK, bold=False, bg=None, fs=BODY):
    kw = {"bbox": {"fc": bg, "ec": "none", "pad": 0.25}} if bg else {}
    return cv.text(x, y, s, fontsize=fs, ha=ha, va=va, color=color, fontweight="bold" if bold else "normal",
                   linespacing=1.15, zorder=5, **kw)


def mark(x, y, state, dia=2.5, color=BLUE, lw=0.6, z=4):
    """Circle mark: f filled, h left half filled, e empty (white)."""
    r = dia / 2
    if state == "f":
        cv.add_patch(Circle((x, y), r, fc=color, ec=color, lw=lw, zorder=z))
        return
    cv.add_patch(Circle((x, y), r, fc="white", ec=color, lw=lw, zorder=z))
    if state == "h":
        cv.add_patch(Wedge((x, y), r, 90, 270, fc=color, ec=color, lw=lw, zorder=z + 0.1))


LX = 2.0
# ================================================================================================
# a  timeline by family
# ================================================================================================
T0, T1 = 2021.0, 2026.7
AX0, AX1 = 27.0, 173.0
xt = lambda t: AX0 + (t - T0) / (T1 - T0) * (AX1 - AX0)  # noqa: E731

A_TOP = 4.6                               # the panel letter sits above the first lane
LANE_STRUCT = (A_TOP, A_TOP + 12.0)
LANE_PROT = (LANE_STRUCT[1], LANE_STRUCT[1] + 12.0)
LANE_AB_TOP = LANE_PROT[1]
DIA = 2.5
PITCH = 2.7

items = []
for e in AB:
    if e["date_first_public"] is None:
        continue
    items.append((e["row"], xt(fyear(e["date_first_public"])), tw(str(e["row"]))))
rows_end, ab_row = [], {}
for key, x, lw_ in sorted(items, key=lambda t: t[1]):
    for r, end in enumerate(rows_end):
        if end <= x - DIA / 2:
            ab_row[key], rows_end[r] = r, x + DIA / 2 + 0.6 + lw_ + 0.9
            break
    else:
        ab_row[key] = len(rows_end)
        rows_end.append(x + DIA / 2 + 0.6 + lw_ + 0.9)
n_sw = len(rows_end)
JAM2_ROW = n_sw
LANE_AB = (LANE_AB_TOP, LANE_AB_TOP + 2.4 + (n_sw + 1) * PITCH + 0.4)
AXIS_Y = LANE_AB[1] + 0.5

for (a0, a1), name, shade in [(LANE_STRUCT, "Structure\nprediction", True), (LANE_PROT, "Protein\ngenerators", False),
                              (LANE_AB, "Antibody and\nnanobody\ngenerators", True)]:
    if shade:
        cv.add_patch(Rectangle((LX, Y(a1)), AX1 + 1.5 - LX, a1 - a0, fc=BAND, ec="none", zorder=0))
    lab(LX, Y((a0 + a1) / 2), name, color=INK)
for yr in range(2021, 2027):
    x = xt(yr)
    hline((x, Y(LANE_STRUCT[0])), (x, Y(AXIS_Y)), color=GRID, lw=0.5, zorder=0.5)
    hline((x, Y(AXIS_Y)), (x, Y(AXIS_Y) - 1.1), lw=0.5)
    lab(x, Y(AXIS_Y + 3.2), str(yr), ha="center", fs=TICK)
hline((AX0, Y(AXIS_Y)), (AX1, Y(AXIS_Y)), lw=0.5)

SHORT_NONAB = {"AlphaFold 2": "AF2", "AlphaFold-Multimer": "AF-M", "IgFold": "IgFold",
               "ABodyBuilder2 (ImmuneBuilder)": "ABB2", "AlphaFold 3": "AF3", "Chai-1": "Chai-1", "Boltz-1": "Boltz-1",
               "Boltz-2": "Boltz-2", "RFdiffusion": "RFdiffusion", "Chroma": "Chroma", "FrameFlow": "FrameFlow",
               "Proteina": "Proteina", "La-Proteina": "La-Proteina", "Proteina-Complexa": "Complexa"}
PLACE = {"AF2": ("up", "center"), "AF-M": ("dn", "center"), "IgFold": ("up", "center"), "ABB2": ("dn", "center"),
         "AF3": ("up", "center"), "Chai-1": ("dn", "center"), "Boltz-1": ("up", "center"), "Boltz-2": ("dn", "center"),
         "RFdiffusion": ("up", "right"), "FrameFlow": ("dn", "center"), "Chroma": ("up", "left"),
         "Proteina": ("up", "center"), "La-Proteina": ("dn", "center"), "Complexa": ("up", "center")}
assert {SHORT_NONAB[e["system"]] for e in SP + PG} == set(PLACE)
for lane, ents, color, bg in [(LANE_STRUCT, SP, GREYPT, BAND), (LANE_PROT, PG, SKY, "white")]:
    yc = (lane[0] + lane[1]) / 2
    hline((AX0, Y(yc)), (AX1, Y(yc)), color="#BDBDBD", lw=0.5, zorder=1)
    for e in ents:
        x = xt(fyear(e["date_first_public"]))
        s_ = SHORT_NONAB[e["system"]]
        side, al = PLACE[s_]
        cv.add_patch(Circle((x, Y(yc)), 0.95, fc=color, ec=color, zorder=3))
        dy = -3.1 if side == "up" else 3.1
        ox = {"center": 0.0, "right": 1.0, "left": -1.0}[al]
        lab(x + ox, Y(yc + dy), s_, ha=al, bg=bg)

x_first = None
for e in AB:
    if e["date_first_public"] is None:
        continue
    x = xt(fyear(e["date_first_public"]))
    x_first = x if x_first is None else x_first
    y = LANE_AB_TOP + 2.4 + ab_row[e["row"]] * PITCH
    mark(x, Y(y), e["marks"][6], dia=DIA)
    lab(x + DIA / 2 + 0.6, Y(y), str(e["row"]), bg=BAND)
j = next(e for e in AB if e["system"] == "JAM-2")
yj = LANE_AB_TOP + 2.4 + JAM2_ROW * PITCH
hline((xt(2025.0), Y(yj)), (xt(2026.0), Y(yj)), dashed=True, lw=0.6, color=BLUE)
for xx in (xt(2025.0), xt(2026.0)):
    hline((xx, Y(yj) - 0.9), (xx, Y(yj) + 0.9), lw=0.6, color=BLUE)
mark(xt(2025.5), Y(yj), j["marks"][6], dia=DIA)
lab(xt(2025.5) + DIA / 2 + 0.6, Y(yj), f"{j['row']} †", bg=BAND)
LEG["a_undated"] = [round(xt(2025.0) - 1.2, 2), round(yj, 2)]            # right-aligned annotation, background BAND
kx, ky = AX0 + 1.5, LANE_AB_TOP + 2.4
assert kx + tw("Numbers: rows of b") < x_first - DIA / 2 - 1.0
LEG["a_numbers"] = [round(kx, 2), round(ky, 2)]
LEG["a_labtest"] = [round(kx, 2), round(ky + PITCH + 0.4, 2)]
LEG["a_key"] = []
for i, (st, s_) in enumerate([("f", "yes"), ("h", "partial"), ("e", "no")]):
    yy = ky + 2 * PITCH + 1.2 + i * PITCH
    mark(kx + 1.25, Y(yy), st, dia=DIA)
    LEG["a_key"].append([round(kx + 3.4, 2), round(yy, 2), s_])

# ================================================================================================
# b  capability matrix
# ================================================================================================
R2 = AXIS_Y + 4.3 + 6.0                   # top of panels b and c: 6 mm below the year labels
CW = 6.0
RP = 3.1
MX0 = 27.5
GAP = 1.6
col_x = [MX0 + i * CW + (GAP if i >= 3 else 0) for i in range(8)]
col_c = [x + CW / 2 for x in col_x]
HEADS = ["VHH", "Fv, scFv,\nFab", "IgG", "Free\nframework", "Epitope\nconditioning", "Self-proteome\npanel",
         "Wet-lab\nvalidation", "Weights\nreleased"]
M_TOP = R2 + 19.5
m_right = col_x[-1] + CW
for xc, h in zip(col_c, HEADS):
    cv.text(xc, Y(M_TOP - 1.0), h, fontsize=BODY, rotation=90, ha="center", va="bottom", color=INK,
            linespacing=1.0, multialignment="left")
bx0_, bx1_ = col_x[0] + 0.6, col_x[2] + CW - 0.6
by_ = M_TOP - 1.0 - 11.6
hline((bx0_, Y(by_)), (bx1_, Y(by_)), lw=0.6)
hline((bx0_, Y(by_)), (bx0_, Y(by_) - 1.0), lw=0.6)
hline((bx1_, Y(by_)), (bx1_, Y(by_) - 1.0), lw=0.6)
lab((bx0_ + bx1_) / 2, Y(by_ - 2.2), "Format", ha="center")
for i, e in enumerate(AB):
    yc = M_TOP + (i + 0.5) * RP
    if i % 2 == 0:
        cv.add_patch(Rectangle((LX, Y(yc + RP / 2)), m_right + 0.8 - LX, RP, fc=BAND, ec="none", zorder=0))
    lab(LX + 3.8, Y(yc), str(e["row"]), ha="right", color=SUB)
    lab(LX + 5.0, Y(yc), e["label"])
    for xc, st in zip(col_c, e["marks"]):
        if st == "n":
            lab(xc, Y(yc), "n/r", ha="center", color=SUB)
        else:
            mark(xc, Y(yc), st, dia=2.6)
M_BOT = M_TOP + 21 * RP
hline((LX, Y(M_BOT)), (m_right + 0.8, Y(M_BOT)), lw=0.5)
ly = M_BOT + 3.6
x = LX + 0.6
LEG["b_legend"] = []
for st, s_ in [("f", "yes"), ("h", "partial"), ("e", "no")]:
    mark(x + 1.3, Y(ly), st, dia=2.6)
    LEG["b_legend"].append([round(x + 3.3, 2), round(ly, 2), s_])
    x += 3.3 + tw(s_) + 3.2
LEG["b_legend"].append([round(x, 2), round(ly, 2), "n/r"])
LEG["b_legend"].append([round(x + tw("n/r") + 1.2, 2), round(ly, 2), "not reported"])
note_lines = ["Half, by column: partly generated; optional; narrower",
              "counter-screen; expression only; partial release.",
              "† Technical report without registry identifier."]
LEG["b_notes"] = []
for k, s_ in enumerate(note_lines):
    assert LX + 0.6 + tw(s_, fs=5.8) < 86.0, s_
    LEG["b_notes"].append([round(LX + 0.6, 2), round(ly + 3.9 + k * 3.1, 2), s_])
B_BOTTOM = ly + 3.9 + 2 * 3.1 + 1.6

# ================================================================================================
# c  published compute, GPU-hours
# ================================================================================================
CX = 90.0
LBL_R = CX + 29.0
PX0, PX1 = CX + 34.0, 173.0
LO1, HI1 = 0, 4
GG = 2.0
N_LINES = 11
C_TOP = R2 + 4.5
AXIS_C = M_BOT
CP = (AXIS_C - 0.4 - C_TOP - 2 * GG) / N_LINES


def lx(v):
    return PX0 + (math.log10(v) - LO1) / (HI1 - LO1) * (PX1 - PX0)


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


def val_text(x_mark, y, s_):
    if x_mark + 1.9 + tw(s_) <= PX1 + 1.0:
        lab(x_mark + 1.9, Y(y), s_, bg="white")
    else:
        lab(x_mark - 1.9, Y(y), s_, ha="right", bg="white")


def header(y, s_):
    lab(CX, Y(y), s_, bold=True, color=INK, bg="white")


def rlabel(y, s_):
    lab(LBL_R, Y(y), s_, ha="right")


def range_row(y, lo, hi, txt_lo, txt_hi, fc, ec):
    xa, xb = lx(lo), lx(hi)
    cv.add_patch(Rectangle((xa, Y(y) - 0.9), xb - xa, 1.8, fc=fc, ec=ec, lw=0.6, zorder=4))
    lab(xa - 1.5, Y(y), txt_lo, ha="right", bg="white")
    lab(xb + 1.5, Y(y), txt_hi, ha="left", bg="white")


cur = Cursor(C_TOP)
H1 = "Training, protein generators"
header(cur.line(True), H1)
for name, card, gh in [("FrameFlow", CARD_FRAME, GH_FRAME), ("MultiFlow", CARD_MULTI, GH_MULTI),
                       ("FoldFlow-2", CARD_FOLD, GH_FOLD)]:
    y = cur.line()
    rlabel(y, f"{name}, {card.split('-')[0]}")
    mark(lx(gh), Y(y), "f", dia=2.4, color=SKY)
    val_text(lx(gh), y, f"{gh:,}")
header(cur.line(True), "Training, antibody generators")
for name in ["IgDiff", "IgGM", "AgForce"]:
    c = AB_C[name]
    v = c["gpu_hours_calculated"]
    y = cur.line()
    rlabel(y, f"{name}, {c['hardware']}")
    mark(lx(v), Y(y), "f", dia=2.4, color=BLUE)
    val_text(lx(v), y, f"{v:,}")
header(cur.line(True), "Inference, antibody generators")
g = AB_C["Germinal"]
y = cur.line()
rlabel(y, f"Germinal, {g['hardware']}")
range_row(y, g["gpu_hours_low"], g["gpu_hours_high"], f"{g['gpu_hours_low']:,}", f"{g['gpu_hours_high']:,}", BLUE, BLUE)
o = AB_C["Origin-1"]
y = cur.line()
rlabel(y, f"Origin-1, {o['hardware']}")
mark(lx(o["gpu_hours"]), Y(y), "f", dia=2.4, color=BLUE)
val_text(lx(o["gpu_hours"]), y, f"about {o['gpu_hours']:,}")
yb1 = AXIS_C
for t in [1, 10, 100, 1000, 10000]:
    xx = lx(t)
    hline((xx, Y(cur.y0)), (xx, Y(yb1)), color=GRID, lw=0.5, zorder=0.5)
    hline((xx, Y(yb1)), (xx, Y(yb1) - 1.1), lw=0.5)
    lab(xx, Y(yb1 + 2.9), f"{t:,}", ha="center", fs=TICK)
hline((PX0, Y(yb1)), (PX1, Y(yb1)), lw=0.5)
assert CX + tw(H1, bold=True) + 2.0 < PX1 + 1.0 - tw("GPU-hours, log scale", fs=5.8)
LEG["c_gpu"] = [round(PX1 + 1.0, 2), round(cur.y0 + CP / 2, 2)]            # right-aligned annotation, background white
assert cur.y + 0.4 <= AXIS_C + 1e-6, (cur.y, AXIS_C)
C_BOTTOM = yb1 + 5.0

# ---- crop the 170 mm canvas to the used height ------------------------------------------------------
HF = round(max(B_BOTTOM, C_BOTTOM) + 1.5, 1)
assert HF <= 170.0, HF
fig.set_size_inches(W * O.MM, HF * O.MM)
cv.set_ylim(H0 - HF, H0)
save_plot_layer(fig, "fig_landscape")
print("H", HF, "R2", round(R2, 2), "M_TOP", round(M_TOP, 2), "M_BOT", round(M_BOT, 2), "swarm rows", n_sw, "c pitch", round(CP, 2))
print("LEG", json.dumps(LEG))
