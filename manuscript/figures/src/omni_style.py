"""Shared figure style for the Omniverso manuscript.

Rules follow the figure standards of Nature and JACS (manuscript/ledger/FIGURE-STANDARDS.md):
  - final widths 178 mm (two columns; inside ACS 7 in and Nature 183 mm) and 89 mm (one column);
    height at most 170 mm; the Word document shows a figure at most 160 mm wide (scaled);
  - Arial, text 7 pt, never below 5.5 pt at final size; panel letters 8 pt bold lower case;
  - line weight 0.5 to 1 pt; no title inside a figure; no shadows, gradients or bevels;
  - role palette for schematics, colour-blind-safe palette for data; every state also coded by line style or label;
  - SVG + PDF (text kept as text) + 600 dpi PNG + a provenance record for every figure.

Typical use:
    from omni_style import *
    fig, cv = new_canvas(W_FULL, 90)          # cv: axes in millimetres, origin bottom-left
    panel_label(cv, 'a', 2, 88)
    box(cv, 5, 60, 30, 14, 'Encoder', role='learned')
    arrow(cv, (35, 67), (50, 67))
    save(fig, 'fig_example', __file__, seed=0, inputs=[...])
"""
from __future__ import annotations

import hashlib
import json
import platform
import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.text  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

MM = 1.0 / 25.4
W_FULL = 178.0   # mm, two-column width of the journal figure
W_HALF = 89.0    # mm, one-column width
H_MAX = 170.0    # mm, maximum height (Nature figure guide)
W_WORD = 160.0   # mm, widest figure shown in the Word document (text block of A4 with 2.5 cm margins)

OUT_DIR = Path(__file__).resolve().parents[1] / "out"

# ---- palette (documentation/Formatting/01 Style guide.md) ----------------------------
ROLES = {
    "input":    ("#E8F0FE", "#3F67A6"),   # input, data or observation
    "learned":  ("#F1EAFE", "#685099"),   # learned or trainable component
    "accepted": ("#E7F6F2", "#247A73"),   # qualified, validated or accepted state; also IMPLEMENTED
    "optional": ("#FFF1D6", "#A46300"),   # conditional, external, optional; also PROPOSED (dashed)
    "blocked":  ("#FBE8E7", "#A14E47"),   # failure, exclusion, blocked; also SUPERSEDED
    "neutral":  ("#EEF1F4", "#5D6773"),   # neutral structure or context
}
CATEGORY_ROLE = {"implemented": "accepted", "proposed": "optional", "superseded": "blocked"}
TEXT = "#16202A"
TEXT2 = "#46515D"
LINE = "#56616D"
GRID = "#D8DDE3"
# Okabe-Ito, for data plots
OI = {"black": "#000000", "orange": "#E69F00", "sky": "#56B4E9", "green": "#009E73",
      "yellow": "#F0E442", "blue": "#0072B2", "vermillion": "#D55E00", "purple": "#CC79A7"}
import os as _os
if _os.environ.get("OMNI_PAL") == "G":    # palette G (sampled from the NanoDeNovo paper): Okabe-Ito names mapped to G data tones, for plot layers written before G
    OI = {"black": "#000000", "orange": "#9A5600", "sky": "#9DB2DA", "green": "#317F45", "yellow": "#FBB153",
          "blue": "#1D397B", "vermillion": "#AC3F3F", "purple": "#7A29BB"}
DATA_COLORS = [OI["blue"], OI["vermillion"], OI["green"], OI["orange"], OI["sky"], OI["purple"]]

FS = 7.0          # body text, pt (Nature: 5 to 7 pt)
FS_LABEL = 7.0
FS_HEAD = 7.5     # one-line panel heading, bold
FS_PANEL = 8.0    # panel letter, bold lower case
FS_TICK = 6.0
FS_MIN = 5.5      # smallest text allowed at final size

_FONT_FAMILIES = ["Arial", "DejaVu Sans"]


def _setup():
    avail = {f.name for f in font_manager.fontManager.ttflist}
    fams = [f for f in _FONT_FAMILIES if f in avail] or ["DejaVu Sans"]
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": fams,
        "font.size": FS,
        "axes.labelsize": FS_LABEL,
        "axes.titlesize": FS_HEAD,
        "xtick.labelsize": FS_TICK,
        "ytick.labelsize": FS_TICK,
        "legend.fontsize": FS_TICK,
        "axes.linewidth": 0.5,
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 2.0,
        "ytick.major.size": 2.0,
        "lines.linewidth": 0.75,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": LINE,
        "axes.labelcolor": TEXT,
        "text.color": TEXT,
        "xtick.color": TEXT,
        "ytick.color": TEXT,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "mathtext.fontset": "custom",
        "mathtext.rm": fams[0],
        "mathtext.it": fams[0] + ":italic",
        "mathtext.bf": fams[0] + ":bold",
    })
    return fams


