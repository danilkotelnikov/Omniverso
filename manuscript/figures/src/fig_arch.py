"""fig_arch (main Figure 5): the architecture and its parameter accounting.

Panel d and panel e are computed here: the modules of code/training/models.py are built on the
meta device (no storage is allocated) and every parameter tensor is counted, in the same way as
code/training/tests/test_counts.py. The script stops if a total differs from Parameter Lock v2.
Nothing is written outside manuscript/figures/.
"""
import copy
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True          # importing models.py must not write __pycache__ into code/
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CODE = REPO / "code" / "training"
sys.path.insert(0, str(HERE))

from omni_style import *  # noqa: E402,F401,F403
from omni_style import OUT_DIR  # noqa: E402

sys.path.insert(0, str(CODE))
import torch  # noqa: E402
from models import Autoencoder, FlowDenoiser, parameter_report  # noqa: E402

CFG_PATH = CODE / "configs" / "reference_2gpu.json"
cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))["model"]

# ------------------------------------------------------------------------------------------
# 1. Counts (meta device)
# ------------------------------------------------------------------------------------------
with torch.device("meta"):
    ae = Autoencoder(copy.deepcopy(cfg))
    dn = {}
    for opt in ("every_layer", "every_2", "none"):
        c = copy.deepcopy(cfg)
        c["pair_option"] = opt
        dn[opt] = FlowDenoiser(c)

MODULES = {"Encoder": ae.encoder, "Decoder": ae.decoder, "Denoiser": dn["every_layer"]}
TOTAL = {k: parameter_report(m)["total"] for k, m in MODULES.items()}
AE_TOTAL = parameter_report(ae)["total"]
OPTION_TOTAL = {k: parameter_report(m)["total"] for k, m in dn.items()}

EXPECT = {"Encoder": 127_949_832, "Decoder": 127_923_844, "Denoiser": 153_102_091}
EXPECT_OPT = {"every_layer": 153_102_091, "every_2": 151_258_123, "none": 149_414_155}
for k, v in EXPECT.items():
    assert TOTAL[k] == v, f"{k}: counted {TOTAL[k]:,}, Lock v2 says {v:,}"
assert AE_TOTAL == 255_873_676 == TOTAL["Encoder"] + TOTAL["Decoder"], AE_TOTAL
assert OPTION_TOTAL == EXPECT_OPT, OPTION_TOTAL

CATS = [  # (label, parameter-name leaves), stacking order
    ("Feed-forward", {"ff_in", "ff_out"}),
    ("Attention", {"qkv", "projection"}),
    ("Modulation", {"modulation"}),
    ("Pair stream", {"pair_bias", "pair_mlp", "separation", "separation_to_pair", "chain_pair",
                     "distance_to_pair"}),
    ("Input layers", {"input", "index", "time", "condition"}),
    ("Norms and heads", {"norm1", "norm2", "stack.norm", "coordinate_head", "latent_head",
                         "residue_head"}),
]


def leaf(name: str) -> str:
    k = name.split(".")
    if k[0] == "stack":
        return k[3] if k[1] == "layers" else "stack.norm"
    return k[0]


def leaf_fine(name: str) -> str:
    k = name.split(".")
    if k[0] == "stack" and k[1] == "layers" and k[3] == "pair_mlp":
        return "pair_mlp." + k[4]
    if k[0] == "time":
        return "time." + k[1]
    return leaf(name)


HATCH = {"Modulation": "////"}
PARTS = {m: {c: 0 for c, _ in CATS} for m in MODULES}
FINE = {m: {} for m in MODULES}
for m, mod in MODULES.items():
    for n, p in mod.named_parameters():
        cat = next(c for c, s in CATS if leaf(n) in s)
        PARTS[m][cat] += p.numel()
        FINE[m][leaf_fine(n)] = FINE[m].get(leaf_fine(n), 0) + p.numel()
    assert sum(PARTS[m].values()) == TOTAL[m] == sum(FINE[m].values()), m

PAIR_MLP_PER_LAYER = sum(v for k, v in FINE["Denoiser"].items() if k.startswith("pair_mlp.")) // 14
assert PAIR_MLP_PER_LAYER == 263_424
DELTA = {k: OPTION_TOTAL[k] - OPTION_TOTAL["every_layer"] for k in OPTION_TOTAL}
assert DELTA["every_2"] == -7 * PAIR_MLP_PER_LAYER and DELTA["none"] == -14 * PAIR_MLP_PER_LAYER

