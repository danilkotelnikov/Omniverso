# ChimeraX script for figS_sel_i (palette G): hen egg-white lysozyme of PDB 1MEL (chain L), painted by residue sets, antigen alone.
# Run from the repo root (OMNI_TAG=G in the environment, so the palette is G and the files land in struct/out_G/):
#   OMNI_TAG=G py -3 -B manuscript/figures/web/struct/run_cx.py manuscript/figures/web/struct/render_fig_sel_i.py seli
#   OMNI_TAG=G py -3 -B manuscript/figures/web/struct/trim.py seli
# Group seli, layers: pat (panel c: two epitope patches, one view for both) and inset (panel d: the three residue classes, patch 1 face on; named inset so that trim.py crops it on its own).
# Output: out_G/seli__pat.png, out_G/seli__inset.png, out_G/seli.anchors.json (pixel anchors), out_G/seli.data.json (the sets and the counts).
# Data: PDB 1MEL, first copy (chains B and M deleted), chain A = VHH cAb-Lys3, chain L = hen egg-white lysozyme. Nothing here is Omniverso output.
# Sets (residue numbers are chain L author numbering; the rules are deterministic and asserted below; the numbers are provisional values of the figure):
#   contacted  = lysozyme residues with any atom within 4.5 angstrom of the VHH (the project's contact definition, 24 residues; tables/fig_modules_1_contacts.csv)
#   exposed    = residues with a residue SASA over 50 A^2 (Shrake-Rupley, 400 points, probe 1.4 A, element radii C 1.7, N 1.55, O 1.52, S 1.8; lysozyme alone)
#   requested  = the 10 exposed residues whose C-alpha lie nearest to the centroid of the 24 contacted C-alpha (a compact patch of 10 residues at the interface centre;
#                a chosen target, not an annotation of 1MEL)
#   patch 2    = the 10 exposed residues, not contacted and not requested, nearest to the exposed non-contacted non-requested residue whose direction from the lysozyme
#                centroid is closest to 90 degrees from the direction of the requested patch (second target patch chosen for the picture)
# Lysozyme alone as a thick ribbon, flat style (variants: SELI_VARIANTS=surf,rib,sph writes layers pat_<v> and inset_<v> for comparison; the default rib writes pat and inset).
# Colours: antigen mint ribbon; panel c: the two patches apricot ribbon with dark amber sticks; panel d: requested only apricot ribbon with dark amber sticks,
# contacted only rose ribbon with dark rose sticks, overlap apricot ribbon with dark rose sticks (amber with a rose edge).
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cx_common as CX  # noqa: E402
from cx_common import *  # noqa: E402,F401,F403
from chimerax.geometry import Place  # noqa: E402

FLAT_GAIN = 1.158          # ChimeraX flat lighting multiplies every colour by this factor; divide it out so the pixels equal the nominal palette values
EXPECT_CONTACTED = [35, 46, 47, 48, 50, 52, 57, 58, 59, 61, 62, 63, 73, 75, 98, 101, 103, 106, 107, 108, 109, 112, 113, 116]
EXPECT_REQUESTED = [44, 46, 62, 75, 97, 103, 106, 107, 109, 112]
EXPECT_PATCH2 = [13, 18, 19, 21, 22, 23, 96, 100, 102, 121]
FIELD_W = 66.0             # angstrom across the 2400 px canvas, the same for both layers
OVERLAP = mix("#9A5600", "#AC3F3F", 0.5)   # one mixed tone for requested and contacted
OVERLAP_MODE = "mix"
DARK_AMBER = "#9A5600"
DARK_ROSE = "#AC3F3F"


def comp(hex_):
    return "#" + "".join("%02X" % min(255, round(int(hex_[i:i + 2], 16) / FLAT_GAIN)) for i in (1, 3, 5))


def rspec(chain_id, nums):
    nums = sorted(nums)
    parts, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        parts.append(f"{nums[i]}-{nums[j]}" if j > i else f"{nums[i]}")
        i = j + 1
    return f"/{chain_id}:" + ",".join(parts)


def unit(v):
    return v / np.linalg.norm(v)


def shrake_rupley(xyz, rad, n=400):
    ga = np.pi * (3 - np.sqrt(5))
    k = np.arange(n)
    z = 1 - 2 * (k + 0.5) / n
    r = np.sqrt(1 - z * z)
    sph = np.stack([r * np.cos(ga * k), r * np.sin(ga * k), z], 1)
    out = np.zeros(len(xyz))
    for i in range(len(xyz)):
        pts = xyz[i] + rad[i] * sph
        d = np.linalg.norm(pts[:, None, :] - xyz[None, :, :], axis=2) - rad[None, :]
        d[:, i] = 1.0
        out[i] = 4 * np.pi * rad[i] ** 2 * (d > -1e-9).all(1).mean()
    return out


