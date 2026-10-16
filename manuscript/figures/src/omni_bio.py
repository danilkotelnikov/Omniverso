"""Biological schematic primitives for the Omniverso figures (deterministic, editable vector art).

Everything is drawn with matplotlib patches and paths on a millimetre canvas (the axes made by
omni_style.new_canvas) in the project palette: grey = neutral framework or context, blue = input role
(CDR loops and the epitope patch, as in fig_state and fig_system), purple = learned, amber = proposed.
No measured structure, no ribbon, no binding pose: antigen, domain and contact objects are abstract
shapes, and a pose thumbnail is an illustrative arrangement, never a predicted complex.

Public functions
    draw_antigen        lobed antigen surface with an epitope patch (optionally with residue dots)
    draw_vhh            one variable domain: two stacked sheets of strands plus three CDR loops
    draw_fv             VH and VL domains with a visible VH/VL interface (six CDR loops)
    draw_mask_overlay   hatched, dashed-edge overlay for a masked (target) region
    draw_contact_inset  two residue surfaces facing each other with an atom-distance marker
    draw_pose_thumb     tiny antigen + domain arrangement (illustrative pose thumbnail)

Coordinates: x to the right, y up, millimetres. Domains face left (their CDR loops point to -x), so
an antigen is drawn on the left of a binder.
"""
from __future__ import annotations

import numpy as np
import matplotlib
from matplotlib.colors import to_hex, to_rgb
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path
from matplotlib.transforms import Affine2D

from omni_style import FS, LINE, ROLES, TEXT, TEXT2, arrow, line, text

matplotlib.rcParams["hatch.linewidth"] = 0.55

NEU_F, NEU_E = ROLES["neutral"]
IN_F, IN_E = ROLES["input"]
LRN_F, LRN_E = ROLES["learned"]
OPT_F, OPT_E = ROLES["optional"]


def _mix(a: str, b: str, t: float) -> str:
    ra, rb = np.array(to_rgb(a)), np.array(to_rgb(b))
    return to_hex(ra * (1 - t) + rb * t)


STRAND_F = _mix(NEU_F, NEU_E, 0.30)        # strand fill, darker than the framework body
EPI_F = _mix(IN_F, IN_E, 0.22)             # epitope patch fill: darker than the antigen so it reads in grayscale
IFACE_F = _mix(IN_F, IN_E, 0.10)
DASH = (0, (3, 2))


# ---------------------------------------------------------------------------------------------
# antigen
# ---------------------------------------------------------------------------------------------
def antigen_outline(x, y, w, h, lobes=1.0, phase=0.0, n=360):
    """Closed multi-lobe outline filling the box (x, y, w, h); deterministic (no random numbers)."""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    p = 2.5                                                    # superellipse: a rounded block, not an oval
    rb = (np.abs(c) ** p + np.abs(s) ** p) ** (-1 / p)
    r = 1 + lobes * (0.085 * np.sin(3 * th + 0.6 + phase) + 0.055 * np.sin(5 * th + 1.9 + phase)
                     + 0.03 * np.sin(7 * th + 0.2 + phase))
    px, py = rb * c * r, rb * s * r
    px = (px - px.min()) / (px.max() - px.min())
    py = (py - py.min()) / (py.max() - py.min())
    return np.c_[x + w * px, y + h * py]


