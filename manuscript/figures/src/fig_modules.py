"""fig_modules (main Figure 7): the six modules of the full system, as one schematic.

Schematic only: nothing here is a result or a quantity. Full-system modules have dashed outlines; the
base-model generator, which they use, has a solid outline. Grey boxes are inputs and outputs.
Third-party art (BioRender, Leo; see assets/biorender/PROVENANCE.json) is drawn through omni_assets in
panels a (antigen with epitope and contact cue), b (visible domain, masked-target domain, mask overlay)
and e (schematic pose thumbnails).

Sources: manuscript/sections/207 to 212 and manuscript/ledger/fig_modules-brief.md. The script asserts that
the four head names and the solver outcomes it draws agree with sections 207 and 212.
"""
from pathlib import Path

import matplotlib._mathtext as _mt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon
from PIL import Image, ImageDraw

from omni_style import *  # noqa: F401,F403
from omni_assets import load, mask_overlay, place, pose, size_px  # noqa: E402

_mt.SHRINK_FACTOR = 0.8      # mathtext scripts at 80 percent of the base size (default 70)

REPO = Path(__file__).resolve().parents[3]
SECT = REPO / "manuscript" / "sections"

# ---- text the figure draws from the sections: check it ------------------------------------------
s207 = (SECT / "207-conditioning-and-jepa.md").read_text(encoding="utf-8")
s212 = (SECT / "212-selection-and-decisions.md").read_text(encoding="utf-8")
HEADS = ["contact", "complex", "comparative maturation", "generic polyspecificity"]
assert f"The four heads are {HEADS[0]}, {HEADS[1]}, {HEADS[2]} and {HEADS[3]}" in s207, \
    "head names differ from section 207"
OUTCOMES = ["returns one of four outcomes", "proved equal to it", "proved upper bound and the relative gap",
            "no feasible set of size", "the budget ends with neither an incumbent nor a proof",
            "cannot report infeasibility"]
assert all(p in s212 for p in OUTCOMES), "solver outcomes differ from section 212"

# ---- layout (mm; t is measured downwards from the top edge) ---------------------------------------
H = 169.4
fig, cv = new_canvas(W_FULL, H)
R = fig.canvas.get_renderer()
X0, X1 = 1.5, 176.5
LP = 2.85
PADY = 1.9
TITLE = 4.4
GAP = 1.8

PROP = ROLES["optional"]
NEUT = ROLES["neutral"]
BASE = ROLES["accepted"]


def nh(n):
    return n * LP + PADY


def Y(t):
    return H - t


def tw(s, bold=False):
    t = cv.text(0, 0, s, fontsize=FS, fontweight="bold" if bold else "normal")
    w = t.get_window_extent(R).width / fig.dpi * 25.4
    t.remove()
    return w


def lw_(lines):
    return max(tw(s.lstrip("*"), s.startswith("*")) for s in lines)


KIND = {  # kind -> (fill, edge, dashed, line width)
    "full": (*PROP, True, 0.75),                    # full-system module: amber, dashed
    "base": (*BASE, False, 1.3),                    # base-model generator: teal, solid, heavier
    "io": (*NEUT, False, 0.75),                     # input or output: grey, solid
    "refuse": (NEUT[0], PROP[1], True, 0.75),       # typed refusal: grey fill, dashed amber edge
}


def rbox(x, y, w, h, kind):
    fc, ec, dashed, lw = KIND[kind]
    cv.add_patch(FancyBboxPatch((x + 1.5, y + 1.5), w - 3, h - 3, boxstyle="round,pad=1.5,rounding_size=1.5",
                                fc=fc, ec=ec, lw=lw, ls=(0, (3, 2)) if dashed else "-", zorder=2))


