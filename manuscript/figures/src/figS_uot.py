"""Supplementary plate: contact plans, unbalanced transport, debiased comparison, placement metrics.

Full-system design. Every quantity is computed here from the worked examples of
documentation/Engine/00 Mathematical Foundations.md section 11 and 00 Overview.md section 7
(and the epitope example of fig-09 panel C). Nothing is fitted or simulated.
178 mm wide, 7 pt text. Panel f uses the BioRender (Leo) art `interface_contact` (schematic) with vector labels.
"""
from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

import matplotlib._mathtext as _mt
from omni_style import *  # noqa: F401,F403
from omni_assets import place, size_px  # noqa: E402

_mt.SHRINK_FACTOR = 0.8      # mathtext scripts at 80 percent of the base size (default 70)

REPO = Path(__file__).resolve().parents[3]
EQ = 7.5


# ---- calculation ---------------------------------------------------------------------------
def kl(u, v):
    """Generalised KL, sum(u log(u/v) - u + v), with 0 log 0 = 0."""
    u, v = np.asarray(u, float).ravel(), np.asarray(v, float).ravel()
    t = np.where(u > 0, u * np.log(np.where(u > 0, u, 1.0) / v), 0.0)
    return float(np.sum(t - u + v))


mu_R = mu_E = np.array([0.5, 0.5])
C = np.array([[0.0, 2.0], [2.0, 0.0]])
G = np.array([[0.4, 0.0], [0.0, 0.3]])
rho, eps = 1.0, 0.1
row, col = G.sum(1), G.sum(0)
kl_row, kl_col = kl(row, mu_R), kl(col, mu_E)
kl_ref = kl(G, np.outer(mu_R, mu_E))
cost = float((G * C).sum())
terms = [("cost", cost), ("row KL", rho * kl_row), ("column KL", rho * kl_col), ("entropic", eps * kl_ref)]
total = sum(v for _, v in terms)
assert np.allclose(row, [0.4, 0.3]) and np.allclose(col, [0.4, 0.3])
assert f"{kl_row:.5f}" == "0.05749" and f"{kl_ref:.4f}" == "0.5427"
assert [f"{v:.5f}" for _, v in terms] == ["0.00000", "0.05749", "0.05749", "0.05427"]
assert f"{total:.5f}" == "0.16926"
mass = float(G.sum())            # 0.7 transported, 0.3 unmatched in each unit-mass marginal
assert abs(mass - 0.7) < 1e-12 and abs((1 - row.sum()) - 0.3) < 1e-12
corr = lambda m_a, m_b, e=eps: e / 2 * (m_a - m_b) ** 2
assert abs(corr(1.0, 0.8) - 0.002) < 1e-12
n_ov, n_ep_only, n_ct_only = 6, 4, 2
n_epi, n_con = n_ov + n_ep_only, n_ov + n_ct_only         # 10 and 8
prec, cov = n_ov / n_con, n_ov / n_epi
f1 = 2 * n_ov / (2 * n_ov + n_ep_only + n_ct_only)
assert abs(f1 - 2 * prec * cov / (prec + cov)) < 1e-12 and f"{f1:.3f}" == "0.667"
assert (prec, cov) == (0.75, 0.6)

# ---- layout --------------------------------------------------------------------------------
W, H = W_FULL, 169.5
fig, cv = new_canvas(W, H)
T = lambda t: H - t          # distance from the top edge -> canvas y
XL, XR = 2.0, 91.0           # column origins (85 mm columns, 4 mm gutter)
R1, R2, R3, R4 = 0.0, 37.0, 85.5, 134.0
DASH = dict(dashed=True)     # full-system component


def title(letter, x, t, s):
    panel_label(cv, letter, x, T(t + 0.3))
    panel_title(cv, x + 5.5, T(t + 0.6), s)


