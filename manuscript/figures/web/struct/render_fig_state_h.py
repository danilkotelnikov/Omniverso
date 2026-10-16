# ChimeraX script for fig_state_h (brief H, palette G): the 1MEL VHH (chain A) once, residues coloured only by the three nested chosen sets.
# Run from the repo root (OMNI_TAG=G in the environment, so the palette is G and the files land in struct/out_G/):
#   OMNI_TAG=G py -3 -B manuscript/figures/web/struct/run_cx.py manuscript/figures/web/struct/render_fig_state_h.py stateh
#   OMNI_TAG=G py -3 -B manuscript/figures/web/struct/trim.py stateh
# Group stateh, layer set. Output: out_G/stateh__set.png, out_G/stateh.anchors.json (loop anchors), out_G/stateh.data.json (facts read from the entry).
# Data: PDB 1MEL chain A, first copy (chain B deleted, lysozyme deleted after the orientation is fixed, so the loops face left as in group c1).
# Residues without coordinates are not drawn (no ghost). The sets m, e and d are chosen for the illustration with the counts of the manuscript text
# (130, 20, 12); they are not annotation of 1MEL. Colours: pale rose (palepink fill) for m, rose for e, dark rose edge for d, white outside m.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cx_common as CX  # noqa: E402
from cx_common import *  # noqa: E402,F401,F403

# Entity sequence of 1MEL entity 1 (chains A and B), 148 residues: RCSB data API polymer_entity/1MEL/1, field entity_poly.pdbx_seq_one_letter_code_can,
# read 2026-10-16 (rcsb_sample_sequence_length 148, description VH SINGLE-DOMAIN ANTIBODY). Checked against the 132 CA records of assets/pdb/1MEL_CA.cif.
SEQ = ("DVQLQASGGGSVQAGGSLRLSCAASGYTIGPYCMGWFRQAPGKEREGVAAINMGGGITYYADSVKGRFTISQDNAKNTVYLLMNSLEPEDTAIYYCAADSTIYASYYECGHGLSTGGYGYDSWGQGTQVTVSSGRYPYDVPDYGSGRA")
N_SEQ = 148
M_RUN = (2, 131)                              # m: 130 residues
E_RUNS = [(27, 31), (52, 56), (97, 106)]      # e: 5 + 5 + 10 = 20
D_RUNS = [(28, 29), (54, 55), (99, 106)]      # d: 2 + 2 + 8 = 12
EXPECT = dict(n_seq=148, with_coords=132, occupied=127, zero_occ=5, absent=16, m=130, e=20, d=12)
SHOW_STICKS = os.environ.get("STATEH_STICKS", "1") == "1"   # side chains of the d residues as sticks (the amino acid may change)

PALE = CX._FAM["palepink"]["fill"]            # pale rose: m (and the family of the binder)
MID, DARK = ROSE, mix(ROSE_E, "#000000", 0.28)   # rose: e; darker rose edge tone (7E2F2F): d
OUTSIDE = "#FFFFFF"                           # coordinates present, outside m
FLAT_GAIN = 1.158                             # ChimeraX flat lighting multiplies every colour by this factor (measured: AC3F3F renders as C74949); divide it out so the
                                              # pixels equal the nominal palette values that the labelled key of the page uses


def comp(hex_):
    return "#" + "".join("%02X" % min(255, round(int(hex_[i:i + 2], 16) / FLAT_GAIN)) for i in (1, 3, 5))


def expand(runs):
    return {k for a, b in runs for k in range(a, b + 1)}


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


def group_stateh(session):
    setup(session)
    m, ab, ag = load_1mel(session)
    ab_res = [r for r in ab.residues if r is not None]
    ag_res = [r for r in ag.residues if r is not None]
    place = orient_complex(m, ab_res, ag_res, chain_residues(ab, VHH_CDR["h3"]))
    cmd(session, "delete /L")
    # ---- facts read from the loaded entry
    assert len(ab.residues) == N_SEQ, len(ab.residues)
    assert ab.characters == SEQ, ab.characters      # file chain A against the RCSB entity record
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
    # ---- colour by the nested sets only; positions without coordinates do not exist in the model, so nothing is drawn for them
    cmd(session, "hide atoms; cartoon; cartoon style protein width 2.4 thick 0.55 xsection oval")
    m.position = place
    cmd(session, "view")
    cmd(session, "zoom 0.94")
    cam = session.main_view.camera
    fixed = (cam.position, cam.field_width)
    cmd(session, f"transparency /A 0 target c; color /A {comp(OUTSIDE)} target c")
    cmd(session, f"color {rspec('A', mset)} {comp(PALE)} target c")
    cmd(session, f"color {rspec('A', eset)} {comp(MID)} target c")
    cmd(session, f"color {rspec('A', dset)} {comp(DARK)} target c")
    if SHOW_STICKS:
        sc = rspec("A", dset)
        cmd(session, f"show ({sc} & (sidechain | @CA)) atoms; style {sc} stick; size {sc} stickRadius 0.2; color {sc} {comp(DARK)} target a")
    session.main_view.camera.position = fixed[0]
    session.main_view.camera.field_width = fixed[1]
    save_layer(session, "stateh", "set")
    pos = m.position
    anch = {}
    for k, rng in VHH_CDR.items():
        res = [r for r in chain_residues(ab, rng) if r.number in dset]   # the leader of a loop name ends on the middle residue of its redesign run
        anch[f"cdr_{k}"] = scene_to_px(session, tp(pos, res[len(res) // 2].find_atom("CA").coord))[0]
    write_anchors("stateh", anch)
    regions = dict(FR1=[1, 25], H1=list(VHH_CDR["h1"]), FR2=[33, 51], H2=list(VHH_CDR["h2"]), FR3=[58, 98], H3=list(VHH_CDR["h3"]), FR4=[123, 133])
    data = dict(entry="1MEL", entity="1", chain="A", copy="first (chain B deleted)", sequence=SEQ, counts=got, regions=regions,
                occupied=runs_of(occupied), zero_occupancy=runs_of(zero), absent=runs_of(absent),
                m=runs_of(mset), e=runs_of(eset), d=runs_of(dset), sticks=SHOW_STICKS,
                colours=dict(m=PALE, e=MID, d=DARK, outside=OUTSIDE),
                note="m, e and d are chosen for the illustration with the counts of the text; they are not annotation of 1MEL")
    with open(os.path.join(OUT, "stateh.data.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


GROUPS = {"stateh": group_stateh}
run_main(session, GROUPS, sys.argv, "render_fig_state_h")  # noqa: F821  (session is injected by ChimeraX)