def node(x, t, w, h, lines, kind="full"):
    """Box with centred lines ('*' = bold). (x, t) is the top-left corner; returns the width."""
    y = Y(t) - h
    if w is None:
        w = lw_(lines) + 3.4
    rbox(x, y, w, h, kind)
    n = len(lines)
    for i, s in enumerate(lines):
        tt = cv.text(x + w / 2, y + h / 2 + ((n - 1) / 2 - i) * LP, s.lstrip("*"), fontsize=FS, ha="center",
                     va="center", color=TEXT, fontweight="bold" if s.startswith("*") else "normal", zorder=3)
        tt._omni_box = (x, y, w, h)
    return w


def head(letter, x, t, title):
    panel_label(cv, letter, x, Y(t) + 0.3)
    panel_title(cv, x + 4.3, Y(t), title)


def note(x, ty, s, ha="left", color=TEXT2):
    return text(cv, x, Y(ty), s, ha=ha, va="center", color=color)


def gate_symbol(xc, yc, r=3.2):
    cv.add_patch(Circle((xc, yc), r, fc=PROP[0], ec=PROP[1], lw=0.75, ls=(0, (3, 2)), zorder=2))
    cv.add_patch(Circle((xc, yc), 0.95, fc=PROP[1], ec=PROP[1], lw=0.5, zorder=3))


def hatch_swatch(x, y, w, h):
    """Key patch drawn like omni_assets.mask_overlay (same colour, alpha, hatch)."""
    import matplotlib as mpl
    with mpl.rc_context({"hatch.linewidth": 0.4}):
        p = Polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], closed=True)
    p.set(facecolor=(0.086, 0.125, 0.165, 0.35), edgecolor=(0.086, 0.125, 0.165, 0.75), hatch="////", linewidth=0.4,
          zorder=3)
    cv.add_patch(p)


def place_array(arr, x, y, w, zorder=2.2):
    ph, pw = arr.shape[:2]
    h = w * ph / pw
    xl, yl = cv.get_xlim(), cv.get_ylim()
    cv.imshow(arr, extent=(x, x + w, y, y + h), origin="upper", aspect="auto", interpolation="antialiased",
              zorder=zorder)
    cv.set_xlim(xl)
    cv.set_ylim(yl)


# ---- the neutral domain used in b: one asset, drawn twice -----------------------------------------
VHH = "vhh_domain"
VW, VH = size_px(VHH)
MASK_POLY = [(270, 20), (500, 20), (500, 215), (270, 215)]       # the middle loop, in asset pixels


def masked_only_array():
    a = load(VHH)
    m = Image.new("L", (VW, VH), 0)
    ImageDraw.Draw(m).polygon(MASK_POLY, fill=255)
    a[..., 3] = (a[..., 3].astype(float) * np.array(m) / 255.0).astype(np.uint8)
    return a


def domain(x, y, hgt, ghost=False):
    """Domain art, bottom-left (x, y), height hgt mm, masked region hatched. ghost: pale, masked region at full strength."""
    w = hgt * VW / VH
    if ghost:
        place(cv, VHH, x, y, w, alpha=0.30, zorder=2.1)
        place_array(masked_only_array(), x, y, w, zorder=2.2)
    else:
        place(cv, VHH, x, y, w, zorder=2.1)
    mask_overlay(cv, VHH, x, y, w, MASK_POLY, zorder=2.6)
    return w


t = 1.0
# legend (top right, on the title row of a)
lg = [("base", "base model"), ("full", "full system")]
xl_ = X1 - sum(5.0 + 1.6 + tw(s) for _, s in lg) - 4.0
for k, s in lg:
    fc, ec, dashed, lw = KIND[k]
    cv.add_patch(FancyBboxPatch((xl_, Y(t) - 3.8), 5.0, 3.8, boxstyle="round,pad=0,rounding_size=0.6", fc=fc, ec=ec,
                                lw=lw, ls=(0, (3, 2)) if dashed else "-"))
    text(cv, xl_ + 5.0 + 1.6, Y(t) - 1.9, s, va="center")
    xl_ += 5.0 + 1.6 + tw(s) + 4.0

