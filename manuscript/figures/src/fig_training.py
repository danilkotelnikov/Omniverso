"""Figure 6: training of the base model (Methods 2.6). Panels a stages, b buckets, c one distributed update.

The buckets are read from the reference configuration of the training code.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omni_style import *  # noqa: E402,F401,F403
from omni_style import TEXT2  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
CFG_PATH = REPO / "code" / "training" / "configs" / "reference_2gpu.json"
CFG = json.loads(CFG_PATH.read_text(encoding="utf-8"))

BUCKETS = CFG["buckets"]
assert [(b["length"], b["microbatch"], b["accumulation"]) for b in BUCKETS] == [(300, 8, 3), (400, 6, 4), (500, 4, 6)]
assert all(2 * b["microbatch"] * b["accumulation"] == CFG["global_batch"] == 48 for b in BUCKETS)

H = 90.0
fig, cv = new_canvas(W_FULL, H)


def Y(t):  # y from the top edge
    return H - t


def note(x, y, s, **kw):
    return text(cv, x, y, s, color=TEXT2, **kw)


LX, RX = 2.0, 92.0

# ---- a: stages ------------------------------------------------------------------
panel_label(cv, "a", LX, Y(1.0))
panel_title(cv, LX + 5.5, Y(1.2), "Training stages of the base model")
bw_, bh_, by = 50.0, 12.0, 8.0
xs = [3.0, 64.0, 125.0]
box(cv, xs[0], Y(by + bh_), bw_, bh_, "Data\nshards, three length buckets", role="input")
box(cv, xs[1], Y(by + bh_), bw_, bh_, "Autoencoder, trained first\nencoder frozen afterwards", role="learned")
box(cv, xs[2], Y(by + bh_), bw_, bh_, "Denoiser: velocity network\non latents of the frozen encoder", role="learned")
for i in range(2):
    arrow(cv, (xs[i] + bw_ + 1.0, Y(by + bh_ / 2)), (xs[i + 1] - 1.0, Y(by + bh_ / 2)), head=3.6)


# ---- b: buckets ----------------------------------------------------------------------------
R2 = 27.0
panel_label(cv, "b", LX, Y(R2))
panel_title(cv, LX + 5.5, Y(R2 + 0.2), "Microbatch × steps × 2 ranks = 48")
cell_s, cx0, rowh = 2.9, 14.0, 4.4
gy = R2 + 8.6
for b in BUCKETS:
    mb, acc, L = b["microbatch"], b["accumulation"], b["length"]
    text(cv, LX, Y(gy), f"Up to {L} residues: {mb} × {acc} × 2 = {2 * mb * acc}", bold=True)
    for r in range(2):
        yy = Y(gy + 2.0 + (r + 1) * rowh)
        text(cv, cx0 - 1.2, yy + rowh / 2, f"rank {r}", ha="right")
        for k in range(acc):
            box(cv, cx0 + k * mb * cell_s, yy, mb * cell_s - 0.5, rowh - 0.5, str(mb), role="neutral", radius=0.5, lw=0.6)
    gy += 14.2
note(LX, Y(gy - 1.0), "Both ranks use one bucket per update.")

# ---- c: one distributed update -------------------------------------------------------------
panel_label(cv, "c", RX, Y(R2))
panel_title(cv, RX + 5.5, Y(R2 + 0.2), "One distributed update")
nx, nw, nh, gap = RX + 1.0, 82.0, 5.6, 3.4
y0 = R2 + 8.0
steps = ["Draw bucket; each rank takes a slice",
         "Microsteps 1 to k-1: loss / 48, no_sync",
         "Last microstep: FP32 gradient sum",
         "Clip global norm to 1; finite check on every rank"]
prev = None
for i, s_ in enumerate(steps):
    yy = Y(y0 + i * (nh + gap) + nh)
    box(cv, nx, yy, nw, nh, s_, role="neutral")
    if prev is not None:
        arrow(cv, (nx + nw / 2, prev), (nx + nw / 2, yy + nh), head=3.6)
    prev = yy
bh = 10.6
yb = Y(y0 + 4 * (nh + gap) - gap + 4.4 + bh)
bwid = 40.0
arrow(cv, (nx + nw / 2, prev), (nx + bwid / 2, yb + bh), head=3.6)
arrow(cv, (nx + nw / 2, prev), (nx + nw - bwid / 2, yb + bh), head=3.6)
box(cv, nx, yb, bwid, bh, "All finite: AdamW step;\nincrement step;\nEMA after step 1000", role="accepted")
box(cv, nx + nw - bwid, yb, bwid, bh, "Any not finite: skip update,\nclear gradients, restore RNG", role="blocked")
note(nx, yb - 2.8, "k = 3, 4 or 6; three skips in a row stop the run.")

rec = save(fig, "fig_training", __file__, seed=0, inputs=[str(CFG_PATH)],
           notes="Panels a to c only. No plotted data; buckets read from the reference configuration.")
print(rec["layout_problems"], rec["size_mm"])