def draw_antigen(ax, x, y, w, h, epitope=True, side="right", patch=(0.80, 0.50, 0.74, 0.78), lw=0.9,
                 residues=0, lobes=1.0, phase=0.0, zorder=2.0):
    """Lobed antigen surface in the box (x, y, w, h). The epitope patch is on `side` (the side that faces
    the binder). residues = number of residue dots drawn inside the patch. Returns anchor points."""
    pts = antigen_outline(x, y, w, h, lobes, phase)
    if side == "left":
        pts[:, 0] = 2 * x + w - pts[:, 0]
        patch = (1 - patch[0], patch[1], patch[2], patch[3])
    ant = Polygon(pts, closed=True, fc=NEU_F, ec=NEU_E, lw=lw, zorder=zorder, joinstyle="round")
    ax.add_patch(ant)
    out = {"outline": pts, "box": (x, y, w, h)}
    if epitope:
        cx, cy = x + w * patch[0], y + h * patch[1]
        ell = Ellipse((cx, cy), w * patch[2], h * patch[3], fc=EPI_F, ec=IN_E, lw=1.4, zorder=zorder + 0.5)
        ax.add_patch(ell)
        ell.set_clip_path(ant)
        ax.add_patch(Polygon(pts, closed=True, fc="none", ec=NEU_E, lw=lw, zorder=zorder + 0.7, joinstyle="round"))
        # visible part of the patch: the intersection with the outline, sampled for anchors
        inside = Path(pts).contains_points(
            np.c_[cx + 0.5 * w * patch[2] * np.cos(np.linspace(0, 2 * np.pi, 180)),
                  cy + 0.5 * h * patch[3] * np.sin(np.linspace(0, 2 * np.pi, 180))])
        out["patch_center"] = (cx, cy)
        out["patch_extent"] = (w * patch[2], h * patch[3])
        out["surface_x"] = pts[:, 0].max() if side == "right" else pts[:, 0].min()
        if residues:
            ang = 2.399963 * np.arange(residues)               # golden angle: deterministic scatter
            rad = np.sqrt((np.arange(residues) + 0.5) / residues)
            rx, ry = 0.30 * w * patch[2] * 2 * rad, 0.30 * h * patch[3] * 2 * rad
            for a_, rx_, ry_ in zip(ang, rx, ry):
                px_, py_ = cx + rx_ * np.cos(a_), cy + ry_ * np.sin(a_)
                if Path(pts).contains_point((px_, py_)):
                    ax.add_patch(Circle((px_, py_), 0.55, fc="white", ec=IN_E, lw=0.7, zorder=zorder + 0.9))
    return out


# ---------------------------------------------------------------------------------------------
# one variable domain
# ---------------------------------------------------------------------------------------------
H0 = 12.6                                                       # design height of the domain body (mm)
# strand rows from the top of the body at the design height; loops sit at the centre of the rows named
ROW_TOP = (1.0, 2.5, 4.0)
ROW_BOT = (8.6, 10.1, 11.6)
LOOP_C = (1.75, 6.3, 10.85)                                     # loop centres from the top
STRAND_T = 0.9                                                  # strand thickness
LOOP_TH = 2.1                                                   # loop (hairpin) thickness
SPANS = ((0.05, 0.96), (0.14, 0.88), (0.05, 0.78), (0.10, 0.95), (0.04, 0.84), (0.14, 0.92))


def _strand(x0, x1, yc, t, forward):
    """Arrow-shaped strand polygon from x0 to x1 centred on yc (thickness t); tip at the right if forward."""
    hl, hw = min(1.6 * t, (x1 - x0) * 0.4), 0.78 * t
    if forward:
        pts = [(x0, yc - t / 2), (x1 - hl, yc - t / 2), (x1 - hl, yc - hw), (x1, yc),
               (x1 - hl, yc + hw), (x1 - hl, yc + t / 2), (x0, yc + t / 2)]
    else:
        pts = [(x1, yc - t / 2), (x0 + hl, yc - t / 2), (x0 + hl, yc - hw), (x0, yc),
               (x0 + hl, yc + hw), (x0 + hl, yc + t / 2), (x1, yc + t / 2)]
    return Polygon(pts, closed=True, fc=STRAND_F, ec=NEU_E, lw=0.35, joinstyle="round")


def _tongue(xf, yc, length, th):
    """A CDR loop: a closed hairpin that leaves the left face (x = xf) and bulges to xf - length."""
    ya, yb = yc + th / 2, yc - th / 2
    k = 1.33 * length
    verts = [(xf + 0.6, ya), (xf, ya), (xf - k, ya), (xf - k, yb), (xf, yb), (xf + 0.6, yb), (xf + 0.6, ya)]
    codes = [Path.MOVETO, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CLOSEPOLY]
    return Path(verts, codes)