# =================================================================================================
# a: antigen conditioning
# =================================================================================================
head("a", X0, t, "Contact-plan antigen conditioning")
RA = 2 * nh(2) + 2.0
ta = t + TITLE
yca = Y(ta) - RA / 2                       # centre line of the rank
AH = 11.6                                  # antigen art height
AW = AH * size_px("antigen_epitope")[0] / size_px("antigen_epitope")[1]
t1, t2 = "Antigen structure", "+ requested epitope"
wbox = 2.2 + AW + 1.6 + max(tw(t1), tw(t2)) + 2.0
rbox(X0, yca - RA / 2, wbox, RA, "io")
place(cv, "antigen_epitope", X0 + 2.2, yca - AH / 2, AW, zorder=2.2)
# contact cue: three dotted stubs with a dot end on the epitope patch
for fx, fy in ((0.80, 0.62), (0.86, 0.46), (0.82, 0.31)):
    px_, py_ = X0 + 2.2 + fx * AW, yca - AH / 2 + fy * AH
    cv.plot([px_, px_ + 1.3], [py_, py_], color=TEXT, lw=0.5, ls=(0, (1.5, 1.2)), zorder=3, solid_capstyle="butt")
    cv.add_patch(Circle((px_, py_), 0.42, fc=TEXT, ec=TEXT, lw=0.3, zorder=3.1))
xt_ = X0 + 2.2 + AW + 1.6 + max(tw(t1), tw(t2)) / 2
for i_, s_ in enumerate((t1, t2)):
    tt = cv.text(xt_, yca + (0.5 - i_) * LP, s_, fontsize=FS, ha="center", va="center", color=TEXT, zorder=3)
    tt._omni_box = (X0, yca - RA / 2, wbox, RA)
xe = X0 + wbox + 4.0
we = node(xe, ta + RA / 2 - nh(2) / 2, None, nh(2), ["*Residue", "*encoder"])
arrow(cv, (X0 + wbox, yca), (xe, yca))
xp = xe + we + 8.0
plan = ["*Predicted contact plan", "soft, antibody to epitope"]
chem = ["*Epitope chemistry", "charge, polarity, geometry"]
wp = max(lw_(plan), lw_(chem)) + 3.4
yp = yca + (nh(2) + 2.0) / 2
yc_ = yca - (nh(2) + 2.0) / 2
node(xp, Y(yp + nh(2) / 2), wp, nh(2), plan)
node(xp, Y(yc_ + nh(2) / 2), wp, nh(2), chem)
xm = xe + we + 4.0
line(cv, (xe + we, yca), (xm, yca))
line(cv, (xm, yp), (xm, yc_))
arrow(cv, (xm, yp), (xp, yp))
arrow(cv, (xm, yc_), (xp, yc_))
xm2 = xp + wp + 4.0
xg = xm2 + 3.0 + 3.2
line(cv, (xp + wp, yp), (xm2, yp))
line(cv, (xp + wp, yc_), (xm2, yc_))
line(cv, (xm2, yp), (xm2, yc_))
arrow(cv, (xm2, yca), (xg - 3.2, yca))
gate_symbol(xg, yca)
note(xg, ta + RA / 2 - 3.2 - 1.9, "gate", ha="center", color=TEXT)
xgen = xg + 3.2 + 4.0
wgen = node(xgen, ta + RA / 2 - nh(2) / 2, None, nh(2), ["*Base-model", "*generator"], "base")
arrow(cv, (xg + 3.2, yca), (xgen, yca))
note(xgen + wgen + 3.0, ta + RA / 2 - LP / 2, "No global antigen")
note(xgen + wgen + 3.0, ta + RA / 2 + LP / 2, "embedding route.")

