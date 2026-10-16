# figS_guid_i (plate figS_guid_i): demoted mathematics, caption lines and re-pointing of references

Source: `figures/web/figs/figS_guid_i.html`, `notes/figS_guid_i.md`; the retired plates `figS_guid_h` (notes `notes/figS_guid_h.md`, `tables/figS_guid.md`), `figS_guid_g` (`notes/figS_guid_g.md`) and `figS_geom_g` (`tables/figS_geom.md`, content copied below); manuscript text `sections/208-guidance-and-smc.md` lines 3, 42 to 82 and `sections/s01-mathematical-supplement.md` lines 267 to 275, 351 to 360, 503 to 509. No section file was edited. This file holds what the old plates drew as mathematics and the new plate does not.

## Panel letters and references to re-point

| New panel | Content | Old plate (`figS_guid_h`) | Manuscript place that cites it |
|---|---|---|---|
| a | a guided run in five moves (pipeline; the support rule is a sub-line of the Guide block) | none (new); the support-condition panel c of the old plate | `208` line 78 says "Supplementary Figure S3c" for the support condition: re-point to "S3a" |
| b | two goals, balanced (weighted sum against shared direction; move 3) | a (two losses, one step) | `208` line 64 says "S3b" for the min-norm check: still right |
| c | same step, different change (equal steps, unequal change in the built molecule, the step limit; move 4) | b (equal cost is not equal length) | `208` lines 42 to 56 (decoder-feature metric and trust region, now called step limit in the figure) cite no figure yet: add "S3c"; `s01` line 503 cites `{{REF:figS_math}}` |
| d | weights and resampling, effective number of runs (move 5) | d (weights can collapse) | `208` line 82 says "S3d": still right |

`208` line 3 must be rewritten: "Supplementary Figure S3 shows a guided run in five moves (panel a), a two-objective example (panel b), the effect of equal steps on the decoded molecule with the step limit (panel c) and weights and resampling with the effective sample size (panel d)." The plate list in `s07-supplementary-figures.md` needs one entry `figS_guid_i` (it replaces `figS_guid_h`); `figS_geom` has no entry of its own and is retired.

## Numbers drawn on the new plate (all provisional, asserted in the page script)

Panel b (score bars, chosen values on a 0 to 100 scale, printed in one row under the bars; the first build had the same values as fractions 0.40 and so on):

| Goal | Before | After, weighted sum | After, shared direction |
|---|---|---|---|
| A (touch the epitope) | 40 | 66 (up) | 62 (up) |
| B (stay stable) | 62 | 40 (down) | 74 (up) |

Panel c (chosen values, printed in one right-aligned column, and "limit 30"): amount of change in the built molecule, step A 45, step B 10, step limit 30 (A beyond it, B inside); both arrows 9.5 mm long (asserted equal). Axis: 50 units equal 38 mm. The dashed ghost of the molecule is the silhouette of the picture rotated by 0.36 degrees x change and shifted by (0.07, -0.035) mm x change: step A 16.2 degrees and (3.15, -1.58) mm, step B 3.6 degrees and (0.70, -0.35) mm (a drawing in proportion to the chosen change, not a computed structure). The silhouette (83 points) is traced from `struct/out_G/anat__vhh_t.png` by `plots/figS_guid_i.py`.

First-build bars of panel c (replaced; kept here), derived from the provisional metric G = diag(4.1, 1.1) of the old plate: Euclidean length of the step (0.1, 0.2) = sqrt(0.05) = 0.2236. The same Euclidean length along axis 1 has metric length 0.2236 x sqrt(4.1) = 0.4528 (large change), along axis 2 0.2236 x sqrt(1.1) = 0.2345 (small change); ratio sqrt(4.1 / 1.1) = 1.93. A diagonal metric with these entries cannot give a ratio far above 1.93 for equal Euclidean steps, which is why the plate now uses chosen change values.

Panel d: normalised weights (0.46, 0.30; six at 0.04), sum 1. Sum of squares 0.2116 + 0.09 + 6 x 0.0016 = 0.3112; effective sample size 1 / 0.3112 = 3.213, printed "about 3 of 8 runs count (effective sample size)"; it is below N / 2 = 4, so resampling runs (`208` line 82). Expected offspring counts 8 x weight: 3.68, 2.40, then 0.32 each. One stratified draw with fixed jitters U = (0.20, 0.50, 0.70, 0.30, 0.40, 0.60, 0.05, 0.55): points (i + U_i) / 8 = 0.025, 0.1875, 0.3375, 0.4125, 0.55, 0.70, 0.756, 0.944 against the cumulative weights (0.46, 0.76, 0.80, 0.84, 0.88, 0.92, 0.96, 1.00); ancestors 0, 0, 0, 0, 1, 1, 1, 6; counts (4, 3, 0, 0, 0, 0, 1, 0); after resampling every weight is 1/8 (effective sample size 8, whatever the number of distinct ancestors: `s01` line 356, so the stored ancestor indices are inspected too). The first build used the weights (0.70; 0.06, 0.05, 0.05, 0.04, 0.04, 0.03, 0.03), effective sample size 1 / 0.5036 = 1.986.

