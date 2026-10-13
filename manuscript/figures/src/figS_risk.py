"""Supplementary plate: ambiguity families, entropic reweighting, exact-size selection, pair losses, gates.

178 mm wide, 7 pt. Every plotted quantity is computed here from the worked examples of
documentation/Engine/00 Mathematical Foundations.md sections 12 and 13 (also 00 Overview.md
sections 8 and 9) and from the signed-loss example of Engine/07 section 3. Nothing is fitted.
"""
from itertools import combinations
from pathlib import Path

import numpy as np

import matplotlib._mathtext as _mt
from omni_style import *  # noqa: F401,F403

_mt.SHRINK_FACTOR = 0.8      # mathtext scripts at 80 percent of the base size (default 70)

REPO = Path(__file__).resolve().parents[3]

# ---- calculation ---------------------------------------------------------------------------
pi = np.array([0.5, 0.5])
U = np.array([0.9, 0.3])
eta = 2.0
Z = float((pi * np.exp(-eta * U)).sum())
U_ent = -np.log(Z) / eta
nu_star = pi * np.exp(-eta * U) / Z
klf = lambda n, p: float(np.sum(n * np.log(n / p)))
mean_star = float((nu_star * U).sum())
penalty = klf(nu_star, pi) / eta
assert f"{U_ent:.3f}" == "0.515" and [f"{v:.3f}" for v in nu_star] == ["0.231", "0.769"]
assert f"{mean_star:.3f}" == "0.439" and f"{penalty:.3f}" == "0.076"
assert abs(mean_star + penalty - U_ent) < 1e-12                  # entropic identity
nu_ex = np.array([0.28, 0.72])                                     # feasible reweighting of the KL-ball example
assert f"{klf(nu_ex, pi):.3f}" == "0.100" and f"{float(nu_ex @ U):.3f}" == "0.468"

# coverage example (three candidates, two targets, equal weights)
P = {"A": np.array([0.8, 0.1]), "B": np.array([0.2, 0.7]), "C": np.array([0.5, 0.5])}
w = np.array([1.0, 1.0])
Fcov = lambda s: float(sum(w * np.log(1 + sum((P[k] for k in s), np.zeros(2)))))
assert f"{Fcov('B'):.3f}" == "0.713" and f"{Fcov('A'):.3f}" == "0.683"
assert f"{Fcov('AB') - Fcov('A'):.3f}" == "0.598"
pairs = {"".join(c): Fcov(c) for c in combinations("ABC", 2)}
assert [f"{pairs[k]:.3f}" for k in ("AB", "AC", "BC")] == ["1.281", "1.303", "1.319"]
gain = lambda p_j, S: np.log(1 + p_j / (1 + S))                   # per-target gain of adding B
assert abs(sum(gain(P["B"][j], P["A"][j]) for j in range(2)) - (Fcov("AB") - Fcov("A"))) < 1e-12

# signed-loss example (Engine/07 section 3)
l_f = float(np.dot([0.5, 0.3, 0.2], [0, 1, 1]))
l_r = float(np.dot([0.7, 0.3], [0, 1]))
assert (round(l_f, 10), round(l_r, 10)) == (0.5, 0.3)

# ---- layout --------------------------------------------------------------------------------
W, H = W_FULL, 167.5
fig, cv = new_canvas(W, H)
T = lambda t: H - t
XL, XR = 2.0, 91.0           # left edge of the left and right column (mm); column width 85


def title(letter, x, t, s):
    panel_label(cv, letter, x, T(t))
    panel_title(cv, x + 5.5, T(t + 0.3), s)


def tbox(x, t, w_, h_, s, role="neutral", dashed=False, bold=False):
    return box(cv, x, T(t + h_), w_, h_, s, role=role, dashed=dashed, bold=bold)


# ---- a: three families -----------------------------------------------------------------------
title("a", XL, 0.6, "Three ambiguity families")
fam = [("Entropic penalty", ["finite worlds, fixed $\\eta$", "differentiable"], "learned", False,
        [r"$U_{\mathrm{ent}}=-\frac{1}{\eta}\log\sum_j\pi_j\exp(-\eta U_j)$"]),
       ("Hard KL ball", [r"radius $\delta$, dual chooses $\lambda$", "finite worlds"], "neutral", False,
        [r"$\min_{\nu}\ \sum_j\nu_jU_j$", r"subject to $\mathrm{KL}(\nu|\pi)\leq\delta$"]),
       ("Wasserstein ball", [r"ground cost $c_W$, radius $\rho_W$", "offline stress"], "optional", True,
        [r"$\inf_{Q}\ \mathrm{E}_Q[U]$", r"subject to $W_{c_W}(Q,\widehat{P})\leq\rho_W$"])]