# =================================================================================================
# b: Interface-JEPA
# =================================================================================================
tb = ta + RA + GAP
head("b", X0, tb, "Interface-JEPA predicts masked latents")
kw_ = tw("masked units")
hatch_swatch(X1 - kw_ - 6.0, Y(tb) - 3.6, 4.2, 3.4)
note(X1, tb + 1.9, "masked units", ha="right", color=TEXT)
RB1 = 12.0
tb1 = tb + TITLE
yb1 = Y(tb1) - RB1 / 2
vh = 10.4
vw = vh * VW / VH
cap = ["Visible interface", "context"]
wctx = 2.2 + vw + 1.8 + lw_(cap) + 2.0
rbox(X0, Y(tb1) - RB1, wctx, RB1, "io")
domain(X0 + 2.2, yb1 - vh / 2, vh)
for i_, s_ in enumerate(cap):
    tt = cv.text(X0 + 2.2 + vw + 1.8 + lw_(cap) / 2, yb1 + (0.5 - i_) * LP, s_, fontsize=FS, ha="center",
                 va="center", color=TEXT, zorder=3)
    tt._omni_box = (X0, Y(tb1) - RB1, wctx, RB1)
enc = ["*Online", "*encoder"]
pred = ["*Predictor", "masked units"]
cmp_ = ["*Compare in latent space", "predicted vs target latent"]
w_enc, w_pred, w_cmp = lw_(enc) + 3.4, lw_(pred) + 3.4, lw_(cmp_) + 3.4
g1 = 18.0
xo = X0 + wctx + g1
xpr = xo + w_enc + g1
xcm = xpr + w_pred + g1
for x_, w_, ls_ in ((xo, w_enc, enc), (xpr, w_pred, pred), (xcm, w_cmp, cmp_)):
    node(x_, tb1 + (RB1 - nh(2)) / 2, w_, nh(2), ls_)
arrow(cv, (X0 + wctx, yb1), (xo, yb1))
arrow(cv, (xo + w_enc, yb1), (xpr, yb1))
arrow(cv, (xpr + w_pred, yb1), (xcm, yb1))
# rank 2: four heads under the online encoder, masked target to the right
tb2 = tb1 + RB1 + 4.2
RB2 = nh(3)
hw = max(lw_(["*Comparative", "*maturation"]), lw_(["*Generic", "*polyspecificity"])) + 3.4
hg = 2.4
hx = [X0 + i * (hw + hg) for i in range(4)]
ybus = Y(tb1 + RB1 + 2.1)
line(cv, (xo + w_enc / 2, Y(tb1 + RB1)), (xo + w_enc / 2, ybus))
line(cv, (hx[0] + hw / 2, ybus), (hx[3] + hw / 2, ybus))
for x_, name in zip(hx, HEADS):
    parts = name.split(" ", 1)
    parts[0] = parts[0].capitalize()
    lines_ = [f"*{p}" for p in parts]
    ht_ = tb2 + (RB2 - nh(2)) / 2
    node(x_, ht_, hw, nh(2), lines_)
    arrow(cv, (x_ + hw / 2, ybus), (x_ + hw / 2, Y(ht_)))
tgl = ["*Target encoder", "moving average,", "no gradient"]
wtg = lw_(tgl) + 3.4
xtg = xcm + w_cmp - wtg
node(xtg, tb2, wtg, RB2, tgl)
arrow(cv, (xtg + wtg / 2, Y(tb2)), (xtg + wtg / 2, Y(tb1 + (RB1 + nh(2)) / 2)))
cap2 = ["masked native", "target"]
th_ = 9.6
tw_ = th_ * VW / VH
xta = xtg - 5.0 - lw_(cap2) - 1.6 - tw_
domain(xta, Y(tb2 + RB2 / 2) - th_ / 2, th_, ghost=True)
for i_, s_ in enumerate(cap2):
    text(cv, xta + tw_ + 1.6, Y(tb2 + RB2 / 2) + (0.5 - i_) * LP, s_, va="center", color=TEXT)
arrow(cv, (xta + tw_ + 1.6 + lw_(cap2) + 0.8, Y(tb2 + RB2 / 2)), (xtg, Y(tb2 + RB2 / 2)))
note(X0, tb2 + RB2 + 2.0, "Pair binding and affinity: separate assay heads")