## Caption, panel b and the old panel a (equation text that left the picture)

```markdown
The multiple-gradient rule takes the weights of the goals from their gradients. For $G=I$, $g_1=(1,0)$ and $g_2=(0,2)$ (axes: whitened state coordinates 1 and 2), the minimum-norm convex combination has weights $\lambda^\star=(0.8,0.2)$ and $w=0.8\,g_1+0.2\,g_2=(0.8,0.4)$. Then $g_1^{\mathrm{T}}w=g_2^{\mathrm{T}}w=\lVert w\rVert^2=0.8$, so $-w$ lowers both losses to first order, whereas a fixed weighted sum can raise one of them. The dotted line joins the convex combinations of $g_1$ and $g_2$; $w$ is at a right angle to it. Bar heights in the plate are chosen values of the goal scores, not a computation.
```

Check line: `208` line 64 ("As a check of this property, $G=I$, $g_1=(1,0)$ and $g_2=(0,2)$ give the weights $(0.8,0.2)$ and $w=(0.8,0.4)$, and both inner products equal $\lVert w\rVert^2=0.8$"). The old plate (`figS_guid_h` panel a) drew two chosen loss functions, $f_1=\tfrac12[(x+1)^2+y^2]$ and $f_2=\tfrac12x^2+(y+1)^2$, whose gradients at the current state $(0,0)$ are $g_1$ and $g_2$ (the manuscript fixes only the gradients); after the full step $-w$ the state is $(-0.8,-0.4)$, where $f_1=0.1$ (was $0.5$) and $f_2=0.68$ (was $1$): both losses fall; rings at levels $0.5$ and $0.05$ for $f_1$, $1$ and $0.15$ for $f_2$. These functions are not on the new plate. The manuscript guarantees descent to first order only; a finite step is accepted under an Armijo condition with backtracking and the trust cap $h\lVert w\rVert_{G}\le\Delta_G$ (`208` lines 61 to 66): the plate shows no step size.

## Caption, panel c and the old panel b (decoder metric)

```markdown
The metric is $G_\phi=J_h^{\mathrm{T}}W_hJ_h+\tau_{\mathrm{ridge}}I$. With $J_h=\mathrm{diag}(2,1)$, $W_h=I$ and $\tau_{\mathrm{ridge}}=0.1$ it is $G=\mathrm{diag}(4.1,1.1)$ (the ridge is included: $4.0+0.1$ and $1.0+0.1$). The step $\Delta q=(0.1,0.2)$ has Euclidean length $\approx0.224$ and metric length $\lVert\Delta q\rVert_G=\sqrt{4.1\cdot0.1^2+1.1\cdot0.2^2}=\sqrt{0.085}\approx0.292$. The same Euclidean length along the first state direction changes the decoded features by $0.453$ and along the second by $0.235$ in this example; the first state direction moves its decoded feature about twice as strongly. The Euclidean length is in design-state units and the metric length in weighted decoder-feature units ($D_h=131\,n_m$ features, `208` line 42); the two are not comparable with each other. The trust region (the step limit of the figure) caps the metric norm of the guided increment at $\Delta_G$, so the allowed step along the sensitive direction is smaller. In the plate the two arrows have equal length, the dashed outline shows the molecule after the step (a schematic displacement in proportion to the chosen change), and the bars give the chosen change, 45 for step A (beyond the dashed limit 30) and 10 for step B (units: 0 to 50); they are not computed from the metric.
```

Old plate (`figS_guid_h` panel b) drew the plane of steps with grid cells 0.1 x 0.1: the grey circle of all steps of Euclidean length 0.224 (radius $0.2236$) and the maroon ellipse of all steps of metric length 0.292 (half-axes 0.144 along $\Delta q_1$ and 0.278 along $\Delta q_2$), the step as an arrow on both curves, and the pointers "sensitive direction, $\Delta q_1$: smaller allowed step" and "less sensitive, $\Delta q_2$: larger allowed step". Check lines: `208` lines 42 to 56; `s01` lines 503 to 509; old note `notes/figS_geom_g.md`. "Allowed step" reads the trust radius in the metric norm for a budget equal to the metric length of the shown step; no number for $\Delta_G$ was named.

