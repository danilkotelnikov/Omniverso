"""Plot layer of fig_modules_2 (design E): antigen and VHH art of the candidate, pose strips of the ranking lane.

Millimetre coordinates as in figs/fig_modules_2.html. T(t) turns a top-down distance into canvas y.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_modules_2.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import new_plot_canvas, save_plot_layer  # noqa: E402  (also puts figures/src on sys.path)
import omni_art as A  # noqa: E402
from omni_diagram import Diagram  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

SRC = Path(__file__).resolve().parents[2] / "src"
TOK = json.loads((SRC / "design_tokens_E.json").read_text(encoding="utf-8"))
W, H = 178.0, 152.269
fig, cv = new_plot_canvas(W, H)
d = Diagram(cv, TOK)
A.use_palette("E")
T = lambda t: H - t

OE = 62.0                      # top of panel e
TPW, PIT, FH = 9.2, 9.9, 9.6   # pose thumbnail width, pitch, frame height
fw = lambda n: n * TPW + (n - 1) * (PIT - TPW) + 1.6
W_LAB = 9.5                    # width of the label "schematic poses"
CW = [20.0, 30.6, 52.9, 20.7, 22.6]                 # lane-1 column widths
GAP = (172.5 - sum(CW)) / 4
XC = [3.0]
for w_ in CW[:-1]:
    XC.append(XC[-1] + w_ + GAP)
FT = OE + 9.0 + 10.0 + 1.4     # top of the frames


def frame(x, w, strong):
    """White frame with a hairline (dark 0.9 pt outline when strong)."""
    y = T(FT + FH)
    p = FancyBboxPatch((x + 0.6, y + 0.6), w - 1.2, FH - 1.2, boxstyle="round,pad=0.6,rounding_size=0.6", fc="white",
                       ec=TOK["color"]["line"] if strong else TOK["color"]["rule"], lw=0.9 if strong else TOK["stroke"]["hairline"], zorder=1.5)
    p.set_gid(d._id("frame"))
    cv.add_patch(p)


def thumbs(x, ks, strong):
    frame(x, fw(len(ks)), strong)
    for j, k in enumerate(ks):
        A.pose(d, x + 0.8 + j * PIT, T(FT + FH) + (FH - 0.7 * TPW) / 2, TPW, k)
    return x + fw(len(ks))


# candidate and antigen: two separate objects in one frame
AW_, VW_ = 9.5, 7.6
wc0 = AW_ + 1.2 + VW_ + 1.6
x0 = XC[0] + (CW[0] - wc0) / 2
frame(x0, wc0, False)
A.antigen_epitope(d, x0 + 0.8, T(FT + FH) + (FH - 0.8 * AW_) / 2, AW_)
A.vhh_domain(d, x0 + 0.8 + AW_ + 1.2, T(FT + FH) + (FH - 0.7 * VW_) / 2, VW_)
# ensemble: three arrangements
thumbs(XC[1] + (CW[1] - fw(3)) / 2, [0, 3, 4], False)
# clusters: the larger cluster is selected
xa = XC[2] + (CW[2] - (fw(3) + 1.6 + fw(2))) / 2
thumbs(xa, [0, 1, 2], True)
thumbs(xa + fw(3) + 1.6, [3, 4], False)
# reranker: inside the selected cluster
thumbs(XC[3] + (CW[3] - fw(2)) / 2, [0, 1], True)
# selected pose
thumbs(XC[4] + 1.0, [0], True)

print(json.dumps({"cols": [round(v, 2) for v in XC], "gap": round(GAP, 3), "frame_top": round(FT, 2), "label_cx": round(XC[4] + 1.0 + fw(1) + 2.0 + W_LAB / 2, 2)}))
save_plot_layer(fig, "fig_modules_2")