def draw_vhh(ax, x, y, w=21.7, h=H0, loop_len=(4.4, 5.0, 6.3), labels=("CDR1", "CDR2", "CDR3"),
             framework_label=None, label_x=None, fs=FS, tone=0, ghost=False, mask=(), zorder=2.0, rotate=0.0,
             solid_loops=(), simple=None):
    """One variable domain, body box with bottom-left (x, y), width w, height h.

    The body is a beta-sandwich schematic: two stacked sheets of short strands around a core band. Three CDR
    loops (top to bottom CDR1, CDR2, CDR3) leave the left face. labels = loop names written right-aligned at
    label_x (None = no labels); framework_label is written in the core band. ghost = pale dashed outline only
    (the object that was masked away), except the loops named in solid_loops. mask = loop indices (0, 1, 2)
    that get a mask overlay. simple (default: on when the body is shorter than 10 mm) draws two strand bars in
    place of the six strands, so a small icon stays clean.
    Returns anchors: face_x, tips [(x, y)], loop_y, body (x, y, w, h)."""
    s = h / H0
    simple = (h < 10.0) if simple is None else simple
    top = y + h
    tr = (Affine2D().rotate_deg_around(x + w / 2, y + h / 2, rotate) + ax.transData) if rotate else None
    z = zorder
    alpha = 0.55 if ghost else 1.0
    ls = DASH if ghost else "-"
    body_fc = NEU_F if tone == 0 else _mix(NEU_F, "#FFFFFF", 0.55)
    loop_y = [top - c * s for c in LOOP_C]
    tips = []
    arts = []
    for i, (yc, L) in enumerate(zip(loop_y, loop_len)):
        gh = ghost and i not in solid_loops
        p = PathPatch(_tongue(x, yc, L * s, LOOP_TH * s), fc="none" if gh else IN_F, ec=IN_E,
                      lw=1.3, ls=DASH if gh else "-", alpha=0.35 if gh else 1.0, zorder=z, joinstyle="round")
        ax.add_patch(p)
        arts.append(p)
        tips.append((x - L * s, yc))
    body = FancyBboxPatch((x + 1.2 * s, y + 1.2 * s), w - 2.4 * s, h - 2.4 * s,
                          boxstyle=f"round,pad={1.2 * s},rounding_size={1.4 * s}",
                          fc="white" if ghost else body_fc, ec=NEU_E, lw=0.9, ls=ls, alpha=alpha, zorder=z + 0.2)
    ax.add_patch(body)
    arts.append(body)
    if simple:
        for k, fr in enumerate((0.30, 0.70)):
            st = _strand(x + 1.6, x + w - 1.6, y + h * (1 - fr), 0.17 * h, forward=(k == 0))
            st.set_zorder(z + 0.4)
            st.set_alpha(alpha)
            if ghost:
                st.set_linestyle(DASH)
            ax.add_patch(st)
            arts.append(st)
    elif not ghost:
        k = 0
        for rows in (ROW_TOP, ROW_BOT):
            for r in rows:
                a0, a1 = SPANS[k]
                st = _strand(x + (0.9 + a0 * (w - 1.8)) * 1.0, x + (0.9 + a1 * (w - 1.8)) * 1.0, top - r * s,
                             STRAND_T * s, forward=(k % 2 == 0))
                st.set_zorder(z + 0.4)
                ax.add_patch(st)
                arts.append(st)
                k += 1
    if framework_label:
        ax.text(x + w / 2 + 0.3, y + h - 6.3 * s, framework_label, fontsize=fs, ha="center", va="center",
                color=TEXT, zorder=z + 0.6)
    if labels:
        lx = label_x if label_x is not None else min(t[0] for t in tips) - 0.9
        for nm, yc in zip(labels, loop_y):
            ax.text(lx, yc, nm, fontsize=fs, ha="right", va="center", color=IN_E, zorder=z + 0.6)
    if tr is not None:
        for a in arts:
            a.set_transform(tr)
    for i in mask:
        if simple:                                                # the loop and its base only
            reg = (tips[i][0] - 0.35, loop_y[i] - 0.6 * LOOP_TH * s - 0.2, x + 1.2, loop_y[i] + 0.6 * LOOP_TH * s + 0.2)
        else:
            reg = (tips[i][0] - 0.3, loop_y[i] - 1.9 * s, x + 0.30 * w, loop_y[i] + 1.9 * s)
        draw_mask_overlay(ax, reg, zorder=z + 1.5)
    return {"face_x": x, "tips": tips, "loop_y": loop_y, "body": (x, y, w, h)}