## Caption, the support rule (the Guide sub-line) and the old panel c

```markdown
An incremental weight $\omega_j=\Psi_j\,\mathrm{d}\mathsf K_j/\mathrm{d}\mathsf R_j$ exists where the base kernel $\mathsf K_j(q,\cdot)$ is absolutely continuous with respect to the proposal kernel $\mathsf R_j(q,\cdot)$, written $\mathsf K_j(q,\cdot)\ll\mathsf R_j(q,\cdot)$. Every move the base kernel can make must be open to the proposal, because no finite weight restores missing support; the Guide block says "never rules out a move the base model can make". If a proposal assigns zero probability to a set that the base kernel can reach, importance weighting cannot recover the missing mass.
```

Support condition as the manuscript states it: `208` line 78 ("The ratio exists when $\mathsf K_j(q,\cdot)$ is absolutely continuous with respect to $\mathsf R_j(q,\cdot)$. Every move the base kernel can make must be open to the proposal, because no finite weight restores missing support"); `s01` line 271 ("They must dominate: $p_0\ll\mathsf R_0$ and $\mathsf K_j(q,\cdot)\ll\mathsf R_j(q,\cdot)$"); `s01` line 275 ("If a proposal assigns zero probability to a measurable set with positive reference probability, the domination condition fails and importance weighting cannot recover the missing mass. Proposal draws outside the reference support receive zero weight"). Flag: `s01` line 275 also states the opposite consequence for guided draws (draws outside the reference support get weight zero); the plate states only the direction of the main text, $\mathsf K\ll\mathsf R$. The first configuration uses the base kernel as proposal, so $\omega_j=\Psi_j$ and the condition holds trivially (`208` line 80).

Old plate panel c (`figS_guid_h`, `figS_guid_g` b): two cases of chosen raised-cosine densities over the next state, base kernel $\mathsf K$ (solid) and proposal $\mathsf R$ (dashed), supports $\mathsf R$ 0.10 to 0.90 and $\mathsf K$ 0.30 to 0.70 (admitted) and $\mathsf R$ 0.10 to 0.62 and $\mathsf K$ 0.30 to 0.90 (rejected); 43 % of the base mass of the rejected pair (0.4325, computed) lies outside the proposal support and was hatched. The supports are the layout numbers of `figS_guid_g`; the density shapes and the 43 % are in no section.

## Caption, panel d and the old panel d (effective sample size)

```markdown
Eight runs carry the normalised weights $(0.46,0.30,0.04,0.04,0.04,0.04,0.04,0.04)$; the effective sample size is $\mathrm{ESS}=1/\sum_k\bar w_k^{2}=1/0.3112\approx3.21$, "about 3 of 8 runs count". One stratified draw copies the heavy runs 4 and 3 times and keeps one light run. Resampling is stratified, runs when the effective sample size falls below $N_{\mathrm p}/2$ and is skipped at the last step; after it every weight is $1/N_{\mathrm p}$, and the ancestor indices, the weights before and after resampling and the effective sample size are stored. The plate draws eight runs because the first configuration has $N_{\mathrm p}\in\{8,16,32\}$. ESS reads the weights only and equals $N_{\mathrm p}$ right after resampling even when every run descends from one ancestor, so the stored ancestor indices are inspected too. ESS is a diagnostic, not an error budget.
```

Check lines: `208` lines 80 to 82 and 97; `s01` Proposition 4.15 (line 351: $\mathrm{ESS}=1/\sum_k\bar w_k^2$, $1\le\mathrm{ESS}\le N$, item 4 of line 356).

Old plate numbers (not on the new plate): equal weights $0.25$ give an effective sample size of $4.00$ ($1/(4\times0.25^2)=1/0.25$); weights $(0.85,0.05,0.05,0.05)$ give $1/0.73\approx1.37$ ($1/(0.85^2+3\times0.05^2)$; the bar height ratio $0.85:0.05=17$). "Four stored particles carry about 1.37 equally weighted trajectories in the second cloud." The old plate also drew a row of discs, each filled by the part of the effective sample size that falls on it (a full disc or a pie wedge), a reading aid for the same number.

## Hutchinson note (the retired plate `figS_geom`, panel b)

Source: `figures/web/plots/figS_geom_g.py` (panel b, retired), `figures/web/notes/figS_geom_g.md`, `figures/alt/src/figS_density.py` (panel d), `figures/web/tables/figS_density.md` (item d), `figures/web/tables/figS_geom.md`. The running-mean plot is no longer drawn. Place: caption list or a short paragraph after Proposition 3.8 in `s01-mathematical-supplement.md` (the Hutchinson estimator is stated in `205-generative-model.md` line 117 and in Proposition 3.8). The numbers 8, -6 and 1 are in no section.

