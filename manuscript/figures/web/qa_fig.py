"""Measure a built figure against the figure grammar. Usage (repo root):  py -3 -B manuscript/figures/web/qa_fig.py fig_flow_g [more keys]

Reads web/out/<key>.png and <key>.pdf. Method follows the study of published figures (ledger/figure-research R2, R4):
  ink      share of pixels darker than 235 of 255 in any channel
  cells    share of 20 x 12 grid cells with less than 1 % ink at 235 (empty cells)
  band     longest run of empty pixel rows, share of the height (empty = no pixel below 235 in the row)
  blank    largest empty axis-aligned rectangle of tiles (tile = 1/60 of the width, occupied = 1 % pixels below 248), share of the area
  type     smallest text in the PDF, pt (the PDF page is the figure at final size)
  render   width in mm of each embedded raster (structure renders); under 15 mm is an icon, under 20 mm needs a larger twin in the figure
Pass marks (grammar, from the published median ink 20 %, empty cells 20 %, longest band 1 to 4 %; the ink mark is lowered for the pale palette): ink >= 9 %, cells <= 25 %,
band <= 4 %, blank <= 6 %, type >= 6.5 pt, render >= 20 mm. A mark that fails is reported, nothing is changed.
"""
import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent / "out"
MARKS = dict(ink=(9.0, ">="), cells=(25.0, "<="), band=(4.0, "<="), blank=(6.0, "<="), type=(6.5, ">="), render=(20.0, ">="))


def largest_empty_rect(empty):
    """Largest all-True rectangle in a boolean matrix (histogram method); returns its area in cells."""
    h = np.zeros(empty.shape[1], int)
    best = 0
    for row in empty:
        h = np.where(row, h + 1, 0)
        stack = []
        for i, v in enumerate(list(h) + [0]):
            start = i
            while stack and stack[-1][1] >= v:
                s, hh = stack.pop()
                best = max(best, hh * (i - s))
                start = s
            stack.append((start, v))
    return best


def metrics(key):
    im = np.asarray(Image.open(OUT / f"{key}.png").convert("RGB")).astype(np.uint8)
    H, W, _ = im.shape
    dark235 = (im < 235).any(axis=2)
    ink = 100.0 * dark235.mean()
    gh, gw = H // 12, W // 20
    cells = dark235[: gh * 12, : gw * 20].reshape(12, gh, 20, gw).mean(axis=(1, 3)) >= 0.01
    empty_cells = 100.0 * (1 - cells.mean())
    rows = ~dark235.any(axis=1)
    run = best = 0
    for r in rows:
        run = run + 1 if r else 0
        best = max(best, run)
    band = 100.0 * best / H
    tile = max(W // 60, 1)
    th, tw = H // tile, W // tile
    d248 = (im < 248).any(axis=2)[: th * tile, : tw * tile].reshape(th, tile, tw, tile).mean(axis=(1, 3)) >= 0.01
    blank = 100.0 * largest_empty_rect(~d248) / (th * tw)
    doc = fitz.open(OUT / f"{key}.pdf")
    p = doc[0]
    sizes, words = [], 0
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip():
                    sizes.append(s["size"])
    words = len(p.get_text("words"))
    imgs = [round(i["bbox"][2] / 72 * 25.4 - i["bbox"][0] / 72 * 25.4, 1) for i in p.get_image_info()]
    fonts = sorted({s["font"] for b in p.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]})
    return dict(ink=ink, cells=empty_cells, band=band, blank=blank, type=min(sizes) if sizes else float("nan"),
                render=min(imgs) if imgs else None, renders=imgs, words=words, pages=len(doc),
                mm=(round(p.rect.width / 72 * 25.4, 1), round(p.rect.height / 72 * 25.4, 1)), fonts=fonts)


def verdict(name, v):
    if v is None:
        return "n/a"
    lim, op = MARKS[name]
    ok = v >= lim - 0.06 if op == ">=" else v <= lim
    return "ok" if ok else "FAIL"


def main(keys):
    print(f"{'figure':<16}{'ink %':>7}{'cells %':>9}{'band %':>8}{'blank %':>9}{'type pt':>9}{'render mm':>11}{'words':>7}  size mm")
    for k in keys:
        m = metrics(k)
        cols = [f"{m[n]:.1f}" if m[n] is not None else "-" for n in ("ink", "cells", "band", "blank", "type", "render")]
        print(f"{k:<16}{cols[0]:>7}{cols[1]:>9}{cols[2]:>8}{cols[3]:>9}{cols[4]:>9}{cols[5]:>11}{m['words']:>7}  {m['mm'][0]} x {m['mm'][1]}")
        print(f"{'':<16}" + "".join(f"{verdict(n, m[n]):>{w}}" for n, w in (("ink", 7), ("cells", 9), ("band", 8), ("blank", 9), ("type", 9), ("render", 11))))
        extra = []
        if m["pages"] != 1:
            extra.append(f"pages {m['pages']}")
        if any(not (f.startswith("Arial") or f.startswith("KaTeX")) for f in m["fonts"]):
            extra.append("fonts " + ", ".join(m["fonts"]))
        if m["renders"]:
            extra.append("renders mm " + ", ".join(str(x) for x in m["renders"]))
        if extra:
            print(f"{'':<16}" + "; ".join(extra))


if __name__ == "__main__":
    main(sys.argv[1:] or ["fig_flow_g"])
