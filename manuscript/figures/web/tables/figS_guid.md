# figS_guid (plate figS_guid_h): demoted text, caption lines and re-pointing of references

Source: `figures/web/figs/figS_guid_h.html`, `plots/figS_guid_h.py`, `notes/figS_guid_h.md`; old plates `figS_guid_g` and `figS_geom_g` (retired, both absorbed); manuscript text `sections/208-guidance-and-smc.md` lines 42 to 82 and `sections/s01-mathematical-supplement.md` lines 267 to 275, 351 to 360, 503 to 509. No section file was edited.

## Panel letters and references to re-point

| Panel | Content | Old plate | Manuscript place that cites it |
|---|---|---|---|
| a | two losses, one step (minimum-norm combination) | figS_guid_g a | `208` line 64 says "Supplementary Figure S3b": now S3a |
| b | equal cost is not equal length (decoder metric) | figS_geom_g a | `208` lines 42 to 48 (decoder-feature metric) cite no figure yet; `s01` line 503 cites `{{REF:figS_math}}`: add the plate here |
| c | support condition | figS_guid_g b | `208` line 78 says "S3c": unchanged |
| d | weights can collapse (effective sample size) | figS_guid_g c | `208` line 82 says "S3d": unchanged |

The plate list `{{IMG:figS_math}}`, `{{IMG:figS_density}}`, `{{IMG:figS_guidance}}` in `s07-supplementary-figures.md` lines 5 to 9 needs one entry `figS_guid_h` for these four panels; `figS_geom` has no entry of its own (it never entered the manuscript). The Hutchinson panel of figS_density d is in `tables/figS_geom.md`.

## Caption, panel a (equation text that left the picture)

```markdown
For $G=I$, $g_1=(1,0)$ and $g_2=(0,2)$ (axes: whitened state coordinates 1 and 2), the minimum-norm convex combination has weights $\lambda^\star=(0.8,0.2)$ and $w=0.8\,g_1+0.2\,g_2=(0.8,0.4)$. Then $g_1^{\mathrm{T}}w=g_2^{\mathrm{T}}w=\lVert w\rVert^2=0.8$, so $-w$ lowers both losses to first order. The dotted line joins the convex combinations of $g_1$ and $g_2$; the small square marks the right angle between $w$ and that line. The rings are level sets of two chosen loss functions, $f_1=\tfrac12[(x+1)^2+y^2]$ and $f_2=\tfrac12x^2+(y+1)^2$, whose gradients at the current state $(0,0)$ are $g_1$ and $g_2$; the manuscript fixes only the gradients. After the full step $-w$ the state is $(-0.8,-0.4)$, where $f_1=0.1$ (was $0.5$) and $f_2=0.68$ (was $1$): both losses fall. The figure draws two rings per loss (levels $0.5$ and $0.05$ for $f_1$, $1$ and $0.15$ for $f_2$); the plane is the latent plane, with two design coordinates.
```

Check lines: weights and `w`: `plots/figS_guid_h.py` (a, asserts); text of the example: `208` line 64 ("As a check of this property, $G=I$, $g_1=(1,0)$ and $g_2=(0,2)$ give the weights $(0.8,0.2)$ and $w=(0.8,0.4)$, and both inner products equal $\lVert w\rVert^2=0.8$"). The contour functions and the values 0.5, 0.1, 1, 0.68 are in no section; they are chosen and computed in the script.

## Caption, panel b

```markdown
The metric is $G_\phi=J_h^{\mathrm{T}}W_hJ_h+\tau_{\mathrm{ridge}}I$. With $J_h=\mathrm{diag}(2,1)$, $W_h=I$ and $\tau_{\mathrm{ridge}}=0.1$ it is $G=\mathrm{diag}(4.1,1.1)$ (the ridge is included: $4.0+0.1$ and $1.0+0.1$). The grey circle holds all steps of the Euclidean length of $\Delta q=(0.1,0.2)$, the maroon ellipse all steps of the same metric length $\lVert\Delta q\rVert_G=\sqrt{4.1\cdot0.1^2+1.1\cdot0.2^2}=\sqrt{0.085}\approx0.292$; the step lies on both ($\lVert\Delta q\rVert\approx0.224$ Euclidean, $0.292$ in the metric; $\Delta q$ is a step in the design state). Along $\Delta q_1$ the ellipse reaches 0.144 and the circle 0.224 (a smaller allowed step: the first state direction moves its decoded feature twice as strongly); along $\Delta q_2$ the ellipse reaches 0.278 (a larger allowed step). Grid cells are 0.1 x 0.1.
```