# =================================================================================================
# c: guidance and sequential Monte Carlo
# =================================================================================================
tc = tb2 + RB2 + 2.0 + 1.6 + GAP
head("c", X0, tc, "Guided steps and particle resampling")
HC = nh(3)
tc1 = tc + TITLE
cs = [(["*Base-model", "*generator", "state at time $u$"], "base"),
      (["*Clean-endpoint", "*estimate"], "full"),
      (["*Utility gradient", "on the estimate"], "full"),
      (["*Metric + MGDA", "common direction,", "trust-radius cap"], "full"),
      (["*Weighted", "*particles", ""], "full")]
cw = [lw_(ls_) + 3.4 for ls_, _ in cs]
cw[4] = max(cw[4], 24.0)
cg = (X1 - 48.0 - X0 - sum(cw)) / 4
xs, x_ = [], X0
for w_ in cw:
    xs.append(x_)
    x_ += w_ + cg
ycc = Y(tc1) - HC / 2
for (ls_, k_), x_, w_ in zip(cs, xs, cw):
    node(x_, tc1, w_, HC, ls_, k_)
for i in range(4):
    arrow(cv, (xs[i] + cw[i], ycc), (xs[i + 1], ycc))
for i, r in enumerate([1.4, 0.45, 0.95, 0.4, 1.15, 0.55]):       # schematic weights, not data
    cv.add_patch(Circle((xs[4] + 4.3 + i * (cw[4] - 8.6) / 5, Y(tc1) - HC + 2.3), r, fc=PROP[1], ec=PROP[1], lw=0.5,
                        zorder=3))
xr = xs[4] + cw[4]
cv.add_patch(FancyArrowPatch((xr, ycc - 2.2), (xr, ycc + 2.2), arrowstyle="-|>,head_length=2.75,head_width=1.4",
                             mutation_scale=1, lw=0.75, color=LINE, connectionstyle="arc3,rad=1.6", shrinkA=0,
                             shrinkB=0, zorder=1))
note(xr + 5.5, tc1 + HC / 2 - LP / 2, "resample when a few")
note(xr + 5.5, tc1 + HC / 2 + LP / 2, "weights dominate")

# =================================================================================================
# d: maturation
# =================================================================================================
td = tc1 + HC + GAP
head("d", X0, td, "Maturation restarts from a corrupted parent")
td1 = td + TITLE
HT = nh(1)
HM = nh(3)
tm = td1 + HT + 3.0
dn = [(["*Parent", "sequence + structure", "encoded with masks"], "io"),
      (["*Partial", "*corruption", "to re-entry $u$*"], "full"),
      (["*Guided", "*solving", "from $u$* to data"], "full"),
      (["*Hard decoding", "context restored"], "full"),
      (["*Accept", "*or reject"], "full")]
dw = [lw_(ls_) + 3.4 for ls_, _ in dn]
dg = 8.5
xd, x_ = [], X0
for w_ in dw:
    xd.append(x_)
    x_ += w_ + dg
cen = lambda i: xd[i] + dw[i] / 2
for (ls_, k_), x_, w_ in zip(dn, xd, dw):
    node(x_, tm, w_, HM, ls_, k_)
ymd = Y(tm) - HM / 2
for i in range(4):
    arrow(cv, (xd[i] + dw[i], ymd), (xd[i + 1], ymd))
