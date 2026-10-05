# Render test: Blender + MolecularNodes and ChimeraX (2026-10-05)

Structure: 7BZ5 (Fab B38 on the SARS-CoV-2 RBD, 1.84 Å), chains H, L and A, from `data/pkg-data/cache/7BZ5.cif`. The vault has no VHH among its 20 cached structures, and its manifest holds no CDRs and no antigen chain for 17 of them.

## Setup
- MolecularNodes v520.2.0 (GPL-3.0-or-later, Blender 5.2.0 and later) installed in Blender 5.2.2 with `blender --command extension install --sync --enable molecularnodes`. Download 133,201,891 bytes. Import path: `bl_ext.blender_org.molecularnodes`.
- ChimeraX MCP not registered. Build 1.10.dev202504170618 has no `mcp` command; the documentation requires a build from 2025-12-05 or later, and `mcp setup` writes a Claude Desktop config, not a Claude Code entry. Nothing was downloaded.
- ChimeraX fetched the NAG ligand definition (10.8 KB) from files.wwpdb.org once. It was not on the approved list.

## Content, identical in both tools (`spec_7BZ5.json`)
IMGT CDRs by ANARCI (WSL, env `immunebuilder`): H1 26-33 GFIVSSNY, H2 51-57 IYSGGST, H3 96-104 AREAYGMDV, L1 27-32 QGISSY, L2 50-52 AAS, L3 89-98 QQLNSYPPYT (deposited numbering). Interface: residues with a heavy atom within 4.5 Å of the other partner: 35 epitope and 31 paratope residues, drawn as sticks. Four labels. Same orthographic camera, field width 119.7 Å, 2400 x 1500 px.

## Results
| | Blender 5.2.2 + MolecularNodes | ChimeraX 1.10 dev |
|---|---|---|
| Render | Cycles OptiX, 128 samples, denoise | `lighting soft`, silhouettes, supersample 3 |
| Render time | white 8.1-8.6 s, transparent 5.8-5.9 s | white 1.8 s, transparent 2.2 s |
| Process wall time | 24.5 s | 11.4 s |
| One-off cost | first GPU render 265 s (kernel build) | cold GUI start about 2.5 min, later 7-14 s |
| Transparent PNG | RGBA, 74.6 % alpha 0 | RGBA, 80.7 % alpha 0 |

Files are in `out/`: `blender_7BZ5_white.png`, `blender_7BZ5_transparent.png`, `chimerax_7BZ5_white.png`, `chimerax_7BZ5_transparent.png`, plus timing and log files. `bash run_renders.sh` reruns everything.

## Verdict
- ChimeraX: analysis figures and batches (interface close-ups, CDR and epitope mapping). Costs: a GUI window on Windows, hand-placed labels.
- Blender: hero images, graphical abstracts, animation. Costs: 135 MB add-on, a Python layer for colours and labels, a long first GPU render. Surface style untested.
- Neither tool knows IMGT or CDRs; ANARCI output feeds both. The vault manifest would need its CDRs and antigen chains filled in at scale.
- The 16 vault figure prompts are vector schematics; `fig-09` forbids a molecular depiction of a specific complex. A molecular figure needs its own prompt.
- Untested: surface style, a VHH complex, other complexes, ChimeraX `lighting full`, Blender EEVEE.
- Seen in the opened images: dense interface sticks are hard to follow; the pale antigen has low contrast on white in ChimeraX.
- WSL stopped responding at about 02:11 after ANARCI finished and had restarted by 02:17.
