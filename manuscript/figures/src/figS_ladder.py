"""Supplementary plate: fixed-horizon record, a decision from it, a sequential trace, the two regimes.

178 mm wide, 7 pt. Computed here, never typed in:
  - the one-sided beta-quantile (Clopper-Pearson) upper endpoint for n = 200, alpha = 0.05;
  - the capital path E_t = product of the factors 1.2, 0.8, 1.1.
Sources: Engine/00 Mathematical Foundations section 16, Engine/00 Overview section 11.
"""
import numpy as np
from scipy.stats import beta

from omni_style import *

plt.rcParams["mathtext.cal"] = "Arial:italic"      # \mathcal letters set as italic: the sans font has no script face

H = 115.0
fig, cv = new_canvas(W_FULL, H)
XL, XR, CW = 2.0, 91.0, 85.0
T = lambda t: H - t                                 # t: mm from the top


def head(x, t, letter, title):
    panel_label(cv, letter, x, T(t))
    panel_title(cv, x + 5.5, T(t + 0.3), title)


def node(x, y, w, h, title, sub="", role="neutral"):
    """Box with a bold title and normal sub-lines, both centred; overflow is checked by save()."""
    box(cv, x, y, w, h, role=role)
    nt, ns = title.count("\n") + 1, (sub.count("\n") + 1 if sub else 0)
    lh = 3.2
    top = y + h / 2 + (nt + ns) * lh / 2
    t1 = cv.text(x + w / 2, top, title, fontsize=FS, fontweight="bold", ha="center", va="top", color=TEXT,
                 linespacing=1.15, zorder=3)
    t1._omni_box = (x, y, w, h)
    if sub:
        t2 = cv.text(x + w / 2, top - nt * lh - 0.2, sub, fontsize=FS, ha="center", va="top", color=TEXT2,
                     linespacing=1.15, zorder=3)
        t2._omni_box = (x, y, w, h)


def clean(ax):
    ax.set_facecolor("none")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


# ================================================================== a: the fixed-horizon record
head(XL, 0.6, "a", "The fixed-horizon record is complete before outcomes")
rows = [
    (r"$\mathcal{P}_k$", "population", "frozen-generator set"),
    (r"$\mathcal{U}_k$", "independent unit", "antibody domain"),
    (r"$n_k$", "terminal count", "200 domains"),
    (r"$T_k$", "statistic", "domain failure rate"),
    (r"$I_k$", "uncertainty", "one-sided exact bound"),
    (r"$\alpha_k$", "error level", "0.05"),
    (r"$\tau_k$", "threshold + direction", "upper bound ≤ 0.10"),
    (r"$\mathcal{M}_{\mathrm{mult},k}$", "multiplicity", "registered correction"),
]
rh = 4.6
tp = H - 6.6                     # top of the table box
hd = 5.6
bot = tp - hd - rh * len(rows) - 1.2
box(cv, XL, bot, CW, tp - bot, role="neutral")
cx = (XL + 2.0, XL + 17.0, XL + 48.5)
for x, s in zip(cx, ("field", "meaning", "chirality-rate example")):
    text(cv, x, tp - 3.0, s, bold=True)
line(cv, (XL + 1.5, tp - hd), (XL + CW - 1.5, tp - hd), color=LINE, lw=0.6)
for i, (sym, name, ex) in enumerate(rows):
    y = tp - hd - rh * (i + 0.5)
    text(cv, cx[0], y, sym)
    text(cv, cx[1], y, name)
    text(cv, cx[2], y, ex, color=TEXT2)
    if i < len(rows) - 1:
        line(cv, (XL + 1.5, y - rh / 2), (XL + CW - 1.5, y - rh / 2), color=GRID, lw=0.5)
A_BOTTOM = bot