# ---- a: three objects -------------------------------------------------------------------------
title("a", XL, R1, "Three contact objects keep separate identifiers")
legend_roles(cv, 150, T(R1 + 2.4), [("optional", "full system", True)], size=4.2)
xs = [2, 38.5, 75, 111.5, 148]
bw, bh, bt = 28, 10.5, 6.2
box(cv, xs[0], T(bt + bh), bw, bh, "Antigen A,\nepitope E,\nfixed context F", role="input", **DASH)
box(cv, xs[1], T(bt + bh), bw, bh, "Learned contact\n$C_{\\mathrm{pred}}$", role="learned", **DASH)
box(cv, xs[2], T(bt + bh), bw, bh, "Initialisation\n$\\Gamma^{(0)}\\geq0$", role="optional", **DASH)
box(cv, xs[3], T(bt + bh), bw, bh, "UOT solver\n(log domain)", role="neutral", **DASH)
box(cv, xs[4], T(bt + bh), bw, bh, "Accepted plan\n$\\Gamma^{\\star}_{\\mathrm{UOT}}$", role="accepted", **DASH)
ym = T(bt + bh / 2)
arrow(cv, (xs[0] + bw, ym), (xs[1], ym))
arrow(cv, (xs[1] + bw, ym), (xs[2], ym), dashed=True)
arrow(cv, (xs[2] + bw, ym), (xs[3], ym))
arrow(cv, (xs[3] + bw, ym), (xs[4], ym))
ct, ch = 19.4, 7.6
box(cv, xs[1], T(ct + ch), bw, ch, "Attention bias\nreads $C_{\\mathrm{pred}}$", role="neutral", **DASH)
box(cv, xs[4], T(ct + ch), bw, ch, "Condition, guide,\nevaluate", role="neutral", **DASH)
arrow(cv, (xs[1] + bw / 2, T(bt + bh)), (xs[1] + bw / 2, T(ct)))
arrow(cv, (xs[4] + bw / 2, T(bt + bh)), (xs[4] + bw / 2, T(ct)))
text(cv, xs[4] - 2.5, T(ct + ch / 2), "Accepted plan stores residual,\ntolerance and cost digest", ha="right", color=TEXT2)
text(cv, 2, T(31.2), "Contact-first factorisation", color=TEXT2)
text(cv, 37, T(31.2),
     r"$p_\theta(X\mid A,E,F)=\int p_\theta(X\mid\Gamma,F)\,p_\theta(\Gamma\mid A,E,F)\,\mathrm{d}\Gamma$", fs=EQ)
text(cv, 101, T(31.2), "Prediction, initialisation and optimiser\nresult retain separate identifiers.", color=TEXT2)

# ---- b: candidate plan and marginals ----------------------------------------------------------
b0 = R2
title("b", XL, b0, "Candidate plan and its marginals")
text(cv, 1.5, T(b0 + 6.4), r"outline: reference $\mu=(0.5, 0.5)$; fill: plan marginal", color=TEXT2)
cell, gx, gt = 9, 20, b0 + 11.8
for i in range(2):
    for j in range(2):
        v = G[i, j]
        a = 0.6 * v / 0.4
        face = tuple(1 - a * (1 - c) for c in (0.0, 0.447, 0.698))     # white -> Okabe-Ito blue
        cv.add_patch(Rectangle((gx + j * cell, T(gt + (i + 1) * cell)), cell, cell, fc=face, ec=LINE, lw=0.75, zorder=2))
        text(cv, gx + j * cell + cell / 2, T(gt + i * cell + 3.0), f"{v:.1f}", ha="center", bold=True)
        text(cv, gx + j * cell + cell / 2, T(gt + i * cell + 6.6), f"C={C[i, j]:.0f}", ha="center", color=TEXT2)
for j in range(2):
    text(cv, gx + j * cell + cell / 2, T(gt - 2.4), f"$E_{j + 1}$", ha="center")
for i in range(2):
    text(cv, gx - 2, T(gt + i * cell + cell / 2), f"$R_{i + 1}$", ha="right")
