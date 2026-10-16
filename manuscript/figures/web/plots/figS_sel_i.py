"""Constants for figs/figS_sel_i.html: centre of mass and visible box of each raster, from the trimmed ChimeraX renders (struct/out_G).

Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_sel_i.py            prints the constants
                         py -3 -B manuscript/figures/web/plots/figS_sel_i.py --check    also fails if the numbers in the page differ

A picture is centred in its card by the centre of mass of its visible pixels (alpha above 0.5), not by the trimmed bounding box, so the numbers are
fractions of the trimmed image: com = (x, y) of the alpha-weighted centroid, box = (x0, y0, x1, y1) of the visible pixels. The page asserts the placement
against these numbers at build time (see the assertions at the end of the page script).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WEB = Path(__file__).resolve().parents[1]
OUT = WEB / "struct" / "out_G"
NAMES = ["anat__vhh", "seli__pat", "seli__inset"]


def constants():
    res = {}
    for n in NAMES:
        a = np.asarray(Image.open(OUT / f"{n}_t.png").convert("RGBA").getchannel("A"), float) / 255.0
        h, w = a.shape
        vis = a > 0.5
        ys, xs = np.nonzero(vis)
        wsum = a[vis].sum()
        com = [float((xs * a[vis]).sum() / wsum / w), float((ys * a[vis]).sum() / wsum / h)]
        box = [float(xs.min() / w), float(ys.min() / h), float((xs.max() + 1) / w), float((ys.max() + 1) / h)]
        res[n] = dict(ar=round(w / h, 5), com=[round(v, 4) for v in com], box=[round(v, 4) for v in box])
    return res


if __name__ == "__main__":
    c = constants()
    print(json.dumps(c))
    if "--check" in sys.argv:
        html = (WEB / "figs" / "figS_sel_i.html").read_text(encoding="utf-8")
        m = re.search(r"const PIC = (\{.*?\});", html, re.S)
        page = json.loads(m.group(1))
        ok = all(page[n]["com"] == c[n]["com"] and page[n]["box"] == c[n]["box"] and abs(page[n]["ar"] - c[n]["ar"]) < 1e-5 for n in NAMES)
        print("page constants match:", ok)
        sys.exit(0 if ok else 1)