bc = ["*Budget controller"]
bg = ["*Base-model generator"]
wbc, wbg = lw_(bc) + 3.4, lw_(bg) + 3.4
node(cen(1) - wbc / 2, td1, wbc, HT, bc)
cg_ = max(cen(2), cen(1) + wbc / 2 + 2.0 + wbg / 2)       # centre of the generator box (kept clear of the controller)
node(cg_ - wbg / 2, td1, wbg, HT, bg, "base")
arrow(cv, (cen(1), Y(td1 + HT)), (cen(1), Y(tm)))
arrow(cv, (cen(2), Y(td1 + HT)), (cen(2), Y(tm))) if cg_ - wbg / 2 <= cen(2) <= cg_ + wbg / 2 else None
note(X0, td1 + HT / 2, "requested mutations $k$")
arrow(cv, (X0 + tw("requested mutations $k$") + 1.2, Y(td1 + HT / 2)), (cen(1) - wbc / 2, Y(td1 + HT / 2)))
# master clock bar under the corruption and solving steps; the pin marks the re-entry point u*
bx0, bx1 = xd[1], xd[2] + dw[2]
BH = 3.8
yb = Y(tm + HM + 2.0 + BH / 2)
cv.add_patch(FancyBboxPatch((bx0, yb - BH / 2), bx1 - bx0, BH, boxstyle="square,pad=0", fc=NEUT[0], ec=NEUT[1], lw=0.75,
                            zorder=2))
cv.add_patch(FancyBboxPatch((cen(1), yb - BH / 2), bx1 - cen(1), BH, boxstyle="square,pad=0", fc=PROP[0], ec=PROP[1],
                            lw=0.75, zorder=3))
line(cv, (cen(1), Y(tm + HM)), (cen(1), yb - BH / 2 - 0.4), lw=1.0, color=TEXT)
text(cv, bx0 + 1.2, yb, "noise", fs=6.0, color=TEXT2)
text(cv, cen(1) + 1.2, yb, "$u$*", fs=6.0, color=TEXT)
text(cv, bx1 - 1.2, yb, "data", fs=6.0, ha="right", color=TEXT2)
text(cv, bx1 + 3.0, yb, "master clock $u$", color=TEXT2)

# =================================================================================================
# e: judging and the specificity panel
# =================================================================================================
te = tm + HM + 2.0 + BH + GAP
head("e", X0, te, "Pose judging and the specificity panel")
tag = "Liability, MHC-II and glycan checks"
wtag = tw(tag) + 4.0
rbox(X1 - wtag, Y(te) - 3.9, wtag, 3.9, "io")
text(cv, X1 - wtag / 2, Y(te) - 1.95, tag, ha="center", va="center")
te1 = te + TITLE
H2 = nh(2)
TWa = 5.6                                          # antigen width in a thumbnail
POSES = [(0.62, 0.00, 90), (0.62, 0.13, 80), (0.62, -0.13, 100), (0.54, 0.30, 60), (0.54, -0.30, 120),
         (0.46, 0.22, 25), (0.48, -0.22, 155)]      # (dx, dy, angle): hand-set arrangements, not predictions
TPW, TPH, TPP = 8.8, 7.0, 9.8                       # thumbnail width, height, pitch
ty0 = te1 + H2 + 1.0                               # top of the band
lane1 = [(["Candidate", "and antigen"], "io"),
         (["*Co-folding ensemble", "fixed seeds"], "full"),
         (["*Pose clusters", "largest cluster is selected"], "full"),
         (["*Reranker", "in one cluster"], "full"),
         (["Selected pose", "with pose score"], "io")]
wp0 = 1.95 * TWa + 0.4
groups = [wp0, 3 * TPP - (TPP - TPW), 5 * TPP - (TPP - TPW) + 2.6, 2 * TPP - (TPP - TPW), TPW]
cwid = [max(lw_(ls_) + 3.4, g_ + 2.0) for (ls_, _), g_ in zip(lane1, groups)]
cwid[4] = max(cwid[4], TPW + 2.0 + lw_(["schematic", "poses"]) + 2.0 + 1.0)
eg = (X1 - X0 - sum(cwid)) / 4
xe5, x_ = [], X0
for w_ in cwid:
    xe5.append(x_)
    x_ += w_ + eg
ye1 = Y(te1) - H2 / 2
for (ls_, k_), x_, w_ in zip(lane1, xe5, cwid):
    node(x_, te1, w_, H2, ls_, k_)
for i in range(4):
    arrow(cv, (xe5[i] + cwid[i], ye1), (xe5[i + 1], ye1))