rx, rs = gx + 2 * cell + 5, 30.0                                 # row-bar origin and mm per unit mass
for i in range(2):
    yc = T(gt + i * cell + cell / 2)
    cv.add_patch(Rectangle((rx, yc - 2.2), rs * mu_R[i], 4.4, fc="white", ec=LINE, lw=0.75, zorder=2))
    cv.add_patch(Rectangle((rx, yc - 2.2), rs * row[i], 4.4, fc=OI["blue"], ec=OI["blue"], lw=0.75, zorder=3))
    text(cv, rx + rs * 0.5 + 1.5, yc, f"{row[i]:.1f}")
text(cv, rx, T(gt - 2.4), f"rows = ({row[0]:.1f}, {row[1]:.1f})")
cs, ctop = 14.0, gt + 2 * cell + 2.0
for j in range(2):
    xc = gx + j * cell + cell / 2
    cv.add_patch(Rectangle((xc - 2.2, T(ctop + cs * mu_E[j])), 4.4, cs * mu_E[j], fc="white", ec=LINE, lw=0.75, zorder=2))
    cv.add_patch(Rectangle((xc - 2.2, T(ctop + cs * col[j])), 4.4, cs * col[j], fc=OI["blue"], ec=OI["blue"], lw=0.75, zorder=3))
    text(cv, xc, T(ctop + cs * 0.5 + 2.4), f"{col[j]:.1f}", ha="center")
tx = 40
for k, s_ in enumerate((f"columns = ({col[0]:.1f}, {col[1]:.1f})", f"each marginal KL = {kl_row:.5f}",
                        f"matched mass {mass:.1f}", f"unmatched {1 - row.sum():.1f} per side")):
    text(cv, tx, T(ctop + 1.8 + 3.7 * k), s_)

# ---- c: objective decomposition -----------------------------------------------------------------
title("c", XR, b0, "Objective terms of the candidate")
text(cv, XR + 17, T(b0 + 6.8), r"$\rho=1,\ \varepsilon=0.1$", color=TEXT2)
ax = mm_axes(fig, XR + 17, T(b0 + 32.5), 50, 22)
labels = ["cost", "row KL", "column KL", "entropic", "total"]
starts, lens, run = [], [], 0.0
for _, v in terms:
    starts.append(run); lens.append(v); run += v
starts.append(0.0); lens.append(total)
ypos = np.arange(5)[::-1]
for k in range(5):
    colr = OI["blue"] if k == 4 else OI["sky"]
    ax.barh(ypos[k], lens[k], left=starts[k], height=0.62, color=colr, ec=LINE, lw=0.5, zorder=3)
    ax.text(starts[k] + lens[k] + 0.004, ypos[k], f"{lens[k]:.5f}", va="center", ha="left", fontsize=FS, color=TEXT)
for k in range(3):                                   # connectors between running totals
    ax.plot([starts[k] + lens[k]] * 2, [ypos[k] - 0.31, ypos[k + 1] + 0.31], color=LINE, lw=0.5, zorder=2)
ax.plot([total, total], [ypos[3] - 0.31, ypos[4] + 0.31], color=LINE, lw=0.5, zorder=2)
ax.set_yticks(ypos); ax.set_yticklabels(labels)
ax.set_xlim(0, 0.2); ax.set_xticks([0, 0.05, 0.10, 0.15, 0.20]); ax.set_xticklabels(["0", "0.05", "0.10", "0.15", "0.20"])
ax.set_ylim(-0.6, 4.6)
ax.set_xlabel("dimensionless objective contribution", labelpad=2)
despine(ax)
ax.patch.set_alpha(0)
text(cv, XR + 1, T(b0 + 43.5),
     r"$\langle\Gamma,C\rangle+\rho\,\mathrm{KL}(\Gamma_1|\mu_R)+\rho\,\mathrm{KL}(\Gamma_2|\mu_E)"
     r"+\,\varepsilon\,\mathrm{KL}(\Gamma|\mu_R\otimes\mu_E)$", fs=EQ, color=TEXT2)

