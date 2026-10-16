"""Plot layer of figS_guid_i (palette G, grammar H, 2026-10-16): the silhouette of the VHH render, for the dashed ghost of panel c.

index.anat.json holds no outline for anat__vhh (c1.json does for c1__ab), so the outline is traced here from the alpha channel of
struct/out_G/anat__vhh_t.png: threshold, close small gaps, keep the largest blob, trace its border at the half level, simplify (Ramer-Douglas-Peucker).
The polygon is stored as fractions of the picture (fx to the right, fy upwards, the convention of window.ART[name].outline) in the SVG as
<script id="geom">; the page reads it. The SVG itself draws nothing. Run from the repo root:  py -3 -B manuscript/figures/web/plots/figS_guid_i.py
"""
from __future__ import annotations

import json
from pathlib import Path

import contourpy
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
PNG = HERE.parent / "struct" / "out_G" / "anat__vhh_t.png"
INDEX = HERE.parent / "struct" / "out_G" / "index.anat.json"
OUT = HERE / "figS_guid_i.svg"

DOWN = 4                                   # work at a quarter of the pixel size
CLOSE = 7                                  # closing radius in working pixels (bridges the gaps between ribbon strands)
EPS = 0.004                                # Ramer-Douglas-Peucker tolerance, fraction of the picture width


def rdp(pts: np.ndarray, eps: float) -> np.ndarray:
    """Ramer-Douglas-Peucker on an open polyline (iterative)."""
    keep = np.zeros(len(pts), bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, b = pts[i], pts[j]
        ab = b - a
        n = np.hypot(*ab) or 1.0
        d = np.abs(ab[0] * (pts[i + 1:j, 1] - a[1]) - ab[1] * (pts[i + 1:j, 0] - a[0])) / n
        k = int(np.argmax(d))
        if d[k] > eps:
            keep[i + 1 + k] = True
            stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return pts[keep]


def main() -> None:
    im = Image.open(PNG).convert("RGBA")
    w, h = im.size
    ar = json.loads(INDEX.read_text(encoding="utf-8"))["anat__vhh"]["ar"]
    assert abs(w / h - ar) < 2e-3, (w, h, ar)
    a = np.asarray(im)[:, :, 3][::DOWN, ::DOWN] > 32
    st = ndimage.generate_binary_structure(2, 2)
    a = ndimage.binary_closing(np.pad(a, CLOSE + 2), structure=st, iterations=CLOSE)[CLOSE + 2:-(CLOSE + 2), CLOSE + 2:-(CLOSE + 2)]
    a = ndimage.binary_fill_holes(a)
    lab, n = ndimage.label(a)
    sizes = ndimage.sum(a, lab, range(1, n + 1))
    a = lab == (1 + int(np.argmax(sizes)))
    sm = ndimage.gaussian_filter(np.pad(a.astype(float), 2), 1.2)[2:-2, 2:-2]
    lines = contourpy.contour_generator(z=sm).lines(0.5)
    line = max(lines, key=len)                                  # (x, y) in working pixels, y downwards
    hh, ww = a.shape
    pts = np.column_stack([line[:, 0] / (ww - 1), 1.0 - line[:, 1] / (hh - 1)])   # fx right, fy up
    j = int(np.argmax(np.hypot(*(pts - pts[0]).T)))               # closed border: split at the farthest point, simplify both halves
    pts = np.vstack([rdp(pts[: j + 1], EPS), rdp(pts[j:], EPS)[1:]])
    assert 40 <= len(pts) <= 400, len(pts)
    assert pts.min() >= -0.01 and pts.max() <= 1.01
    geom = dict(vhh_outline=[[round(float(x), 4), round(float(y), 4)] for x, y in pts], source="struct/out_G/anat__vhh_t.png alpha, closed and traced")
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="0 0 1 1">'
           '<script type="application/json" id="geom">' + json.dumps(geom) + "</script></svg>\n")
    OUT.write_text(svg, encoding="utf-8")
    print(f"outline: {len(pts)} points, blob share of the picture {a.mean():.3f}, fx {pts[:, 0].min():.3f}..{pts[:, 0].max():.3f}, fy {pts[:, 1].min():.3f}..{pts[:, 1].max():.3f}")


if __name__ == "__main__":
    main()