bandy = Y(ty0 + TPH)                               # bottom of the thumbnails


def frame(xa, xb, bold):
    cv.add_patch(FancyBboxPatch((xa - 0.6, bandy - 0.5), xb - xa + 1.2, TPH + 1.0,
                                boxstyle="round,pad=0.3,rounding_size=0.8", fc="white",
                                ec=PROP[1] if bold else NEUT[1], lw=1.2 if bold else 0.6, zorder=1.5))


def thumbs(xs_, idx):
    for k, p_ in enumerate(idx):
        dx, dy, ang = POSES[p_]
        pose(cv, "antigen_epitope", "vhh_domain", xs_ + k * TPP, bandy + (TPH - TWa * 0.965) / 2, TWa, dx, dy, ang,
             dom_h=0.95, zorder=2.0)
    return xs_ + len(idx) * TPP - (TPP - TPW)


def centred(i, width):
    return xe5[i] + (cwid[i] - width) / 2


x_ = centred(0, wp0)                                # candidate and antigen: two separate objects
frame(x_, x_ + wp0, False)
pose(cv, "antigen_epitope", "vhh_domain", x_ + 0.2, bandy + (TPH - TWa * 0.965) / 2, TWa, 1.12, 0.0, 0, dom_h=0.95,
     zorder=2.0)
x_ = centred(1, groups[1])                          # ensemble: three different arrangements
frame(x_, thumbs(x_, [0, 3, 4]), False)
xa_ = centred(2, groups[2])                         # clusters: the larger is selected, a smaller one is not
frame(xa_, thumbs(xa_, [0, 1, 2]), True)
xb_ = xa_ + 3 * TPP - (TPP - TPW) + 2.6
frame(xb_, thumbs(xb_, [5, 6]), False)
x_ = centred(3, groups[3])                          # reranker: arrangements inside the selected cluster
frame(x_, thumbs(x_, [0, 1]), True)
x_ = xe5[4] + 1.0                                   # selected pose
frame(x_, thumbs(x_, [0]), True)
for i_, s_ in enumerate(("schematic", "poses")):
    text(cv, x_ + TPW + 2.0, bandy + TPH / 2 + (0.5 - i_) * LP, s_, va="center", color=TEXT2)
# lane 2: signed panel, oracle, two losses, thresholds
te2 = ty0 + TPH + 1.4
sg = ["Signed panel", "required tier", "forbidden tier"]
orc = ["*Pair-specific", "*oracle", "candidate × member"]
lr, lf = ["Required-miss loss $\\ell_r$"], ["Forbidden-hit loss $\\ell_f$"]
thr = ["*Thresholds", "fixed on calibration", "cohort first"]
H3 = nh(3)
hl = nh(1)
wl = max(lw_(lr), lw_(lf)) + 3.4
ws = [lw_(sg) + 3.4, lw_(orc) + 3.4, wl, lw_(thr) + 3.4]
g2 = (X1 - X0 - sum(ws)) / 3
x2, x_ = [], X0
for w_ in ws:
    x2.append(x_)
    x_ += w_ + g2
ym2 = Y(te2) - H3 / 2
node(x2[0], te2, ws[0], H3, sg, "io")
node(x2[1], te2, ws[1], H3, orc)
arrow(cv, (x2[0] + ws[0], ym2), (x2[1], ym2))
ytl, ybl = ym2 + hl / 2 + 0.65, ym2 - hl / 2 - 0.65
node(x2[2], Y(ytl + hl / 2), wl, hl, lr, "io")
node(x2[2], Y(ybl + hl / 2), wl, hl, lf, "io")
xf = x2[1] + ws[1] + g2 * 0.45
line(cv, (x2[1] + ws[1], ym2), (xf, ym2))
line(cv, (xf, ytl), (xf, ybl))
arrow(cv, (xf, ytl), (x2[2], ytl))
arrow(cv, (xf, ybl), (x2[2], ybl))
xm3 = x2[2] + wl + g2 * 0.45
line(cv, (x2[2] + wl, ytl), (xm3, ytl))
line(cv, (x2[2] + wl, ybl), (xm3, ybl))
line(cv, (xm3, ytl), (xm3, ybl))
node(x2[3], te2, ws[3], H3, thr)
arrow(cv, (xm3, ym2), (x2[3], ym2))

