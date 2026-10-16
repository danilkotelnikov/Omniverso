# ChimeraX script: real-structure renders for the schematic figures (design E colours).
# Run: ChimeraX.exe --nostatus --script render_complex.py   (a ChimeraX window opens briefly; the OpenGL renderer needs it)
# Output: web/struct/out/<name>.png, transparent background, trimmed afterwards by trim.py.
# 1MEL: camel VHH cAb-Lys3 (chain A) with hen egg-white lysozyme (chain L). 1VFB: mouse D1.3 Fv (A = VL, B = VH) with lysozyme (C).
# CDRs by sequence index (label_seq_id) as in omni_art; epitope = antigen residues with any atom within 4.5 A of the antibody.
import os

import numpy as np
from chimerax.core.commands import run
from chimerax.geometry import Place

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

MINT, ROSE, ROSE_E, PERI, PERI_E = "#A9DCCD", "#F6B9C8", "#C24E6E", "#B3BCE8", "#4256B5"
APRICOT, APRICOT_E, INK = "#F8CC98", "#C9772A", "#222222"

SPECS = {
    "complex_vhh": dict(pdb="1mel", drop="/B,M", ag="L", chains={"A": (ROSE, ROSE_E, {"h1": (26, 32), "h2": (52, 57), "h3": (99, 122)})}, tip=("A", "h3")),
    "complex_fv": dict(pdb="1vfb", drop="", ag="C", chains={"B": (ROSE, ROSE_E, {"h1": (26, 32), "h2": (52, 56), "h3": (98, 105)}),
                                                              "A": (PERI, PERI_E, {"l1": (24, 34), "l2": (50, 56), "l3": (89, 97)})}, tip=("B", "h3")),
}


def frame(session):
    run(session, "set bgColor white; windowsize 900 700; camera ortho; lighting soft; lighting depthCue false")
    run(session, "graphics silhouettes true width 2.2 color %s depthJump 0.015" % INK)


def save(session, name, width=2400, height=1800):
    run(session, f"save {OUT}/{name}.png width {width} height {height} supersample 3 transparentBackground true")


def ca(res):
    return np.array([r.find_atom("CA").coord for r in res if r is not None and r.find_atom("CA")])


def spec_of(chain, rng):
    a, b = rng
    return " ".join(f"/{chain.chain_id}:{r.number}{r.insertion_code}" for r in chain.residues[a - 1:b] if r is not None)


def orient(m, ab_res, ag_res, tip_res):
    """Antigen left, antibody right; the CDR3 tip toward the antigen; screen up = framework side minus tip direction."""
    cab, cag, ct = ca(ab_res), ca(ag_res), ca(tip_res)
    x = cab.mean(0) - cag.mean(0)
    x /= np.linalg.norm(x)
    up = cab.mean(0) - ct.mean(0)
    up -= up.dot(x) * x
    up /= np.linalg.norm(up)
    z = np.cross(x, up)
    R = np.stack([x, up, z])
    t0 = -R @ np.concatenate([cab, cag]).mean(0)
    m.position = Place(matrix=[[*R[0], t0[0]], [*R[1], t0[1]], [*R[2], t0[2]]])


def build(session, name, spec, epitope=True):
    run(session, "close")
    m = run(session, f"open {spec['pdb']}")[0]
    if spec["drop"]:
        run(session, f"delete {spec['drop']}")
    run(session, "delete solvent; delete ligand; delete ions")
    run(session, "hide atoms; cartoon; cartoon style protein width 2.4 thick 0.55 xsection oval")
    by_id = {c.chain_id: c for c in m.chains}
    ag = by_id[spec["ag"]]
    run(session, f"color /{spec['ag']} {MINT} target c")
    ab_res = []
    for cid, (fill, edge, cdrs) in spec["chains"].items():
        c = by_id[cid]
        ab_res += [r for r in c.residues if r is not None]
        run(session, f"color /{cid} {fill} target c")
        for k, rng in cdrs.items():
            run(session, f"color {spec_of(c, rng)} {edge} target c")
    if epitope:
        ab_spec = ",".join(spec["chains"])
        run(session, f"select (/{spec['ag']} & (/{ab_spec} :<4.5)) & protein")
        run(session, f"color sel {APRICOT} target c; show sel atoms; style sel stick; color sel & C {APRICOT_E} target a; ~select")
    tc, tk = spec["tip"]
    orient(m, ab_res, [r for r in ag.residues if r is not None], spec_residues(by_id[tc], spec["chains"][tc][2][tk]))
    frame(session)
    run(session, "view")
    save(session, name)


def spec_residues(chain, rng):
    a, b = rng
    return [r for r in chain.residues[a - 1:b] if r is not None]


for nm, sp in SPECS.items():
    build(session, nm, sp)  # noqa: F821  (session is injected by ChimeraX)
run(session, "exit")  # noqa: F821