Jacobian of the toy field (a 2 x 2 matrix with chosen entries, not model output):

$$
J=\begin{bmatrix}2&7\\0&-1\end{bmatrix},\qquad \mathrm{tr}\,J=2+(-1)=1 .
$$

The estimator is the mean of $\xi^{\mathrm{T}}J\xi$ over random probe vectors $\xi$ with entries $\pm1$ (Rademacher; covariance the identity), as in section 205.

| Probe $\xi$ | $\xi^{\mathrm{T}}J\xi$ |
|---|---|
| $(1,\,1)$ | $8$ |
| $(1,\,-1)$ | $-6$ |
| paired mean (the orthogonal pair) | $(8-6)/2=1=\mathrm{tr}\,J$ |

For any probe, $\xi^{\mathrm{T}}J\xi=\mathrm{tr}\,J+7\,\xi_1\xi_2=1+7s$ with $s=\xi_1\xi_2=\pm1$ (the entry $J_{21}=0$ and the diagonal terms give $2-1$). Two independent Rademacher probes therefore give $8$ or $-6$ with probability $1/2$ each: mean $1=\mathrm{tr}\,J$, variance $49$. The mean of $N$ independent probes has standard error $7/\sqrt N$:

| $N$ | 1 | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|
| standard error $7/\sqrt N$ | 7.00 | 4.95 | 3.50 | 2.47 | 1.75 | 1.24 |

Five independent probe sequences of 32 Rademacher probes each (running mean of $\xi^{\mathrm{T}}J\xi$ after $N$ probes; seed 20261011, eight bridge variables drawn first with `rng.standard_normal(8)`, then `rng.choice([-1, 1], size=(5, 32, 2))`; same draws as `alt/src/figS_density.py`):

| $N$ | run 1 | run 2 | run 3 | run 4 | run 5 |
|---|---|---|---|---|---|
| 1 | 8 | -6 | 8 | 8 | 8 |
| 2 | 1 | 1 | 1 | 8 | 8 |
| 4 | 1 | 1 | 4.5 | 4.5 | 8 |
| 8 | 1 | 1 | 1 | 6.25 | 4.5 |
| 16 | -0.75 | 0.125 | 0.125 | 5.375 | 1.875 |
| 32 | -1.625 | 0.125 | 0.125 | 1.4375 | 1.875 |

The old plot also drew the line $\mathrm{tr}\,J=1$ and a star at $N=2$ for the orthogonal pair $(1,1),(1,-1)$, whose mean is exactly $1$.

Sampling-variation caveat (text for the caption):

```markdown
For the Jacobian $J=\begin{bmatrix}2&7\\0&-1\end{bmatrix}$ the probe $\xi=(1,1)$ gives $\xi^{\mathrm{T}}J\xi=8$ and the probe $\xi=(1,-1)$ gives $-6$. The paired mean is $(8-6)/2=1$, and $\mathrm{E}[\xi^{\mathrm{T}}J\xi]=\mathrm{tr}(J)=1$. Finite independent probe averages usually retain sampling variation: in this toy a single probe has variance 49, so the mean of 32 probes has standard error about 1.2, and the five runs at 32 probes lie between $-1.6$ and $1.9$ around the true value 1. The orthogonal pair recovers the trace of this 2 x 2 matrix exactly; two arbitrary probes need not.
```

The exact match of the orthogonal pair belongs to this 2 x 2 matrix and these two probes. It says nothing about the divergence estimate of the trained model, about its variance, or about how many probes a run needs.

## Content that is no longer in the figure

- Old `figS_guid_h` panel a (rings of two losses, gradient arrows, $w$ and $-w$), panel b (circle and ellipse in the plane of steps), panel c (two kernel densities with hatched mass), panel d (sorted weight bars 0.25 x 4 and 0.85, 0.05 x 3, disc row): replaced by the pictures of b, c and d of the new plate; the support condition is the Guide sub-line.
- Old key texts: "gradients: uphill", "$w$: shortest mix of $g_1$ and $g_2$ (dotted)", "$-w$: direction to move", "rings: equal loss; lower is better inside", "latent plane: two latent coordinates; $G=I$ here", "equal Euclidean length 0.224", "equal regularised metric length 0.292", "sensitive direction", "base kernel $K$", "proposal $R$", "outside proposal $R$", "condition holds", "condition fails", "next state", "ESS = effective sample size = 1 / sum of squared weights", "filled discs: effective sample size, from weights only", "provisional weights; 0.25 and 0.73 = sum of squared weights".
- The trust-region and resampling toys of the old `fig_modules_1` stay in `tables/fig_modules_1.md`.
