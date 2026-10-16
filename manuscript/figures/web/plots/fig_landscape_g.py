"""Plot layer of fig_landscape_g (grammar G, type ladder of 2026-10-16 evening; revision after the independent review): selected antibody design and
engineering reports (Introduction 1.4).

a  timeline of 35 systems by family on one true time axis: two sparse lanes with names, and the antibody and nanobody reports as a dot histogram
   (one dot = one system, stacked by calendar quarter); JAM-2 has no release month and is drawn as a dashed span over 2025 without a dot
b  dated list of the 21 reports: only the positive mark is drawn, the three format columns are one cell of format glyphs, the laboratory assay
   and the specificity control are two slots of one column (no ordinal glyph), one legend placed first, family brackets above the columns
c  published compute in GPU-hours (log axis), value beside each point, one short qualifier under each row label

Data, order, marks and colours are those of web/plots/fig_landscape.py (design E page) and alt/src/fig_landscape.py: manuscript/ledger/landscape.json and
the table tab_103_compute of manuscript/sections/103-generative-protein-models.md, both read at run time; every assert of the E script is kept.
Changes against the ledger are explicit (DATE_FIX and the fix_mark calls below, each asserted against the ledger value it replaces); sources are in
tables/fig_landscape.md. Colours: design-E tokens (ink, sub, line, rule, grey family) and Okabe-Ito blue and sky blue; no other hex.
Type: 7 pt labels, 6.5 pt ticks and secondary text, 7.5 pt bold group names (matplotlib renders 7.05, 6.55 and 7.55 so that the PDF is not under the ladder).
The page (figs/fig_landscape_g.html) adds the panel letters, the two icons and the one footnote line, at the positions printed as LEG at the end.

Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_landscape_g.py
"""
import json
import math
import re
import sys
from datetime import date
from pathlib import Path

from matplotlib.colors import to_rgba
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle, Wedge

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402
import omni_style as O  # noqa: E402

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]
LAND_PATH = REPO / "manuscript" / "ledger" / "landscape.json"
SEC103 = REPO / "manuscript" / "sections" / "103-generative-protein-models.md"
DATA = json.loads(LAND_PATH.read_text(encoding="utf-8"))
TOK = json.loads((HERE.parents[2] / "src" / "design_tokens_E.json").read_text(encoding="utf-8"))

# ================================================================================================
# data: ledger as it is, then the explicit corrections of the review (each asserted against the ledger value)
# ================================================================================================
assert len(DATA) == 35
# first public date of the report assessed (preprint, technical report or release); primary records in tables/fig_landscape.md, Table 5
DATE_FIX = {"RFdiffusion": ("2023-07-11", "2022-12-10"),      # bioRxiv v1 10.1101/2022.12.09.519842, posted 2022-12-10 (ledger: Nature)
            "Chroma": ("2023-11-15", "2022-12-02"),           # bioRxiv v1 10.1101/2022.12.01.518682, posted 2022-12-02 (ledger: Nature)
            "Chai-1": ("2024-10-11", "2024-09-09"),           # technical report dated and weights released 2024-09-09 (ledger: bioRxiv)
            "BoltzGen": ("2025-11-24", "2025-10-26"),         # announcement, paper PDF and code 2025-10-26 (ledger: bioRxiv v1)
            "TFDesign-sdAb": ("2025-10-29", "2025-05-14")}    # bioRxiv v1 10.1101/2025.05.09.653014, posted 2025-05-14 (ledger: Cell Discovery)
for e in DATA:
    if e["system"] in DATE_FIX:
        old, new = DATE_FIX[e["system"]]
        assert e["date_first_public"] == old, (e["system"], e["date_first_public"])
        e["date_first_public"] = new

AB = [e for e in DATA if e["family"] == "antibody_generator"]
SP = [e for e in DATA if e["family"] == "structure_prediction"]
PG = [e for e in DATA if e["family"] == "protein_generator"]
assert (len(AB), len(SP), len(PG)) == (21, 8, 6)


def fyear(iso):
    dd = date.fromisoformat(iso)
    return dd.year + (dd.timetuple().tm_yday - 1) / (366 if dd.year % 4 == 0 else 365)