# per-block counts must follow the shapes in Parameter Lock v2 section 3
W = cfg["width"]
BLK = {"modulation": cfg["cond_width"] * 6 * W + 6 * W, "qkv": W * 3 * W + 3 * W,
       "projection": W * W + W, "ff_in": W * 8 * W + 8 * W, "ff_out": 4 * W * W + W}
for k, v in BLK.items():
    assert FINE["Encoder"][k] == v * cfg["ae_layers"], k
    assert FINE["Denoiser"][k] == v * cfg["denoiser_layers"], k

# ---- counts table for the notes and the supplementary information ----
DESC = [
    ("input", "Input projection (encoder 169 to 768; decoder and denoiser 11 to 768)"),
    ("index", "Residue-index projection, 256 to 768"),
    ("condition", "Learned constant condition, 256 (encoder and decoder only)"),
    ("time.0", "Time MLP, 512 to 256"), ("time.2", "Time MLP, 256 to 256"),
    ("separation", "Separation embedding, 258 by 128"),
    ("separation_to_pair", "Separation to pair, 128 to 256"),
    ("chain_pair", "Chain embedding, 2 by 256"),
    ("distance_to_pair", "Distance bins to pair, 30 to 256"),
    ("modulation", "Block modulation, 256 to 4608 (six vectors of 768), per block 1,184,256"),
    ("norm1", "Block LayerNorm before attention, 768 (per block 1,536)"),
    ("qkv", "Block QKV, 768 to 2304, per block 1,771,776"),
    ("projection", "Block attention output, 768 to 768, per block 590,592"),
    ("norm2", "Block LayerNorm before feed-forward, 768 (per block 1,536)"),
    ("ff_in", "Block feed-forward in, 768 to 6144, per block 4,724,736"),
    ("ff_out", "Block feed-forward out, 3072 to 768, per block 2,360,064"),
    ("pair_bias", "Block pair bias, 256 to 12, no bias term (per block 3,072)"),
    ("pair_mlp.0", "Pair update LayerNorm, 256 (per update 512)"),
    ("pair_mlp.1", "Pair update 256 to 512 (per update 131,584)"),
    ("pair_mlp.3", "Pair update 512 to 256 (per update 131,328)"),
    ("stack.norm", "Final LayerNorm of the trunk, 768"),
    ("latent_head", "Latent head, 768 to 8 (encoder output; denoiser latent velocity)"),
    ("coordinate_head", "Coordinate head (decoder 768 to 111; denoiser velocity 768 to 3)"),
    ("residue_head", "Residue head, 768 to 21 (decoder only)"),
]
assert set(k for f in FINE.values() for k in f) <= {d[0] for d in DESC}, "undescribed tensor group"
rows = ["| Component | Encoder | Decoder | Denoiser (pair update every layer) |", "|---|---:|---:|---:|"]
for key, d in DESC:
    vals = [FINE[m].get(key, 0) for m in MODULES]
    if any(vals):
        rows.append(f"| {d} | " + " | ".join(f"{v:,}" if v else "0" for v in vals) + " |")
rows.append("| **Total** | " + " | ".join(f"**{TOTAL[m]:,}**" for m in MODULES) + " |")
rows.append(f"| Autoencoder (encoder + decoder) | **{AE_TOTAL:,}** (sum of both columns) | | |")
rows += ["", "| Panel d group | Encoder | Decoder | Denoiser (pair update every layer) | Share of denoiser |", "|---|---:|---:|---:|---:|"]
for cname, _ in CATS:
    rows.append(f"| {cname} | " + " | ".join(f"{PARTS[m][cname]:,}" for m in MODULES)
                + f" | {100 * PARTS['Denoiser'][cname] / TOTAL['Denoiser']:.2f} percent |")
rows.append("| **Total** | " + " | ".join(f"**{TOTAL[m]:,}**" for m in MODULES) + " | 100 percent |")
rows += ["", "| Pair-update option | Pair updates | Denoiser parameters | Change from every layer |", "|---|---|---:|---:|",
         f"| every_layer | all 14 layers | {OPTION_TOTAL['every_layer']:,} | 0 |",
         f"| every_2 | layers 2, 4, 6, 8, 10, 12, 14 | {OPTION_TOTAL['every_2']:,} | {DELTA['every_2']:,} |",
         f"| none | none | {OPTION_TOTAL['none']:,} | {DELTA['none']:,} |"]
OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / "fig_arch.counts.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
(OUT_DIR / "fig_arch.counts.json").write_text(json.dumps(
    {"totals": TOTAL, "autoencoder": AE_TOTAL, "categories": PARTS, "components": FINE,
     "pair_options": OPTION_TOTAL, "pair_update_parameters_per_layer": PAIR_MLP_PER_LAYER,
     "config": cfg}, indent=1), encoding="utf-8")

# ------------------------------------------------------------------------------------------
# 2. Layout helpers (top-down millimetres)
# ------------------------------------------------------------------------------------------
H = 154.0
fig, cv = new_canvas(W_FULL, H)
R = fig.canvas.get_renderer()
PITCH = 3.2
XL, XR, XE = 2.0, 92.0, 176.0      # left column origin, right column origin, right edge (mm)


def Y(t):
    return H - t


def tw(s, bold=False, fs=FS):
    t = cv.text(0, 0, s, fontsize=fs, fontweight="bold" if bold else "normal")
    w = t.get_window_extent(R).width * 25.4 / fig.dpi
    t.remove()
    return w


def node(x, t, w, h, lines, role="learned", dashed=False):
    box(cv, x, Y(t + h), w, h, "", role, dashed=dashed)
    y0 = t + (h - len(lines) * PITCH) / 2 + PITCH / 2
    for i, ln in enumerate(lines):
        s, b = (ln, False) if isinstance(ln, str) else ln
        assert tw(s, b) <= w - 2.2, f"node text too wide: {s!r} {tw(s, b):.1f} > {w - 2.2:.1f}"
        tt = cv.text(x + w / 2, Y(y0 + i * PITCH), s, fontsize=FS, fontweight="bold" if b else "normal",
                     ha="center", va="center", color=TEXT, zorder=3)
        tt._omni_box = (x, Y(t + h), w, h)


def arr(x0, t0, x1, t1, **kw):
    arrow(cv, (x0, Y(t0)), (x1, Y(t1)), **kw)


def lab(x, t, s, ha="left", bold=False, color=TEXT):
    return text(cv, x, Y(t), s, ha=ha, va="center", bold=bold, color=color)


def title(letter, x, t, s):
    panel_label(cv, letter, x, Y(t))
    panel_title(cv, x + 5.5, Y(t + 0.4), s)


# ------------------------------------------------------------------------------------------
# panel a: autoencoder
# ------------------------------------------------------------------------------------------
A = 1.0
title("a", XL, A, "Autoencoder: 169 numbers per residue to 8 and back")
tn, hn = A + 12.0, 14.0
xs = {"in": (2, 24), "enc": (32, 36), "lat": (74, 24), "dec": (104, 36), "out": (146, 30)}
node(xs["in"][0], tn, xs["in"][1], hn, ["Residue", "packet", "169 numbers"], "input")
node(xs["enc"][0], tn, xs["enc"][1], hn, [("Encoder", True), "12 blocks", "width 768, 12 heads"], "learned")
node(xs["lat"][0], tn, xs["lat"][1], hn, [("Latent", True), "8 per residue"], "input")
node(xs["dec"][0], tn, xs["dec"][1], hn, [("Decoder", True), "12 blocks", "width 768, 12 heads"], "learned")
node(xs["out"][0], tn, xs["out"][1], hn, [("Outputs", True), "atom37, 37 × 3", "21 logits"], "input")
for a_, b_ in (("in", "enc"), ("enc", "lat"), ("lat", "dec"), ("dec", "out")):
    xa, wa = xs[a_]
    xb = xs[b_][0]
    arr(xa + wa, tn + hn / 2, xb, tn + hn / 2)
# centred C-alpha goes straight from the packet to the decoder input
xi = xs["in"][0] + xs["in"][1] / 2
xd = xs["dec"][0] + xs["dec"][1] / 2
t_lane = A + 9.4
line(cv, (xi, Y(tn)), (xi, Y(t_lane)))
line(cv, (xi, Y(t_lane)), (xd, Y(t_lane)))
arr(xd, t_lane, xd, tn)
lab((xi + xd) / 2, A + 6.6, "centred C-alpha, 3 numbers; decoder input 3 + 8 = 11", ha="center")
lab(89, tn + hn + 4.0,
    f"Parameters: encoder {TOTAL['Encoder']:,} + decoder {TOTAL['Decoder']:,} = {AE_TOTAL:,}", ha="center")