def draw_fv(ax, x, y, w=21.7, h=H0, gap=3.4, loop_len_h=(4.4, 5.0, 6.3), loop_len_l=(4.4, 5.0, 5.6),
            label_x=None, fs=FS, interface_label="VH/VL interface", zorder=2.0):
    """VH (above) and VL (below) variable domains side by side along the interface strip; six CDR loops,
    all pointing left. (x, y) is the bottom-left of the VL body. Returns anchors of both domains."""
    y_vh = y + h + gap
    lx = label_x if label_x is not None else x - max(max(loop_len_h), max(loop_len_l)) * h / H0 - 0.9
    vl = draw_vhh(ax, x, y, w, h, loop_len_l, ("CDR-L1", "CDR-L2", "CDR-L3"), "VL framework", lx, fs, tone=1, zorder=zorder)
    vh = draw_vhh(ax, x, y_vh, w, h, loop_len_h, ("CDR-H1", "CDR-H2", "CDR-H3"), "VH framework", lx, fs, tone=0, zorder=zorder)
    # interface strip: the two domains face each other along a shaded band with dotted edges
    strip = Rectangle((x + 1.0, y + h - 0.2), w - 2.0, gap + 0.4, fc=_mix(NEU_F, NEU_E, 0.16), ec="none", zorder=zorder + 0.1)
    ax.add_patch(strip)
    for yy in (y + h - 0.2, y + h + gap + 0.2):
        ax.plot([x + 1.0, x + w - 1.0], [yy, yy], color=NEU_E, lw=0.7, ls=(0, (1.2, 1.2)), zorder=zorder + 0.5)
    if interface_label:
        ax.text(x + w / 2, y + h + gap / 2, interface_label, fontsize=fs, ha="center", va="center", color=TEXT,
                zorder=zorder + 0.6)
    return {"vh": vh, "vl": vl, "interface_y": y + h + gap / 2, "label_x": lx}


# ---------------------------------------------------------------------------------------------
# mask overlay
# ---------------------------------------------------------------------------------------------
def draw_mask_overlay(ax, region, color=OPT_E, hatch="//////", lw=0.8, zorder=5.0):
    """Hatched overlay with a dashed edge for a masked region. region = (x0, y0, x1, y1) or an N x 2 array.
    The fill is transparent so the object below stays visible; amber marks a proposed mask."""
    if len(region) == 4 and np.ndim(region[0]) == 0:
        x0, y0, x1, y1 = region
        pts = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
    else:
        pts = np.asarray(region, float)
    hp = Polygon(pts, closed=True, fc="none", ec=color, hatch=hatch, lw=0, zorder=zorder)
    ax.add_patch(hp)
    ax.add_patch(Polygon(pts, closed=True, fc="none", ec=color, lw=lw, ls=DASH, zorder=zorder + 0.1))
    return pts


# ---------------------------------------------------------------------------------------------
# contact inset (figS_uot f)
# ---------------------------------------------------------------------------------------------
def draw_contact_inset(ax, x, y, w, h, fs=FS, d_label=r"atom distance $<d_c$", ab_label=("antibody", "residues"),
                       ag_label=("antigen", "residues"), zorder=2.0):
    """Two residue surfaces facing each other in the box (x, y, w, h): antibody residues (blue) on the left,
    antigen residues (purple) on the right, each residue a disc with a few atom dots. The atom distance is a
    dashed double arrow between two atoms (labelled, shorter than d_c); a thinner dotted arrow marks a second
    pair. Residue membership is a different thing: a residue is shaded when any of its atoms lies within d_c of
    an atom of the other side (the contact set), open residues are not in the set. Schematic and not to scale."""
    n = 3
    dia = min(h / 3.0, 3.4)
    r = dia / 2
    ymid = y + h / 2
    cab, cag = x + 0.24 * w, x + 0.7467 * w                        # column centres
    res_y = [ymid + (i - 1) * dia * 0.96 for i in range(n)]       # bottom, middle, top
    offs = {"ab": [[(-0.2, 0.3), (0.5, -0.1), (0.1, -0.55)], [(0.35, 0.25), (0.55, -0.1), (-0.3, -0.35)],
                   [(0.25, 0.5), (0.5, 0.0), (-0.3, 0.0)]],
            "ag": [[(-0.45, 0.25), (0.2, -0.4), (0.0, 0.5)], [(-0.55, -0.1), (0.3, 0.3), (0.1, -0.5)],
                   [(-0.5, 0.0), (-0.35, 0.45), (0.3, 0.0)]]}
    members = {"ab": (1, 2), "ag": (1, 2)}                         # the contact set (illustrative)
    pos = {}
    for side, xc, role in (("ab", cab, (IN_F, IN_E)), ("ag", cag, (LRN_F, LRN_E))):
        for i, yc in enumerate(res_y):
            inside = i in members[side]
            ax.add_patch(Circle((xc, yc), r, fc=_mix(role[0], role[1], 0.38) if inside else "white", ec=role[1],
                                lw=1.1 if inside else 0.7, zorder=zorder))
            for k, (dx, dy) in enumerate(offs[side][i]):
                p_ = (xc + dx * r * 0.72, yc + dy * r * 0.72)
                pos[(side, i, k)] = p_
                ax.add_patch(Circle(p_, 0.3, fc=role[1], ec="none", zorder=zorder + 0.3))
    pa, pb = pos[("ab", 1, 1)], pos[("ag", 1, 0)]
    arrow(ax, (pa[0] + 0.5, pa[1]), (pb[0] - 0.5, pb[1]), style="<|-|>", head=3.2, lw=0.9, color=TEXT, dashed=True,
          zorder=zorder + 0.5)
    qa, qb = pos[("ab", 2, 1)], pos[("ag", 2, 0)]
    arrow(ax, (qa[0] + 0.5, qa[1]), (qb[0] - 0.5, qb[1]), style="<|-|>", head=3.2, lw=0.6, color=LINE, dashed=True,
          zorder=zorder + 0.5)
    ax.text((pa[0] + pb[0]) / 2, pa[1] - 2.4, d_label, fontsize=fs, ha="center", va="center", color=TEXT,
            zorder=zorder + 0.6)
    for lab, xx, ha in ((ab_label, cab - r - 1.0, "right"), (ag_label, cag + r + 1.0, "left")):
        for j, ln in enumerate(lab):
            ax.text(xx, ymid + (0.5 - j) * 3.25, ln, fontsize=fs, ha=ha, va="center", color=TEXT, zorder=zorder + 0.6)
    return {"atom_a": pa, "atom_b": pb, "res_y": res_y, "ab_x": cab, "ag_x": cag, "dia": dia}