FONTS = _setup()


def new_canvas(width_mm: float, height_mm: float, design_width: float | None = None):
    """Figure with one full-figure axes whose data coordinates are millimetres (origin bottom-left).

    width_mm and height_mm are the physical size. When design_width is given, the data coordinates
    run over design_width x (height_mm * design_width / width_mm): a layout drawn for a narrower
    canvas keeps its coordinates while text stays at its point size.
    """
    assert width_mm <= W_FULL + 1e-6 and height_mm <= H_MAX + 1e-6, "figure exceeds 178 x 170 mm"
    fig = plt.figure(figsize=(width_mm * MM, height_mm * MM), dpi=100)
    cv = fig.add_axes([0, 0, 1, 1])
    s = (design_width or width_mm) / width_mm
    cv.set_xlim(0, width_mm * s)
    cv.set_ylim(0, height_mm * s)
    cv.axis("off")
    cv._omni_size = (width_mm, height_mm)
    cv._omni_scale = s
    return fig, cv


def mm_axes(fig, x, y, w, h, **kw):
    """Data axes placed by millimetres: (x, y) bottom-left, size (w, h)."""
    W, H = fig.get_size_inches() / MM
    ax = fig.add_axes([x / W, y / H, w / W, h / H], **kw)
    ax.tick_params(length=2.5, width=0.75, pad=2)
    return ax


def panel_label(cv, letter, x, y):
    """Lowercase bold panel letter, anchored top-left at (x, y) mm."""
    cv.text(x, y, letter, fontsize=FS_PANEL, fontweight="bold", ha="left", va="top", color=TEXT)


def panel_title(cv, x, y, text, width=None):
    cv.text(x, y, text, fontsize=FS_HEAD, fontweight="bold", ha="left", va="top", color=TEXT)


def wrap(text: str, width_chars: int) -> str:
    return "\n".join(textwrap.fill(p, width_chars) for p in text.split("\n"))


def box(cv, x, y, w, h, text="", role="neutral", dashed=False, fs=FS, bold=False, ha="center",
        lw=0.75, radius=1.5, color=None, valign="center", pad=1.5):
    """Rounded box with centred text; (x, y) is the bottom-left corner in mm."""
    face, edge = ROLES[role]
    patch = FancyBboxPatch((x + radius, y + radius), w - 2 * radius, h - 2 * radius,
                           boxstyle=f"round,pad={radius},rounding_size={radius}",
                           fc=face, ec=edge, lw=lw, ls=(0, (3, 2)) if dashed else "-", zorder=2)
    cv.add_patch(patch)
    if text:
        tx = {"center": x + w / 2, "left": x + pad, "right": x + w - pad}[ha]
        ty = {"center": y + h / 2, "top": y + h - pad, "bottom": y + pad}[valign]
        t = cv.text(tx, ty, text, fontsize=fs, ha=ha, va=("center" if valign == "center" else valign),
                    color=color or TEXT, fontweight="bold" if bold else "normal", zorder=3,
                    linespacing=1.15)
        t._omni_box = (x, y, w, h)
    return patch


def arrow(cv, p0, p1, dashed=False, lw=0.75, color=LINE, head=5, style="-|>", rad=0.0, zorder=1):
    ap = FancyArrowPatch(p0, p1, arrowstyle=f"{style},head_length={head*0.55},head_width={head*0.28}",
                         mutation_scale=1, lw=lw, color=color, ls=(0, (3, 2)) if dashed else "-",
                         connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0, zorder=zorder)
    cv.add_patch(ap)
    return ap


def line(cv, p0, p1, dashed=False, lw=0.75, color=LINE, zorder=1):
    cv.plot([p0[0], p1[0]], [p0[1], p1[1]], color=color, lw=lw, ls=(0, (3, 2)) if dashed else "-",
            solid_capstyle="butt", zorder=zorder)


def text(cv, x, y, s, fs=FS, ha="left", va="center", color=TEXT, bold=False, italic=False, rot=0):
    return cv.text(x, y, s, fontsize=fs, ha=ha, va=va, color=color, rotation=rot,
                   fontweight="bold" if bold else "normal", fontstyle="italic" if italic else "normal",
                   linespacing=1.15)


