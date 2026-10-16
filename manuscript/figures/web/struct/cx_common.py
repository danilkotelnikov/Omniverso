# Shared helpers for the ChimeraX render scripts (design E colours, flat style). Imported by render_assets.py and by figure-specific scripts:
#   import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cx_common import *
# Run from the repo root:
#   ChimeraX.exe --nostatus --script manuscript/figures/web/struct/render_assets.py [group ...]
# A ChimeraX window opens briefly (the OpenGL renderer needs it; --offscreen does not work on this machine).
# Groups: c1 (1MEL complex: full, antigen, VHH layers), poses (native and two rigid-body decoys, plus ensemble),
#         series (noise to structure, 1MEL VHH Calpha trace), anat (1VFB Fv and 1MEL VHH alone, CDR loops up).
# Output: out/<group>__<layer>.png (transparent, 2400 px wide, one shared camera per group) and out/<group>.anchors.json
#         (pixel anchors in the full 2400 x 1800 canvas). trim.py crops all layers of a group to one box and writes index.json.
# Data: PDB 1MEL chain A (VHH cAb-Lys3) and chain L (hen egg-white lysozyme), first copy; PDB 1VFB chains A (VL), B (VH), C (lysozyme).
# CDRs are taken by sequence index (label_seq_id), as in omni_art.py. The epitope is every antigen residue with any atom
# within EPITOPE_A angstrom of the antibody. Decoys are rigid-body displacements of the VHH, declared as decoys in the figures.
import json
import os
import sys
import tempfile

import numpy as np
from chimerax.core.commands import run
from chimerax.geometry import Place

HERE = os.path.dirname(os.path.abspath(__file__))
# Palette: set OMNI_TAG=F1 or F2 to render with design F1 or F2 (colours read from figures/src/design_tokens_<tag>.json, output in out_<tag>/).
# Without it the renders are design E and go to out/.
TAG = os.environ.get("OMNI_TAG", "")
OUT = os.path.join(HERE, f"out_{TAG}" if TAG else "out")
os.makedirs(OUT, exist_ok=True)
TMP = tempfile.mkdtemp().replace("\\", "/")

_TOK = json.load(open(os.path.join(HERE, "..", "..", "src", f"design_tokens_{TAG or 'E'}.json"), encoding="utf-8"))
_FAM = _TOK["color"]["family"]
MINT, ROSE, ROSE_E = _FAM["mint"]["fill"], _FAM["rose"]["fill"], _FAM["rose"]["edge"]
PERI, PERI_E = _FAM["peri"]["fill"], _FAM["peri"]["edge"]
APRICOT, APRICOT_E, INK = _FAM["apricot"]["fill"], _FAM["apricot"]["edge"], ("#0A0A0A" if TAG else "#222222")
SIL_PX = _TOK.get("render", {}).get("silhouette_px", 2.4)


def mix(a, b, t=0.5):
    """Mix two #rrggbb colours: t = 0 gives a, t = 1 gives b."""
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02X" % round(x + (y - x) * t) for x, y in zip(pa, pb))


ROSE_MID = mix(ROSE, ROSE_E, 0.45)   # tint of the transparent cartoon in the denoising series
EPITOPE_A = 4.5
LIGHT = os.environ.get("OMNI_LIGHT", "flat")
SERIES_T = (0.0, 0.4375, 0.75, 1.0)  # t_x at u = 0, 0.25, 0.5, 1 on the candidate clock t_x = 2u - u^2
W, H = 2400, 1800
VHH_CDR = {"h1": (26, 32), "h2": (52, 57), "h3": (99, 122)}
FV_VH_CDR = {"h1": (26, 32), "h2": (52, 56), "h3": (98, 105)}
FV_VL_CDR = {"l1": (24, 34), "l2": (50, 56), "l3": (89, 97)}


def cmd(session, text):
    return run(session, text)


def setup(session):
    cmd(session, "close")
    cmd(session, "set bgColor white; windowsize 900 675; camera ortho")
    # design E for structures: flat colour, no shading, no reflections, dark silhouettes (set LIGHT=soft to compare)
    cmd(session, "lighting flat" if LIGHT == "flat" else "lighting soft multiShadow 12 msMapSize 512")
    cmd(session, "lighting depthCue false; material specularReflectivity 0")
    cmd(session, "graphics silhouettes true width %s color %s depthJump 0.015" % (SIL_PX, INK))


def chain_residues(chain, rng):
    a, b = rng
    return [r for r in chain.residues[a - 1:b] if r is not None]


def spec(chain_id, residues):
    return " ".join(f"/{chain_id}:{r.number}{r.insertion_code}" for r in residues)


def ca_array(residues):
    return np.array([r.find_atom("CA").coord for r in residues if r is not None and r.find_atom("CA") is not None])


def open_clean(session, pdb, drop=""):
    m = cmd(session, f"open {pdb}")[0]
    if drop:
        cmd(session, f"delete {drop}")
    cmd(session, "delete solvent; delete ligand; delete ions; delete H")
    return m


def color_chain(session, chain, fill, edge, cdrs):
    cmd(session, f"color /{chain.chain_id} {fill} target c")
    for rng in cdrs.values():
        cmd(session, f"color {spec(chain.chain_id, chain_residues(chain, rng))} {edge} target c")


def cartoon_style(session):
    cmd(session, "hide atoms; cartoon; cartoon style protein width 2.4 thick 0.55 xsection oval")


