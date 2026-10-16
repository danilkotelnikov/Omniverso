"""fig_system plot layer (design E): antibody and antigen art of panel a, drawn from public coordinates (omni_art, palette E).

Everything else of the figure is HTML (figs/fig_system.html). The page labels the CDR loops and the epitope patch at the anchors
returned here; the printed JSON (x, t with t from the top edge) is pasted into the page as ANCH. Geometry is in millimetres, origin bottom-left, the same as the page.
Run from the repo root:  py -3 -B manuscript/figures/web/plots/fig_system.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plots_common import HERE as WEB, new_plot_canvas, save_plot_layer  # noqa: E402
from omni_diagram import Diagram  # noqa: E402
import omni_art as A  # noqa: E402

W, H = 178.0, 132.5                      # figure size, mm (page: figs/fig_system.html)
TOK = json.loads((WEB.parent / "src" / "design_tokens_E.json").read_text(encoding="utf-8"))

# panel a geometry, mm from the top edge of the figure (t) and from the left edge (x)
ANT_X, ANT_W, ANT_BOT = 1.5, 32.0, 43.5      # antigen: left, width, bottom (t)
ART_X = 55.0                                 # left face of the VHH and Fv art
VHH_W, VHH_BOT = 25.0, 24.0                  # VHH width, bottom (t)
FV_W, FV_BOT = 23.0, 57.0                    # Fv width, bottom (t)

fig, cv = new_plot_canvas(W, H)
d = Diagram(cv, TOK)
A.use_palette("E")
Y = lambda t: H - t                          # noqa: E731
ant = A.antigen_epitope(d, ANT_X, Y(ANT_BOT), ANT_W)
vhh = A.vhh_domain(d, ART_X, Y(VHH_BOT), VHH_W)
fv = A.fv_domains(d, ART_X, Y(FV_BOT), FV_W)
save_plot_layer(fig, "fig_system")

rnd = lambda p: [round(p[0], 2), round(H - p[1], 2)]  # noqa: E731  (x, t): t is the distance from the top edge
print(json.dumps({"ant": {k: rnd(v) for k, v in ant.items()},
                  "vhh": {k: rnd(v) for k, v in vhh.items()},
                  "fv": {k: rnd(v) for k, v in fv.items()}}))
