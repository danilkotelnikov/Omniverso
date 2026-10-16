# figS_uot_2: panels d and e

Source: `figures/alt/src/figS_uot_2.py`, `figures/web/figs/figS_uot_2.html`, `figures/web/notes/figS_uot_2.md`, `figures/out/figS_uot.png`, caption `figures/captions/figS_uot.md`. Panel f (epitope sets, the two bars) stays a picture.

## d. Contact lane and comparison lane: an equation block and caption lines

Place for the block: `s01-mathematical-supplement.md`, "Transport and particle limits", directly after the paragraph that ends "...makes the problem strictly convex." (line 217), before "Lemma 4.1". There $\mathrm{OT}_{\varepsilon,\rho}$ is defined and $\rho=\rho_{\mathrm{OT}}$, $\varepsilon=\varepsilon_{\mathrm{OT}}$. The formula is not in any section now. Section 207 line 31 only says that Sinkhorn divergences remove the entropic bias. The formula is in `documentation/Engine/00 Mathematical Foundations.md` (line 962) and matches the figure.

Place for the lane lines: the caption of the new plate figS_uot_2, or the text right after the block.

Markdown, block:

```markdown
The debiased statistic compares two positive measures $\alpha$ and $\beta$ on one common space $\mathcal Z$. Here $\mathrm{OT}=\mathrm{OT}_{\varepsilon,\rho}$ is built from one symmetric cost, and $\mathfrak m$ is the total mass:

$$
S_{\varepsilon,\rho}(\alpha,\beta)=\mathrm{OT}(\alpha,\beta)-\tfrac{1}{2}\mathrm{OT}(\alpha,\alpha)-\tfrac{1}{2}\mathrm{OT}(\beta,\beta)+\tfrac{\varepsilon}{2}\big(\mathfrak m(\alpha)-\mathfrak m(\beta)\big)^{2}.
$$
```

Markdown, caption lines:

```markdown
**d,** Two lanes use different declared costs.

- Contact lane, antibody to epitope: the RE cost $C_{RE}$, then the contact plan $\Gamma^{\star}_{\mathrm{UOT}}$, then the consumers (condition, guide, evaluate).
- Comparison lane, one common space: $\alpha,\beta$ on $\mathcal Z$, then cross and self OT with one symmetric cost, then the debiased report $S_{\varepsilon,\rho}(\alpha,\beta)$.
```

Check lines:

- $S_{\varepsilon,\rho}(\alpha,\beta)=\mathrm{OT}(\alpha,\beta)-\frac12\mathrm{OT}(\alpha,\alpha)-\frac12\mathrm{OT}(\beta,\beta)+\frac{\varepsilon}{2}(\mathfrak m(\alpha)-\mathfrak m(\beta))^2$: `alt/src/figS_uot_2.py:75-78`; `web/figs/figS_uot_2.html:44`.
- "positive measures on one common space": "Common space", $\alpha,\beta$ on $\mathcal Z$: `figS_uot_2.py:70`; html:40. "positive" and the definition of $\mathfrak m$ as the total mass are from `documentation/Engine/00 Mathematical Foundations.md:962-973`. The figure labels $\mathfrak m(\beta)$ "mass" (`figS_uot_2.py:95`).
- "Cross + self OT", "one symmetric cost": `figS_uot_2.py:71`; html:41.
- "Debiased report", $S_{\varepsilon,\rho}(\alpha,\beta)$: `figS_uot_2.py:72`; html:42.
- "Contact lane: antibody to epitope", "RE cost" $C_{RE}$, "Contact plan" $\Gamma^{\star}_{\mathrm{UOT}}$, "Consumers", "condition, guide, evaluate": `figS_uot_2.py:61,63-65`; html:34-37.
- "Comparison lane: one common space": `figS_uot_2.py:68`; html:39.
- "The two lanes use different declared costs.": `figS_uot_2.py:79`; html:45.
- Full-system status of the whole panel: `figS_uot_2.py:44`; `notes/figS_uot_2.md` ("Status and colour"). The lines carry no status words. The plate note "Dashed outline, full system" has no object left once the boxes go. The author decides whether to say "full system" in the caption.

## e. Mass correction: one caption sentence

Place: caption of the new plate figS_uot_2 for the plot that stays, or the sentence after the block above.

Markdown:

```markdown
The mass correction is quadratic in the mass gap: for $\mathfrak m(\alpha)=1.0$, $\mathfrak m(\beta)=0.8$ and $\varepsilon=0.1$ it is $0.1(1.0-0.8)^2/2=0.002$.
```

Check lines:

- "mass correction: $0.1(1.0-0.8)^2/2=0.002$": `figS_uot_2.py:87` (asserted at 27: `corr(1.0, 0.8) = 0.002`); html:51.
- "mass $\mathfrak m(\beta)$ with $\mathfrak m(\alpha)=1.0$, $\varepsilon=0.1$": `figS_uot_2.py:95`; html:50.
- "The mass term is quadratic in the mass gap" is the dropped panel title: `figS_uot_2.py:82`; `notes/figS_uot_2.md` ("Dropped panel titles").