AB.sort(key=lambda e: e["date_first_public"] or "2025-12-31")
SHORT_AB = {"Absci 2023 zero-shot HER2 design": "Absci 2023", "tFold system (Wu et al.)": "tFold 2025"}
for i, e in enumerate(AB, 1):
    e["row"] = i
    e["label"] = SHORT_AB.get(e["system"], e["system"]) + (" †" if e["reference_key"] is None else "")
    assert len(e["label"]) <= 20, e["label"]
    assert e["self_proteome_panel"] == "n/r", e["system"]          # no source reports a self-proteome panel
assert [e["system"] for e in AB if e["date_first_public"] is None] == ["JAM-2"]
assert [e["reference_key"] for e in AB if e["system"] == "JAM-2"] == [None]

# marks: f filled, h half, a n/a (text), n n/r (text), None blank
MAP_FW = {"generated": "f", "partial": "h", "fixed": None, "n/r": "n"}
MAP_EP = {"yes": "f", "optional": "h", "no": None, "n/r": "n"}
MAP_WR = {"yes": "f", "partial": "h", "no": None, "n/r": "n"}
MAP_AS = {"yes": "f", "partial": "h", "no": None}                  # laboratory assay; partial = expression only (IgDiff)


def formats(e):
    toks = set(e["formats"])
    assert toks <= {"Fv", "VHH", "scFv", "Fab", "IgG", "VH"}, toks
    return [bool(toks & {"VHH", "VH"}), bool(toks & {"Fv", "scFv", "Fab"}), ("IgG" in toks)]


for e in AB:
    e["fmt"] = formats(e)
    e["fw"], e["ep"], e["wr"] = MAP_FW[e["framework_handling"]], MAP_EP[e["epitope_conditioning"]], MAP_WR[e["weights_released"]]
    e["assay"] = MAP_AS[e["wet_lab_validation"]]
    e["ctrl"] = e["specificity_panel"] != "none_reported"
    assert e["specificity_panel"] in ("none_reported", "single_decoy", "off_target_panel", "pooled_cross_screen"), e["system"]
    assert not (e["ctrl"] and e["assay"] is None), e["system"]        # a control needs an assay


def fix_mark(system, key, old, new):
    e = next(x for x in AB if x["system"] == system)
    assert e[key] == old, (system, key, e[key])
    e[key] = new


# where the categorical ledger field differs from its own explanation field the explanation is followed (tables/fig_landscape.md, Table 2)
fix_mark("Germinal", "fw", None, "h")        # framework_detail: held by sequence bias, not hard-fixed, mutations permitted
fix_mark("TFDesign-sdAb", "fw", "f", "h")    # framework_detail: at most 3 substitutions at contact positions of an existing sdAb
fix_mark("mBER", "ep", "f", "h")             # conditioning: one hotspot residue, a random surface-exposed residue
fix_mark("GeoFlow-V3", "wr", None, "n")      # weights_detail: weights n/r
fix_mark("Germinal", "wr", "h", "a")         # weights_detail: no model training; third-party parameters
fix_mark("mBER", "wr", "f", "a")             # weights_detail: no training of underlying models; third-party parameters

# breadth of the specificity control as printed number, only where the ledger text states it (tables/fig_landscape.md, Table 3)
CTRL_N = {"Chai-2": 6, "Origin-1": 2, "mBER": 145, "BoltzGen": 1, "Germinal": 1, "JAM-2": 1}
for k in CTRL_N:
    assert next(x for x in AB if x["system"] == k)["ctrl"], k
assert {e["system"] for e in AB if e["fw"] == "f"} == {"AbDiffuser", "IgDiff"}
assert {e["system"] for e in AB if e["fw"] == "h"} == {"JAM-2", "Ophiuchus-Ab", "Germinal", "TFDesign-sdAb"}
assert {e["system"] for e in AB if e["assay"] is None} == {"DiffAb", "UniMoMo", "Ophiuchus-Ab", "AgForce"}
assert {e["system"] for e in AB if e["assay"] == "h"} == {"IgDiff"}
assert {e["system"] for e in AB if e["ctrl"]} == {"Chai-2", "JAM", "mBER", "BoltzGen", "JAM-2", "Origin-1", "Germinal", "RFantibody"}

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
assert CARD_FOLD == "A100-40GB" and "frozen ESM2-650M excluded" in row("FoldFlow-2")[1]