# ---- d: two lanes ----------------------------------------------------------------------------
d0 = R3
title("d", XL, d0, "A contact lane and a comparison lane")
lw_, lh, lg = 25, 10.5, 5
lx = [2, 2 + lw_ + lg, 2 + 2 * (lw_ + lg)]
text(cv, 2, T(d0 + 7.0), "Contact lane: antibody to epitope", color=TEXT2)
t1 = d0 + 9.0
box(cv, lx[0], T(t1 + lh), lw_, lh, "RE cost\n$C_{RE}$", role="input", **DASH)
box(cv, lx[1], T(t1 + lh), lw_, lh, "Contact plan\n$\\Gamma^{\\star}_{\\mathrm{UOT}}$", role="accepted", **DASH)
box(cv, lx[2], T(t1 + lh), lw_, lh, "Consumers\ncondition, guide,\nevaluate", role="neutral", **DASH)
for k in range(2):
    arrow(cv, (lx[k] + lw_, T(t1 + lh / 2)), (lx[k + 1], T(t1 + lh / 2)))
text(cv, 2, T(d0 + 22.6), "Comparison lane: one common space", color=TEXT2)
t2 = d0 + 24.6
box(cv, lx[0], T(t2 + lh), lw_, lh, "Common space\n$\\alpha,\\beta$ on $\\mathcal{Z}$", role="input", **DASH)
box(cv, lx[1], T(t2 + lh), lw_, lh, "Cross + self OT\none symmetric cost", role="neutral", **DASH)
box(cv, lx[2], T(t2 + lh), lw_, lh, "Debiased report\n$S_{\\varepsilon,\\rho}(\\alpha,\\beta)$", role="accepted", **DASH)
for k in range(2):
    arrow(cv, (lx[k] + lw_, T(t2 + lh / 2)), (lx[k + 1], T(t2 + lh / 2)))
text(cv, 2, T(d0 + 39.6),
     r"$S_{\varepsilon,\rho}(\alpha,\beta)=\mathrm{OT}(\alpha,\beta)-\frac{1}{2}\mathrm{OT}(\alpha,\alpha)"
     r"-\frac{1}{2}\mathrm{OT}(\beta,\beta)+\frac{\varepsilon}{2}\left(\mathfrak{m}(\alpha)-\mathfrak{m}(\beta)\right)^{2}$", fs=EQ)
text(cv, 2, T(d0 + 44.2), "The two lanes use different declared costs.", bold=True)

# ---- e: mass correction -----------------------------------------------------------------------
e0 = R3
title("e", XR, e0, "The mass term is quadratic in the mass gap")
ax = mm_axes(fig, XR + 14, T(e0 + 36), 56, 25)
m_b = np.linspace(0.4, 1.6, 241)
ax.plot(m_b, corr(1.0, m_b), color=OI["blue"], lw=1.25)
ax.plot([0.8], [corr(1.0, 0.8)], "o", color=OI["vermillion"], ms=4.5, zorder=4, clip_on=False)
ax.annotate("mass correction:\n$0.1(1.0-0.8)^2/2=0.002$", xy=(0.8, 0.002), xytext=(1.0, 0.0135),
            fontsize=EQ, color=TEXT, ha="center", va="center",
            arrowprops=dict(arrowstyle="-|>", color=LINE, lw=0.75, shrinkA=1, shrinkB=3))
ax.set_xlim(0.4, 1.6); ax.set_ylim(0, 0.02)
ax.set_xticks([0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6]); ax.set_yticks([0, 0.01, 0.02])
ax.set_yticklabels(["0", "0.01", "0.02"])
ax.set_xlabel(r"mass $\mathfrak{m}(\beta)$ with $\mathfrak{m}(\alpha)=1.0$, $\varepsilon=0.1$", labelpad=2)
ax.set_ylabel("correction", labelpad=2)
despine(ax)
ax.patch.set_alpha(0)

