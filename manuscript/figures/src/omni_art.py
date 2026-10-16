"""Vector art for the antibody figures, drawn in design D from public structure coordinates.

Stable API used by the figure scripts. Each function draws into a Diagram (omni_diagram) at (x, y) with
width w in millimetres, anchored bottom-left, and returns a dict of anchor points in millimetres
(e.g. {"epitope": (x, y), "cdr_h1": (x, y), ...}) so that labels and arrows can attach to the art.

    antigen_epitope(d, x, y, w)    antigen silhouette with the epitope patch highlighted
    vhh_domain(d, x, y, w)         single-domain antibody (VHH) fold with CDR1 to CDR3 loops in colour
    fv_domains(d, x, y, w)         paired VH and VL domains with the six CDR loops
    interface_contact(d, x, y, w)  antibody and antigen surfaces facing each other with one contact marked
    pose(d, x, y, w, k)            antigen with a VHH docked in pose k (0 to 4), for ranking panels

Boxes. The art fits the box (x, y, w, ASPECT[name] * w), centred in it; the box heights are those of the
earlier placeholders, so a layout made for the placeholders keeps working. The art has no text. Draw it on a
white or very pale ground: the framework is the grey family fill.

Orientation (the same convention as the BioRender art it replaces). The antigen is on the left and its epitope
faces right; domains face left, so the CDR loops of the VHH and of the Fv point to -x. In the Fv the VH is
above the VL. Anchors are millimetre points on the drawn outline: cdr_* is the left-most point of the loop
(where a leader line from a label on the left ends), epitope is the centre of the yellow patch, centre the
centre of the antigen silhouette, contact the middle of the dotted line.

Data and method (details in manuscript/figures/alt/notes/art.md; sources in assets/pdb/SOURCES.md):
  1MEL  camel VHH cAb-Lys3 (chain A) with hen egg-white lysozyme (chain L): the VHH, the antigen, the epitope
  1VFB  mouse D1.3 Fv (chains B = VH, A = VL): the Fv
Only the CA atoms are used. Secondary structure is the entry's own (struct_sheet_range, struct_conf).
The 3D CA trace is rotated by a fixed matrix (_R_*), smoothed with a cubic spline and projected on the screen
plane; strands are arrows, helices short ribbons, framework loops 0.6 pt lines, CDR loops tubes in the family
colours. Elements are drawn back to front and tinted in three flat depth steps. The silhouettes are offset
outlines of the projected CA atoms. The epitope is a CA-based approximation (see EPITOPE_CA_CUTOFF).
fv_domains moves VH and VL apart by FV_SPLIT so that both can be read; pose() draws the VHH as a silhouette with
CDR tubes when the drawing is small. This is schematic art, not a structural result; do not read distances, areas or
poses from it.
Requires numpy, scipy and shapely.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from matplotlib.colors import to_hex, to_rgb
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
from scipy.interpolate import CubicSpline
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import nearest_points, unary_union

from omni_diagram import Diagram

# ----------------------------------------------------------------------------------------------- constants
ASPECT = {"antigen_epitope": 0.8, "vhh_domain": 0.7, "fv_domains": 1.1, "interface_contact": 0.75, "pose": 0.7}
LW_OUT = 0.5            # pt, outline of strands, helices, tubes and silhouettes (design D: 0.4 to 0.6 pt)
LW_LOOP = 0.6           # pt, framework loops
Z0 = 2.2                # zorder of the back-most element (modules are at 2, text at 4)
FV_SPLIT = 8.0         # angstrom, VH and VL are moved apart by this much along the screen y axis (legibility, schematic)
SMALL_SCALE = 0.25      # mm per angstrom: below this, pose() draws the VHH as a silhouette with CDR tubes; vhh_domain and fv_domains drop the framework loop lines
EPITOPE_CA_CUTOFF = 7.5  # angstrom: antigen residue is in the epitope when its CA is this close to an antibody CA
PDB_DIR = Path(__file__).resolve().parents[1] / "assets" / "pdb"

# Secondary structure of the entries (label_seq_id, inclusive), from struct_sheet_range and struct_conf
# (RCSB ModelServer, read 2026-10-12). Strands of fewer than three residues are drawn as loop.
_SS = {
    ("1MEL", "A"): dict(E=[(3, 7), (10, 13), (18, 25), (33, 39), (46, 52), (58, 60), (68, 74), (78, 83), (92, 99), (127, 132)],
                        H=[(88, 90), (110, 114)]),
    ("1VFB", "B"): dict(E=[(3, 7), (11, 12), (18, 25), (33, 39), (46, 51), (57, 59), (67, 72), (77, 82), (91, 98), (103, 106), (110, 114)],
                        H=[(63, 65), (86, 90)]),
    ("1VFB", "A"): dict(E=[(4, 7), (10, 13), (19, 25), (33, 38), (45, 49), (53, 54), (62, 67), (70, 75), (84, 90), (102, 106)],
                        H=[(79, 83)]),
}
# CDR loops (label_seq_id of the deposited sequence, inclusive). Chothia-style H1 (Kabat 26-32) and H2 (Kabat 52-56 plus
# 52a), Kabat H3 (95-102 plus insertions) and the light-chain loops L1 24-34, L2 50-56, L3 89-97 (Kabat numbers).
# 1VFB VL: label_seq_id = Kabat number. 1VFB VH: equal up to 82, then three less than the label (insertions 82a to 82c),
# so Kabat 95-102 is label 98-105. 1MEL VHH: insertion 52a and 82a to 82c, so Kabat 52-56 (+52a) is label 52-57 and the
# long H3 runs from Kabat 95 (label 99) to the residue before Trp103 (label 122).
_CDR = {
    ("1MEL", "A"): {"h1": (26, 32), "h2": (52, 57), "h3": (99, 122)},
    ("1VFB", "B"): {"h1": (26, 32), "h2": (52, 56), "h3": (98, 105)},
    ("1VFB", "A"): {"l1": (24, 34), "l2": (50, 56), "l3": (89, 97)},
}
_FAMILY = {"1": "blue", "2": "green", "3": "pink"}      # CDR1 blue, CDR2 green, CDR3 pink (VL: lighter tints)
# Family names of the non-CDR parts. Design D (default) uses grey frameworks and a yellow epitope; design E (lab
# reference, Baker and Chai) uses a mint antigen, a rose heavy chain or VHH, a periwinkle light chain and an apricot epitope.
PAL = dict(framework="grey", framework_light="grey", antigen="grey", epitope="yellow", ab_sil="blue")


def use_palette(name: str) -> None:
    """Switch the art between design D ("D") and design E ("E"); call before drawing. Use Diagram(cv, tokens_E)."""
    if name == "E":
        PAL.update(framework="rose", framework_light="peri", antigen="mint", epitope="apricot", ab_sil="rose")
        _FAMILY.update({"1": "indigo", "2": "violet", "3": "peri"})
    else:
        PAL.update(framework="grey", framework_light="grey", antigen="grey", epitope="yellow", ab_sil="blue")
        _FAMILY.update({"1": "blue", "2": "green", "3": "pink"})
_DEPTH_FILL = (0.50, 0.24, 0.0)      # mix with white by depth step (back, middle, front): framework
_DEPTH_EDGE = (0.38, 0.16, 0.0)
_DEPTH_CDR = (0.18, 0.07, 0.0)
_VL_LIGHT = 0.38                      # VL framework and VL CDR fills are mixed this far toward white

# View matrices. Each row is a unit vector in the coordinate frame of the PDB entry: screen x (right), screen y (up)
# and screen z (towards the viewer); they are applied to CA coordinates minus a centre (the centroid of the chain or
# of the lysozyme). Found by a search over one roll angle t and then fixed (notes/art.md). With an axis u (unit
# vector), e1 = u x z_entry, e2 = u x e1 and y = cos(t) e1 + sin(t) e2, x = -u, z = x cross y:
#   _R_VHH      1MEL chain A alone. u = barrel axis (first principal axis of the framework CA atoms, pointing to
#               the CDR end), so the CDR loops point left. t = 135 degrees: tips of CDR1, CDR2 and CDR3 from top to bottom.
#   _R_FV       1VFB. u = unit vector from the framework centroid to the centroid of the six CDRs, CDR loops point
#               left. t = 100 degrees: VH above VL, the six loops spread over the left edge.
#   _R_COMPLEX  1MEL complex. x = unit vector from the lysozyme centroid to the VHH centroid (antigen left, VHH right),
#               y = x rolled by 30 degrees about itself (e1 = x cross z_entry as above), z = x cross y.
_R_VHH = [[0.7943, -0.5826, -0.172], [-0.5163, -0.4982, -0.6966], [0.3201, 0.6421, -0.6966]]
_R_FV = [[-0.3323, 0.5133, -0.7913], [0.5692, -0.5598, -0.6021], [-0.752, -0.6505, -0.1062]]
_R_COMPLEX = [[0.204, -0.8314, -0.5168], [-0.9027, 0.0446, -0.428], [0.379, 0.5538, -0.7414]]


# ----------------------------------------------------------------------------------------------- data
@lru_cache(maxsize=None)
def _chain(pdb: str, asym: str):
    """(label_seq_id array, CA coordinates (n, 3)) of one chain from assets/pdb/<pdb>_CA.cif."""
    res, xyz = [], []
    for ln in (PDB_DIR / f"{pdb}_CA.cif").read_text(encoding="utf-8").splitlines():
        t = ln.split()
        if len(t) == 13 and t[0] == "ATOM" and t[6] == asym:
            res.append(int(t[5]))
            xyz.append([float(t[7]), float(t[8]), float(t[9])])
    return np.array(res), np.array(xyz)


def _orthonormal(R):
    u, _, vt = np.linalg.svd(np.asarray(R, float))
    r = u @ vt
    return r if np.linalg.det(r) > 0 else -r


def _mix(hexc: str, t: float, other: str = "#FFFFFF") -> str:
    a, b = np.array(to_rgb(hexc)), np.array(to_rgb(other))
    return to_hex(a * (1 - t) + b * t)


@lru_cache(maxsize=None)
def _epitope_residues(cutoff: float = EPITOPE_CA_CUTOFF):
    """Index (into the lysozyme CA array) of the residues whose CA is within `cutoff` of any VHH CA, 1MEL."""
    _, ab = _chain("1MEL", "A")
    _, ag = _chain("1MEL", "C")
    dist = np.linalg.norm(ag[:, None, :] - ab[None, :, :], axis=2)
    return np.where(dist.min(axis=1) <= cutoff)[0]


# ----------------------------------------------------------------------------------------------- geometry
def _spline(P, per=6):
    P = np.asarray(P, float)
    n = len(P)
    if n == 1:
        return P
    if n == 2:
        t = np.linspace(0, 1, per + 1)[:, None]
        return P[0] * (1 - t) + P[1] * t
    cs = CubicSpline(np.arange(n), P, bc_type="natural", axis=0)
    return cs(np.linspace(0, n - 1, (n - 1) * per + 1))


def _guide(P, w=1.0):
    """Smoothed guide points of a strand or helix: neighbour average with weight w on the residue itself."""
    G = P.copy()
    if len(P) > 2:
        G[1:-1] = (P[:-2] + w * P[1:-1] + P[2:]) / (w + 2)
    return G


def _runs(mask):
    """Index ranges (a, b) of maximal runs of True in a boolean array."""
    idx = np.where(mask)[0]
    if len(idx) == 0:
        return []
    cut = np.where(np.diff(idx) > 1)[0]
    starts = np.r_[idx[0], idx[cut + 1]]
    ends = np.r_[idx[cut], idx[-1]]
    return list(zip(starts, ends))


def _resample(c, step):
    seg = np.linalg.norm(np.diff(c, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    L = s[-1]
    ss = np.linspace(0, L, max(6, int(L / step) + 1))
    return np.c_[np.interp(ss, s, c[:, 0]), np.interp(ss, s, c[:, 1])], L


def _normals(c):
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    return np.c_[-t[:, 1], t[:, 0]]


def _arrow_polygon(c2, W, Wh, Lh):
    """Flat arrow along the 2D centre line c2 (N to C): body of width W, head of width Wh and length Lh (shapely)."""
    c, L = _resample(c2, 0.5)
    if L < 1.0:
        return None
    n = _normals(c)
    s = np.linspace(0, L, len(c))
    hl = min(Lh, 0.45 * L)
    ib = np.where(s <= L - hl)[0][-1]
    body = LineString(c[:ib + 1]).buffer(W / 2, 8, cap_style="flat", join_style="round") if ib > 0 else None
    head = Polygon([c[ib] + n[ib] * Wh / 2, c[-1], c[ib] - n[ib] * Wh / 2])
    g = unary_union([body, head]) if body is not None else head
    return max(g.geoms, key=lambda q: q.area) if isinstance(g, MultiPolygon) else g


def _ribbon_polygon(c2, W):
    c, L = _resample(c2, 0.5)
    if L < 0.8:
        return None
    return LineString(c).buffer(W / 2, 8, cap_style="flat", join_style="round")


def _silhouette(xy, r=4.8, close=3.4, opening=2.2):
    """Smooth offset outline of 2D points: union of discs, closed and opened (round corners), holes removed."""
    g = unary_union([Point(p).buffer(r, 12) for p in xy])
    g = g.buffer(close, 12).buffer(-close, 12).buffer(-opening, 12).buffer(opening, 12)
    if isinstance(g, MultiPolygon):
        g = max(g.geoms, key=lambda q: q.area)
    return Polygon(g.exterior).simplify(0.08)


def _to_path(geom, f):
    """Matplotlib compound path of a shapely (Multi)Polygon after the point map f (angstrom -> mm)."""
    verts, codes = [], []
    for g in (geom.geoms if isinstance(geom, MultiPolygon) else [geom]):
        g = orient(g, 1.0)
        for ring in [g.exterior, *g.interiors]:
            pts = f(np.asarray(ring.coords))
            verts.extend(pts.tolist())
            codes.extend([MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 2) + [MPath.CLOSEPOLY])
    return MPath(verts, codes)


# ----------------------------------------------------------------------------------------------- scene
class _Scene:
    """Elements in angstrom (screen plane) with a depth; draws them back to front into a Diagram."""

    def __init__(self, d: Diagram):
        self.d = d
        self.items = []

    def add(self, kind, geom, z, fam="grey", light=False, name="", fixed=False):
        self.items.append(dict(kind=kind, geom=geom, z=z, fam=fam, light=light, name=name, fixed=fixed))

    def draw(self, f, base):
        d = self.d
        zs = np.array([i["z"] for i in self.items if not i["fixed"]])
        lo, hi = (np.quantile(zs, [1 / 3, 2 / 3]) if len(zs) else (0, 0))
        order = sorted(self.items, key=lambda i: i["z"])
        for k, it in enumerate(order):
            fam = d.fam(it["fam"])
            step = 2 if it["fixed"] else (0 if it["z"] < lo else (1 if it["z"] < hi else 2))
            cdr = it["kind"] == "cdr"
            fill, edge = fam["fill"], fam["edge"]
            if it["light"]:
                fill = _mix(fill, _VL_LIGHT)
            t = (_DEPTH_CDR if cdr else _DEPTH_FILL)[step] * (0.5 if it["light"] else 1.0)
            fill = _mix(fill, t)
            edge = _mix(edge, 0.0 if cdr else _DEPTH_EDGE[step])
            gid = f"{base}-{it['kind']}-{k:03d}" + (f"-{it['name']}" if it["name"] else "")
            zo = Z0 + 1e-3 * k
            if it["kind"] == "loop":
                xy = f(it["geom"])
                (ln,) = d.cv.plot(xy[:, 0], xy[:, 1], color=_mix(fam["edge"], _DEPTH_EDGE[step] + 0.1), lw=LW_LOOP,
                                  solid_capstyle="round", solid_joinstyle="round", zorder=zo)
                ln.set_gid(gid)
            else:
                geom = it["geom"] if not isinstance(it["geom"], np.ndarray) else Polygon(it["geom"])
                p = PathPatch(_to_path(geom, f), fc=fill, ec=edge, lw=LW_OUT, joinstyle="round", zorder=zo)
                p.set_gid(gid)
                d.cv.add_patch(p)


def _dims(s):
    """Element sizes in angstrom for a drawing scale s (mm per angstrom): never thinner than a readable minimum."""
    k = max(1.0, 0.40 / (2.6 * s))
    return dict(strand=2.6 * k, head=4.4 * k, head_l=3.2 * k, helix=3.4 * k, tube=max(0.55, 0.16 / s), loops=s >= SMALL_SCALE)


def _antibody_items(sc: _Scene, pdb, asym, Q, dims, light=False, fam_of=None, framework=True):
    """Strands, helices, framework loops and CDR tubes of one chain (CDR tubes only when framework is False).
    Q: (n, 3) rotated CA (x, y, depth). Returns the anchors of the CDR loops."""
    res, _ = _chain(pdb, asym)
    n = len(res)
    cdr_of = np.full(n, "", dtype=object)
    for name, (a, b) in _CDR[(pdb, asym)].items():
        cdr_of[(res >= a) & (res <= b)] = name
    kind = np.full(n, "L")
    for key in ("E", "H"):
        for a, b in _SS[(pdb, asym)][key]:
            kind[(res >= a) & (res <= b)] = key
    kind[cdr_of != ""] = "L"
    anchors = {}
    for key in ("E", "H") if framework else ():
        for a, b in _runs(kind == key):
            if b - a + 1 < 3:
                kind[a:b + 1] = "L"
                continue
            P = Q[a:b + 1]
            c = _spline(_guide(P) if key == "E" else _guide(P, 0.5), 6)
            poly = (_arrow_polygon(c[:, :2], dims["strand"], dims["head"], dims["head_l"]) if key == "E"
                    else _ribbon_polygon(c[:, :2], dims["helix"]))
            if poly is not None:
                sc.add("strand" if key == "E" else "helix", poly, P[:, 2].mean(), PAL["framework_light" if light else "framework"], False if PAL["framework_light"] != "grey" else light)
    for a, b in _runs((kind == "L") & (cdr_of == "")) if (dims["loops"] and framework) else []:
        if (a == 0 or b == n - 1) and b - a + 1 <= 2:        # a one- or two-residue chain end is not drawn as a loop
            continue
        a2, b2 = max(a - 1, 0), min(b + 1, n - 1)
        c = _spline(Q[a2:b2 + 1], 6)
        sc.add("loop", c[:, :2], Q[a2:b2 + 1, 2].mean(), PAL["framework_light" if light else "framework"], False if PAL["framework_light"] != "grey" else light)
    for name in _CDR[(pdb, asym)]:
        idx = np.where(cdr_of == name)[0]
        a2, b2 = max(idx[0] - 1, 0), min(idx[-1] + 1, n - 1)
        c = _spline(Q[a2:b2 + 1], 8)
        tube = LineString(c[:, :2]).buffer(dims["tube"], 10)
        sc.add("cdr", tube, Q[a2:b2 + 1, 2].mean(), (fam_of or _FAMILY)[name[1]], light, name)
        j = int(np.argmin(c[:, 0]))
        anchors["cdr_" + name] = (float(c[j, 0] - dims["tube"]), float(c[j, 1]))
    return anchors


def _fit(extent, x, y, w, name):
    """Scale (mm per angstrom) and the map from angstrom to mm that centres `extent` in the box of `name`."""
    x0, y0, x1, y1 = extent
    h = ASPECT[name] * w
    s = min(w / (x1 - x0), h / (y1 - y0))
    ox = x + (w - s * (x1 - x0)) / 2 - s * x0
    oy = y + (h - s * (y1 - y0)) / 2 - s * y0
    return s, (lambda p: np.asarray(p, float)[..., :2] * s + np.array([ox, oy]))


def _extent(*arrays, pad=2.5):
    xy = np.vstack([np.asarray(a)[:, :2] for a in arrays])
    return xy[:, 0].min() - pad, xy[:, 1].min() - pad, xy[:, 0].max() + pad, xy[:, 1].max() + pad


def _pt(f, p):
    q = f(np.array(p, float))
    return (float(q[0]), float(q[1]))


# ----------------------------------------------------------------------------------------------- 1MEL frame
def _complex_frame(R=None):
    """Rotated CA arrays of the 1MEL complex (VHH, lysozyme) in the complex view, origin at the lysozyme centroid."""
    _, ab = _chain("1MEL", "A")
    _, ag = _chain("1MEL", "C")
    o = ag.mean(axis=0)
    R = _orthonormal(_R_COMPLEX if R is None else R)
    return (ab - o) @ R.T, (ag - o) @ R.T


def _antigen_items(sc: _Scene, QA, base_z=0.0):
    """Antigen silhouette and epitope patch; returns (silhouette, epitope polygon or None)."""
    sil = _silhouette(QA[:, :2])
    sc.add("sil", sil, base_z, PAL["antigen"], fixed=True)
    ep = QA[_epitope_residues(), :2]
    patch = unary_union([Point(p).buffer(3.6, 12) for p in ep]).buffer(2.0, 12).buffer(-2.0, 12)
    patch = patch.intersection(sil.buffer(-1.4, 12)).buffer(-1.0, 12).buffer(1.0, 12)
    if patch.is_empty:
        return sil, None
    if isinstance(patch, MultiPolygon):
        patch = MultiPolygon([g for g in patch.geoms if g.area > 0.1 * max(q.area for q in patch.geoms)])
    sc.add("epitope", patch, base_z + 1e-6, PAL["epitope"], fixed=True)
    return sil, patch


def _rep(poly):
    g = max(poly.geoms, key=lambda q: q.area) if isinstance(poly, MultiPolygon) else poly
    p = g.representative_point()
    return (p.x, p.y)


# ----------------------------------------------------------------------------------------------- public API
def antigen_epitope(d: Diagram, x, y, w):
    QA = _complex_frame()[1]
    sc = _Scene(d)
    sil, patch = _antigen_items(sc, QA)
    s, f = _fit(sil.bounds, x, y, w, "antigen_epitope")
    sc.draw(f, d._id("antigen"))
    c = sil.centroid
    return {"epitope": _pt(f, _rep(patch)) if patch is not None else _pt(f, (c.x, c.y)), "centre": _pt(f, (c.x, c.y))}


def _vhh_frame(R=None):
    _, ab = _chain("1MEL", "A")
    return (ab - ab.mean(axis=0)) @ _orthonormal(_R_VHH if R is None else R).T


def vhh_domain(d: Diagram, x, y, w):
    Qa = _vhh_frame()
    s, f = _fit(_extent(Qa), x, y, w, "vhh_domain")
    sc = _Scene(d)
    anc = _antibody_items(sc, "1MEL", "A", Qa, _dims(s))
    sc.draw(f, d._id("vhh"))
    return {k: _pt(f, v) for k, v in anc.items()}


def fv_domains(d: Diagram, x, y, w):
    Qh, Ql = _fv_frame()
    s, f = _fit(_extent(Qh, Ql), x, y, w, "fv_domains")
    sc = _Scene(d)
    anc = _antibody_items(sc, "1VFB", "B", Qh, _dims(s))
    anc.update(_antibody_items(sc, "1VFB", "A", Ql, _dims(s), light=True))
    sc.draw(f, d._id("fv"))
    return {k: _pt(f, v) for k, v in anc.items()}


def _fv_frame(R=None):
    _, vh = _chain("1VFB", "B")
    _, vl = _chain("1VFB", "A")
    o = np.vstack([vh, vl]).mean(axis=0)
    R = _orthonormal(_R_FV if R is None else R)
    split = np.array([0.0, FV_SPLIT / 2, 0.0])          # VH up and VL down on the screen, so the two domains do not hide each other
    return (vh - o) @ R.T + split, (vl - o) @ R.T - split


# Poses of the VHH on the antigen for pose(k): (swing about the view axis through the antigen centre, spin about the
# view axis through the VHH centre, roll about the VHH barrel axis), all in degrees. k = 0 is the reference pose of the
# crystal complex. The other four are chosen by hand: rigid transforms of the reference, then moved radially (away from
# the antigen centre) until the nearest CA-CA distance to the antigen is POSE_GAP.
_POSES = [(0, 0, 0), (10, 25, 40), (-12, -30, -50), (24, 55, 120), (-26, -62, 180)]
POSE_GAP = 6.5   # angstrom, nearest CA-CA distance between the VHH and the antigen in the four moved poses


def _rot(axis, deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = np.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def _pose_coords(Qab, Qag, k):
    """VHH CA coordinates in pose k of the complex frame (rigid motion of the reference VHH)."""
    if k == 0:
        return Qab
    swing, spin, roll = _POSES[k]
    c = Qab.mean(axis=0)
    axis = np.linalg.svd(Qab - c, full_matrices=False)[2][0]          # long axis of the VHH
    P = (Qab - c) @ _rot(axis, roll).T
    P = P @ _rot([0, 0, 1], spin).T + c
    P = P @ _rot([0, 0, 1], swing).T
    r = P.mean(axis=0)[:2]
    r = np.r_[r / np.linalg.norm(r), 0.0]
    for s in np.arange(40.0, -40.0, -0.5):                              # from far to near: first touch
        Ps = P + s * r
        if np.linalg.norm(Ps[:, None, :] - Qag[None, :, :], axis=2).min() <= POSE_GAP:
            return Ps
    return P


def interface_contact(d: Diagram, x, y, w):
    Qa, Qg = _complex_frame()
    sc = _Scene(d)
    sil_g, patch = _antigen_items(sc, Qg)
    sil_a = _silhouette(Qa[:, :2])
    gap, shift = 12.0, 0.0                                               # pull the VHH out along x until the gap is 12 A
    for shift in np.arange(0.0, 40.0, 0.25):
        sa = Polygon(np.asarray(sil_a.exterior.coords) + [shift, 0.0])
        if sa.distance(patch if patch is not None else sil_g) >= gap:
            break
    sil_a = Polygon(np.asarray(sil_a.exterior.coords) + [shift, 0.0])
    sc.add("sil", sil_a, 0.0, PAL["ab_sil"], fixed=True)
    p0, p1 = nearest_points(patch if patch is not None else sil_g, sil_a)
    s, f = _fit(_extent(np.array(sil_g.bounds).reshape(2, 2), np.array(sil_a.bounds).reshape(2, 2)), x, y, w, "interface_contact")
    sc.draw(f, d._id("interface"))
    a, b = f(np.array([p0.x, p0.y])), f(np.array([p1.x, p1.y]))
    (ln,) = d.cv.plot([a[0], b[0]], [a[1], b[1]], color=d.col["line"], lw=LW_LOOP, ls=(0, (0.2, 2.6)),
                      dash_capstyle="round", zorder=Z0 + 0.5)
    ln.set_gid(d._id("contact"))
    mid = (float((a[0] + b[0]) / 2), float((a[1] + b[1]) / 2))
    return {"contact": mid, "contact_antigen": (float(a[0]), float(a[1])), "contact_antibody": (float(b[0]), float(b[1]))}


def pose(d: Diagram, x, y, w, k: int = 0):
    if not 0 <= k < len(_POSES):
        raise ValueError(f"pose k must be 0 to {len(_POSES) - 1}, got {k}")
    Qa, Qg = _complex_frame()
    poses = [_pose_coords(Qa, Qg, j) for j in range(len(_POSES))]
    sil_g = _silhouette(Qg[:, :2])
    s, f = _fit(_extent(np.array(sil_g.bounds).reshape(2, 2), *poses, pad=6.0), x, y, w, "pose")   # same scale and place for every k
    sc = _Scene(d)
    _, patch = _antigen_items(sc, Qg, base_z=-1e3)
    if s >= SMALL_SCALE:                                     # large enough for the ribbon drawing
        _antibody_items(sc, "1MEL", "A", poses[k], _dims(s))
    else:                                                    # small thumbnail: pale VHH silhouette with the CDR tubes
        sc.add("sil", _silhouette(poses[k][:, :2], 4.4, 3.0, 1.5), -1e3 + 0.5, PAL["ab_sil"], light=True, fixed=True)
        _antibody_items(sc, "1MEL", "A", poses[k], _dims(s), framework=False)
    sc.draw(f, d._id(f"pose{k}"))
    c = sil_g.centroid
    return {"centre": _pt(f, (c.x, c.y)), "vhh": _pt(f, poses[k][:, :2].mean(axis=0)),
            "epitope": _pt(f, _rep(patch)) if patch is not None else _pt(f, (c.x, c.y))}