fw = 54.6
fx = [XL + k * (fw + 4.7) for k in range(3)]
a0 = 6.5
for (name, lines, role, dashed, formulas), x_ in zip(fam, fx):
    tbox(x_, a0, fw, 24.0, "", role=role, dashed=dashed)
    text(cv, x_ + fw / 2, T(a0 + 3.2), name, ha="center", bold=True)
    for k, s_ in enumerate(lines):
        text(cv, x_ + fw / 2, T(a0 + 7.2 + 3.4 * k), s_, ha="center")
    ys = [a0 + 17.2] if len(formulas) == 1 else [a0 + 15.9, a0 + 21.0]
    for y_, f_ in zip(ys, formulas):
        text(cv, x_ + fw / 2, T(y_), f_, ha="center")

# ---- b: two-world reweighting -------------------------------------------------------------------
r2 = 33.5
title("b", XL, r2, "Entropic reweighting of two worlds")
ax = mm_axes(fig, XL + 10, T(r2 + 32), 50, 24)
xs_ = np.array([0.0, 1.0]); bw_ = 0.32
ax.bar(xs_ - bw_ / 2 - 0.01, pi, bw_, color=ROLES["neutral"][0], ec=LINE, lw=0.75, zorder=3)
ax.bar(xs_ + bw_ / 2 + 0.01, nu_star, bw_, color=OI["orange"], ec=LINE, lw=0.75, zorder=3)
for x0_, vals in ((-bw_ / 2 - 0.01, pi), (bw_ / 2 + 0.01, nu_star)):
    for j in range(2):
        ax.text(xs_[j] + x0_, vals[j] + 0.03, f"{vals[j]:.3f}", ha="center", va="bottom", fontsize=FS_TICK)
ax.set_xlim(-0.55, 1.55); ax.set_ylim(0, 1.0)
ax.set_xticks(xs_); ax.set_xticklabels([f"world {j + 1}\n$U={U[j]:.1f}$" for j in range(2)])
ax.set_yticks([0, 0.5, 1.0]); ax.set_yticklabels(["0", "0.5", "1.0"])
ax.set_ylabel("weight")
despine(ax); ax.patch.set_alpha(0)
lx = XL + 64.5
for k, (fc, lab) in enumerate(((ROLES["neutral"][0], r"Reference $\pi$"), (OI["orange"], r"Adversarial $\nu^{\star}$"))):
    cv.add_patch(plt.Rectangle((lx, T(r2 + 8.6 + 4.2 * k) - 1.3), 3.2, 2.6, fc=fc, ec=LINE, lw=0.75))
    text(cv, lx + 4.6, T(r2 + 8.6 + 4.2 * k), lab)
text(cv, lx, T(r2 + 19.5), r"$\eta=2$", color=TEXT)
text(cv, lx, T(r2 + 23.4), rf"$U_{{\mathrm{{ent}}}}\approx{U_ent:.3f}$")
text(cv, lx, T(r2 + 27.6), f"= mean {mean_star:.3f}", color=TEXT2)
text(cv, lx, T(r2 + 31.0), f"+ KL penalty {penalty:.3f}", color=TEXT2)