# ================================================================================================
# canvas and helpers; layout in mm from the top edge (t); the canvas is drawn 170 mm high and cropped at the end
# ================================================================================================
W, H0 = 178.0, 170.0
fig, cv = new_plot_canvas(W, H0)
RND = fig.canvas.get_renderer()
FAM, COL = TOK["color"]["family"], TOK["color"]
INK, SUB, LINE, RULE = COL["ink"], COL["sub"], COL["line"], COL["rule"]
GREYF, GREYE = FAM["grey"]["fill"], FAM["grey"]["edge"]
BLUE, SKY = O.OI["blue"], O.OI["sky"]
ROWBAND = to_rgba(RULE, 0.2)                    # zebra of the matrix: the E rule grey at 20 % (an alpha on an E value, as in fig_evidence_g)
LBL, TCK, NAME = 7.05, 6.55, 7.55            # pt: labels, ticks and secondary text, bold group names
PTMM = 25.4 / 72.0
CAP = 0.716                                   # Arial cap height, em
LEG = {}


def Y(t):
    return H0 - t


def tw(s, fs=LBL, bold=False):
    """Width of a string in mm."""
    t = cv.text(0, 0, s, fontsize=fs, fontweight="bold" if bold else "normal")
    w = t.get_window_extent(RND).width / fig.dpi / O.MM
    t.remove()
    return w


def txt(x, t, s, fs=LBL, color=INK, ha="left", bold=False, bg=None, z=6):
    """Text whose cap-height centre sits on t (same baseline for every row, descenders or not)."""
    base = t + CAP * fs * PTMM / 2.0
    kw = {"bbox": {"fc": bg, "ec": "none", "pad": 0.3}} if bg else {}
    return cv.text(x, Y(base), s, fontsize=fs, color=color, ha=ha, va="baseline", fontweight="bold" if bold else "normal", zorder=z, **kw)


def seg(x0, t0, x1, t1, color=LINE, lw=0.5, ls="-", z=2, cap="butt", alpha=1.0):
    cv.plot([x0, x1], [Y(t0), Y(t1)], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle=cap, dash_capstyle=cap, alpha=alpha)


def dot(x, t, state, d=2.9, color=BLUE, z=4):
    """f filled; h left half filled on white."""
    r, cy = d / 2, Y(t)
    if state == "f":
        cv.add_patch(Circle((x, cy), r, fc=color, ec=color, lw=0.6, zorder=z))
        return
    cv.add_patch(Circle((x, cy), r, fc="white", ec=color, lw=0.6, zorder=z))
    cv.add_patch(Wedge((x, cy), r, 90, 270, fc=color, ec=color, lw=0.6, zorder=z + 0.1))


def fmt_glyph(x, t, kind, color=BLUE, z=4):
    """VHH or VH one domain, Fv (also scFv, Fab) two domains, IgG a Y."""
    cy = Y(t)
    dw, dh = 1.5, 3.0

    def dom(cx):
        cv.add_patch(FancyBboxPatch((cx - dw / 2 + 0.4, cy - dh / 2 + 0.4), dw - 0.8, dh - 0.8, boxstyle="round,pad=0.4,rounding_size=0.55",
                                    fc=color, ec=color, lw=0.0, zorder=z))
    if kind == 0:
        dom(x)
    elif kind == 1:
        dom(x - 1.05)
        dom(x + 1.05)
    else:
        for (xa, ya, xb, yb) in [(x, cy - 1.3, x, cy - 0.05), (x, cy - 0.05, x - 1.2, cy + 1.2), (x, cy - 0.05, x + 1.2, cy + 1.2)]:
            cv.plot([xa, xb], [ya, yb], color=color, lw=2.3, solid_capstyle="round", zorder=z)


LX = 1.5                                       # outer margin: letters, bands, footnote
TX = 2.6                                       # text inside a band

# ================================================================================================
# a  timeline by family, one true time axis
# ================================================================================================
T0, T1 = 2021.0, 2026.7
AX0, AX1 = 27.0, 174.0
xt = lambda t: AX0 + (t - T0) / (T1 - T0) * (AX1 - AX0)  # noqa: E731
BAND_R = 176.5

L1 = (4.6, 15.2)
L2 = (15.2, 25.8)
DOT_D, PITCH_S = 2.7, 2.9
quarters = {}
for e in AB:
    if e["date_first_public"] is not None:
        quarters.setdefault(int(math.floor(fyear(e["date_first_public"]) * 4)), []).append(e)
