"""BioRender (Leo) raster assets for the Omniverso figures.

Assets live in manuscript/figures/assets/biorender/ (see PROVENANCE.json there; cut-outs made by
biorender_cutout.py). Names: antigen_epitope, vhh_domain, fv_domains, interface_contact.

All positions are millimetres on a canvas from omni_style.new_canvas (origin bottom-left, like box()):
    from omni_assets import place, pose, mask_overlay
    place(cv, 'antigen_epitope', x=5, y=10, w=30)               # (x, y) = bottom-left of the unrotated picture
    pose(cv, 'antigen_epitope', 'vhh_domain', 60, 10, 30, dx=0.62, dy=0.1, angle=-25)
    mask_overlay(cv, 'antigen_epitope', 5, 10, 30, (800, 300, 1000, 700))   # region in asset pixels

The art is raster (about 1300-2200 px wide), fine for 600 dpi at the 15-40 mm widths used in the figures.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from matplotlib.patches import Ellipse, Polygon
from PIL import Image

DPI_OUT = 600   # figures are saved at 600 dpi (omni_style.save)
ASSET_DIR = Path(__file__).resolve().parents[1] / "assets" / "biorender"


@lru_cache(maxsize=None)
def _load(name: str) -> np.ndarray:
    a = np.array(Image.open(ASSET_DIR / f"{name}.png").convert("RGBA"))
    # bleed edge colours into fully transparent pixels so that resampling never mixes in white or black
    from scipy import ndimage as ndi
    empty = a[..., 3] == 0
    idx = ndi.distance_transform_edt(empty, return_distances=False, return_indices=True)
    a[..., :3][empty] = a[idx[0][empty], idx[1][empty], :3]
    return a


def load(name: str) -> np.ndarray:
    """RGBA uint8 array (rows, cols, 4) of the cut-out asset (a copy; the cache stays clean)."""
    return _load(name).copy()


def size_px(name: str) -> tuple[int, int]:
    """(width, height) of the asset in pixels."""
    h, w = _load(name).shape[:2]
    return w, h


def place(cv, name, x, y, w, rotate=0, flip=False, alpha=1.0, zorder=2):
    """Draw asset `name` with its bottom-left corner at (x, y) mm and width w mm (height from the aspect ratio).

    rotate: degrees, counter-clockwise, about the centre of the (x, y, w, h) box; the rotated picture may
    extend beyond the box. flip: mirror left-right (before rotating). alpha multiplies the picture opacity.
    Returns the (x0, y0, x1, y1) mm extent that was drawn.
    """
    arr = _load(name)
    pw, ph = arr.shape[1], arr.shape[0]
    h = w * ph / pw
    im = Image.fromarray(arr, "RGBA")
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    cx, cy = x + w / 2, y + h / 2
    if rotate % 360:
        im = im.convert("RGBa").rotate(rotate, resample=Image.BICUBIC, expand=True).convert("RGBA")  # premultiplied: no fringe
    s = w / pw                                   # mm per pixel
    ew, eh = im.width * s, im.height * s
    tw = int(np.ceil(ew / 25.4 * DPI_OUT))              # pre-shrink to the output resolution (premultiplied)
    if tw < im.width:
        im = im.convert("RGBa").resize((tw, max(1, round(tw * im.height / im.width))), Image.LANCZOS).convert("RGBA")
    a = np.array(im)
    if alpha != 1.0:
        a = a.copy()
        a[..., 3] = np.round(a[..., 3] * float(alpha)).astype(np.uint8)
    ext = (cx - ew / 2, cx + ew / 2, cy - eh / 2, cy + eh / 2)
    xl, yl = cv.get_xlim(), cv.get_ylim()
    cv.imshow(a, extent=ext, origin="upper", aspect="auto", interpolation="antialiased", zorder=zorder)
    cv.set_xlim(xl)
    cv.set_ylim(yl)
    return ext[0], ext[2], ext[1], ext[3]


def pose(cv, a, b, x, y, w, dx, dy, angle, dom_h=0.5, flip=False, zorder=2):
    """Antigen `a` and one domain asset `b` in a given relative arrangement (small illustrative pose thumbnails).

    The antigen is placed with bottom-left (x, y) and width w mm. The domain is scaled so that its height is
    dom_h times the antigen height, its centre sits at the antigen centre shifted by (dx * w, dy * w) mm
    (dx > 0 right, dy > 0 up), and it is rotated by `angle` degrees counter-clockwise about its own centre.
    The domain is drawn over the antigen. These are illustrations of relative placement, not coordinates.
    Returns the union extent (x0, y0, x1, y1) in mm.
    """
    aw, ah = size_px(a)
    ha = w * ah / aw
    bw, bh = size_px(b)
    hb = dom_h * ha
    wb = hb * bw / bh
    e1 = place(cv, a, x, y, w, zorder=zorder)
    cx, cy = x + w / 2 + dx * w, y + ha / 2 + dy * w
    e2 = place(cv, b, cx - wb / 2, cy - hb / 2, wb, rotate=angle, flip=flip, zorder=zorder + 0.1)
    return min(e1[0], e2[0]), min(e1[1], e2[1]), max(e1[2], e2[2]), max(e1[3], e2[3])


def _to_mm(name, x, y, w, pts):
    pw, ph = size_px(name)
    h = w * ph / pw
    return [(x + px / pw * w, y + h - py / ph * h) for px, py in pts]


def mask_overlay(cv, name, x, y, w, region, color="#16202A", alpha=0.35, hatch="////", lw=0.4,
                 edge=True, zorder=3):
    """Hatched translucent overlay on a region given in the asset's own pixel coordinates (origin top-left).

    The asset must have been drawn with place(cv, name, x, y, w) (no rotation or flip). region is one of
      (x0, y0, x1, y1)                    rectangle,
      ("ellipse", cx, cy, rx, ry)         ellipse,
      [(px, py), ...]                     polygon.
    The fill is `color` at `alpha` with hatch lines in the same colour (line width lw, pt); edge=False drops
    the outline but keeps the hatch. The overlay is not clipped to the opaque part of the art.
    """
    import matplotlib as mpl
    with mpl.rc_context({"hatch.linewidth": lw}):      # read when the patch is created
        if isinstance(region, tuple) and region and region[0] == "ellipse":
            _, cx, cy, rx, ry = region
            (mx, my), = _to_mm(name, x, y, w, [(cx, cy)])
            k = w / size_px(name)[0]                     # mm per pixel
            patch = Ellipse((mx, my), 2 * rx * k, 2 * ry * k)
        else:
            if len(region) == 4 and not hasattr(region[0], "__len__"):
                x0, y0, x1, y1 = region
                region = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            patch = Polygon(_to_mm(name, x, y, w, region), closed=True)
    ec = (*_rgb(color), min(1.0, alpha + 0.4))
    patch.set(facecolor=(*_rgb(color), alpha), edgecolor=ec, hatch=hatch, linewidth=lw if edge else 0.0,
              zorder=zorder)
    cv.add_patch(patch)
    return patch


def _rgb(c):
    from matplotlib.colors import to_rgb
    return to_rgb(c)


if __name__ == "__main__":
    # self-check: draw everything once and save to the scratch folder given as argv[1] (default: assets dir)
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from omni_style import new_canvas, W_FULL
    fig, cv = new_canvas(W_FULL, 60)
    place(cv, "antigen_epitope", 2, 5, 30)
    mask_overlay(cv, "antigen_epitope", 2, 5, 30, ("ellipse", 1050, 420, 130, 220))
    pose(cv, "antigen_epitope", "vhh_domain", 40, 5, 25, 0.55, 0.05, -30)
    place(cv, "fv_domains", 75, 12, 30, flip=True, alpha=0.8)
    place(cv, "interface_contact", 110, 15, 45, rotate=10)
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ASSET_DIR / "_selfcheck.png"
    fig.savefig(out, dpi=200)
    print("ok", out)