# ---- c: penalty and ball cap the shift -----------------------------------------------------------
title("c", XR, r2, "Penalty and ball both limit the shift")
ax = mm_axes(fig, XR + 11, T(r2 + 32), 66, 24)
v2 = np.linspace(0.5 + 1e-9, 1 - 1e-9, 400)
nus = np.stack([1 - v2, v2], 1)
mean_u = nus @ U
pen = mean_u + (nus * np.log(nus / pi)).sum(1) / eta
ax.plot(v2, mean_u, color=LINE, lw=1.0, ls=(0, (3, 2)), zorder=2)
ax.plot(v2, pen, color=OI["blue"], lw=1.25, zorder=3)
ax.plot([nu_star[1]], [U_ent], "o", color=OI["vermillion"], ms=4.5, zorder=5)
ax.plot([nu_star[1]], [mean_star], "D", color=OI["vermillion"], mfc="white", ms=4.2, zorder=5)
ax.plot([nu_ex[1]], [float(nu_ex @ U)], "s", color=OI["green"], ms=4.2, zorder=5)
ax.set_xlim(0.5, 1.0); ax.set_ylim(0.25, 1.2)
ax.set_xticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0]); ax.set_yticks([0.3, 0.5, 0.7])
ax.set_xlabel(r"weight on world 2, $\nu_2$"); ax.set_ylabel("utility")
despine(ax); ax.patch.set_alpha(0)
lx0, lt0 = XR + 14, r2 + 9.2
items = [(dict(color=LINE, lw=1.0, ls=(0, (3, 2))), "mean utility", 0, 0),
         (dict(color=OI["blue"], lw=1.25), r"mean + KL/$\eta$", 0, 1),
         (dict(color=OI["vermillion"], marker="o", ms=4.5), f"entropic {U_ent:.3f}", 0, 2),
         (dict(color=OI["vermillion"], marker="D", mfc="white", ms=4.2), rf"mean at $\nu^{{\star}}$ {mean_star:.3f}", 1, 0),
         (dict(color=OI["green"], marker="s", ms=4.2), rf"KL ball {float(nu_ex @ U):.3f}", 1, 1)]
for sty, lab, col, rw in items:
    xx, yy = lx0 + 31 * col, T(lt0 + 3.8 * rw)
    if "marker" in sty:
        cv.plot([xx + 2.5], [yy], ls="", **sty)
    else:
        cv.plot([xx, xx + 5], [yy, yy], **sty)
    text(cv, xx + 7, yy, lab)
text(cv, lx0 + 31 + 7, T(lt0 + 3.8 * 2), r"$\delta\approx0.100$", color=TEXT2)

# ---- d: diminishing returns --------------------------------------------------------------------
r3 = 74.5
title("d", XL, r3, "Marginal gain falls as coverage grows")
text(cv, XL + 0.5, T(r3 + 6.6), r"$p_j$ for targets 1, 2:  " +
     "  ".join(f"{k} ({P[k][0]:.1f}, {P[k][1]:.1f})" for k in "ABC"), color=TEXT2)
ax = mm_axes(fig, XL + 11, T(r3 + 31.5), 70, 21)
S = np.linspace(0, 1.4, 200)
for j, (c_, nm) in enumerate(((OI["blue"], "Target 1"), (OI["vermillion"], "Target 2"))):
    ax.plot(S, gain(P["B"][j], S), color=c_, lw=1.25, ls="-" if j == 0 else (0, (4, 2)))
    ax.plot([0], [gain(P["B"][j], 0)], "o", color=c_, mfc="white", ms=4.5, zorder=4, clip_on=False)
    ax.plot([P["A"][j]], [gain(P["B"][j], P["A"][j])], "o", color=c_, ms=4.5, zorder=4)
    ax.text(1.4, gain(P["B"][j], 1.4) + 0.025, nm, color=c_, ha="right", va="bottom", fontsize=FS)
ax.set_xlim(0, 1.4); ax.set_ylim(0, 0.6)
ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4]); ax.set_xticklabels(["0", "0.2", "0.4", "0.6", "0.8", "1.0", "1.2", "1.4"])
ax.set_yticks([0, 0.2, 0.4, 0.6]); ax.set_yticklabels(["0", "0.2", "0.4", "0.6"])
ax.set_xlabel("existing target coverage $S$"); ax.set_ylabel("gain of B")
despine(ax); ax.patch.set_alpha(0)
text(cv, XL + 40, T(r3 + 12.0), f"open marks: B alone, {Fcov('B'):.3f}", color=TEXT2)
text(cv, XL + 40, T(r3 + 15.6), f"filled marks: B after A, {Fcov('AB') - Fcov('A'):.3f}", color=TEXT2)
text(cv, XL + 0.5, T(r3 + 43.4), "Pair scores, $N=2$: " + ",  ".join(f"{{{k[0]},{k[1]}}} {pairs[k]:.3f}" for k in ("AB", "AC", "BC")), color=TEXT2)