assert sum(len(v) for v in quarters.values()) == 20
MAXST = max(len(v) for v in quarters.values())
L3 = (25.8, 25.8 + 2.6 + 1.2 + 1.6 + MAXST * PITCH_S + 1.4)
AXIS_Y = L3[1] + 0.4

for (a0, a1), name, shade in [(L1, "Structure\nprediction", True), (L2, "Protein\ngenerators", False),
                              (L3, "Antibody and\nnanobody\ngenerators", True)]:
    if shade:
        cv.add_patch(Rectangle((LX, Y(a1)), BAND_R - LX, a1 - a0, fc=GREYF, ec="none", zorder=0))
    lines = name.split("\n")
    for k, ln in enumerate(lines):
        txt(TX, (a0 + a1) / 2 + (k - (len(lines) - 1) / 2) * 3.0, ln)
for yr in range(2021, 2027):
    x = xt(yr)
    seg(x, L1[0], x, AXIS_Y, color=RULE, lw=0.3, z=0.5, alpha=0.5)
    seg(x, AXIS_Y, x, AXIS_Y + 1.1, lw=0.5)
    txt(x, AXIS_Y + 3.5, str(yr), fs=TCK, ha="center")
seg(AX0, AXIS_Y, AX1, AXIS_Y, lw=0.5)

SHORT_NONAB = {"AlphaFold 2": "AF2", "AlphaFold-Multimer": "AF-M", "IgFold": "IgFold",
               "ABodyBuilder2 (ImmuneBuilder)": "ABB2", "AlphaFold 3": "AF3", "Chai-1": "Chai-1", "Boltz-1": "Boltz-1",
               "Boltz-2": "Boltz-2", "RFdiffusion": "RFdiffusion", "Chroma": "Chroma", "FrameFlow": "FrameFlow",
               "Proteina": "Proteina", "La-Proteina": "La-Proteina", "Proteina-Complexa": "Complexa"}
PLACE = {"AF2": ("up", "center"), "AF-M": ("dn", "center"), "IgFold": ("up", "center"), "ABB2": ("dn", "center"),
         "AF3": ("up", "center"), "Chai-1": ("dn", "center"), "Boltz-1": ("up", "center"), "Boltz-2": ("dn", "center"),
         "RFdiffusion": ("up", "right"), "FrameFlow": ("dn", "center"), "Chroma": ("dn", "center"),
         "Proteina": ("up", "center"), "La-Proteina": ("dn", "center"), "Complexa": ("up", "center")}
assert {SHORT_NONAB[e["system"]] for e in SP + PG} == set(PLACE)
for lane, ents, color, bg in [(L1, SP, GREYE, GREYF), (L2, PG, SKY, "white")]:
    yc = (lane[0] + lane[1]) / 2
    seg(AX0, yc, AX1, yc, color=RULE, lw=0.5, z=1, alpha=0.7)
    for e in sorted(ents, key=lambda q: q["date_first_public"]):
        x = xt(fyear(e["date_first_public"]))
        s_ = SHORT_NONAB[e["system"]]
        side, al = PLACE[s_]
        cv.add_patch(Circle((x, Y(yc)), 1.0, fc=color, ec="white", lw=0.35, zorder=3))
        ox = {"center": 0.0, "right": 1.0, "left": -1.0}[al]
        txt(x + ox, yc + (-3.2 if side == "up" else 3.2), s_, ha=al, bg=bg)

# antibody and nanobody reports: one dot per system, stacked by quarter
for q, es in sorted(quarters.items()):
    xq = xt((q + 0.5) / 4.0)
    for k in range(len(es)):
        yy = L3[1] - 1.4 - DOT_D / 2 - k * PITCH_S
        cv.add_patch(Circle((xq, Y(yy)), DOT_D / 2, fc=BLUE, ec=BLUE, lw=0.5, zorder=4))
yj = L3[0] + 2.7
seg(xt(2025.0), yj, xt(2026.0), yj, color=BLUE, lw=0.6, ls=(0, (3, 2)), z=3)        # JAM-2: the year is known, the month is not: no dot
for xx in (xt(2025.0), xt(2026.0)):
    seg(xx, yj - 0.9, xx, yj + 0.9, color=BLUE, lw=0.6, z=3)
