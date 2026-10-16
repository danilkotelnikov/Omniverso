# figS_risk_1: panels a and b

Source: `figures/alt/src/figS_risk_1.py`, `figures/web/figs/figS_risk_1.html`, `figures/web/notes/figS_risk_1.md`, `figures/out/figS_risk.png`, caption `figures/captions/figS_risk.md`. Panel c (utility against the weight on world 2) stays a picture.

## a. Three ambiguity families: a table

Place: `212-selection-and-decisions.md`, after the paragraph that ends "...a leave-one-world-out sensitivity." (line 27), at the end of the subsection and before "Fixed-size portfolio". The three formulas are already in that subsection: entropic (line 16), hard KL ball (line 21), Wasserstein (line 27). The table puts them side by side with their parameters. New table key `tab_212_families`.

Markdown:

```markdown
| Family | Parameters | Note | Formula |
|---|---|---|---|
| Entropic penalty | fixed $\eta$ | finite worlds; differentiable | $U_{\mathrm{ent}}=-\frac{1}{\eta}\log\sum_j\pi_j\exp(-\eta U_j)$ |
| Hard KL ball | radius $\delta$; the dual chooses $\lambda$ | finite worlds | $\min_{\nu}\sum_j\nu_jU_j$ subject to $\mathrm{KL}(\nu\mid\pi)\le\delta$ |
| Wasserstein ball | ground cost $c_W$, radius $\rho_W$ | offline stress | $\inf_{Q}\mathrm{E}_Q[U]$ subject to $W_{c_W}(Q,\widehat{P})\le\rho_W$ |

::: {custom-style="Table Caption"}
{{TAB:tab_212_families}} The three ambiguity families that stress a common dimensionless utility $U$.
:::
```

Check lines:

- Row 1: "Entropic penalty", "finite worlds, fixed $\eta$", "differentiable", $U_{\mathrm{ent}}=-\frac{1}{\eta}\log\sum_j\pi_j\exp(-\eta U_j)$: `alt/src/figS_risk_1.py:68-69`; `web/figs/figS_risk_1.html:27,31`.
- Row 2: "Hard KL ball", "radius $\delta$, dual chooses $\lambda$", "finite worlds", $\min_\nu\sum_j\nu_jU_j$ subject to $\mathrm{KL}(\nu|\pi)\le\delta$: `figS_risk_1.py:70-71`; html:28,32-33. The bar in the figure is written $\nu|\pi$; in a table cell it is written `\mid` so that it does not split the cell.
- Row 3: "Wasserstein ball", "ground cost $c_W$, radius $\rho_W$", "offline stress", $\inf_Q\mathrm{E}_Q[U]$ subject to $W_{c_W}(Q,\widehat P)\le\rho_W$: `figS_risk_1.py:72-73`; html:29,34-35.
- Same objects in the text: 212 line 16 (entropic), line 21 (KL ball), line 27 ("$U_{\mathrm W}=\inf\{\mathbb E_Q[U]:W_{c_W}(Q,\widehat P)\le\rho_W\}$", "Guidance uses the entropic utility, and the Wasserstein value is evaluated offline").
- "common dimensionless utility" in the table caption: wording of `figures/captions/figS_risk.md` line 1 and of `documentation/Engine/00 Overview.md` line 1361 (Figure 11, "stress a common dimensionless utility").

## b. Two worlds and the reweighting: one caption sentence

Place: caption of the new plate figS_risk_1, for the picture of panel c. The numbers are already in `212` line 19 (0.515; $(0.231,0.769)$) and `s01` line 378 (0.4389; 0.0760; 0.6). The mean 0.439 and the penalty 0.076 are not in section 212.

Markdown:

```markdown
In the worked example with $\eta=2$, the reference weights $\pi=(0.5,0.5)$ of the two worlds, with utilities $U=0.9$ and $U=0.3$, move to the adversarial weights $\nu^{\star}=(0.231,0.769)$, and $U_{\mathrm{ent}}\approx0.515$ is the mean 0.439 plus the KL penalty 0.076.
```

Check lines:

- Bars 0.5, 0.5 (reference $\pi$) and 0.231, 0.769 (adversarial $\nu^{\star}$), labelled to three decimals: `figS_risk_1.py:22,27,86-88` (asserted at 31); html plot layer `web/plots/figS_risk_1.py`.
- "world 1, $U=0.9$", "world 2, $U=0.3$": `figS_risk_1.py:92`; html:42-43.
- $\eta=2$, $U_{\mathrm{ent}}\approx0.515$, "= mean 0.439", "+ KL penalty 0.076": `figS_risk_1.py:102-105` (asserted at 31-33: mean plus penalty equals $U_{\mathrm{ent}}$); html:48-51.
- Rounding: 0.439 + 0.076 = 0.515 in three decimals. The script asserts the sum to $10^{-12}$ on the unrounded values.
