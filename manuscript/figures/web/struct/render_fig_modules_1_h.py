# ChimeraX script for fig_modules_1_h (group fm1h): the interface of the deposited complex PDB 1MEL (VHH cAb-Lys3 chain A, hen egg-white lysozyme chain L,
# first copy), palette G. VHH framework white, the three CDR loops in three shades of the binder family (H1 pale, H2 rose, H3 dark, as the CDR strip of the
# contact profile in the page), lysozyme mint with the contact patch apricot. Sticks are the residues that the contact table lists (heavy atoms within
# 4.5 angstrom of the other chain). The hydrogen bonds that PDBe Arpeggio reports between the chains are drawn as dashed black lines, one per residue pair
# (the shortest donor-acceptor atom pair of the pair; tables/fig_modules_1_arpeggio_inter.csv, contact name "hbond"): nine lines for the nine HB tiles.
# Anchors (pixel positions of the C-alpha atoms of all contact residues and of the hydrogen-bond atoms) go to out_G/fm1h.anchors.json for the page labels.
# Run from the repo root (palette G, outputs in struct/out_G):
#   OMNI_TAG=G py -3 -B manuscript/figures/web/struct/run_cx.py manuscript/figures/web/struct/render_fig_modules_1_h.py fm1h
#   OMNI_TAG=G py -3 -B manuscript/figures/web/struct/trim.py fm1h
# Orientation as in render_assets.py group c1: antigen left, VHH right, CDR-H3 faces the antigen. Flat style from cx_common.
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cx_common as CX  # noqa: E402
from cx_common import *  # noqa: E402,F401,F403

TABLES = os.path.join(HERE, "..", "tables")
FLAT_GAIN = 1.158          # ChimeraX flat lighting multiplies every colour by this factor (measured, as in render_fig_state_h.py): divide it out so that the pixels equal the nominal palette values
PALE = CX._FAM["palepink"]["fill"]                    # H1
MID = CX.ROSE                                         # H2
DARK = "#7E2F2F"                                      # H3 (rose edge tone darkened, as in fig_state_h)
LOOP = {"h1": PALE, "h2": MID, "h3": DARK}


def comp(hex_):
    return "#" + "".join("%02X" % min(255, round(int(hex_[i:i + 2], 16) / FLAT_GAIN)) for i in (1, 3, 5))


def hbond_pairs():
    """One entry per residue pair with an Arpeggio hbond record: (VHH number, VHH atom, lysozyme number, lysozyme atom), the shortest atom pair of the residue pair."""
    best = {}
    with open(os.path.join(TABLES, "fig_modules_1_arpeggio_inter.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if "hbond" in r["contact_types"].split(";"):
                k = (int(re.sub(r"\D", "", r["vhh_residue"])), int(re.sub(r"\D", "", r["lys_residue"])))
                d = float(r["distance_A"])
                if k not in best or d < best[k][0]:
                    best[k] = (d, r["vhh_atom"], r["lys_atom"])
    return [(a, v, l, la) for (a, l), (d, v, la) in sorted(best.items())]


def contact_numbers():
    with open(os.path.join(TABLES, "fig_modules_1_contacts.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return sorted({int(r["vhh_num"]) for r in rows}), sorted({int(r["lys_num"]) for r in rows})


def group_fm1h(session):
    setup(session)
    m, ab, ag = load_1mel(session)
    paint_complex(session, ab, ag)  # cartoon, mint antigen, rose VHH, apricot epitope sticks: recoloured below with the flat-light compensation
    ab_res = [r for r in ab.residues if r is not None]
    ag_res = [r for r in ag.residues if r is not None]
    m.position = orient_complex(m, ab_res, ag_res, chain_residues(ab, VHH_CDR["h3"]))
    cmd(session, f"color /L {comp(CX.MINT)} target c; color /A {comp('#FFFFFF')} target c")
    cmd(session, f"select (/L & (/A :<{EPITOPE_A})) & protein")
    cmd(session, f"color sel {comp(CX.APRICOT)} target c; show sel atoms; style sel stick; size sel stickRadius 0.22; color sel & C {comp(CX.APRICOT_E)} target a; ~select")
    nb, _ = contact_numbers()
    for k, rng in VHH_CDR.items():
        cmd(session, f"color {spec('A', chain_residues(ab, rng))} {comp(LOOP[k])} target c")
        a, b = rng
        cmd(session, f"select /A:{a}-{b} & (/L :<{EPITOPE_A}) & protein")
        cmd(session, f"show sel atoms; style sel stick; size sel stickRadius 0.22; color sel & C {comp(LOOP[k])} target a; ~select")
    # every contact residue of the VHH lies in one of the loops (checked here against the table)
    assert all(any(a <= n <= b for a, b in VHH_CDR.values()) for n in nb)
    # hydrogen bonds reported by Arpeggio between the chains: one dashed black pseudobond per residue pair
    byres = {(r.chain_id, r.number): r for r in m.residues}
    pbg = m.pseudobond_group("arpeggio hydrogen bonds", create_type="normal")
    hb = hbond_pairs()
    assert len(hb) == 9
    for a, an, l, ln in hb:
        pb = pbg.new_pseudobond(byres[("A", a)].find_atom(an), byres[("L", l)].find_atom(ln))
        pb.color = [10, 10, 10, 255]
        pb.radius = 0.14
    pbg.dashes = 6
    print("hydrogen bonds drawn:", len(hb))
    for t in [x for x in os.environ.get("FM1H_TURN", "").split(";") if x]:   # optional extra turns of the scene (axis angle), for trying other views
        cmd(session, f"turn {t} center /A:106@CA")
    cmd(session, "view /A:26-32,52-57,99-122 | (/L & (/A :<4.5))")
    cmd(session, "zoom 1.3")
    save_layer(session, "fm1h", "ins")
    anc = anchors_complex(session, m, ab, ag)
    nb, nl = contact_numbers()
    pos = m.position
    for n in nb:
        anc[f"ca_A_{n}"] = scene_to_px(session, tp(pos, byres[("A", n)].find_atom("CA").coord))[0]
    for n in nl:
        anc[f"ca_L_{n}"] = scene_to_px(session, tp(pos, byres[("L", n)].find_atom("CA").coord))[0]
    for a, an, l, ln in hb:
        anc[f"hbv_{a}_{l}"] = scene_to_px(session, tp(pos, byres[("A", a)].find_atom(an).coord))[0]
        anc[f"hbl_{a}_{l}"] = scene_to_px(session, tp(pos, byres[("L", l)].find_atom(ln).coord))[0]
    write_anchors("fm1h", anc)


GROUPS = {"fm1h": group_fm1h}
run_main(session, GROUPS, sys.argv, "render_fig_modules_1_h")  # noqa: F821  (session is injected by ChimeraX)