def derive_sets(ag, ab):
    res = [r for r in ag.existing_residues]
    nums = np.array([r.number for r in res])
    ca = np.array([r.find_atom("CA").coord for r in res])
    ab_xyz = ab.existing_residues.atoms.coords
    mind = np.array([np.linalg.norm(r.atoms.coords[:, None, :] - ab_xyz[None, :, :], axis=2).min() for r in res])
    cont = mind <= EPITOPE_A
    assert sorted(nums[cont].tolist()) == EXPECT_CONTACTED, sorted(nums[cont].tolist())
    cc = ca[cont].mean(0)
    # exposure first (Shrake-Rupley on the lysozyme alone)
    El = {"C": 1.7, "N": 1.55, "O": 1.52, "S": 1.8}
    atoms = ag.existing_residues.atoms
    owner = np.concatenate([[i] * len(r.atoms) for i, r in enumerate(res)])
    rad = np.array([El.get(a.element.name, 1.7) for a in atoms]) + 1.4
    sasa = shrake_rupley(atoms.coords, rad)
    rsasa = np.array([sasa[owner == i].sum() for i in range(len(res))])
    exposed = rsasa > 50.0
    order = np.argsort(np.linalg.norm(ca - cc, axis=1))
    req_idx = np.array([i for i in order if exposed[i]][:10])
    assert sorted(nums[req_idx].tolist()) == EXPECT_REQUESTED, sorted(nums[req_idx].tolist())
    c0 = ca.mean(0)
    u1 = unit(ca[req_idx].mean(0) - c0)
    dirs = (ca - c0) / np.linalg.norm(ca - c0, axis=1, keepdims=True)
    ang = np.degrees(np.arccos(np.clip(dirs @ u1, -1, 1)))
    req_set = set(nums[req_idx].tolist())
    free = [i for i in range(len(res)) if exposed[i] and not cont[i] and nums[i] not in req_set]
    cand = [i for i in free if 70 <= ang[i] <= 110]
    a2 = min(cand, key=lambda i: abs(ang[i] - 90.0))
    order2 = np.argsort(np.linalg.norm(ca - ca[a2], axis=1))
    p2_idx = [i for i in order2 if i in set(free)][:10]
    assert sorted(nums[p2_idx].tolist()) == EXPECT_PATCH2, sorted(nums[p2_idx].tolist())
    anchor = int(np.argmin(np.where(cont, np.linalg.norm(ca - cc, axis=1), 1e9)))
    return dict(nums=nums, ca=ca, c0=c0, cont=cont, req_idx=req_idx, p2_idx=p2_idx, anchor=int(nums[anchor]), a2=int(nums[a2]),
                angle_between=float(np.degrees(np.arccos(np.clip(u1 @ unit(ca[p2_idx].mean(0) - c0), -1, 1)))))


def frame_pat(S):
    """Camera frame for panel c: the bisector of the two patch directions faces the viewer, patch 1 to the right, patch 2 to the left."""
    c0 = S["c0"]
    u1 = unit(S["ca"][S["req_idx"]].mean(0) - c0)
    u2 = unit(S["ca"][S["p2_idx"]].mean(0) - c0)
    z = unit(u1 + u2)
    x = unit(u1 - (u1 @ z) * z)
    y = np.cross(z, x)
    return np.stack([x, y, z])


def frame_cls(S):
    """Camera frame for panel d: the direction to the centroid of requested and contacted residues faces the viewer; the long axis of the lysozyme is vertical."""
    c0, ca = S["c0"], S["ca"]
    idx = sorted(set(S["req_idx"].tolist()) | set(np.where(S["cont"])[0].tolist()))
    z = unit(ca[idx].mean(0) - c0)
    w, v = np.linalg.eigh(np.cov((ca - c0).T))
    long_ax = v[:, -1]
    y = unit(long_ax - (long_ax @ z) * z)
    x = np.cross(y, z)
    return np.stack([x, y, z])


def place_of(Rm, c0):
    t0 = -Rm @ c0
    return Place(matrix=[[*Rm[0], t0[0]], [*Rm[1], t0[1]], [*Rm[2], t0[2]]])