txt(xt(2025.0) - 1.4, yj, "release month unknown", ha="right", bg=GREYF)
txt(AX0 + 1.5, L3[0] + 2.7, "one dot, one system", color=SUB, fs=TCK)

# ================================================================================================
# b  dated list of the 21 reports
# ================================================================================================
R2 = AXIS_Y + 8.4                              # top of panels b and c
RP = 3.6                                       # row pitch
M_TOP = R2 + 27.3
M_BOT = M_TOP + 21 * RP
B_R = 109.0                                    # right edge of the band of b
DATE_L, DATE_R = 22.6, 31.6                    # date text: left edge of the dates, right edge of the column
SLOT = [35.4, 39.5, 43.6]                      # format glyph centres
FW_C, EP_C = 52.9, 66.4
AS_C, CT_C = 80.4, 89.2                        # laboratory assay and specificity control slots of "Reported tests"
PA_C = 101.0                                    # parameters available
TESTS_C = (AS_C + CT_C) / 2

# title of the list, then the legend placed first: row 1 marks, row 2 formats and the blank
txt(LX + 5.2, R2 + 1.3, "Selected antibody design and engineering reports", fs=NAME, bold=True)
t1, t2 = R2 + 7.2, R2 + 11.4
x = LX + 1.4
dot(x, t1, "f"); txt(x + 2.4, t1, "yes"); x += 2.4 + tw("yes") + 3.0
dot(x, t1, "h"); txt(x + 2.4, t1, "partial"); x += 2.4 + tw("partial") + 3.0
txt(x, t1, "n/r", color=SUB); txt(x + tw("n/r") + 1.2, t1, "not established (not absence)"); x += tw("n/r") + 1.2 + tw("not established (not absence)") + 3.0
txt(x, t1, "n/a", color=SUB); txt(x + tw("n/a") + 1.2, t1, "no new weights"); x += tw("n/a") + 1.2 + tw("no new weights")
LEG["legend_row1_end"] = round(x, 2)
assert x < B_R + 0.5, ("legend row 1 too wide", x)
x = LX + 1.6
for k, name in enumerate(["VHH, VH", "Fv, scFv, Fab", "IgG"]):
    fmt_glyph(x + 1.5, t2, k); txt(x + 4.5, t2, name); x += 4.5 + tw(name) + 2.6
txt(x, t2, "blank: not documented", color=SUB)
x += tw("blank: not documented")
LEG["legend_row2_end"] = round(x, 2)
assert x < B_R + 0.5, ("legend row 2 too wide", x)

# family brackets above the columns
tb = R2 + 18.6
for xa, xb, name in [(33.4, 73.2, "Design features"), (76.0, 107.6, "Tests and availability")]:
    seg(xa, tb, xb, tb, lw=0.6)
    seg(xa, tb, xa, tb + 1.0, lw=0.6)
    seg(xb, tb, xb, tb + 1.0, lw=0.6)
    txt((xa + xb) / 2, tb - 2.0, name, fs=NAME, ha="center", bold=True)
# headers: two lines at most, centred over the glyph column, bottom line on one baseline
hb = M_TOP - 2.7                                 # cap-height centre of the bottom header line
HEAD = [(SLOT[1], ["Reported", "formats"]), (FW_C, ["Free", "framework"]), (EP_C, ["Epitope", "conditioning"]),
        (TESTS_C, ["Reported tests", ""]), (PA_C, ["Parameters", "available"])]
for xc, lines in HEAD:
    for k, ln in enumerate(reversed(lines)):
        if ln:
            txt(xc, hb - k * (3.5 if xc == TESTS_C else 2.95), ln, ha="center")
txt(AS_C, hb, "assay", ha="center")
txt(CT_C, hb, "control", ha="center")
txt(DATE_R, hb, "Date", ha="right")
assert AS_C + tw("assay") / 2 + 1.0 < CT_C - tw("control") / 2, "assay and control headings meet"
LEG["flask"] = [round(TESTS_C - tw("Reported tests") / 2 - 3.5, 2), round(hb - 3.5, 2)]       # icon left of the first header line
LEG["hdr"] = [round(hb, 2)]

