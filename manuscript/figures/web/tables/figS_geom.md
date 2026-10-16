# figS_geom (retired): Hutchinson running means, matrix J, probe values and the sampling-variation caveat

Source: `figures/web/plots/figS_geom_g.py` (panel b, retired), `figures/web/notes/figS_geom_g.md`, `figures/alt/src/figS_density.py` (panel d), `figures/web/tables/figS_density.md` (item d). The plate figS_geom is retired (BRIEF-H 4.6): its panel a (circle and ellipse of the regularised metric) is now panel b of `figS_guid_h`; its panel b, the running-mean plot below, is no longer drawn. The numbers are re-asserted and printed by `plots/figS_guid_h.py` (block "carried over from figS_geom_g panel b").

Place: caption list or a short paragraph after Proposition 3.8 in `s01-mathematical-supplement.md` (the Hutchinson estimator is stated in `205-generative-model.md` line 117 and in Proposition 3.8). The numbers 8, -6 and 1 are in no section.

## The toy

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

For any probe, $\xi^{\mathrm{T}}J\xi=\mathrm{tr}\,J+7\,\xi_1\xi_2=1+7s$ with $s=\xi_1\xi_2=\pm1$ (the entry $J_{21}=0$ and the diagonal terms give $2-1$). Two independent Rademacher probes therefore give $8$ or $-6$ with probability $1/2$ each: mean $1=\mathrm{tr}\,J$, variance $49$ (asserted in the script). The mean of $N$ independent probes has standard error $7/\sqrt N$:

| $N$ | 1 | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|
| standard error $7/\sqrt N$ | 7.00 | 4.95 | 3.50 | 2.47 | 1.75 | 1.24 |

## The retired plot: five running means

Five independent probe sequences of 32 Rademacher probes each; the line is the running mean of $\xi^{\mathrm{T}}J\xi$ after $N$ probes. Same draws as `alt/src/figS_density.py`: seed 20261011, eight bridge variables drawn first (`rng.standard_normal(8)`), then `rng.choice([-1, 1], size=(5, 32, 2))`. Values printed by `plots/figS_guid_h.py`:

| $N$ | run 1 | run 2 | run 3 | run 4 | run 5 |
|---|---|---|---|---|---|
| 1 | 8 | -6 | 8 | 8 | 8 |
| 2 | 1 | 1 | 1 | 8 | 8 |
| 4 | 1 | 1 | 4.5 | 4.5 | 8 |
| 8 | 1 | 1 | 1 | 6.25 | 4.5 |
| 16 | -0.75 | 0.125 | 0.125 | 5.375 | 1.875 |
| 32 | -1.625 | 0.125 | 0.125 | 1.4375 | 1.875 |

The old plot also drew the line $\mathrm{tr}\,J=1$ and a star at $N=2$ for the orthogonal pair $(1,1),(1,-1)$, whose mean is exactly $1$.

## Sampling-variation caveat (text for the caption)

```markdown
For the Jacobian $J=\begin{bmatrix}2&7\\0&-1\end{bmatrix}$ the probe $\xi=(1,1)$ gives $\xi^{\mathrm{T}}J\xi=8$ and the probe $\xi=(1,-1)$ gives $-6$. The paired mean is $(8-6)/2=1$, and $\mathrm{E}[\xi^{\mathrm{T}}J\xi]=\mathrm{tr}(J)=1$. Finite independent probe averages usually retain sampling variation: in this toy a single probe has variance 49, so the mean of 32 probes has standard error about 1.2, and the five runs at 32 probes lie between $-1.6$ and $1.9$ around the true value 1. The orthogonal pair recovers the trace of this 2 x 2 matrix exactly; two arbitrary probes need not.
```

Caveat in words: the exact match of the orthogonal pair belongs to this 2 x 2 toy and these two probes. It says nothing about the divergence estimate of the trained model, about its variance, or about how many probes a run needs. The toy has no model output in it.

## Check lines

- $J$, $8$, $-6$, $1$, `tr J = 1`: `plots/figS_guid_h.py` block "carried over from figS_geom_g panel b" (asserts `qa == 8`, `qb == -6`, `(qa + qb)/2 == 1 == trace(J)`, `quad` values in {8, -6}, `quad == 1 + 7 xi_1 xi_2`, variance 49).
- Running means: same block; seed `20261011`, probes `rng.choice([-1., 1.], size=(5, 32, 2))` after `rng.standard_normal(8)`.
- Old plot: `plots/figS_geom_g.py` lines 47-58 and 97-107; old note `notes/figS_geom_g.md` ("Caption text to add").
- The standard errors $7/\sqrt N$ and the range $-1.6$ to $1.9$ are computed from the two items above; they are not in the manuscript text.