# ---- f: literal contact set and placement metrics ---------------------------------------------
f0 = R4
title("f", XL, f0, "Placement metrics use a literal contact set")
ax0, aw = 16.0, 34.0                                  # BioRender art `interface_contact` (schematic)
apw, aph = size_px("interface_contact")
ah = aw * aph / apw
a_top = f0 + 9.2
place(cv, "interface_contact", ax0, T(a_top + ah), aw)
fx = lambda f: ax0 + f * aw                           # art fractions -> mm
fy = lambda f: T(a_top + f * ah)
text(cv, ax0 - 1.5, fy(0.50), "antibody\nresidues", ha="right")
text(cv, ax0 + aw + 1.5, fy(0.50), "antigen\nresidues", ha="left")
text(cv, fx(0.38), T(f0 + 7.6), "residue membership", ha="center")
arrow(cv, (fx(0.38), T(f0 + 9.2)), (fx(0.38), fy(0.31)), color=TEXT, head=3.2)
text(cv, fx(0.504), T(a_top + ah + 2.9), r"atom distance $<d_c$", ha="center")
line(cv, (fx(0.504), T(a_top + ah + 1.2)), (fx(0.504), fy(0.505)), color=TEXT, lw=0.5)
u, bx = 7.0, 72.0                                    # mm per residue, left edge
bar_h = 4.6
t_b1, t_b2 = f0 + 11.0, f0 + 20.0
text(cv, bx, T(t_b1 - 2.0), f"requested epitope: {n_epi} residues", color=TEXT2)
text(cv, bx, T(t_b2 - 2.0), f"contacted antigen residues: {n_con}", color=TEXT2)
segs = [(bx, n_ep_only, OI["sky"], t_b1), (bx + u * n_ep_only, n_ov, OI["green"], t_b1),
        (bx + u * n_ep_only, n_ov, OI["green"], t_b2), (bx + u * (n_ep_only + n_ov), n_ct_only, OI["orange"], t_b2)]
for x_, n_, c_, t_ in segs:
    cv.add_patch(Rectangle((x_, T(t_ + bar_h)), u * n_, bar_h, fc=c_, ec=LINE, lw=0.75, zorder=2))
    text(cv, x_ + u * n_ / 2, T(t_ + bar_h / 2), str(n_), ha="center", bold=True)
for k, (c_, s_) in enumerate(((OI["green"], f"{n_ov} overlap"), (OI["sky"], f"{n_ep_only} epitope only"),
                              (OI["orange"], f"{n_ct_only} contact only"))):
    ly = f0 + 9.4 + 3.8 * k
    cv.add_patch(Rectangle((150, T(ly + 1.5)), 3.0, 3.0, fc=c_, ec=LINE, lw=0.75))
    text(cv, 154.4, T(ly), s_)
text(cv, bx, T(f0 + 27.6), f"precision {n_ov}/{n_con} = {prec:.2f}, coverage {n_ov}/{n_epi} = {cov:.2f}", color=TEXT)
text(cv, bx, T(f0 + 31.6), rf"$\mathrm{{EpiF1}}=2\cdot{n_ov}/({2 * n_ov}+{n_ep_only}+{n_ct_only})={f1:.3f}$", fs=EQ, color=TEXT)

rec = save(fig, "figS_uot", __file__, seed=None, inputs=[
    str(REPO / "documentation/figures/prompts/fig-10-contact-uot.md"),
    str(REPO / "documentation/figures/prompts/fig-09-antigen-interface.md"),
    str(REPO / "documentation/Engine/00 Mathematical Foundations.md"),
    str(REPO / "documentation/Engine/00 Overview.md"),
    str(REPO / "manuscript/figures/assets/biorender/interface_contact.png"),
], notes="Full-system design. All values calculated in the script from the worked examples; no data fitted. Panel f art is schematic.")
print(rec["layout_problems"], rec["size_mm"])
