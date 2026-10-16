"""Cut the four Leo (BioRender) raw previews into transparent RGBA assets.

Raw files: manuscript/figures/assets/biorender/<name>_raw.png (never modified).
Output:    manuscript/figures/assets/biorender/<name>.png, RGBA, cropped to content + 3 percent padding.
Method: near-white background found by flood fill from the borders (tolerance TOL on the distance to the border
colour); enclosed near-white pockets larger than MIN_HOLE px are cleared too (gaps between beta strands); a soft
edge is built from the colour distance in a 3 px band around the cut, and the edge colour is un-mixed from white
so that no light halo remains. For fv_domains the printed letters VH and VL are painted over with the nearest
surrounding fill colour first.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

D = Path(__file__).resolve().parents[1] / "assets" / "biorender"
NAMES = ["antigen_epitope", "vhh_domain", "fv_domains", "interface_contact"]
TOL = 14.0        # max channel distance from the background colour counted as background
SOFT = 40.0       # distance at which a pixel is fully opaque
MIN_HOLE = 150    # px, enclosed near-white pockets at least this large become transparent
PAD = 0.03
# letter boxes in the full-size raw image (x0, y0, x1, y1)
LETTER_BOXES = [(880, 735, 1020, 845), (1740, 735, 1880, 845)]


def erase_letters(rgb):
    out = rgb.copy()
    lum = rgb.astype(float) @ np.array([0.299, 0.587, 0.114])
    mask = np.zeros(lum.shape, bool)
    for x0, y0, x1, y1 in LETTER_BOXES:
        sub = np.zeros_like(mask)
        sub[y0:y1, x0:x1] = lum[y0:y1, x0:x1] < 130
        mask |= ndi.binary_dilation(sub, iterations=3)
    idx = ndi.distance_transform_edt(mask, return_distances=False, return_indices=True)
    out[mask] = rgb[idx[0][mask], idx[1][mask]]
    return out


def cutout(rgb):
    a = rgb.astype(float)
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    d = np.abs(a - bg).max(axis=2)
    near = d <= TOL
    lab, n = ndi.label(near)
    edge_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = ndi.sum(near, lab, index=np.arange(1, n + 1))
    clear = np.zeros_like(near)
    for l in range(1, n + 1):
        if l in edge_labels or sizes[l - 1] >= MIN_HOLE:
            clear |= lab == l
    # soft band: pixels within 3 px of the cleared region get a graded alpha
    band = ndi.binary_dilation(clear, iterations=3) & ~clear
    alpha = np.ones(d.shape)
    alpha[clear] = 0.0
    alpha[band] = np.clip((d[band] - TOL * 0.5) / (SOFT - TOL * 0.5), 0.0, 1.0)
    # un-mix from the background colour where partially transparent
    rgb_out = a.copy()
    m = band & (alpha < 0.999) & (alpha > 0.02)
    rgb_out[m] = np.clip((a[m] - (1 - alpha[m, None]) * bg) / alpha[m, None], 0, 255)
    rgb_out[alpha <= 0.02] = rgb_out[alpha <= 0.02]  # colour is irrelevant where alpha is 0
    rgba = np.dstack([rgb_out, alpha * 255]).round().astype(np.uint8)
    return rgba


def crop(rgba):
    ys, xs = np.where(rgba[..., 3] > 8)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    h, w = y1 - y0, x1 - x0
    p = int(round(PAD * max(h, w)))
    y0, x0 = max(0, y0 - p), max(0, x0 - p)
    y1, x1 = min(rgba.shape[0], y1 + p), min(rgba.shape[1], x1 + p)
    return rgba[y0:y1, x0:x1]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


if __name__ == "__main__":
    for n in NAMES:
        rgb = np.array(Image.open(D / f"{n}_raw.png").convert("RGB"))
        if n == "fv_domains":
            rgb = erase_letters(rgb)
            Image.fromarray(rgb).save(D / "_fv_letters_erased_check.png")
        out = crop(cutout(rgb))
        Image.fromarray(out, "RGBA").save(D / f"{n}.png")
        print(n, out.shape[1], out.shape[0])
