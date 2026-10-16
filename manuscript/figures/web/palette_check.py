"""Colour-vision check and role assignment for palette G (sampled from the NanoDeNovo paper, IJMS 2025, 26, 9262, Fig. 8).

Distance = CIEDE2000 between sRGB colours after simulating normal vision, deuteranopia, protanopia and tritanopia
(Machado, Oliveira and Fernandes 2009, severity 1.0). Run: py -3 -B manuscript/figures/web/palette_check.py
"""
from __future__ import annotations

import itertools
import math

import numpy as np

# exact flat fills read from the embedded raster of Fig. 8 (modes within 2 levels), plus plot colours of Figs 1, 4, 7
SAMPLED = {
    "navy": "#1D397B", "salmon": "#E16F6B", "green": "#01B151", "lightgreen": "#91D7AB", "forest": "#317F45",
    "purple": "#9B51E1", "lilac": "#C79DED", "palelilac": "#EFCBFF", "maroon": "#9B2D61", "pink": "#F1C3DD",
    "palepink": "#FFD9D7", "palemint": "#D1F1EB", "cream": "#FFEDD1", "teal": "#41AA89", "indigo": "#4146AA",
    "orange": "#FF861B", "red": "#D72B2C", "amber": "#FBB153",
}
MACHADO = {
    "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "tritan": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}


def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lab(l):
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = (m @ l) / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def de2000(a, b):
    L1, a1, b1 = a; L2, a2, b2 = b
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cm = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1 = math.degrees(math.atan2(b1, a1p)) % 360
    h2 = math.degrees(math.atan2(b2, a2p)) % 360
    dL, dC = L2 - L1, C2p - C1p
    dh = 0 if C1p * C2p == 0 else (h2 - h1 + 540) % 360 - 180
    dH = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dh / 2))
    Lm, Cpm = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hm = h1 + h2
    elif abs(h1 - h2) <= 180:
        hm = (h1 + h2) / 2
    else:
        hm = (h1 + h2 + 360) / 2 if h1 + h2 < 360 else (h1 + h2 - 360) / 2
    T = 1 - 0.17 * math.cos(math.radians(hm - 30)) + 0.24 * math.cos(math.radians(2 * hm)) + 0.32 * math.cos(math.radians(3 * hm + 6)) - 0.20 * math.cos(math.radians(4 * hm - 63))
    dth = 30 * math.exp(-(((hm - 275) / 25) ** 2))
    Rc = 2 * math.sqrt(Cpm ** 7 / (Cpm ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lm - 50) ** 2 / math.sqrt(20 + (Lm - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cpm, 1 + 0.015 * Cpm * T
    Rt = -math.sin(math.radians(2 * dth)) * Rc
    return math.sqrt((dL / Sl) ** 2 + (dC / Sc) ** 2 + (dH / Sh) ** 2 + Rt * (dC / Sc) * (dH / Sh))


def seen(h, kind):
    l = lin(rgb(h))
    if kind != "normal":
        l = np.clip(np.array(MACHADO[kind]) @ l, 0, 1)
    return lab(l)


def min_de(hexes):
    """Smallest CIEDE2000 between any two colours, over the four vision types; returns (value, kind, pair)."""
    best = (1e9, None, None)
    for kind in ("normal", "deutan", "protan", "tritan"):
        labs = {h: seen(h, kind) for h in hexes}
        for a, b in itertools.combinations(hexes, 2):
            d = de2000(labs[a], labs[b])
            if d < best[0]:
                best = (d, kind, (a, b))
    return best


if __name__ == "__main__":
    S = SAMPLED
    fixed = {"base": S["navy"], "binder": S["salmon"]}
    options = {
        "antigen": ["teal", "green", "lightgreen"],
        "light": ["purple", "lilac", "indigo"],
        "patch": ["orange", "amber"],
        "complex": ["maroon", "pink", "palelilac"],
    }
    rows = []
    for combo in itertools.product(*options.values()):
        hexes = list(fixed.values()) + [S[c] for c in combo]
        rows.append((min_de(hexes), dict(zip(options, combo))))
    rows.sort(key=lambda r: -r[0][0])
    for (d, kind, pair), c in rows[:12]:
        print(f"{d:5.1f} {kind:7s} {pair}  {c}")
