# ChimeraX script: the render library for the schematic figures (design E colours, flat style).
# Run through the lock wrapper from the repo root:
#   py -3 -B manuscript/figures/web/struct/run_cx.py manuscript/figures/web/struct/render_assets.py c1
# Groups: c1 (1MEL complex: full, antigen, VHH layers, inset), poses (native and two rigid-body decoys, plus ensemble),
#         series (noise to structure, C-alpha spheres), anat (1VFB Fv and 1MEL VHH alone, CDR loops up).
# Output and data: see ASSETS.md; helpers are in cx_common.py.
import os
import sys

import numpy as np
from chimerax.geometry import Place

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cx_common import *  # noqa: E402,F401,F403


def group_c1(session):
    setup(session)
    m, ab, ag = load_1mel(session)
    paint_complex(session, ab, ag)
    ab_res = [r for r in ab.residues if r is not None]
    ag_res = [r for r in ag.residues if r is not None]
    m.position = orient_complex(m, ab_res, ag_res, chain_residues(ab, VHH_CDR["h3"]))
    cmd(session, "view")
    cmd(session, "zoom 0.92")
    save_layer(session, "c1", "full")
    anchors = anchors_complex(session, m, ab, ag)
    cmd(session, "hide /A cartoons; hide /A atoms")
    save_layer(session, "c1", "ag")
    cmd(session, "show /A cartoons; hide /L cartoons; hide /L atoms")
    save_layer(session, "c1", "ab")
    write_anchors("c1", anchors)
    # close-up of the interface: CDR3 and the epitope as sticks, same orientation
    cmd(session, "show /L cartoons")
    show_epitope(session, "L", "A")
    cmd(session, f"show {spec('A', chain_residues(ab, VHH_CDR['h3']))} atoms; style {spec('A', chain_residues(ab, VHH_CDR['h3']))} stick; size {spec('A', chain_residues(ab, VHH_CDR['h3']))} stickRadius 0.22")
    cmd(session, f"color {spec('A', chain_residues(ab, VHH_CDR['h3']))} & C {ROSE_E} target a")
    cmd(session, f"view {spec('A', chain_residues(ab, VHH_CDR['h3']))} | (/L & (/A :<4.5))")
    cmd(session, "zoom 0.9")
    save_layer(session, "c1", "inset")
    write_anchors("c1_inset", {**anchors_complex(session, m, ab, ag)})