# ---- e: exact-size selector ----------------------------------------------------------------------
title("e", XR, r3, "Exact-size selection under hard filters")
text(cv, XR + 2, T(r3 + 8.6), r"$F_{\mathrm{cov}}(\mathcal{B})=\sum_j w_j\log\left(1+\sum_{X\in\mathcal{B}}p_j(X)\right)$", fs=7.5)
bx_, bw2 = XR + 2, 78
tbox(bx_, r3 + 13, bw2, 8, r"Exact size $|\mathcal{B}|=N$, set before scoring", role="neutral")
tbox(bx_, r3 + 24.5, bw2, 9.5, "Hard feasibility\nself-risk · collision · format · assembly", role="neutral")
tbox(bx_, r3 + 37, bw2, 12, "Solver status\nOPTIMAL · FEASIBLE_WITH_GAP\nINFEASIBLE_PORTFOLIO · UNKNOWN", role="neutral")
arrow(cv, (bx_ + bw2 / 2, T(r3 + 21)), (bx_ + bw2 / 2, T(r3 + 24.5)))
arrow(cv, (bx_ + bw2 / 2, T(r3 + 34)), (bx_ + bw2 / 2, T(r3 + 37)))

# ---- f: signed losses ---------------------------------------------------------------------------
r4 = 125.0
bw3, gp = 24.0, 6.5
cx = [XL + k * (bw3 + gp) for k in range(3)]
title("f", XL, r4, "Pair-specific signed losses for one candidate")
tbox(cx[1], r4 + 6, bw3, 8.5, "Signed panel $\\Pi$\nrequired · forbidden", role="neutral")
tbox(cx[2], r4 + 6, bw3, 8.5, "Generic PSR\nseparate field", role="neutral")
rr = r4 + 18.5
tbox(cx[0], rr, bw3, 10, "Candidate $X$\nconstruct fixed", role="input")
tbox(cx[1], rr, bw3, 10, "Pair oracle\nassay-mapped", role="learned")
tbox(cx[2], rr, bw3, 10, "Signed losses\n$\\ell_r$ · $\\ell_f$", role="neutral")
arrow(cv, (cx[1] + bw3 / 2, T(r4 + 14.5)), (cx[1] + bw3 / 2, T(rr)))
for k in range(2):
    arrow(cv, (cx[k] + bw3, T(rr + 5)), (cx[k + 1], T(rr + 5)))
text(cv, XL + 0.5, T(rr + 14.2), "Worked example, 3 forbidden and 2 required:", color=TEXT2)
text(cv, XL + 0.5, T(rr + 18.0), rf"$\ell_f=0.3+0.2={l_f:.1f}$,   $\ell_r={l_r:.1f}$", color=TEXT2)

# ---- g: calibration, export and gate separation -----------------------------------------------------
gx = [XR + k * (bw3 + gp) for k in range(3)]
title("g", XR, r4, "Calibration, export and gate separation")
g1, g2, g3 = r4 + 6, r4 + 17.0, r4 + 31.0
tbox(gx[0], g1, bw3, 9.5, "$P_{cal}$\nfix thresholds", role="input")
tbox(gx[1], g1, bw3, 9.5, "F-COV\nboth UCL ≤ 0.20", role="neutral")
tbox(gx[2], g1, bw3, 9.5, "Panel export", role="accepted")
tbox(gx[0], g2, bw3, 12, "Delivered panels\n400 designs", role="input")
tbox(gx[1], g2, bw3, 12, "F-SET\nFDP UCL ≤ 0.30\n$\\Delta D_{80}$ LCL ≥ 0.05", role="neutral")
tbox(gx[2], g2, bw3, 12, "Optional\ndiversification", role="optional", dashed=True)
for k in range(2):
    arrow(cv, (gx[k] + bw3, T(g1 + 4.75)), (gx[k + 1], T(g1 + 4.75)))
arrow(cv, (gx[0] + bw3, T(g2 + 6)), (gx[1], T(g2 + 6)))
arrow(cv, (gx[1] + bw3, T(g2 + 6)), (gx[2], T(g2 + 6)), dashed=True)
tbox(gx[0], g3, bw3, 9.5, "$P_{gen}$\nlater cohort", role="input")
text(cv, gx[1] + 0.5, T(g3 + 2.8), "gaps to $P_{gen}$ are reported;", color=TEXT2)
text(cv, gx[1] + 0.5, T(g3 + 6.6), "they do not feed F-COV", color=TEXT2)

rec = save(fig, "figS_risk", __file__, seed=None, inputs=[
    str(REPO / "documentation/figures/prompts/fig-11-risk-portfolio.md"),
    str(REPO / "documentation/Engine/00 Mathematical Foundations.md"),
    str(REPO / "documentation/Engine/00 Overview.md"),
    str(REPO / "documentation/Engine/07 Cross-Reactivity Coverage-Gap Instrument.md"),
], notes="Values computed in the script from worked examples; no data fitted.")
print(rec["layout_problems"], rec["size_mm"])