# ------------------------------------------------------------------------------------------
# panel b: denoiser (left column, 84 mm)
# ------------------------------------------------------------------------------------------
B = A + 33.5
title("b", XL, B, "Denoiser, 14 blocks, two heads")
r2, h2 = B + 12.0, 16.5
wn = [24, 32, 24]
gx = 2.0
xb = [XL, XL + wn[0] + gx, XL + wn[0] + wn[1] + 2 * gx]
cb = [x + w / 2 for x, w in zip(xb, wn)]
node(xb[0], r2, wn[0], h2, [("Input", True), ("projection", True), "11 → 768"], "learned")
node(xb[1], r2, wn[1], h2, [("Pair builder", True), "distance bins", "separation", "chain flag", "→ 256"], "learned")
node(xb[2], r2, wn[2], h2, [("Time", True), ("condition", True), "2 × 256", "→ 256"], "learned")
lab(cb[0], B + 7.4, "state, index", ha="center")
lab(cb[1], B + 7.4, "state, index, chain", ha="center")
lab(cb[2], B + 7.4, "block times", ha="center")
for c_ in cb:
    arr(c_, B + 9.0, c_, r2)
r3, h3 = B + 36.0, 10.5
node(XL, r3, 84, h3, [("14 sequence blocks", True), "width 768, 12 heads of 64, no triangle layers"], "learned")
for c_, s_ in zip(cb, ("768", "pair 256", "cond 256")):
    arr(c_, r2 + h2, c_, r3)
    lab(c_ - 1.4, (r2 + h2 + r3) / 2, s_, ha="right")
r4, h4 = B + 52.0, 12.5
node(XL, r4, 41, h4, [("Velocity head", True), "768 → 3", "coordinates"], "learned")
node(XL + 43, r4, 41, h4, [("Velocity head", True), "768 → 8", "latent"], "learned")
arr(XL + 20.5, r3 + h3, XL + 20.5, r4)
arr(XL + 63.5, r3 + h3, XL + 63.5, r4)

# ------------------------------------------------------------------------------------------
# panel c: sequence block (right column, 84 mm)
# ------------------------------------------------------------------------------------------
xc = XR
title("c", xc, B, "Sequence block, all three networks")
rt, ht = B + 7.5, 12.5
node(xc, rt, 22, ht, ["Sequence", "stream h", "768"], "input")
node(xc + 25, rt, 31, ht, [("Pair update", True), "256 → 512 → 256", "denoiser only"], "learned")
node(xc + 59, rt, 25, ht, [("Modulation", True), "condition 256", "→ 6 × 768"], "learned")
ra, ha_ = B + 27.5, 16.0
node(xc, ra, 62, ha_, [("Attention with pair bias", True), "QKV 768 → 2304, 12 heads of 64",
                       "pair bias 256 → 12 (denoiser)", "output 768 → 768, gated residual"], "learned")
rf, hf = B + 50.0, 12.5
node(xc, rf, 62, hf, [("Gated feed-forward", True), "768 → 6144 → 3072 → 768",
                      "SiLU gate, gated residual"], "learned")
arr(xc + 11, rt + ht, xc + 11, ra)
arr(xc + 40, rt + ht, xc + 40, ra)
lab(xc + 41.5, (rt + ht + ra) / 2, "bias", ha="left")
bus = xc + 59 + 12.5
line(cv, (bus, Y(rt + ht)), (bus, Y(rf + hf / 2)))
arr(bus, ra + ha_ / 2, xc + 62, ra + ha_ / 2)
arr(bus, rf + hf / 2, xc + 62, rf + hf / 2)
lab(bus + 1.6, ra + ha_ / 2 - 3.3, "shift,", ha="left")
lab(bus + 1.6, ra + ha_ / 2, "scale,", ha="left")
lab(bus + 1.6, ra + ha_ / 2 + 3.3, "gate", ha="left")
arr(xc + 31, ra + ha_, xc + 31, rf)
arr(xc + 31, rf + hf, xc + 31, rf + hf + 3.8)
lab(xc + 33, rf + hf + 3.0, "to next block", ha="left")