def displaced_pdb(session, name, axis, angle_deg, shift):
    """Write a PDB in which the VHH is moved as a rigid body about the CDR3 centre (decoy pose)."""
    cmd(session, "close")
    m, ab, ag = load_1mel(session)
    atoms = ab.existing_residues.atoms
    xyz = atoms.coords
    c = ca_array(chain_residues(ab, VHH_CDR["h3"])).mean(0)
    a = np.asarray(axis, float)
    a /= np.linalg.norm(a)
    th = np.deg2rad(angle_deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    Rm = np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K
    atoms.coords = (xyz - c) @ Rm.T + c + np.asarray(shift, float)
    path = f"{TMP}/{name}.pdb"
    cmd(session, f"save {path} models #1")
    return path


def group_poses(session):
    setup(session)
    m, ab, ag = load_1mel(session)
    ab_res = [r for r in ab.residues if r is not None]
    ag_res = [r for r in ag.residues if r is not None]
    place = orient_complex(m, ab_res, ag_res, chain_residues(ab, VHH_CDR["h3"]))
    cab = ca_array(ab_res)
    # displacement directions in model space: along the screen axes of the native view
    inv = place.inverse()
    ax_up = inv.transform_vector([0, 1, 0])
    ax_z = inv.transform_vector([0, 0, 1])
    ax_x = inv.transform_vector([1, 0, 0])
    variants = {
        "native": None,
        "decoy1": displaced_pdb(session, "decoy1", ax_z, 28, ax_up * 4.0),
        "decoy2": displaced_pdb(session, "decoy2", ax_up, -35, ax_x * 6.0 + ax_z * 3.0),
    }
    first = True
    anchors = {}
    for name, path in variants.items():
        setup(session)
        if path is None:
            m, ab, ag = load_1mel(session)
        else:
            m, ab, ag = load_1mel(session, path)
        paint_complex(session, ab, ag)
        m.position = place
        if first:
            cmd(session, "view")
            cmd(session, "zoom 0.78")
            first = False
            cam = session.main_view.camera
            fixed = (cam.position, cam.field_width)
        else:
            session.main_view.camera.position = fixed[0]
            session.main_view.camera.field_width = fixed[1]
        save_layer(session, "poses", name)
        if name == "native":
            anchors = anchors_complex(session, m, ab, ag)
    write_anchors("poses", anchors)
    # ensemble: the native antigen with all three VHH poses overlaid (decoys translucent)
    setup(session)
    m, ab, ag = load_1mel(session)
    paint_complex(session, ab, ag)
    m.position = place
    for k, name in enumerate(("decoy1", "decoy2")):
        mk, abk, agk = load_1mel(session, variants[name])
        cmd(session, f"delete #{k + 2}/L")
        cartoon_style(session)
        color_chain(session, abk, ROSE, ROSE_E, VHH_CDR)
        mk.position = place
        cmd(session, f"transparency #{k + 2} 55 target c")
    cmd(session, "select (#1/L & (#1/A :<%s)) & protein" % EPITOPE_A)
    cmd(session, f"color sel {APRICOT} target c; show sel atoms; style sel stick; size sel stickRadius 0.22; color sel & C {APRICOT_E} target a; ~select")
    session.main_view.camera.position = fixed[0]
    session.main_view.camera.field_width = fixed[1]
    save_layer(session, "poses", "ens")


# --------------------------------------------------------------------------------------------------------- group series
def group_series(session):
    """Straight interpolation path x_t = (1 - t) * noise + t * x_1 on the CA coordinates of the 1MEL VHH (seed 7; noise sigma = std of the
    centred structure coordinates). Frames are CA spheres only; the last frame (t = 1) adds the cartoon of the real chain as a transparent tint."""
    setup(session)
    m, ab, ag = load_1mel(session)
    cmd(session, "delete ~/A")
    m = [x for x in session.models if hasattr(x, "atoms")][0]
    ca = np.array([r.find_atom("CA").coord for r in m.residues if r.find_atom("CA") is not None])
    mean = ca.mean(0)
    x1 = ca - mean
    names = [r.name for r in m.residues if r.find_atom("CA") is not None]
    nums = [r.number for r in m.residues if r.find_atom("CA") is not None]
    rng = np.random.default_rng(7)
    sigma = 10.0  # angstrom: N(0, I) in nanometres, the noise law of the implemented code (coordinates are scaled by 0.1 before the networks)
    eps = rng.normal(size=x1.shape) * sigma
    u, s_, vt = np.linalg.svd(x1, full_matrices=False)
    R = vt.copy()
    if np.linalg.det(R) < 0:
        R[2] *= -1
    place0 = Place(matrix=[[*R[0], 0], [*R[1], 0], [*R[2], 0]])
    t_full = -R @ mean
    place_full = Place(matrix=[[*R[0], t_full[0]], [*R[1], t_full[1]], [*R[2], t_full[2]]])

    def write_pdb(path, xyz):
        lines = ["ATOM  %5d  CA  %3s A%4d    %8.3f%8.3f%8.3f  1.00  0.00           C" % (i, n, num % 10000, *c)
                 for i, (n, num, c) in enumerate(zip(names, nums, xyz), 1)]
        open(path, "w").write(chr(10).join(lines + ["END"]) + chr(10))

    first = True
    for i, t in enumerate(SERIES_T):
        cmd(session, "close")
        if i < len(SERIES_T) - 1:
            p = f"{TMP}/frame_{i}.pdb"
            write_pdb(p, (1 - t) * eps + t * x1)
            cmd(session, f"open {p}")
            mm = [x for x in session.models if hasattr(x, "atoms")][0]
            mm.position = place0
            cmd(session, "hide cartoons; hide pseudobonds; hide bonds; show @CA atoms; style sphere; size atomRadius 0.95")
            cmd(session, f"color @CA {ROSE} target a")
        else:
            mm, abx, agx = load_1mel(session)
            cmd(session, "delete ~/A; delete ~protein; hide atoms")
            cmd(session, "cartoon; cartoon style protein width 2.4 thick 0.55 xsection oval")
            cmd(session, f"color /A {ROSE_MID} target c; transparency /A 45 target c")
            cmd(session, "cartoon suppressBackboneDisplay false")
            cmd(session, f"show @CA atoms; style sphere; size atomRadius 0.95; color @CA {ROSE} target a")
            mm.position = place_full
        if first:
            cmd(session, "view")
            cmd(session, "zoom 0.8")
            cam = session.main_view.camera
            fixed = (cam.position, cam.field_width)
            first = False
        else:
            session.main_view.camera.position = fixed[0]
            session.main_view.camera.field_width = fixed[1]
        save_layer(session, "series", f"t{i}")
    write_anchors("series", {"t": list(SERIES_T), "seed": 7, "sigma_A": round(sigma, 2)})


# ---------------------------------------------------------------------------------------------------------- group anat
def group_anat(session):
    # 1VFB Fv (VH rose, VL periwinkle) and the 1MEL VHH alone, CDR loops up, one camera each
    setup(session)
    m = open_clean(session, "1vfb")
    ch = {c.chain_id: c for c in m.chains}
    vh, vl = ch["B"], ch["A"]
    cartoon_style(session)
    cmd(session, "delete /C")
    color_chain(session, vh, ROSE, ROSE_E, FV_VH_CDR)
    color_chain(session, vl, PERI, PERI_E, FV_VL_CDR)
    fw = [r for r in vh.residues + vl.residues if r is not None]
    cdr = [r for c, d in ((vh, FV_VH_CDR), (vl, FV_VL_CDR)) for rng in d.values() for r in chain_residues(c, rng)]
    m.position = orient_cdr_up(m, fw, cdr)
    cmd(session, "view")
    cmd(session, "zoom 0.92")
    save_layer(session, "anat", "fv")
    anch = {}
    pos = m.position
    for c, d in ((vh, FV_VH_CDR), (vl, FV_VL_CDR)):
        for k, rng in d.items():
            res = chain_residues(c, rng)
            anch[f"cdr_{k}"] = scene_to_px(session, tp(pos, res[len(res) // 2].find_atom("CA").coord))[0]
    write_anchors("anat_fv", anch)
    setup(session)
    m, ab, ag = load_1mel(session)
    cmd(session, "delete /L")
    cartoon_style(session)
    color_chain(session, ab, ROSE, ROSE_E, VHH_CDR)
    ab_res = [r for r in ab.residues if r is not None]
    cdr = [r for rng in VHH_CDR.values() for r in chain_residues(ab, rng)]
    m.position = orient_cdr_up(m, ab_res, cdr)
    cmd(session, "view")
    cmd(session, "zoom 0.92")
    save_layer(session, "anat", "vhh")
    anch = {}
    pos = m.position
    for k, rng in VHH_CDR.items():
        res = chain_residues(ab, rng)
        anch[f"cdr_{k}"] = scene_to_px(session, tp(pos, res[len(res) // 2].find_atom("CA").coord))[0]
    write_anchors("anat_vhh", anch)


GROUPS = {"c1": group_c1, "poses": group_poses, "series": group_series, "anat": group_anat}
run_main(session, GROUPS, sys.argv, "render_assets")  # noqa: F821  (session is injected by ChimeraX)
