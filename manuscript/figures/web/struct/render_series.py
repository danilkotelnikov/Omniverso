# ChimeraX script: noise-to-structure series of one real backbone (1MEL chain A, CA trace), same view in every frame.
# x_t = (1 - t) * noise + t * x_1, noise Gaussian with SIGMA angstrom per coordinate, x_1 the centred CA coordinates.
# Illustration of a straight interpolation path only; it is not model output. Beads: CA atoms, sticks: consecutive CA.
# Frames are written as PDB files and opened one by one (assigning coordinates in place does not redraw in a script).
# Run: ChimeraX.exe --nostatus --script render_series.py
import os
import tempfile

import numpy as np
from chimerax.core.commands import run
from chimerax.geometry import Place

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
ROSE, ROSE_E, INK = "#F6B9C8", "#C24E6E", "#222222"
TS = (0.0, 0.25, 0.5, 0.75, 1.0)
SEED = 7
SIGMA = 12.0  # angstrom, about one radius of gyration of a VHH

run(session, "close")  # noqa: F821
run(session, "open 1mel")  # noqa: F821
run(session, "delete ~/A; delete ~@CA")  # noqa: F821
m = [x for x in session.models if hasattr(x, "atoms")][0]  # noqa: F821
atoms = m.atoms
x1 = atoms.coords - atoms.coords.mean(0)
names = [r.name for r in atoms.residues]
nums = [r.number for r in atoms.residues]
rng = np.random.default_rng(SEED)
eps = rng.normal(size=x1.shape) * SIGMA
u, s, vt = np.linalg.svd(x1, full_matrices=False)
R = vt.copy()
if np.linalg.det(R) < 0:
    R[2] *= -1
tmp = tempfile.mkdtemp()


def write_pdb(path, xyz):
    lines = []
    for i, (n, num, c) in enumerate(zip(names, nums, xyz), 1):
        lines.append("ATOM  %5d  CA  %3s A%4d    %8.3f%8.3f%8.3f  1.00  0.00           C" % (i, n, num % 10000, *c))
    lines.append("END")
    open(path, "w").write("\n".join(lines) + "\n")


run(session, "close")  # noqa: F821
run(session, "set bgColor white; windowsize 600 600; camera ortho; lighting soft; lighting depthCue false")  # noqa: F821
run(session, "graphics silhouettes true width 2 color %s depthJump 0.02" % INK)  # noqa: F821
for i, t in enumerate(TS):
    p = os.path.join(tmp, "frame_%d.pdb" % i).replace("\\", "/")
    write_pdb(p, (1 - t) * eps + t * x1)
    run(session, "close")  # noqa: F821
    run(session, f"open {p}")  # noqa: F821
    mm = [x for x in session.models if hasattr(x, "atoms")][0]  # noqa: F821
    mm.position = Place(matrix=[[*R[0], 0], [*R[1], 0], [*R[2], 0]])
    run(session, "hide cartoons; hide atoms; hide pseudobonds; hide bonds")  # noqa: F821
    run(session, f"shape tube /A@CA radius 0.55 segmentSubdivisions 6 color {ROSE} name trace")  # noqa: F821
    run(session, f"show @CA atoms; style sphere; size atomRadius 0.9; color @CA {ROSE_E}")  # noqa: F821
    run(session, "view")  # noqa: F821
    run(session, f"save {OUT}/series_{i}.png width 900 height 900 supersample 3 transparentBackground true")  # noqa: F821
run(session, "exit")  # noqa: F821