for i, e in enumerate(AB):
    yc = M_TOP + (i + 0.5) * RP
    if i % 2 == 0:
        cv.add_patch(Rectangle((LX, Y(yc + RP / 2)), B_R - LX, RP, fc=ROWBAND, ec="none", zorder=0))
    txt(TX, yc, e["label"])
    if e["date_first_public"] is None:
        txt(DATE_R, yc, "2025, month n/r", ha="right")
    else:
        d_ = date.fromisoformat(e["date_first_public"])
        txt(DATE_L, yc, f"{d_.year}-{d_.month:02d}")
    for k, on in enumerate(e["fmt"]):
        if on:
            fmt_glyph(SLOT[k], yc, k)
    for xc, key in [(FW_C, "fw"), (EP_C, "ep"), (PA_C, "wr")]:
        st = e[key]
        if st in ("f", "h"):
            dot(xc, yc, st)
        elif st == "n":
            txt(xc, yc, "n/r", color=SUB, fs=TCK, ha="center")
        elif st == "a":
            txt(xc, yc, "n/a", color=SUB, fs=TCK, ha="center")
    if e["assay"]:
        dot(AS_C, yc, e["assay"])
    if e["ctrl"]:
        dot(CT_C, yc, "f")
        if e["system"] in CTRL_N:
            txt(CT_C + 2.0, yc, str(CTRL_N[e["system"]]), fs=TCK)
seg(LX, M_BOT, B_R, M_BOT, lw=0.5)
jm = next(e for e in AB if e["system"] == "JAM-2")
assert TX + tw(jm["label"]) + 1.0 < DATE_R - tw("2025, month n/r"), "JAM-2 date text meets its name"
assert max(TX + tw(e["label"]) for e in AB) + 1.2 < DATE_L, "a name meets a date"
assert CT_C + 2.0 + tw("145", fs=TCK) + 1.5 < PA_C - 1.5, "control number meets the next column"

# ================================================================================================
# c  published compute, GPU-hours
# ================================================================================================
CX = 112.6
PX0, PX1 = CX + 30.0, 172.4
LBL_R = PX0 - 3.0
LO1, HI1 = 0, 4
GG = 2.2
N_LINES = 11
C_TOP = R2 + 6.6
AXIS_C = M_BOT
CP = (AXIS_C - 1.0 - C_TOP - 2 * GG) / N_LINES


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


def val_text(x_mark, t, s_):
    if x_mark + 1.9 + tw(s_) <= PX1 + 1.0:
        txt(x_mark + 1.9, t, s_, bg="white")
    else:
        txt(x_mark - 1.9, t, s_, ha="right", bg="white")


def rlabel(t, name, qual):
    """Two-line row label: the system and the card (7 pt), under it what the value covers (6.5 pt)."""
    txt(LBL_R, t - 1.5, name, ha="right")
    txt(LBL_R, t + 1.6, qual, ha="right", fs=TCK, color=SUB)
    assert CX < LBL_R - max(tw(name), tw(qual, fs=TCK)) - 0.3, name


groups = []                                    # (first row t, last row t) per group, for the gridline segments
cur = Cursor(C_TOP)
H1 = "Training, protein generators"
txt(CX, cur.line(True), H1, fs=NAME, bold=True)
g0 = cur.y
for name, card, gh, qual in [("FrameFlow", CARD_FRAME, GH_FRAME, "training run"), ("MultiFlow", CARD_MULTI, GH_MULTI, "training run"),
                             ("FoldFlow-2", CARD_FOLD, GH_FOLD, "no ESM2 pretraining")]:
    t = cur.line()
    rlabel(t, f"{name}, {card}", qual)
    dot(lx(gh), t, "f", d=2.9, color=SKY)
    val_text(lx(gh), t, f"{gh:,}")
groups.append((g0, cur.y))
txt(CX, cur.line(True), "Training, antibody generators", fs=NAME, bold=True)
g0 = cur.y
for name, qual, lab in [("IgDiff", "fine-tuning only", None), ("IgGM", "two training stages", None), ("AgForce", "training run", "about 2")]:
    c = AB_C[name]
    v = c["gpu_hours_calculated"]
    t = cur.line()
    rlabel(t, f"{name}, {c['hardware']}", qual)
    dot(lx(v), t, "f", d=2.9)
    val_text(lx(v), t, lab or f"{v:,}")
