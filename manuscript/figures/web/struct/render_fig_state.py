# ChimeraX script for fig_state_g: the 1MEL VHH (chain A) four times in one view, residues outside a set drawn as a transparent ghost.
# Run through the lock wrapper from the repo root:
#   py -3 -B manuscript/figures/web/struct/run_cx.py manuscript/figures/web/struct/render_fig_state.py state
#   py -3 -B manuscript/figures/web/struct/trim.py state
# Group state, layers cov (residues whose coordinates have occupancy above 0), m, e, d (the example masks). Output: out/state__<layer>.png,
# out/state.anchors.json and out/state.masks.json (the sets drawn here and the observed mask read from the file; plots/fig_state_g.py reads it).
# Data: PDB 1MEL chain A, first copy (chain B deleted), the same view convention as group c1 (antigen would be on the left, CDR3 faces it).
# The masks m, e and d are chosen for the illustration with the counts of the manuscript text (130, 20, 12). They are not annotation of 1MEL.
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cx_common import *  # noqa: E402,F401,F403

GHOST = 78                                    # transparency (percent) of residues outside the set
N_SEQ = 148                                   # SEQRES length of entity 1 (chain A)
M_RUN = (2, 131)                              # m: 130 assembled residues
E_RUNS = [(27, 31), (52, 56), (97, 106)]      # e: 5 + 5 + 10 = 20 transported residues (the last run starts two residues before H3)
D_RUNS = [(28, 29), (54, 55), (99, 106)]      # d: 2 + 2 + 8 = 12 sequence-design residues
EXPECT = dict(n_seq=148, with_coords=132, occupied=127, zero_occ=5, absent=16, m=130, e=20, d=12)


def expand(runs):
    return {k for a, b in runs for k in range(a, b + 1)}


def rspec(chain_id, nums):
    """Residue spec /A:a-b,c-d from a set of sequence indices (author numbers equal label_seq_id for chain A of 1MEL)."""
    nums = sorted(nums)
    parts, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        parts.append(f"{nums[i]}-{nums[j]}" if j > i else f"{nums[i]}")
        i = j + 1
    return f"/{chain_id}:" + ",".join(parts)


def runs_of(nums):
    nums = sorted(nums)
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append([nums[i], nums[j]])
        i = j + 1
    return out


def group_state(session):
    setup(session)
    m, ab, ag = load_1mel(session)
    ab_res = [r for r in ab.residues if r is not None]
    ag_res = [r for r in ag.residues if r is not None]
    place = orient_complex(m, ab_res, ag_res, chain_residues(ab, VHH_CDR["h3"]))
    cmd(session, "delete /L")
    # ---- the observed mask, read from the loaded entry
    assert len(ab.residues) == N_SEQ, len(ab.residues)
    seq = {k: r for k, r in enumerate(ab.residues, 1)}
    assert all(r is None or r.number == k for k, r in seq.items())
    coords = {k for k, r in seq.items() if r is not None}
    zero = {k for k in coords if min(a.occupancy for a in seq[k].atoms) == 0.0}
    occupied = coords - zero
    absent = set(seq) - coords
    mset, eset, dset = set(range(M_RUN[0], M_RUN[1] + 1)), expand(E_RUNS), expand(D_RUNS)
    got = dict(n_seq=len(seq), with_coords=len(coords), occupied=len(occupied), zero_occ=len(zero), absent=len(absent), m=len(mset), e=len(eset), d=len(dset))
    assert got == EXPECT, got
    assert dset <= eset <= mset and mset <= coords
    cdr = {k for rng in VHH_CDR.values() for k in range(rng[0], rng[1] + 1)}
    assert cdr <= occupied and expand(E_RUNS) - cdr == {97, 98}
    cmd(session, "hide atoms; cartoon; cartoon style protein width 2.4 thick 0.55 xsection oval")
    m.position = place
    cmd(session, "view")
    cmd(session, "zoom 0.92")
    cam = session.main_view.camera
    fixed = (cam.position, cam.field_width)
    layers = dict(cov=occupied, m=mset, e=eset, d=dset)
    for name, solid in layers.items():
        cmd(session, f"transparency /A 0 target c; color /A {ROSE} target c")
        for rng in VHH_CDR.values():
            cmd(session, f"color {rspec('A', range(rng[0], rng[1] + 1))} {ROSE_E} target c")
        ghost = coords - solid
        if ghost:
            cmd(session, f"transparency {rspec('A', ghost)} {GHOST} target c")
        session.main_view.camera.position = fixed[0]
        session.main_view.camera.field_width = fixed[1]
        save_layer(session, "state", name)
    pos = m.position
    anch = {}
    for k, rng in VHH_CDR.items():
        res = chain_residues(ab, rng)
        anch[f"cdr_{k}"] = scene_to_px(session, tp(pos, res[len(res) // 2].find_atom("CA").coord))[0]
    write_anchors("state", anch)
    regions = dict(FR1=[1, 25], H1=list(VHH_CDR["h1"]), FR2=[33, 51], H2=list(VHH_CDR["h2"]), FR3=[58, 98], H3=list(VHH_CDR["h3"]), FR4=[123, 133])
    data = dict(entry="1MEL", chain="A", copy="first (chain B deleted)", counts=got, regions=regions,
                occupied=runs_of(occupied), zero_occupancy=runs_of(zero), absent=runs_of(absent),
                m=runs_of(mset), e=runs_of(eset), d=runs_of(dset),
                note="m, e and d are chosen for the illustration with the counts of the text; they are not annotation of 1MEL")
    with open(os.path.join(OUT, "state.masks.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


GROUPS = {"state": group_state}
run_main(session, GROUPS, sys.argv, "render_fig_state")  # noqa: F821  (session is injected by ChimeraX)
