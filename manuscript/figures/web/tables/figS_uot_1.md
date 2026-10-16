# figS_uot_1: panels a and c

Source: `figures/alt/src/figS_uot_1.py`, `figures/web/figs/figS_uot_1.html`, `figures/web/notes/figS_uot_1.md`, `figures/out/figS_uot.png`, caption `figures/captions/figS_uot.md`. Panel b (the 2 x 2 plan with its marginals) stays a picture.

## a. Seven boxes and the factorisation: a numbered list and an equation block

Place: `207-conditioning-and-jepa.md`, after the paragraph "For $\varepsilon_{\mathrm{OT}}>0$ ..." (line 33), before "Fidelity controls." (line 35). Line 25 already names $C_{\mathrm{pred}}$, $\Gamma^{(0)}$ and $\Gamma^{\star}$ in one sentence. The list gives the order and the two branches. R3 would also allow it in the caption of the plate.

Markdown:

```markdown
The contact path has seven parts. All belong to the full system.

1. Antigen $A$, epitope $E$ and fixed context $F$ are the inputs.
2. The learned contact $C_{\mathrm{pred}}$ is predicted from them.
3. An attention bias reads $C_{\mathrm{pred}}$ (a branch from part 2).
4. The initialisation $\Gamma^{(0)}\ge0$ starts the solver. The link from $C_{\mathrm{pred}}$ to it is optional.
5. The UOT solver runs in the log domain.
6. The accepted plan $\Gamma^{\star}_{\mathrm{UOT}}$ stores residual, tolerance and cost digest.
7. Conditioning, guidance and evaluation consume the accepted plan (a branch from part 6).

The contact-first factorisation writes the generator through the plan. Prediction, initialisation and optimiser result keep separate identifiers.

$$
p_\theta(X\mid A,E,F)=\int p_\theta(X\mid\Gamma,F)\,p_\theta(\Gamma\mid A,E,F)\,\mathrm{d}\Gamma .
$$
```

Check lines:

- "Antigen A, epitope E, fixed context F": `alt/src/figS_uot_1.py:73`; `web/figs/figS_uot_1.html:28`.
- "Learned contact", $C_{\mathrm{pred}}$: `figS_uot_1.py:74`; html:29.
- "Attention bias", "reads $C_{\mathrm{pred}}$", branch below the learned contact: `figS_uot_1.py:84,86`; html:38.
- "Initialisation", $\Gamma^{(0)}\ge0$: `figS_uot_1.py:75`; html:30. The dashed arrow from the learned contact to the initialisation: `figS_uot_1.py:80`. `notes/figS_uot_1.md` ("Status and colour") calls it "the optional link to the initialisation".
- "UOT solver", "(log domain)": `figS_uot_1.py:76`; html:31.
- "Accepted plan", $\Gamma^{\star}_{\mathrm{UOT}}$, and "Accepted plan stores residual, tolerance and cost digest": `figS_uot_1.py:77,88`; html:32,42.
- "Condition, guide, evaluate" below the accepted plan: `figS_uot_1.py:85,87`; html:39. The list says "Conditioning, guidance and evaluation"; the figure's words are "Condition, guide, evaluate".
- "Every component belongs to the full system": `figS_uot_1.py:57`; `notes/figS_uot_1.md` ("Status and colour").
- "Contact-first factorisation" and the integral: `figS_uot_1.py:90-92`; html:43-44. "Prediction, initialisation and optimiser result retain separate identifiers.": `figS_uot_1.py:93`; html:45.

Flag: section 207 writes the same factorisation differently (lines 7 to 9): $p_\theta(X\mid A,E,F)=\int p_\theta(X\mid C_{\mathrm{pred}},C_{\mathrm{pred}}\odot\chi_E(A),F)\,p_\theta(C_{\mathrm{pred}}\mid A,E,F)\,\mathrm{d}C_{\mathrm{pred}}$. The figure integrates over $\Gamma$, the section over $C_{\mathrm{pred}}$ with a chemistry gate. The two are not the same equation. The author decides which one stays.

## c. Five objective terms: a one-row table with the sum

Place: `s01-mathematical-supplement.md`, "Transport and particle limits", after the paragraph that ends "...makes the problem strictly convex." (line 217), which follows the objective $\mathcal F(\Gamma)$. There $\rho=\rho_{\mathrm{OT}}$ and $\varepsilon=\varepsilon_{\mathrm{OT}}$ (line 213), as in the figure. New table key `tab_s01_uot_terms`. The panel b numbers are the inputs: they are repeated in the caption so that the table stands alone.

Markdown:

```markdown
| Term | Cost | Row KL | Column KL | Entropic | Total |
|---|---|---|---|---|---|
| Contribution | 0.00000 | 0.05749 | 0.05749 | 0.05427 | 0.16926 |

::: {custom-style="Table Caption"}
{{TAB:tab_s01_uot_terms}} Terms of $\mathcal F(\Gamma)$ for a candidate plan, calculated with $\rho=1$ and $\varepsilon=0.1$. The plan is $\Gamma=\mathrm{diag}(0.4,0.3)$, the cost is $C=\begin{bmatrix}0&2\\2&0\end{bmatrix}$ and $\mu_R=\mu_E=(0.5,0.5)$. The four terms are $\langle C,\Gamma\rangle$, $\rho\operatorname{KL}(\Gamma\mathbf{1}\mid\mu_R)$, $\rho\operatorname{KL}(\Gamma^\top\mathbf{1}\mid\mu_E)$ and $\varepsilon\operatorname{KL}(\Gamma\mid\mu_R\otimes\mu_E)$. Terms are rounded to five decimals. The total is the sum of the unrounded terms, and the rounded terms add to 0.16925.
:::
```

Check lines:

- Terms 0.00000, 0.05749, 0.05749, 0.05427 and total 0.16926: `figS_uot_1.py:39-44` (asserted: `["0.00000", "0.05749", "0.05749", "0.05427"]`, total `0.16926`); labels "cost", "row KL", "column KL", "entropic", "total": `figS_uot_1.py:134`; bar values printed at 146.
- Recomputed here with the script's formulas: row KL 0.05749489, column KL 0.05749489, $\varepsilon\,\mathrm{KL}$ 0.05426979, total 0.16925958. So the figure's total 0.16926 is correct for the unrounded terms, and the rounded terms add to 0.16925. That is why the caption says it.
- $\rho=1$, $\varepsilon=0.1$: `figS_uot_1.py:34,132`; html:59.
- $\Gamma=\mathrm{diag}(0.4,0.3)$ (marginals 0.4, 0.3), $C=[[0,2],[2,0]]$, $\mu_R=\mu_E=(0.5,0.5)$: `figS_uot_1.py:31-33,41`.
- Objective $\langle\Gamma,C\rangle+\rho\,\mathrm{KL}(\Gamma_1|\mu_R)+\rho\,\mathrm{KL}(\Gamma_2|\mu_E)+\varepsilon\,\mathrm{KL}(\Gamma|\mu_R\otimes\mu_E)$: `figS_uot_1.py:159-161`; html:60. The caption uses the notation of s01 line 215 ($\Gamma\mathbf 1$ and $\Gamma^\top\mathbf 1$ for the figure's $\Gamma_1$ and $\Gamma_2$, and $\langle C,\Gamma\rangle$ for $\langle\Gamma,C\rangle$).
