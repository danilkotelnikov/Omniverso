# Stochastic sampling and intrinsic density use distinct but compatible differential identities

**Slug.** `fig-07-stochastic-density`.

**Target section.** Engine.

**Panels (from build source).** A, B, C, D.

**Canvas.** 183 mm wide by 145 mm tall.

**Width class.** intermediate.

**Aspect ratio.** 1.2621.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

An illustrative stochastic interpolant adds a Gaussian bridge term $\gamma(u)\zeta$ to a deterministic endpoint interpolation; $\gamma$ vanishes at $u=0$ and $u=1$.

## Prose prompt block

```
A print-ready scientific figure titled "Stochastic sampling and intrinsic density use distinct but compatible differential identities". The plate is a single vector figure, 183 millimetres wide by 145 millimetres tall, aspect ratio 1.2621. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panels C and D on the bottom. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is stochastic interpolation and score identity. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "$I(u,q_0,q_1)$". Panel A label: "$\bar q_u=I+\gamma\zeta$". Panel A label: "master time u". Panel A label: "illustrative state coordinate". Panel A label: "$s(q)=-\mathrm{E}[\zeta\mid q]/\gamma=1.25$". Panel B is Fokker-Planck cancellation for a matched stochastic path. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "B". Panel B label: "Velocity field". Panel B label: "$b(u,q)$". Panel B label: "Transport PDE". Panel B label: "$\partial_up=-\nabla\cdot(bp)$". Panel B label: "Marginal". Panel B label: "$p_u$". Panel B label: "Matched SDE". Panel B label: "$\mathrm{d}Q=(b+\epsilon\nabla\log p)\,\mathrm{d}u+\sqrt{2\epsilon}\,\mathrm{d}W$". Panel B label: "Same marginal". Panel B label: "$-\nabla\cdot(\epsilon\nabla p)+\epsilon\Delta p=0$". Panel C is instantaneous change of variables under expansion and contraction. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "master time u". Panel C label: "$\log p_u-\log p_0$". Panel C label: "$\mathrm{d}\log p/\mathrm{d}u=-\mathrm{div}\,f$". Panel C label: "$\mathrm{div}\,f=\dot t_x\,\mathrm{tr}J_x+\dot t_z\,\mathrm{tr}J_z$". Panel D is exact two-probe Hutchinson trace example. Panel D draws only the labels listed for panel D below, verbatim, in the order given. Panel D label: "D". Panel D label: "Jacobian J". Panel D label: "[ 2   7 ]\n[ 0  -1 ]". Panel D label: "Probe (1,1)". Panel D label: "$\xi^\top J\xi=8$". Panel D label: "Probe (1,-1)". Panel D label: "$\xi^\top J\xi=-6$". Panel D label: "Paired mean". Panel D label: "$(8-6)/2=1$". Panel D label: "$\mathrm{E}[\xi^\top J\xi]=\mathrm{tr}(J)=1$". Panel D label: "Finite independent probe averages\nusually retain sampling variation.". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `$I(u,q_0,q_1)$`

- `$\bar q_u=I+\gamma\zeta$`

- `master time u`

- `illustrative state coordinate`

- `$s(q)=-\mathrm{E}[\zeta\mid q]/\gamma=1.25$`

### Panel A source-only strings (present in build source, not drawn on canvas)

- `declared score example is inconsistent`

### Panel B drawable labels

- `B`

- `Velocity field`

- `$b(u,q)$`

- `Transport PDE`

- `$\partial_up=-\nabla\cdot(bp)$`

- `Marginal`

- `$p_u$`

- `Matched SDE`

- `$\mathrm{d}Q=(b+\epsilon\nabla\log p)\,\mathrm{d}u+\sqrt{2\epsilon}\,\mathrm{d}W$`

- `Same marginal`

- `$-\nabla\cdot(\epsilon\nabla p)+\epsilon\Delta p=0$`

### Panel C drawable labels

- `master time u`

- `$\log p_u-\log p_0$`

- `$\mathrm{d}\log p/\mathrm{d}u=-\mathrm{div}\,f$`

- `$\mathrm{div}\,f=\dot t_x\,\mathrm{tr}J_x+\dot t_z\,\mathrm{tr}J_z$`

### Panel C source-only strings (present in build source, not drawn on canvas)

- `contraction $\beta=-1$`

- `expansion $\beta=1$`

- `center left`

### Panel D drawable labels

- `D`

- `Jacobian J`

- `[ 2   7 ]
[ 0  -1 ]`

- `Probe (1,1)`

- `$\xi^\top J\xi=8$`

- `Probe (1,-1)`

- `$\xi^\top J\xi=-6$`

- `Paired mean`

- `$(8-6)/2=1$`

- `$\mathrm{E}[\xi^\top J\xi]=\mathrm{tr}(J)=1$`

- `Finite independent probe averages
usually retain sampling variation.`

### Panel D source-only strings (present in build source, not drawn on canvas)

- `Hutchinson arithmetic differs from declared values`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 0, 1, 201, 1.25, 1.5, 28, 4, -1.18, 1.18, 8, 0.98, 0.05, 8.5, 1.14, 10, 0.075, 9.5

### Panel B numeric literals

- 0.03, 0.14, 8.5

### Panel C numeric literals

- 0, 1, 101, 0.75, -1.18, 1.18, 8, 0.98, 0.05, 8.5, 0.94, 1.5, 28, 4, 1.14, 10, 0.075, 9.5

### Panel D numeric literals

- 0.03, 0.18, 8.5, 0.09, 8

## Panel geometry (grid position and span)

The 12-column grid is used by every plate.

Panel positions in the current plate follow the build source when the build renders more panels than the layout skeleton declares; otherwise they follow the layout skeleton.

panels A and B on the top; panels C and D on the bottom.

## Palette hexes with semantic roles

- `#247A73`, Qualified, validated or accepted state (stroke).

- `#A14E47`, Failure, exclusion or blocked state (stroke).

- `#3F67A6`, Input, data or observation (stroke).

- `#F1EAFE`, Learned or trainable component (fill).

- `#685099`, Learned or trainable component (stroke).

- `#56616D`, Neutral line.

- `#46515D`, Secondary text.

## Aspect ratio (from declared millimetres, not from rendered pixels)

aspect_ratio = width_mm / depth_mm = 183 / 145 = 1.262100.

## Target section

Target section for the manuscript: Engine.

Purpose recorded in the build source: Stochastic interpolation, score, divergence, density.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **gaussian_bridge_endpoints** (panel A). Identity: gamma(u) vanishes at u = 0 and u = 1; not a derived numeric identity. Independent recomputation passes. Expected value: `None`.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: none identified beyond the generic set.

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