# ================================================================== b: worked decision
head(XR, 0.6, "b", "A point estimate below the ceiling can still miss it")
n, alpha, ceiling, k0 = 200, 0.05, 0.10, 18
ks = np.arange(0, 31)
upper = np.array([beta.ppf(1 - alpha, k + 1, n - k) for k in ks])      # k < n for every k shown
est = ks / n
assert abs(est[k0] - 0.09) < 1e-12 and round(upper[k0], 3) == 0.131
K_CLEAR = int(max(k for k in range(0, 60) if beta.ppf(1 - alpha, k + 1, n - k) <= ceiling))
assert K_CLEAR == 12                                                 # stated in the caption
AX_X, AX_Y, AX_W, AX_H = XR + 12.0, A_BOTTOM + 8.5, 66.0, 30.0
ax = mm_axes(fig, AX_X, AX_Y, AX_W, AX_H)
clean(ax)
ax.plot(ks, upper, color=OI["vermillion"], lw=1.2, solid_capstyle="butt")
ax.plot(ks, est, color=OI["blue"], lw=1.2, ls=(0, (1, 1.2)), solid_capstyle="butt")
ax.axhline(ceiling, color=OI["black"], lw=0.8, ls=(0, (4, 2)))
ax.plot([k0, k0], [est[k0], upper[k0]], color=TEXT2, lw=0.6)
ax.plot([k0], [est[k0]], marker="o", ms=4, color=OI["blue"], mec="white", mew=0.4, zorder=5)
ax.plot([k0], [upper[k0]], marker="^", ms=4.6, color=OI["vermillion"], mec="white", mew=0.4, zorder=5)
ax.set_xlim(0, 30)
ax.set_ylim(0, 0.2)
ax.set_xticks([0, 10, 20, 30])
ax.set_yticks([0, 0.1, 0.2])
ax.set_yticklabels(["0", "0.10", "0.20"])
ax.set_xlabel(r"failing domains $k$ of $n=200$", labelpad=1.5)
ax.set_ylabel("failure rate", labelpad=1.5)
ax.text(0.6, 0.107, "ceiling 0.10", fontsize=FS, color=TEXT, va="bottom")
ax.text(0.8, 0.168, "upper endpoint", fontsize=FS, color=OI["vermillion"], va="center", fontweight="bold")
ax.text(29.6, 0.047, "estimate $k/n$", fontsize=FS, color=OI["blue"], va="center", ha="right", fontweight="bold")
ax.text(k0 + 0.9, est[k0] - 0.004, "0.09", fontsize=FS, color=OI["blue"], ha="left", va="top")
ax.text(k0 - 0.9, upper[k0] + 0.005, "0.131", fontsize=FS, color=OI["vermillion"], ha="right", va="bottom")
box(cv, AX_X + 2.2 * 12.6, AX_Y + AX_H * 0.168 / 0.2, 24.0, 6.2, "ceiling missed", role="blocked", bold=True)

# ================================================================== c: sequential trace
R2 = 56.0
head(XL, R2, "c", "A sequential trace conditioned on the recorded past")
text(cv, XL + 0.5, T(R2 + 7.6), r"Conditional contract: $\mathrm{E}_P[e_t\mid\mathcal{F}_{t-1}]\leq1$")
factors = [1.2, 0.8, 1.1]
cap = np.cumprod([1.0] + factors)
assert abs(cap[3] - 1.056) < 1e-12 and abs(cap[2] - 0.96) < 1e-12
ax2 = mm_axes(fig, XL + 9.5, T(R2 + 31.5), 40.0, 20.0)
clean(ax2)
ax2.axhline(1.0, color=GRID, lw=0.8, zorder=0)
ax2.plot([0, 1, 2, 3], cap, color=OI["vermillion"], lw=1.2, marker="o", ms=3.8, mec="white", mew=0.4)
ax2.set_xlim(-0.35, 3.45)
ax2.set_ylim(0.8, 1.4)
ax2.set_xticks([0, 1, 2, 3])
ax2.set_xticklabels(["$t=0$"] + [f"$t={t}$\n$e_{t}={f}$" for t, f in enumerate(factors, start=1)])
ax2.set_yticks([0.8, 1.0, 1.2])
ax2.set_yticklabels(["0.8", "1.0", "1.2"])
ax2.set_ylabel(r"capital $E_t$", labelpad=1.5)
for t_, off, va in ((1, 0.045, "bottom"), (2, -0.045, "top"), (3, 0.045, "bottom")):
    lab = f"{cap[t_]:.3f}" if t_ == 3 else f"{cap[t_]:g}"
    ax2.text(t_, cap[t_] + off, lab, fontsize=FS, color=OI["vermillion"], ha="center", va=va)
text(cv, XL + 55.0, T(R2 + 14.5), r"$\mathcal{F}_{t-1}$" + "\nchooses stake", bold=True)
text(cv, XL + 55.0, T(R2 + 23.5), r"$E_3=1.2\times0.8\times1.1$" + "\n" + r"$=1.056$")
text(cv, XL + 55.0, T(R2 + 32.0), "Arithmetic trace;\nvalidity comes\nfrom the contract", color=TEXT2)
node(XL, H - (R2 + 56.0), 36.0, 9.5, "Terminal e-values", "one per declared null")
node(XL + 49.0, H - (R2 + 56.0), 36.0, 9.5, "e-BH", "under theorem conditions")
arrow(cv, (XL + 36.0, T(R2 + 51.25)), (XL + 49.0, T(R2 + 51.25)))

# ================================================================== d: regimes remain separate
head(XR, R2, "d", "Operational regimes remain separate")
text(cv, XR + 0.5, T(R2 + 8.0), "registered gates", bold=True)
node(XR, T(R2 + 26.5), CW, 15.5, "Fixed-horizon gate",
     "terminal $n$ fixed in advance\nstatistic read once\nregistered multiplicity")
line(cv, (XR, T(R2 + 31.5)), (XR + CW, T(R2 + 31.5)), color=LINE, lw=0.9, dashed=True)
text(cv, XR + 0.5, T(R2 + 36.0), "separate research interface", bold=True)
node(XR, T(R2 + 54.5), CW, 15.5, "Sequential research",
     "filtration + null family\npredictable stake\ntime-indexed e-process")

rec = save(fig, "figS_ladder", __file__, seed=None, inputs=[],
           notes="Worked examples computed in the script: beta-quantile endpoint and capital path.")
print(rec["size_mm"], rec["layout_problems"])