# ---------------------------------------------------------------------------------------------
# pose thumbnails (illustrative)
# ---------------------------------------------------------------------------------------------
POSES = [(0.74, 0.50, 0.0), (0.72, 0.57, 12.0), (0.73, 0.43, -12.0), (0.70, 0.80, 38.0), (0.70, 0.22, -38.0),
         (0.60, 0.88, 68.0), (0.62, 0.14, -62.0)]


def _glyph(ax, cx, cy, s, angle, z, ghost=False):
    """Small domain glyph: body (grey) with three loop stubs on its left face, rotated by `angle` degrees."""
    tr = Affine2D().rotate_deg_around(cx, cy, angle) + ax.transData
    bw, bh = 1.0 * s, 0.78 * s
    x0, y0 = cx - bw / 2, cy - bh / 2
    for k in range(3):
        yc = y0 + bh * (0.2 + 0.3 * k)
        p = PathPatch(_tongue(x0, yc, 0.42 * s, 0.17 * s), fc=IN_F, ec=IN_E, lw=0.6, zorder=z, transform=tr)
        ax.add_patch(p)
    b = FancyBboxPatch((x0 + 0.1 * s, y0 + 0.1 * s), bw - 0.2 * s, bh - 0.2 * s, boxstyle=f"round,pad={0.1 * s},rounding_size={0.14 * s}",
                       fc=NEU_F, ec=NEU_E, lw=0.6, zorder=z + 0.2, transform=tr)
    ax.add_patch(b)
    for k, yy in enumerate((0.3, 0.5, 0.7)):                    # three strand ticks hint at the sheets
        q = Rectangle((x0 + 0.22 * s, y0 + bh * yy - 0.03 * s), bw - 0.44 * s, 0.06 * s, fc=NEU_E, ec="none", zorder=z + 0.3, transform=tr)
        ax.add_patch(q)


def draw_pose_thumb(ax, x, y, w, h, pose=0, frame=None, zorder=2.0):
    """Illustrative thumbnail of one arrangement: a small lobed antigen with its epitope patch (left) and a
    small domain glyph placed and rotated by POSES[pose] (None = an unpaired antigen and domain side by side,
    for 'candidate and antigen'). frame = None | 'thin' | 'bold': a rounded frame around the thumbnail.
    Not a predicted complex: positions are drawn by hand."""
    if frame:
        fb = FancyBboxPatch((x + 0.4, y + 0.4), w - 0.8, h - 0.8, boxstyle="round,pad=0.4,rounding_size=0.8",
                            fc="white", ec=OPT_E if frame == "bold" else NEU_E, lw=1.2 if frame == "bold" else 0.6,
                            zorder=zorder - 0.1)
        ax.add_patch(fb)
    ant = draw_antigen(ax, x + 0.10 * w, y + 0.12 * h, 0.40 * w, 0.76 * h, epitope=True, lw=0.6,
                       patch=(0.80, 0.50, 0.66, 0.70), zorder=zorder)
    gs = 0.36 * min(w, h * 1.3)
    if pose is None:
        _glyph(ax, x + 0.76 * w, y + 0.5 * h, gs, 0.0, zorder + 1.0)
        return
    gx, gy, ang = POSES[pose]
    _glyph(ax, x + gx * w, y + gy * h, gs, ang, zorder + 1.0)