# ------------------------------------------------------------------------------------------
# panel d: parameter accounting
# ------------------------------------------------------------------------------------------
C = B + 69.0
title("d", XL, C, "Parameters per module")
AXX, AXW = 24.0, 60.0
ax = mm_axes(fig, AXX, Y(C + 27.0), AXW, 19.0)
despine(ax)
ax.spines["left"].set_linewidth(0.5)
ax.spines["bottom"].set_linewidth(0.5)
ax.tick_params(axis="y", length=0, pad=2)
ax.tick_params(axis="x", labelsize=FS_TICK, length=2.0, width=0.5, pad=1.5)
names = list(MODULES)
XMAX = 160.0
for i, m in enumerate(names):
    yy = len(names) - 1 - i
    left = 0.0
    for (cname, _), col in zip(CATS, DATA_COLORS):
        v = PARTS[m][cname] / 1e6
        ax.barh(yy, v, left=left, height=0.74, color=col, edgecolor="white", linewidth=0.5, hatch=HATCH.get(cname))
        wmm = v / XMAX * AXW
        s = f"{v:.1f}"
        if wmm >= tw(s) + 1.4:
            lum = {"#0072B2": "white"}.get(col, TEXT)
            ax.text(left + v / 2, yy, s, ha="center", va="center", fontsize=FS, color=lum)
        left += v
ax.set_xlim(0, XMAX)
ax.set_ylim(-0.55, 2.55)
ax.set_xticks([0, 50, 100, 150])
ax.set_yticks(range(len(names)))
ax.set_yticklabels([f"{m}\n{TOTAL[m]:,}" for m in reversed(names)], fontsize=FS, linespacing=1.15)
ax.set_xlabel("Parameters (millions)", fontsize=FS, labelpad=1.5)
leg_t = C + 37.5
for i, ((cname, _), col) in enumerate(zip(CATS, DATA_COLORS)):
    cx_ = XL + (i % 3) * 28.5
    ct_ = leg_t + (i // 3) * 3.9
    cv.add_patch(FancyBboxPatch((cx_ + 0.3, Y(ct_) - 1.4), 2.8, 2.8, boxstyle="square,pad=0", fc=col, ec="white", lw=0.5, hatch=HATCH.get(cname)))
    lab(cx_ + 4.6, ct_, cname)

# ------------------------------------------------------------------------------------------
# panel e: pair-update options
# ------------------------------------------------------------------------------------------
ex = XR
title("e", ex, C, "Pair-update options")
OPTS = [("every_layer", "Every layer (default)", set(range(1, 15))),
        ("every_2", "Every 2nd layer", set(range(2, 15, 2))),
        ("none", "None", set())]
sq, pitch = 5.0, 6.0
PRESENT = ROLES["learned"][1]
for i, (key, name, on) in enumerate(OPTS):
    t0 = C + 7.8 + i * 10.5
    lab(ex, t0, name)
    s = f"{OPTION_TOTAL[key]:,}" + ("" if key == "every_layer" else f" ({DELTA[key]:,})".replace("-", "−"))
    lab(XE, t0, s, ha="right")
    for j in range(1, 15):
        x_ = ex + (j - 1) * pitch
        cv.add_patch(FancyBboxPatch((x_, Y(t0 + 2.0 + sq)), sq, sq, boxstyle="round,pad=0,rounding_size=0.5",
                                    fc=PRESENT if j in on else "white", ec=PRESENT if j in on else "#8A949F", lw=0.75))
t_idx = C + 7.8 + 2 * 10.5 + 2.0 + sq + 2.6
lab(ex + sq / 2, t_idx, "1", ha="center")
lab(ex + 13 * pitch + sq / 2, t_idx, "14", ha="center")
lab(ex + 6.5 * pitch + sq / 2, t_idx, "layer", ha="center")
t_leg = t_idx + 5.0
cv.add_patch(FancyBboxPatch((ex, Y(t_leg) - 1.5), 3.0, 3.0, boxstyle="round,pad=0,rounding_size=0.5", fc=PRESENT, ec=PRESENT, lw=0.75))
lab(ex + 4.4, t_leg, f"pair update, {PAIR_MLP_PER_LAYER:,} parameters each")
lab(ex, t_leg + 4.0, "In brackets: change from every layer")
H_USED = t_leg + 4.0 + 1.5
assert H_USED <= H, (H_USED, H)

rec = save(fig, "fig_arch", __file__, seed=None,
           inputs=[str(CODE / "models.py"), str(CFG_PATH),
                   str(CODE / "tests" / "test_counts.py"),
                   str(REPO / "documentation" / "Engine" / "11 Parameter Lock v2.md")],
           notes="Panels d and e: parameter counts computed on the meta device from code/training/models.py; "
                 "totals asserted equal to Parameter Lock v2. Panels a-c are schematics.")
print("saved", rec["size_mm"], "layout problems:", rec["layout_problems"], "bottom used", H_USED)