# =================================================================================================
# f: portfolio selection with typed refusals
# =================================================================================================
tf = te2 + H3 + GAP
head("f", X0, tf, "Portfolio selection and typed refusals")
tf1 = tf + TITLE
fc_ = [(["Candidates scored", "in several worlds"], "io"),
       (["*Cautious utility", "entropic, KL ball,", "Wasserstein"], "full"),
       (["*Per-candidate", "*gates", ""], "full"),
       (["*Integer programme", "exactly $N$, self-risk,", "collision, format"], "full")]
fw = [lw_(ls_) + 3.4 for ls_, _ in fc_]
fw[2] = max(fw[2], 22.0)
fg = 11.0
xf_, x_ = [], X0
for w_ in fw:
    xf_.append(x_)
    x_ += w_ + fg
yf1 = Y(tf1) - H3 / 2
for (ls_, k_), x_, w_ in zip(fc_, xf_, fw):
    node(x_, tf1, w_, H3, ls_, k_)
for i in range(3):
    arrow(cv, (xf_[i] + fw[i], yf1), (xf_[i + 1], yf1))
cx, cy = xf_[2] + fw[2] / 2, Y(tf1 + H3) + 2.6        # funnel glyph for the gate filter
cv.add_patch(Polygon([(cx - 3.0, cy + 1.3), (cx + 3.0, cy + 1.3), (cx + 0.6, cy - 0.3), (cx + 0.6, cy - 1.5),
                      (cx - 0.6, cy - 1.5), (cx - 0.6, cy - 0.3)], closed=True, fc=PROP[1], ec=PROP[1], lw=0.5,
                     zorder=3))
outs = [("full", ["*OPTIMAL", "set returned, bound proved equal"]),
        ("full", ["*FEASIBLE_WITH_GAP", "set returned, with proved bound"]),
        ("refuse", ["*INFEASIBLE_PORTFOLIO", "no set, proof of no feasible set"]),
        ("refuse", ["*UNKNOWN", "no set, budget ended, no proof"])]
ow = (X1 - X0 - 3 * 3.2) / 4
assert all(lw_(ls_) + 3.0 <= ow for _, ls_ in outs), [lw_(ls_) for _, ls_ in outs]
to = tf1 + H3 + 4.4
xo_ = [X0 + i * (ow + 3.2) for i in range(4)]
ip_c = xf_[3] + fw[3] / 2
ybus = Y(tf1 + H3 + 2.2)
line(cv, (ip_c, Y(tf1 + H3)), (ip_c, ybus))
line(cv, (xo_[0] + ow / 2, ybus), (xo_[3] + ow / 2, ybus))
for i, (k, ls_) in enumerate(outs):
    node(xo_[i], to, ow, H2, ls_, k)
    arrow(cv, (xo_[i] + ow / 2, ybus), (xo_[i] + ow / 2, Y(to)))
bottom = to + H2
print("content bottom (mm from top):", round(bottom, 2), "canvas H:", H)

rec = save(fig, "fig_modules", __file__, seed=None,
           inputs=[str(SECT / n) for n in ("207-conditioning-and-jepa.md", "208-guidance-and-smc.md",
                                          "209-maturation.md", "210-judging-and-specificity.md",
                                          "211-liability-immunogenicity-glycans.md",
                                          "212-selection-and-decisions.md")]
           + [str(REPO / "manuscript" / "ledger" / "fig_modules-brief.md")],
           notes="Schematic of the six modules of the full system. BioRender (Leo) art in panels a, b, e. "
                 "No data are plotted and no quantity is calculated.")
print(rec["layout_problems"], rec["size_mm"], rec["outputs"]["png"]["file"])
