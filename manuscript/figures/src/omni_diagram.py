"""Omniverso diagram system, design D: line geometry with Tol pale fills.

One token file (design_tokens.json) holds colour, type, stroke and geometry. This module draws the
components on an axes whose data coordinates are millimetres (see omni_style.new_canvas):

    module     rounded box with a bold title and regular sub-lines, filled by module family
    route      orthogonal connector with an arrowhead on the last segment (dashed inside the full system)
    plus, dot  residual node (circle with plus) and junction dot
    bracket    repeat bracket with a count ("x 14")
    lane       swim-lane band with a rotated name
    legend     status and family chips
    label      free text at a point

Every artist carries an id (SVG group) such as "module-003", so the exported SVG opens in Inkscape,
Illustrator, Affinity or Figma with named layers. `Diagram.problems` and `lint(fig)` report text below the
minimum size, text outside the canvas or its box, strokes outside 0.25 to 1 pt and text contrast below 4.5:1.

    from omni_diagram import *
    fig, cv = new_canvas(W_FULL, 80)
    d = Diagram(cv)
    d.module(5, 40, 40, 16, "Attention", ["12 heads"], family="attn")
    save_alt(fig, "fig_example", __file__, diagram=d)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

import omni_style as O
from omni_style import W_FULL, W_HALF, W_WORD, H_MAX, new_canvas, mm_axes, wrap  # noqa: F401

HERE = Path(__file__).resolve().parent
TOKENS = json.loads((HERE / "design_tokens.json").read_text(encoding="utf-8"))
ALT_OUT = HERE.parent / "alt" / "out"


# ---------------------------------------------------------------- colour helpers
def _rgb(h: str) -> np.ndarray:
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255.0


def _lin(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _delin(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def luminance(h: str) -> float:
    r, g, b = _lin(_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _lab(rgb_lin: np.ndarray) -> np.ndarray:
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = m @ rgb_lin / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


_CVD = {  # Machado, Oliveira and Fernandes 2009, severity 1.0, linear RGB
    "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "tritan": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}


def check_tokens(tokens=TOKENS) -> dict:
    """Smallest CIE76 colour difference between any two family fills (and edges) under each colour-vision type."""
    fam = {k: v for k, v in tokens["color"]["family"].items() if k != "full"}
    out = {}
    for kind in ("fill", "edge"):
        for cvd, mat in [("normal", None)] + list(_CVD.items()):
            labs = {}
            for k, v in fam.items():
                lin = _lin(_rgb(v[kind]))
                if mat is not None:
                    lin = np.clip(np.array(mat) @ lin, 0, 1)
                labs[k] = _lab(lin)
            names = list(labs)
            pairs = [(float(np.linalg.norm(labs[a] - labs[b])), a, b) for i, a in enumerate(names) for b in names[i + 1:]]
            d, a, b = min(pairs)
            out[f"{kind}/{cvd}"] = (round(d, 1), a, b)
    return out


def export_dtcg(path: Path, tokens=TOKENS) -> None:
    """W3C design-tokens file for Penpot, Figma plugins and Style Dictionary."""
    c = tokens["color"]
    doc = {"color": {"$type": "color"}, "type": {}, "stroke": {}, "geometry": {}}
    for k in ("ink", "sub", "line", "rule", "guide", "white"):
        doc["color"][k] = {"$value": c[k]}
    for name, v in c["family"].items():
        doc["color"][name] = {"fill": {"$value": v["fill"]}, "edge": {"$value": v["edge"]}}
    for k, v in tokens["type"].items():
        if k != "family":
            doc["type"][k] = {"$type": "dimension", "$value": f"{v}pt"}
    for k, v in tokens["stroke"].items():
        doc["stroke"][k] = {"$type": "dimension", "$value": f"{v}pt"}
    for k, v in tokens["geometry"].items():
        if isinstance(v, (int, float)):
            doc["geometry"][k] = {"$type": "dimension", "$value": f"{v}mm"}
    Path(path).write_text(json.dumps(doc, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- diagram
class Diagram:
    """Components on a millimetre axes. See the module docstring."""

    def __init__(self, cv, tokens=TOKENS):
        self.cv, self.t = cv, tokens
        self.col, self.ty, self.st, self.ge = tokens["color"], tokens["type"], tokens["stroke"], tokens["geometry"]
        self.problems: list[str] = []
        self._n = 0
        self.DASH = tuple(self.ge["dash"])

    # -- internals
    def _id(self, kind: str, gid: str | None = None) -> str:
        self._n += 1
        return gid or f"{kind}-{self._n:03d}"

    def fam(self, name: str) -> dict:
        name = self.col["alias"].get(name, name)
        return self.col["family"][name]

    def _lw(self, lw: float, what: str) -> float:
        if not (self.st["min"] - 1e-9 <= lw <= self.st["max"] + 1e-9):
            self.problems.append(f"stroke {lw} pt outside {self.st['min']} to {self.st['max']} pt: {what}")
        return lw

    def _ls(self, dashed: bool):
        return (0, self.DASH) if dashed else "-"

    # -- text
    def label(self, x, y, s, ha="left", va="center", fs=None, bold=False, italic=False, color=None, rot=0, gid=None, z=4):
        t = self.cv.text(x, y, s, fontsize=fs or self.ty["body"], ha=ha, va=va, color=color or self.col["sub"],
                         fontweight="bold" if bold else "normal", fontstyle="italic" if italic else "normal",
                         rotation=rot, linespacing=1.15, zorder=z)
        t.set_gid(self._id("label", gid))
        return t

    def panel_label(self, letter, x, y):
        t = self.cv.text(x, y, letter, fontsize=self.ty["panel"], fontweight="bold", ha="left", va="top", color=self.col["ink"])
        t.set_gid(f"panel-{letter}")
        return t

    def panel_title(self, x, y, s):
        t = self.cv.text(x, y, s, fontsize=self.ty["head"], fontweight="bold", ha="left", va="top", color=self.col["ink"])
        t.set_gid(self._id("panel-title"))
        return t

    # -- components
    def module(self, x, y, w, h, title="", sub=(), family="blue", dashed=False, align="center", gid=None, fs=None, lw=None):
        f = self.fam(family)
        is_full = bool(f.get("dash"))
        face = self.col["white"] if (dashed or is_full) else f["fill"]
        dash = dashed or is_full
        r = self.ge["radius"]
        lw = self._lw(lw or self.st["module"], f"module {title}")
        gid = self._id("module", gid)
        p = FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r},rounding_size={r}",
                           fc=face, ec=f["edge"], lw=lw, ls=self._ls(dash), zorder=2)
        p.set_gid(gid)
        self.cv.add_patch(p)
        titles = [title] if isinstance(title, str) and title else list(title or [])
        subs = [sub] if isinstance(sub, str) else list(sub)
        lines = [(s, True) for s in titles] + [(s, False) for s in subs]
        lh = self.ge["line_height"]
        cy = y + h / 2
        for i, (s, bold) in enumerate(lines):
            yy = cy + (len(lines) - 1) / 2 * lh - i * lh
            tx = {"center": x + w / 2, "left": x + self.ge["pad"], "right": x + w - self.ge["pad"]}[align]
            colr = self.col["ink"] if bold else self.col["sub"]
            if contrast(colr, face) < 4.5:
                self.problems.append(f"contrast {contrast(colr, face):.1f}:1 below 4.5:1 in module {title}")
            t = self.cv.text(tx, yy, s, fontsize=(fs or self.ty["title"]) if bold else (fs or self.ty["body"]) - (0.6 if fs else 0),
                             fontweight="bold" if bold else "normal", color=colr, ha=align, va="center", zorder=4)
            t.set_gid(f"{gid}-text-{i + 1}")
            t._omni_box = (x, y, w, h)
        return dict(x=x, y=y, w=w, h=h, cx=x + w / 2, cy=y + h / 2, l=x, r=x + w, b=y, t=y + h)

    def route(self, pts, dashed=False, head=True, color=None, lw=None, gid=None):
        c = color or self.col["line"]
        lw = self._lw(lw or self.st["connector"], "connector")
        gid = self._id("route", gid)
        ls = self._ls(dashed)
        for a, b in zip(pts[:-2], pts[1:-1]):
            (ln,) = self.cv.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=lw, ls=ls, solid_capstyle="butt", zorder=1)
            ln.set_gid(gid + "-seg")
        a, b = pts[-2], pts[-1]
        style = f"-|>,head_length={self.ge['head_length']},head_width={self.ge['head_width']}" if head else "-"
        ap = FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=1, lw=lw, color=c, ls=ls, shrinkA=0, shrinkB=0, zorder=1)
        ap.set_gid(gid)
        self.cv.add_patch(ap)

    def plus(self, x, y, r=None, gid=None):
        r = r or self.ge["plus_radius"]
        lw = self.st["connector"]
        c = self.col["line"]
        gid = self._id("plus", gid)
        circ = Circle((x, y), r, fc="white", ec=c, lw=lw, zorder=3)
        circ.set_gid(gid)
        self.cv.add_patch(circ)
        k = r * 0.62
        for xs, ys in (([x - k, x + k], [y, y]), ([x, x], [y - k, y + k])):
            (ln,) = self.cv.plot(xs, ys, color=c, lw=lw, solid_capstyle="butt", zorder=4)
            ln.set_gid(gid + "-mark")

    def dot(self, x, y, r=0.5):
        c = Circle((x, y), r, fc=self.col["line"], ec="none", zorder=5)
        c.set_gid(self._id("junction"))
        self.cv.add_patch(c)

    def bracket(self, x, y0, y1, text, side="left", gid=None):
        s = 1.6 if side == "left" else -1.6
        gid = self._id("bracket", gid)
        (ln,) = self.cv.plot([x + s, x, x, x + s], [y0, y0, y1, y1], color=self.col["line"], lw=self.st["connector"],
                             solid_capstyle="butt", solid_joinstyle="miter", zorder=1)
        ln.set_gid(gid)
        t = self.cv.text(x - 2.2 if side == "left" else x + 2.2, (y0 + y1) / 2, text, fontsize=self.ty["body"], rotation=90,
                         ha="center", va="center", color=self.col["ink"], zorder=4)
        t.set_gid(gid + "-text")

    def lane(self, x, y, w, h, name, head=7.0):
        r1 = Rectangle((x, y), w, h, fc="none", ec=self.col["rule"], lw=self.st["hairline"], zorder=0.2)
        r2 = Rectangle((x, y), head, h, fc="#EFEFEF", ec=self.col["rule"], lw=self.st["hairline"], zorder=0.3)
        gid = self._id("lane")
        r1.set_gid(gid)
        r2.set_gid(gid + "-head")
        self.cv.add_patch(r1)
        self.cv.add_patch(r2)
        t = self.cv.text(x + head / 2, y + h / 2, name, fontsize=self.ty["body"], rotation=90, ha="center", va="center",
                         color=self.col["ink"], fontweight="bold", zorder=4)
        t.set_gid(gid + "-name")

    def legend(self, x, y, items, dx=28.0, size=3.6):
        """Horizontal legend. items: (family, label) with family 'full' for the dashed full-system chip."""
        for i, (fam, lab) in enumerate(items):
            self.module(x + i * dx, y - size / 2, size, size, "", [], family=fam)
            self.label(x + i * dx + size + 1.6, y, lab, fs=self.ty["body"], color=self.col["ink"])

    def polygon(self, pts, family="grey", dashed=False, gid=None):
        f = self.fam(family)
        p = Polygon(pts, closed=True, fc="white" if dashed else f["fill"], ec=f["edge"], lw=self.st["module"],
                    ls=self._ls(dashed), zorder=2)
        p.set_gid(self._id("shape", gid))
        self.cv.add_patch(p)

    # -- checks
    def finish(self, fig) -> list[str]:
        return list(dict.fromkeys(self.problems + O.check(fig)))


def lint(fig, diagram: Diagram | None = None) -> list[str]:
    return diagram.finish(fig) if diagram else O.check(fig)


def save_alt(fig, key: str, script: str, diagram: Diagram | None = None, **kw):
    """Write SVG, PDF and 600 dpi PNG to figures/alt/out (never to figures/out). Fails on layout problems."""
    probs = lint(fig, diagram)
    if probs:
        for p in probs:
            print("FIGURE PROBLEM:", p, file=sys.stderr)
        raise SystemExit(f"{key}: {len(probs)} layout problem(s)")
    O.OUT_DIR = ALT_OUT
    return O.save(fig, key, script, **kw)


if __name__ == "__main__":
    for k, v in check_tokens().items():
        print(f"{k:14} min dE {v[0]:5.1f}  ({v[1]} vs {v[2]})")
    export_dtcg(HERE.parent / "alt" / "design_tokens.dtcg.json")