def group_seli(session):
    setup(session)
    m, ab, ag = load_1mel(session)
    S = derive_sets(ag, ab)
    nums, ca, cont = S["nums"], S["ca"], S["cont"]
    req = nums[S["req_idx"]].tolist()
    p2 = nums[S["p2_idx"]].tolist()
    contn = nums[cont].tolist()
    both = sorted(set(req) & set(contn))
    req_only = sorted(set(req) - set(contn))
    cont_only = sorted(set(contn) - set(req))
    counts = dict(requested=len(req), contacted=len(contn), overlap=len(both), requested_only=len(req_only), contacted_only=len(cont_only))
    assert counts == dict(requested=10, contacted=24, overlap=8, requested_only=2, contacted_only=16), counts
    cmd(session, "delete /A")
    cmd(session, "hide atoms")
    cmd(session, "surface /L")
    anchors = {}
    variants = os.environ.get("SELI_VARIANTS", "rib").split(",")

    def prep(variant):
        cmd(session, "hide atoms")
        if variant == "surf":
            cmd(session, f"hide cartoons; surface /L; transparency /L 0 target s; color /L {comp(MINT)} target s")
        else:
            cmd(session, "surface hide /L; cartoon /L")
            cmd(session, f"cartoon style protein width {3.4 if variant == 'rib' else 2.0} thick {1.3 if variant == 'rib' else 0.6} xsection oval; color /L {comp(MINT)} target c")

    def paint(variant, classes):
        for nlist, fill, edge in classes:
            if not nlist:
                continue
            sp = rspec("L", nlist)
            if variant == "surf":
                cmd(session, f"color {sp} {comp(fill)} target s")
            elif variant == "rib":
                cmd(session, f"color {sp} {comp(fill)} target c; show {sp} atoms; style {sp} stick; size {sp} stickRadius 0.42; color {sp} {comp(edge)} target a")
            else:
                cmd(session, f"color {sp} {comp(fill)} target c; show {sp} atoms; style {sp} sphere; color {sp} {comp(fill)} target a")

    def camera(Rm):
        m.position = place_of(Rm, S["c0"])
        cmd(session, "view")
        cam = session.main_view.camera
        cam.field_width = FIELD_W
        return cam

    camera(frame_pat(S))
    pos = m.position
    for tag, lst, pick in (("patch1", req, np.argmax), ("patch2", p2, np.argmin)):
        idx = [i for i, n in enumerate(nums) if n in lst]
        pts = scene_to_px(session, tp(pos, ca[idx]))
        xs = [p[0] for p in pts]
        j = int(pick(xs))
        anchors[tag + "_edge"] = pts[j]
        anchors[tag + "_c"] = [float(np.mean([p[0] for p in pts])), float(np.mean([p[1] for p in pts]))]
    for v in variants:
        camera(frame_pat(S))
        prep(v)
        paint(v, [(req, APRICOT, DARK_AMBER), (p2, APRICOT, DARK_AMBER)])
        save_layer(session, "seli", "pat" if len(variants) == 1 else "pat_" + v)
        camera(frame_cls(S))
        prep(v)
        paint(v, [(req_only, APRICOT, DARK_AMBER), (cont_only, ROSE, DARK_ROSE), (both, APRICOT, DARK_ROSE)])
        save_layer(session, "seli", "inset" if len(variants) == 1 else "inset_" + v)
    write_anchors("seli", anchors)
    data = dict(entry="1MEL", copy="first (chains B and M deleted)", chains="A = VHH cAb-Lys3, L = hen egg-white lysozyme", numbering="author numbering of chain L",
                contact_rule=f"any atom within {EPITOPE_A} angstrom of the VHH, protein only",
                requested_rule="10 exposed residues (residue SASA over 50 A^2) with C-alpha nearest the centroid of the contacted C-alpha",
                nearest_contacted_to_centroid=S["anchor"], patch2_anchor_residue=S["a2"], angle_between_patches_deg=round(S["angle_between"], 1),
                patch2_rule="10 exposed, non-contacted, non-requested residues nearest the one whose direction from the centroid is closest to 90 degrees from the requested patch",
                contacted=contn, requested=req, patch2=p2, overlap=both, requested_only=req_only, contacted_only=cont_only, counts=counts,
                colours=dict(mint=MINT, apricot=APRICOT, rose=ROSE, overlap=OVERLAP, overlap_mode=OVERLAP_MODE))
    with open(os.path.join(OUT, "seli.data.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


GROUPS = {"seli": group_seli}
run_main(session, GROUPS, sys.argv, "render_fig_sel_i")  # noqa: F821  (session is injected by ChimeraX)