def show_epitope(session, ag_id, ab_ids):
    cmd(session, f"select (/{ag_id} & (/{ab_ids} :<{EPITOPE_A})) & protein")
    cmd(session, f"color sel {APRICOT} target c; show sel atoms; style sel stick; size sel stickRadius 0.22; color sel & C {APRICOT_E} target a; ~select")


def orient_complex(m, ab_res, ag_res, tip_res):
    """Antigen on the left, antibody on the right; the CDR3 tip faces the antigen; framework above."""
    cab, cag, ct = ca_array(ab_res), ca_array(ag_res), ca_array(tip_res)
    x = cab.mean(0) - cag.mean(0)
    x /= np.linalg.norm(x)
    up = cab.mean(0) - ct.mean(0)
    up -= up.dot(x) * x
    up /= np.linalg.norm(up)
    z = np.cross(x, up)
    R = np.stack([x, up, z])
    t0 = -R @ np.concatenate([cab, cag]).mean(0)
    return Place(matrix=[[*R[0], t0[0]], [*R[1], t0[1]], [*R[2], t0[2]]])


def orient_cdr_up(m, fw_res, cdr_res):
    """Anatomy view: the CDR loops point up; the first principal axis of the domain lies along x."""
    cf, cc = ca_array(fw_res), ca_array(cdr_res)
    up = cc.mean(0) - cf.mean(0)
    up /= np.linalg.norm(up)
    allca = np.concatenate([cf, cc]) - np.concatenate([cf, cc]).mean(0)
    _, _, vt = np.linalg.svd(allca - np.outer(allca @ up, up), full_matrices=False)
    x = vt[0] - vt[0].dot(up) * up
    x /= np.linalg.norm(x)
    z = np.cross(x, up)
    R = np.stack([x, up, z])
    t0 = -R @ np.concatenate([cf, cc]).mean(0)
    return Place(matrix=[[*R[0], t0[0]], [*R[1], t0[1]], [*R[2], t0[2]]])


def tp(pos, pts):
    """Model coordinates -> scene coordinates through a Place."""
    return pos.transform_points(np.atleast_2d(np.asarray(pts, float)))


def scene_to_px(session, pts):
    """Scene coordinates -> pixels of the saved W x H image (orthographic camera, horizontal field of view fixed)."""
    cam = session.main_view.camera
    inv = cam.position.inverse()
    scale = W / cam.field_width
    out = []
    for p in pts:
        c = inv * np.asarray(p)
        out.append([float(W / 2 + c[0] * scale), float(H / 2 - c[1] * scale)])
    return out


def set_light(session):
    """Lighting is set right before every save: opening a model resets it in ChimeraX."""
    cmd(session, "lighting flat" if LIGHT == "flat" else "lighting soft multiShadow 12 msMapSize 512")
    cmd(session, "lighting depthCue false; material specularReflectivity 0")
    cmd(session, "graphics silhouettes true width %s color %s depthJump 0.015" % (SIL_PX, INK))


def save_layer(session, group, layer):
    set_light(session)
    cmd(session, f"save {OUT}/{group}__{layer}.png width {W} height {H} supersample 3 transparentBackground true")


def write_anchors(group, data):
    data["canvas"] = [W, H]
    with open(os.path.join(OUT, f"{group}.anchors.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


# ----------------------------------------------------------------------------------------------- group c1 and poses
def load_1mel(session, pdb_path=None):
    m = open_clean(session, pdb_path or "1mel", drop="/B,M" if pdb_path is None else "")
    chains = {c.chain_id: c for c in m.chains}
    return m, chains["A"], chains["L"]


def paint_complex(session, ab, ag):
    cartoon_style(session)
    cmd(session, f"color /L {MINT} target c")
    color_chain(session, ab, ROSE, ROSE_E, VHH_CDR)
    show_epitope(session, "L", "A")


def anchors_complex(session, m, ab, ag):
    pos = m.position
    to_scene = lambda residues: tp(pos, ca_array(residues))
    out = {}
    for k, rng in VHH_CDR.items():
        res = chain_residues(ab, rng)
        mid = res[len(res) // 2]
        out[f"cdr_{k}"] = scene_to_px(session, tp(pos, mid.find_atom("CA").coord))[0]
    cmd(session, f"select (/L & (/A :<{EPITOPE_A})) & protein & @CA")
    ep = list(tp(pos, [a.coord for a in session.selection.items("atoms")[0]])) if session.selection.items("atoms") else []
    cmd(session, "~select")
    if ep:
        out["epitope"] = scene_to_px(session, [np.mean(ep, axis=0)])[0]
        out["epitope_n"] = len(ep)
    out["antigen"] = scene_to_px(session, [np.mean(to_scene([r for r in ag.residues if r is not None]), axis=0)])[0]
    out["vhh"] = scene_to_px(session, [np.mean(to_scene([r for r in ab.residues if r is not None]), axis=0)])[0]
    return out




def run_main(session, groups, argv, stem):
    """Standard entry point of a render script: run the groups named in argv (all if none), write last_error_<stem>.txt on failure, always exit."""
    import sys as _sys
    import traceback

    err = os.path.join(HERE, f"last_error_{stem}.txt")
    if os.path.exists(err):
        os.remove(err)
    want = [g for g in argv[1:] if g in groups] or list(groups)
    try:
        for g in want:
            groups[g](session)
    except Exception:
        with open(err, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
    run(session, "exit")
