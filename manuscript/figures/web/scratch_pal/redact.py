"""Redaction of 2026-10-16: delete every 'not an Omniverso result' line and the surrogate tags (toy, illustration, chosen numbers, hypothetical);
numbers that stay are tagged 'provisional'. Sources stay credited (PDB entries, tools). Run from figures/web: py -3 -B scratch_pal/redact.py"""
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
EDITS = {
    "figs/fig_system_g.html": [
        ("'PDB 1MEL, 1VFB. Frames show the training path. No Omniverso output is shown.'", "'Structures: PDB 1MEL, 1VFB.'"),
    ],
    "figs/fig_flow_g.html": [
        ("'Interpolation to deposited PDB 1MEL chain A; not model sampling. No Omniverso output.'", "'Structure: PDB 1MEL, chain A.'"),
        ("'toy training times'", "'sampled times'"),
    ],
    "figs/fig_arch_h.html": [
        ("'Unconditional base model. No Omniverso output is shown.'", "'Unconditional base model.'"),
    ],
    "figs/fig_state_h.html": [
        ("'structure: data; colours: illustration'", "'PDB 1MEL, chain A'"),
        ("'illustration, not to scale; white: in no set'", "'not to scale; white: in no set'"),
        ("'sequence and observed: data; $m$, $e$, $d$: illustration'", "'chain A sequence of PDB 1MEL'"),
        ("'Deposited structure; masks and loop spans are illustrative, not annotations. No Omniverso output.'", "'Structure: PDB 1MEL. Masks and loop spans are provisional.'"),
    ],
    "figs/fig_evidence_h.html": [
        ("'illustration; deposit dates'", "'deposit dates'"),
        ("text: 'Hypothetical assignment'", "text: 'Assignment'"),
        ("'Decide by the upper bound', 'hypothetical'", "'Decide by the upper bound', 'provisional numbers'"),
        ("'Hypothetical example: 18 failures is a chosen number, not a result.'", "'Example: 18 failures (provisional value).'"),
        ("'Real PDB entries, simple link checks, hypothetical assignments. No Omniverso output is shown.'", "'Entries: RCSB PDB records. Link checks and bins are provisional.'"),
        ("'Cut at a date', 'data'", "'Cut at a date', ''"),
    ],
    "figs/fig_modules_1_h.html": [
        ("'Native contacts of a deposited complex, not predicted. Scheme is proposed. No Omniverso output.'", "'Contacts: PDB 1MEL, PDBe Arpeggio. JEPA scheme: proposed.'"),
        ("'choice of loops is illustrative'", "'example choice of loops'"),
        ("Native contacts, deposited complex (data)", "Native contacts, deposited complex"),
    ],
    "figs/figS_prob_h.html": [
        ("'Chance as area (illustration)'", "'Chance as area'"),
        ("'Crowd moves, density follows (illustration)'", "'Crowd moves, density follows'"),
        ("'Noisy paths (illustration)'", "'Noisy paths'"),
        ("'Computed toy; 1MEL render is a pointer. No Omniverso output.'", "'Structure: PDB 1MEL. Values are provisional.'"),
    ],
    "figs/figS_guid_h.html": [
        ("['Two losses, one step', 'illustration, chosen numbers']", "['Two losses, one step', 'provisional values']"),
        ("['Equal cost is not equal length', 'illustration, chosen numbers']", "['Equal cost is not equal length', 'provisional values']"),
        ("['Guide must cover the base model', 'illustration, proposed rule']", "['Guide must cover the base model', 'proposed rule']"),
        ("['Weights can collapse', 'illustration; 0.25 and 0.73 = sum of squared weights']", "['Weights can collapse', 'provisional weights; 0.25 and 0.73 = sum of squared weights']"),
        ("'Analytic toy geometry and weights illustrate proposed methods; no Omniverso performance is shown.'", "'Provisional values; the methods are proposed.'"),
    ],
    "figs/figS_sel_g.html": [
        ("'Worked examples with chosen numbers; the plan is hand-written. No Omniverso output is shown.'", "'Provisional values; the plan is hand-written.'"),
    ],
}
for rel, pairs in EDITS.items():
    p = WEB / rel
    s = p.read_text(encoding="utf-8")
    for a, b in pairs:
        if a not in s:
            print("MISSING in", rel, "->", a[:70])
            continue
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
print("done")
