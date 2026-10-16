"""Palette G provenance sheet: the NanoDeNovo Fig. 8 crop beside the sampled swatches and their Omniverso roles."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image

HERE = Path(__file__).resolve().parent
TOK = json.loads((HERE.parents[1] / "src" / "design_tokens_G.json").read_text(encoding="utf-8"))
FAM = TOK["color"]["family"]
PROV = TOK["provenance"]
plt.rcParams["font.family"] = ["Arial", "DejaVu Sans"]

fig = plt.figure(figsize=(13.2, 7.4), dpi=170)
ax = fig.add_axes([0.0, 0.0, 0.46, 1.0])
im = Image.open(HERE / "nd_img_p19_0.png")
ax.imshow(im.crop((0, 0, im.width, int(im.height * 0.98))))
ax.set_axis_off()
ax.set_title("Source: NanoDeNovo, IJMS 2025, 26, 9262, Fig. 8", fontsize=9, loc="left", pad=4)

bx = fig.add_axes([0.47, 0.02, 0.52, 0.92])
bx.set_xlim(0, 100)
bx.set_ylim(0, 100)
bx.set_axis_off()
rows = [
    ("mint", "antigen"), ("rose", "binder, VHH, heavy chain"), ("peri", "light chain"), ("apricot", "contact patch"),
    ("indigo", "implemented base model, tool blocks"), ("violet", "complexes"), ("grey", "neutral cards, inputs"),
    ("green", "stage: selection"), ("purple", "stage: dynamics"), ("maroon", "stage: evaluation, holdout"),
    ("palemint", "data pill"), ("palelilac", "data pill"), ("palepink", "data pill"), ("palesky", "pass-zone shading"),
]
bx.text(0, 98, "Role", fontsize=9, fontweight="bold", va="center")
bx.text(40, 98, "fill", fontsize=9, fontweight="bold", va="center")
bx.text(52, 98, "dark tone", fontsize=9, fontweight="bold", va="center")
bx.text(63.5, 98, "where the fill appears in the paper", fontsize=9, fontweight="bold", va="center")
y = 92
for k, role in rows:
    f, e = FAM[k]["fill"], FAM[k]["edge"]
    bx.add_patch(FancyBboxPatch((38.5, y - 2.6), 11, 5.2, boxstyle="round,pad=0,rounding_size=0.8", fc=f, ec="#0A0A0A", lw=0.9))
    bx.add_patch(FancyBboxPatch((51, y - 2.6), 11, 5.2, boxstyle="round,pad=0,rounding_size=0.8", fc=e, ec="#0A0A0A", lw=0.9))
    bx.text(0, y, role, fontsize=8.6, va="center")
    bx.text(39.5, y, f, fontsize=7.2, va="center", color="#fff" if k in ("indigo", "maroon", "purple", "peri") else "#0A0A0A")
    bx.text(52, y, e, fontsize=7.2, va="center", color="#fff" if k in ("indigo", "maroon", "grey") else "#0A0A0A")
    n0 = PROV[k]["note"]; note = n0.split(";",1)[1].strip() if ";" in n0 else n0
    bx.text(63.5, y, note[:62], fontsize=6.4, va="center", color="#333")
    y -= 6.15
bx.text(0, 4.5, "Fills are sampled exactly from the paper's flat colours; dark tones are the sampled colour darkened in OKLab (text and loops only).", fontsize=7.4, va="center")
bx.text(0, 0.8, "Six core fills, worst case over three colour-vision types: CIEDE2000 11.5 (the previous palette F3: 7.7).", fontsize=7.4, va="center")
fig.savefig(HERE / "palette_G_from_NanoDeNovo.png", dpi=170)
print("ok")
