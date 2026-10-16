# figS_math_3: panels b, c and d

Source: `figures/alt/src/figS_math_3.py`, `figures/web/figs/figS_math_3.html`, `figures/web/notes/figS_math_3.md`, `figures/out/figS_math.png` and the old `fig_flow` and `fig_state` captions. Panel a (ODE state and density transport) stays a picture. In this plate, b and c come from the old `fig_flow` and d from the old `fig_state` panel c.

## b. Two conditional paths: equation block

Place: `205-generative-model.md`, after the paragraph that ends "Each data state is paired with an independent noise draw ..." (line 33). Lines 27 and 33 already give every number below in running prose. The block collects them. If the author keeps the block, the two worked sentences in lines 27 and 33 and the pointer "Panel b of {{REF:fig_flow}} draws both worked paths" can go.

Markdown:

```markdown
The two worked paths are as follows. The paired linear path, with $q_0=(-1,2)$ and $q_1=(3,0)$, has at $u=0.25$ the state and the target

$$
q_u=(1-u)\,q_0+u\,q_1,\qquad q_{0.25}=(0,1.5),\qquad b_u=q_1-q_0=(4,-2).
$$

The Gaussian conditional path, with $q_1=2$ and $\zeta=-1$, has at $u=0.5$ the state and the velocity

$$
q_u=\alpha(u)\,q_1+\sigma(u)\,\zeta,\quad \alpha=u,\ \sigma=1-u,\qquad q_{0.5}=0.5,\qquad \frac{\mathrm{d}q_u}{\mathrm{d}u}=3 .
$$
```

Check lines:

- $q_u=(1-u)q_0+uq_1$ and $q_0=(-1,2)$, $q_1=(3,0)$: `alt/src/figS_math_3.py:154-155`; `web/figs/figS_math_3.html:62-63`.
- $q_u=\alpha(u)q_1+\sigma(u)\zeta$, $\alpha=u$, $\sigma=1-u$: `figS_math_3.py:157-158`; html:65-66.
- $v_{\mathrm{target}}=(4,-2)$: `figS_math_3.py:171` (asserted at 42: $q_1-q_0=(4,-2)$). The figure names it $v_{\mathrm{target}}$. Section 205 names the same quantity $b_u(q_u\mid q_0,q_1)=q_1-q_0$ (line 31), so the block uses $b_u$.
- $q_{0.25}=(0,1.5)$: marker at $u=0.25$, `figS_math_3.py:41,165` (asserted at 42). It is also in 205 line 33.
- $q_1=2$, $\zeta=-1$: `figS_math_3.py:188`; $\mathrm{d}q_u/\mathrm{d}u=3$: `figS_math_3.py:189` (asserted at 47). State 0.5 at $u=0.5$: marker `figS_math_3.py:179` (asserted at 47). Both are in 205 line 27 ("the state is 0.5 and the velocity is 3").

## c. Block-normalised loss: one caption sentence

Place: this sentence is already in `205-generative-model.md` line 47 ("With $d_x=60$, $\|r_x\|^2=30$, $d_z=160$ and $\|r_z\|^2=80$ the loss is $30/60+80/160=0.5+0.5=1$ (panel c of {{REF:fig_flow}})."). Nothing needs adding to the text. Only the pointer "(panel c of {{REF:fig_flow}})" goes when the bars are dropped. If a caption of the new plate needs the line, use:

```markdown
In the worked example the squared residuals are $\|r_x\|^2=30$ over $d_x=60$ and $\|r_z\|^2=80$ over $8n_e=160$, so the block-normalised loss is $30/60+80/160=0.5+0.5=1$.
```

Check lines:

- $L_{\mathrm{block}}=\lambda_x\|r_x\|^2/d_x+\lambda_z\|r_z\|^2/(8n_e)$: `figS_math_3.py:194`; html:82.
- Bars 30 and 80: `figS_math_3.py:200,206-207`. Fractions 30/60 and 80/160, each 0.5, total 1: `figS_math_3.py:49-50,222-224`.
- "$r_x$ coordinate block, $d_x=60$. $r_z$ latent block, $8n_e=160$.": `figS_math_3.py:226`.

## d. Coordinate profiles and dimension count: a 2 x 2 table

Place: `202-state-and-geometry.md`, after the last paragraph, "Scaling and the dimension of the state" (line 81), which ends "...assessed with the reconstruction diagnostics of {{SEC:sec_evaluation}}." Put the table after the sentence "For $n_e=130$ the latent block has ... {{REF:fig_state}}c shows the first two counts." and replace that last pointer with {{REF:tab_202_dimension}}. New table key `tab_202_dimension`. The three counts are already in line 81 as prose, and the formulas are in lines 77 to 79. The table is the compact form.

Markdown:

```markdown
| Profile | $D$ | $n_e=130$ | $n_e=20$ |
|---|---|---|---|
| Unanchored, centroid removed | $11\,n_e-3$ | 1,427 | no entry |
| Anchored, context frame kept | $11\,n_e$ | 1,430 | 220 |

::: {custom-style="Table Caption"}
{{TAB:tab_202_dimension}} State dimension $D$ of the two coordinate profiles, calculated for the example of 130 assembled residues. The unanchored count holds only if $e=m$, so the figure gives no unanchored count for 20 transported residues.
:::
```

Check lines:

- "Unanchored", "centroid removed", $D=11\,n_e-3$, $n_e=130$: 1,427, "only if $e=m$": `figS_math_3.py:251-252,269-271`; html:115-116.
- "Anchored", "context frame kept", $D=11\,n_e$, $n_e=130$: 1,430, $n_e=20$: 220: `figS_math_3.py:273-274,289-291`; html:132-134.
- Arithmetic: $11\cdot130-3=1427$, $11\cdot130=1430$, $11\cdot20=220$: asserted at `figS_math_3.py:53-54`.
- The empty cell is the figure's own gap: the unanchored profile lists only $n_e=130$. In 202 the unanchored profile needs $e_{\mathrm{res}}=m_{\mathrm{res}}$ (line 43), and the example with $n_e=20$ has $n_m=130$ (line 25).
- Counts in the section text: 202 line 81 (1,427; 1,430; 220).

Already in the text, nothing to add for the rest of panel d: the centroid example (positions 1, 4 and 7 Å, centroid 4 Å, shifted by -4 to -3, 0 and 3) is 202 line 49. The frame formula $y_i=R_c^{\top}(x_i-a_c)$ is line 54. The dimensionless strip "6 Å / 3 Å = 2 and (5 - 3) / 1 = 2" is line 71 (`figS_math_3.py:295`).
