"""Plot layer of fig_modules_1 (design E): antigen and VHH art, hatch marks of masked units.

Millimetre coordinates as in figs/fig_modules_1.html. T(t) turns a top-down distance into canvas y.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_modules_1.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402  (also puts figures/src on sys.path)
import omni_art as A  # noqa: E402
from omni_diagram import Diagram  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
import matplotlib as mpl  # noqa: E402

SRC = Path(__file__).resolve().parents[2] / "src"
TOK = json.loads((SRC / "design_tokens_E.json").read_text(encoding="utf-8"))
W, H = 178.0, 160.737
fig, cv = new_plot_canvas(W, H)
d = Diagram(cv, TOK)
A.use_palette("E")
T = lambda t: H - t

OB = 51.5                           # top of panel b
TMB = OB + 19.9                     # centre line of its first row
TMT = OB + 38 + 2.5 + 11.5 / 2        # centre line of the target row
anch = {}


def art(fn, name, cx, ct, w):
    """Draw art centred on (cx, ct) with width w; returns the anchors."""
    h = A.ASPECT[fn.__name__] * w
    a = fn(d, cx - w / 2, T(ct) - h / 2, w)
    anch[name] = a
    return a


def hatch(x, y, w, h, z=3):
    """Masked-units mark: pale tint plus an unfilled hatch patch (the SVG hatch pattern keeps the face colour, so the two are separate)."""
    tint = Rectangle((x, y), w, h, fc=(0.07, 0.07, 0.07, 0.14), ec="none", lw=0, zorder=z)
    tint.set_gid(d._id("mask-tint"))
    cv.add_patch(tint)
    with mpl.rc_context({"hatch.linewidth": 0.4}):
        p = Rectangle((x, y), w, h, fc="none", ec=(0.07, 0.07, 0.07, 0.85), lw=0.4, hatch="//////", zorder=z + 0.1)
    p.set_gid(d._id("mask"))
    cv.add_patch(p)


def mask_on(a, s=1.0):
    hatch(a["cdr_h2"][0] - 0.6 * s, a["cdr_h2"][1] - 1.4 * s, 2.4 * s, 2.8 * s)


# ---- a: antigen with the requested epitope
art(A.antigen_epitope, "antigen", 16.5, 27.65, 24.0)

# ---- b: visible context (VHH) and the masked native target (VHH); both carry the hatch mark
ctx = art(A.vhh_domain, "ctx", 16.5, TMB, 16.0)
mask_on(ctx)
tgt = art(A.vhh_domain, "tgt", 122.0, TMT, 14.0)
mask_on(tgt, 14 / 16)
# key of the hatch mark (label in the page)
hatch(139.0, T(TMT + 13) - 1.7, 3.4, 3.4)

print(json.dumps({k: {kk: [round(v, 2) for v in vv] for kk, vv in a.items()} for k, a in anch.items()}))
save_plot_layer(fig, "fig_modules_1")
