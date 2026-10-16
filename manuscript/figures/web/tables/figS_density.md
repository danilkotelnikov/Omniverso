# figS_density: panels b, c and d

Source: `figures/alt/src/figS_density.py`, `figures/web/figs/figS_density.html`, `figures/web/notes/figS_density.md`, `figures/out/figS_density.png`, caption `figures/captions/figS_density.md`. Panel a (bridge draws, kernel, gamma) stays a picture, and so does the running-mean plot of panel d.

## b. Velocity, transport equation, marginal: equation block

Place: `s01-mathematical-supplement.md`, "Scores, diffusion reversal and flow likelihood", after the paragraph "The marginals agree and the path laws do not ..." (line 169), which follows Theorem 3.5. Theorem 3.5 proves this statement for a general diffusion matrix $\Xi$. The block is the case $\Xi=2\epsilon I$ with the figure's letters. The figure calls the ODE velocity $b(u,q)$. Theorem 3.5 calls it $v$ and uses $b$ for the SDE drift. The first sentence of the block fixes the letter.

Markdown:

```markdown
For $\Xi=2\epsilon I$ the statement of Theorem 3.5 reads as follows. Let $b(u,q)$ be the velocity field (the field $v$ of the theorem). It moves the density $p_u$ by the transport equation

$$
\partial_u p=-\nabla\cdot(b\,p).
$$

The full system adds a matched SDE with the same marginal $p_u$:

$$
\mathrm{d}Q=(b+\epsilon\nabla\log p)\,\mathrm{d}u+\sqrt{2\epsilon}\,\mathrm{d}W,\qquad -\nabla\cdot(\epsilon\nabla p)+\epsilon\Delta p=0,
$$

because $(\nabla\log p)\,p=\nabla p$.
```

Check lines:

- Chain of boxes "Velocity field" $b(u,q)$, "Transport PDE" $\partial_up=-\nabla\cdot(bp)$, "Marginal" $p_u$: `alt/src/figS_density.py:147-154`; `web/figs/figS_density.html:46-48,51-53`.
- "Matched SDE" and "Same marginal", dashed arrow, equation $\mathrm{d}Q=(b+\epsilon\nabla\log p)\,\mathrm{d}u+\sqrt{2\epsilon}\,\mathrm{d}W$: `figS_density.py:155-159`; html:54-55,58.
- $-\nabla\cdot(\epsilon\nabla p)+\epsilon\Delta p=0$: `figS_density.py:160`; html:59.
- "because $(\nabla\log p)\,p=\nabla p$": `figS_density.py:161`; html:60.
- Status: the two boxes of the matched SDE are the full-system colour, the three upper boxes are base model (`figS_density.py:147-156,162`; `notes/figS_density.md` line 19). The sentence "The full system adds ..." carries that.
- Theorem 3.5 (2): "For $\Xi=2\epsilon(u)I$ this is the SDE with drift $v+\epsilon\nabla\log p_u$ and noise $\sqrt{2\epsilon}\,\mathrm{d}W$" (s01 line 165).

Flag: the letter $b$ in this block and in Theorem 3.5 mean different things (velocity here, SDE drift there). The first sentence says so. The author may prefer to rename $b$ to $v$ in the block.

## c. Divergence and log density: one caption sentence

Place: caption of the new plate figS_density, for the plot that stays. Section 205 (line 115) already has the integrated form $\log p_1(q_1)=\log p_0(q_0)-\int_0^1\operatorname{div}f_\theta\,\mathrm{d}u$ and line 117 has the divergence as $t_x'$ and $t_z'$ times traces.

Markdown:

```markdown
The log density changes at the rate $\mathrm{d}\log p/\mathrm{d}u=-\mathrm{div}\,f$, with $\mathrm{div}\,f=\dot t_x\,\mathrm{tr}J_x+\dot t_z\,\mathrm{tr}J_z$; for the straight-line flow $\mathrm{d}q/\mathrm{d}u=\beta q$ the divergence is $\beta$, so $\log p_u-\log p_0$ rises to 1 for contraction ($\beta=-1$) and falls to $-1$ for expansion ($\beta=1$) over $u\in[0,1]$.
```

Check lines:

- $\mathrm{d}\log p/\mathrm{d}u=-\mathrm{div}\,f$ and $\mathrm{div}\,f=\dot t_x\,\mathrm{tr}J_x+\dot t_z\,\mathrm{tr}J_z$: `figS_density.py:166-167`; html:65-66.
- "contraction, $\beta=-1$", "expansion, $\beta=1$": `figS_density.py:181-182`; html:68-69.
- The ODE $\mathrm{d}q/\mathrm{d}u=\beta q$ and the end values: the script integrates $[\beta y_0,-\beta]$ for $\beta=\pm1$ and asserts the final log-density change $-\beta$ (`figS_density.py:47-52`). The ODE is not printed in the figure. The end values 1 and $-1$ are on the y-axis ticks (`figS_density.py:177-178`).
- The symbols $\dot t_x$, $J_x$ are the figure's. Section 205 writes $t_x'(u)$ and $\partial v^x_\theta/\partial x$ for the same objects.

## d. Hutchinson trace: caption text for the matrix and the probe values

Place: caption of the new plate figS_density, for the running-mean plot that stays. Section 205 (line 117) and Proposition 3.8 (s01 line 193) state the estimator and its variance. The numbers 8, $-6$ and 1 are in no section.

Markdown:

```markdown
For the Jacobian $J=\begin{bmatrix}2&7\\0&-1\end{bmatrix}$ the probe $\xi=(1,1)$ gives $\xi^{\mathrm{T}}J\xi=8$ and the probe $\xi=(1,-1)$ gives $-6$. The paired mean is $(8-6)/2=1$, and $\mathrm{E}[\xi^{\mathrm{T}}J\xi]=\mathrm{tr}(J)=1$. Finite independent probe averages usually retain sampling variation.
```

Check lines:

- $J$ with entries 2, 7, 0, $-1$: `figS_density.py:54,191`; html:76.
- "Probe (1,1)", $\xi^{\mathrm{T}}J\xi=8$; "Probe (1,−1)", $\xi^{\mathrm{T}}J\xi=-6$: `figS_density.py:193-196`; html:77-80. Arithmetic asserted at `figS_density.py:55-57` ($8$, $-6$, mean $1=\mathrm{tr}J$).
- "Paired mean", $(8-6)/2=1$, $\mathrm{E}[\xi^{\mathrm{T}}J\xi]=\mathrm{tr}(J)=1$: `figS_density.py:197-199`; html:81-83.
- "Finite independent probe averages usually retain sampling variation.": `figS_density.py:200`; html:84.
- The plot has 5 runs of 32 independent probes, a dashed line at $\mathrm{tr}J=1$ and a star at $N=2$ for the paired mean (`figS_density.py:58-61,207-208`). A caption for the plot itself is not written here.
