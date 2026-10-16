# ChimeraX script for fig_modules_1_g (group fm1): the 1MEL interface close-up in which the three CDR loops carry the colours of the
# three illustrative masked target blocks (H1, H2, H3) used in the plot layer and in the page. Run from the repo root:
#   py -3 -B manuscript/figures/web/struct/run_cx.py manuscript/figures/web/struct/render_fig_modules_1.py fm1
# then:  py -3 -B manuscript/figures/web/struct/trim.py fm1
# Same orientation convention as render_assets.py group c1 (antigen left, VHH right, CDR3 faces the antigen). Flat style from cx_common.
# Sticks: residues with any heavy atom within EPITOPE_A angstrom of the partner chain (epitope on lysozyme, paratope residues on the VHH).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cx_common import *  # noqa: E402,F401,F403

# one colour per illustrative target block, in the order H1, H2, H3 (same hex values as plots/fig_modules_1_g.py and figs/fig_modules_1_g.html)
BLOCK = {"h1": "#56B4E9", "h2": "#7B4FC4", "h3": "#0072B2"}


def group_fm1(session):
    setup(session)
    m, ab, ag = load_1mel(session)
    paint_complex(session, ab, ag)  # cartoon, mint antigen, rose VHH, apricot epitope sticks
    ab_res = [r for r in ab.residues if r is not None]
    ag_res = [r for r in ag.residues if r is not None]
    m.position = orient_complex(m, ab_res, ag_res, chain_residues(ab, VHH_CDR["h3"]))
    for k, rng in VHH_CDR.items():
        sp = spec("A", chain_residues(ab, rng))
        cmd(session, f"color {sp} {BLOCK[k]} target c")
        # paratope sticks of this loop: loop residues within EPITOPE_A of the lysozyme
        a, b = rng
        cmd(session, f"select /A:{a}-{b} & (/L :<{EPITOPE_A}) & protein")
        cmd(session, f"show sel atoms; style sel stick; size sel stickRadius 0.22; color sel & C {BLOCK[k]} target a; ~select")
    cmd(session, "view /A:26-32,52-57,99-122 | (/L & (/A :<4.5))")
    cmd(session, "zoom 0.9")
    save_layer(session, "fm1", "ins")
    write_anchors("fm1", anchors_complex(session, m, ab, ag))


GROUPS = {"fm1": group_fm1}
run_main(session, GROUPS, sys.argv, "render_fig_modules_1")  # noqa: F821  (session is injected by ChimeraX)
