# Structure assets: provenance (2026-10-16)

Script: `render_assets.py` (ChimeraX 1.10, flat lighting, specular 0, silhouettes). Trim and index: `trim.py` writes `out/<group>__<layer>_t.png` and `out/index.json` (aspect, anchors, outlines). All structures are deposited entries from the RCSB PDB; nothing here is output of the Omniverso model.

| Entry | What | Chains used | Selection | Numbering |
|---|---|---|---|---|
| 1MEL | Camel VHH cAb-Lys3 with hen egg-white lysozyme | A (VHH, 132 residues present), L (lysozyme) | First copy only: chains B and M deleted; solvent, ligands, ions and hydrogens deleted | CDRs by sequence index (label_seq_id), residue k is `chain.residues[k - 1]`: H1 26-32, H2 52-57, H3 99-122 |
| 1VFB | Mouse D1.3 Fv with lysozyme | B (VH), A (VL); chain C (lysozyme) deleted for the anatomy view | solvent, ligands, ions, hydrogens deleted | VH: H1 26-32, H2 52-56, H3 98-105; VL: L1 24-34, L2 50-56, L3 89-97 (sequence index) |

Epitope (1MEL): every lysozyme residue with any atom within 4.5 angstrom of the VHH, protein only. It has 24 residues by C-alpha count. It is a contact definition from the deposited complex; it is not an independent epitope annotation, and it is not evidence that a designed binder would target it.

Groups and layers

| Group | Layers | Content | Note |
|---|---|---|---|
| c1 | full, ag, ab, inset | 1MEL complex, antigen alone, VHH alone (same camera, shared crop), interface close-up (CDR-H3 and epitope as sticks) | antigen left, VHH right, CDR3 faces the antigen; anchors for CDR tips, epitope, antigen, VHH in `c1.anchors.json`; `ab` has a silhouette outline for the dashed ghost |
| poses | native, decoy1, decoy2, ens | the VHH as a rigid body: native, decoy 1 (28 degrees about the screen z axis, 4 angstrom shift up), decoy 2 (-35 degrees about the screen y axis, 6 angstrom right, 3 angstrom along the viewing axis), and an overlay | decoys are not predictions or docking results; always called decoys |
| series | t0 to t3 | C-alpha spheres at t_x = 0, 0.4375, 0.75, 1 on the straight path x_t = (1 - t) noise + t x_1; t3 adds the real cartoon as a transparent tint | noise: Gaussian, seed 7, N(0, I) in nanometres, i.e. 10 angstrom per coordinate, the noise law of the implemented code (coordinates are scaled by 0.1 before the networks); t_x values are those of the candidate clock t_x = 2u - u^2 at u = 0, 0.25, 0.5, 1 |
| anat | fv, vhh | 1VFB Fv and the 1MEL VHH alone, CDR loops up | different antibodies; labelled as such in the figure |

Colours (design E): antigen mint #A9DCCD, heavy chain or VHH rose #F6B9C8 (loops #C24E6E), light chain periwinkle #B3BCE8 (loops #4256B5), epitope apricot #F8CC98 (sticks #C9772A), silhouette #222222.