groups.append((g0, cur.y))
txt(CX, cur.line(True), "Inference, antibody generators", fs=NAME, bold=True)
g0 = cur.y
g = AB_C["Germinal"]
t = cur.line()
rlabel(t, f"Germinal, {g['hardware']}", "200 to 400 designs, v3")
xa, xb = lx(g["gpu_hours_low"]), lx(g["gpu_hours_high"])
cv.add_patch(Rectangle((xa, Y(t) - 0.9), xb - xa, 1.8, fc=BLUE, ec=BLUE, lw=0.6, zorder=4))
txt(xa - 1.5, t, f"{g['gpu_hours_low']:,}", ha="right", bg="white")
txt(xb + 1.5, t, f"{g['gpu_hours_high']:,}", ha="left", bg="white")
o = AB_C["Origin-1"]
t = cur.line()
rlabel(t, f"Origin-1, {o['hardware']}", "search per target, v2")
xo = lx(o["gpu_hours"])                         # a budget read from a plot axis: an end bar with an arrow, not an ordinary point
seg(xo, t - 1.5, xo, t + 1.5, color=BLUE, lw=1.4, z=4)
cv.annotate("", xy=(xo - 4.0, Y(t)), xytext=(xo - 0.3, Y(t)), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=0.7, shrinkA=0, shrinkB=0,
                                                                                mutation_scale=5), zorder=4)
txt(xo - 5.0, t, f"up to about {o['gpu_hours']:,}", ha="right", bg="white")
groups.append((g0, cur.y))
for tick in [1, 10, 100, 1000, 10000]:
    xx = lx(tick)
    for (ga, gb) in groups:
        seg(xx, ga, xx, gb, color=RULE, lw=0.3, z=0.5, alpha=0.5)
    seg(xx, AXIS_C, xx, AXIS_C + 1.1, lw=0.5)
    txt(xx, AXIS_C + 3.5, f"{tick:,}", fs=TCK, ha="center")
seg(PX0, AXIS_C, PX1, AXIS_C, lw=0.5)
unit = "GPU-hours, log scale"
txt(PX1 + 1.0, C_TOP + CP / 2, unit, fs=TCK, color=SUB, ha="right")
assert CX + tw(H1, fs=NAME, bold=True) + 2.0 < PX1 + 1.0 - tw(unit, fs=TCK), "unit label meets the first group name"
assert cur.y + 1.0 <= AXIS_C + 1e-6, (cur.y, AXIS_C)
assert xo - 5.0 - tw("up to about 1,005") > LBL_R + 1.0, "Origin-1 label meets the row label"

LEG.update({"b_t": round(R2, 2), "CX": CX, "R2": round(R2, 2), "M_BOT": round(M_BOT, 2), "foot_t": round(M_BOT + 4.6, 2)})
HF = round(M_BOT + 4.6 + 2.6, 1)
assert HF <= 170.0, HF

# ---- text overlaps (the lint does not test these) -------------------------------------------------
import matplotlib.text as mtext  # noqa: E402

fig.canvas.draw()
items_ = [(t.get_text()[:25], t.get_window_extent(RND)) for t in fig.findobj(mtext.Text) if t.get_text().strip() and t.get_visible()]
bad = [(items_[i][0], items_[j][0]) for i in range(len(items_)) for j in range(i + 1, len(items_))
       if items_[i][1].x0 < items_[j][1].x1 - 0.5 and items_[j][1].x0 < items_[i][1].x1 - 0.5
       and items_[i][1].y0 < items_[j][1].y1 - 0.5 and items_[j][1].y0 < items_[i][1].y1 - 0.5]
print("text overlaps:", bad)

fig.set_size_inches(W * O.MM, HF * O.MM)
cv.set_ylim(H0 - HF, H0)
save_plot_layer(fig, "fig_landscape_g")
LEG["H"] = HF
print("H", HF, "R2", round(R2, 2), "M_TOP", round(M_TOP, 2), "M_BOT", round(M_BOT, 2), "AXIS_Y", round(AXIS_Y, 2), "c pitch", round(CP, 2))
print("marks: assay", sum(1 for e in AB if e["assay"]), "control", sum(1 for e in AB if e["ctrl"]), "stacks", {q: len(v) for q, v in sorted(quarters.items())})
print("order:", [e["label"] for e in AB])
print("LEG", json.dumps(LEG))