Check lines: `G`, `0.085`, `0.292`: `plots/figS_guid_h.py` (b, asserts); old note `notes/figS_geom_g.md`. The reaches 0.144, 0.224 and 0.278 are computed in the script (`ex`, `rc`, `ey`) and printed on no part of the figure.

## Caption, panel c

```markdown
An incremental weight $\omega_j=\Psi_j\,\mathrm{d}\mathsf K_j/\mathrm{d}\mathsf R_j$ exists where the base kernel $\mathsf K_j(q,\cdot)$ is absolutely continuous with respect to the proposal kernel $\mathsf R_j(q,\cdot)$. Every move the base kernel can make must be open to the proposal, because no finite weight restores missing support. In the figure the base kernel is called the base model $K$ and the proposal kernel the guide $R$. Upper pair: the support of $\mathsf K$ lies inside that of $\mathsf R$ (admitted). Lower pair: part of the base mass lies where the proposal has none (hatched), so the proposal is rejected; the figure says "hatched base mass the guide cannot reach". The curves are chosen raised-cosine densities over the next state (supports $\mathsf R$ 0.10 to 0.90 and $\mathsf K$ 0.30 to 0.70 in the upper pair; $\mathsf R$ 0.10 to 0.62 and $\mathsf K$ 0.30 to 0.90 in the lower pair); 43 % of the base mass of the lower pair lies outside the proposal support. The bars under the axis show the supports.
```

Check lines: first two sentences: `208` line 78 (quoted); the same condition with the dominance wording: `s01` line 271 ("They must dominate: $p_0\ll\mathsf R_0$ and $\mathsf K_j(q,\cdot)\ll\mathsf R_j(q,\cdot)$") and line 275. The supports (0.10, 0.62, 0.90, 0.30, 0.70) are the layout numbers of the old plate figS_guid_g; the density shapes and the 43 % (0.4325, the base mass above 0.62, computed in the script) are in no section.

Flag for the author: the same section also states the opposite direction for the guided draws: `s01` line 275, "Proposal draws outside the reference support receive zero weight". The plate draws only the direction that the main text and the notation table ask for ($\mathsf K\ll\mathsf R$). The phrase of the brief, "the guide may only reweight what the base model can reach", reads as $\mathsf R\ll\mathsf K$; the panel title is therefore "Guide must cover the base model".

## Caption, panel d

```markdown
Equal weights $0.25$ give an effective sample size (ESS) of $4.00$; weights $(0.85,0.05,0.05,0.05)$ give $1/0.73\approx1.37$. $\mathrm{ESS}=1/\sum_k\bar w_k^{2}$; $1/(4\times0.25^2)=1/0.25=4.00$; $1/(0.85^2+3\times0.05^2)=1/0.73\approx1.37$. Four stored particles carry about 1.37 equally weighted trajectories in the second cloud (discs: each of the four discs is filled by the part of the effective sample size that falls on it, a full disc or a pie wedge, so the filled areas add up to 1.37). ESS is a diagnostic, not an error budget.
```

Check lines: formulas and numbers: `s01` line 351 (Proposition 4.15) and `208` line 82; the sentences "Four stored particles carry ..." and "ESS is a diagnostic, not an error budget." are from the old plate (`notes/figS_guid_g.md`, panel c). The bar height ratio 0.85 : 0.05 = 17 is asserted in the script (it was the disc area ratio of the old plate). The discs are a reading aid for the same number, not a new quantity.

## Content that is no longer in the figure

- Old `figS_guid_g` panel c discs with area = weight: replaced by sorted bars and a disc row for the effective sample size.
- Old status chevron "Full system / designed": replaced by the sub-line "illustration" of each panel and the claim-boundary line.
- Old panel b of `figS_geom_g` (Hutchinson running means): `tables/figS_geom.md`.
- The trust-region and resampling toys of the old `fig_modules_1` (panels c and d) are not drawn here; they stay in `tables/fig_modules_1.md`.
- Old key texts: "gradients, min-norm, convex combinations, descent" (now "gradients: uphill", "w: shortest mix of g1 and g2 (dotted)", "-w: direction to move"), "equal Euclidean steps", "equal regularised metric length", "proposal R", "base K", "admitted", "rejected", "outside R", "next state", "equal", "concentrated", "particle", "area = weight" (gone with the discs).