def legend_roles(cv, x, y, items, dx=0.0, dy=-6.0, size=3.6, fs=FS):
    """Vertical legend of (role, label, dashed) items starting at (x, y) mm."""
    for i, (role, label, dashed) in enumerate(items):
        yy = y + i * dy
        face, edge = ROLES[role]
        cv.add_patch(FancyBboxPatch((x, yy - size / 2), size, size, boxstyle="round,pad=0,rounding_size=0.6",
                                    fc=face, ec=edge, lw=0.75, ls=(0, (3, 2)) if dashed else "-"))
        cv.text(x + size + 1.6, yy, label, fontsize=fs, va="center", ha="left")


def despine(ax, left=True, bottom=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_visible(left)
    ax.spines["bottom"].set_visible(bottom)


# ---- checks ------------------------------------------------------------------------------
def check(fig, min_pt: float = FS_MIN - 0.05) -> list[str]:
    """Return a list of problems: text below min size, text outside the canvas, text overflowing its box."""
    problems = []
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    fb = fig.bbox
    skip = set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            drawn = set()
            if ax.axison:
                for tk in axis._update_ticks():
                    drawn.update((id(tk.label1), id(tk.label2)))
            for tk in list(axis.get_major_ticks()) + list(axis.get_minor_ticks()):
                for lab in (tk.label1, tk.label2):
                    if id(lab) not in drawn:
                        skip.add(id(lab))
    for t in fig.findobj(matplotlib.text.Text):
        s = t.get_text().strip()
        if not s or not t.get_visible() or id(t) in skip:
            continue
        if t.get_fontsize() < min_pt:
            problems.append(f"small text {t.get_fontsize():.1f} pt: {s[:40]!r}")
        bb = t.get_window_extent(r)
        if bb.x0 < fb.x0 - 1 or bb.x1 > fb.x1 + 1 or bb.y0 < fb.y0 - 1 or bb.y1 > fb.y1 + 1:
            problems.append(f"text outside canvas: {s[:40]!r}")
        box_ = getattr(t, "_omni_box", None)
        if box_:
            ax = t.axes
            (x0, y0), (x1, y1) = ax.transData.transform((box_[0], box_[1])), ax.transData.transform((box_[0] + box_[2], box_[1] + box_[3]))
            if bb.x0 < x0 - 0.5 or bb.x1 > x1 + 0.5 or bb.y0 < y0 - 0.5 or bb.y1 > y1 + 0.5:
                problems.append(f"text overflows its box: {s[:40]!r}")
    return problems


def save(fig, key: str, script: str, seed: int | None = None, inputs: list[str] | None = None,
         notes: str = "", dpi: int = 600, strict: bool = True) -> dict:
    """Write SVG, PDF and 600 dpi PNG to figures/out and a provenance record next to them."""
    problems = check(fig)
    if problems and strict:
        for p in problems:
            print("FIGURE PROBLEM:", p, file=sys.stderr)
        raise SystemExit(f"{key}: {len(problems)} layout problem(s)")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    paths = {ext: OUT_DIR / f"{key}.{ext}" for ext in ("svg", "pdf", "png")}
    fig.savefig(paths["svg"], format="svg")
    fig.savefig(paths["pdf"], format="pdf")
    fig.savefig(paths["png"], format="png", dpi=dpi)
    w_in, h_in = fig.get_size_inches()
    rec = {
        "schema": "omniverso.figure_provenance.v1",
        "key": key,
        "size_mm": [round(w_in / MM, 2), round(h_in / MM, 2)],
        "png_dpi": dpi,
        "standard": "Nature and JACS figure guides; manuscript/ledger/FIGURE-STANDARDS.md",
        "script": str(Path(script).name),
        "script_sha256": hashlib.sha256(Path(script).read_bytes()).hexdigest(),
        "seed": seed,
        "inputs": {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (inputs or []) if Path(p).exists()},
        "renderer": {"matplotlib": matplotlib.__version__, "python": platform.python_version(), "fonts": FONTS},
        "outputs": {k: {"file": v.name, "sha256": hashlib.sha256(v.read_bytes()).hexdigest()} for k, v in paths.items()},
        "layout_problems": problems,
        "notes": notes,
    }
    (OUT_DIR / f"{key}.provenance.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    plt.close(fig)
    return rec
