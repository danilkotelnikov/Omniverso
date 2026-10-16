# figS_sel, demoted content (tables), 2026-10-16

Source: `figures/alt/src/figS_risk_2.py` and `figures/alt/src/figS_risk_1.py`. Both belong in a Word table or in the caption of plate figS_sel, not in the picture. All values are worked-example numbers chosen for the supplement, not measurements.

## Table S-sel-1: candidate coverage probabilities (old figS_risk_2 panel d, first line)

| Candidate | p_1 (target 1) | p_2 (target 2) |
|---|---|---|
| A | 0.8 | 0.1 |
| B | 0.2 | 0.7 |
| C | 0.5 | 0.5 |

Gain of adding B to a set that already covers target j to the degree S: log(1 + p_j(B) / (1 + S)) with weights w_j = 1. In the plot, the open marks sit at S = 0 (B alone: 0.713 over both targets) and the filled marks at S = p_j(A) = 0.8 and 0.1 (B after A: 0.598 over both targets).

## Table S-sel-2: pair scores for N = 2 (old figS_risk_2 panel d, last line)

| Set | F_cov |
|---|---|
| {A, B} | 1.281 |
| {A, C} | 1.303 |
| {B, C} | 1.319 |

F_cov(B) = 0.713 and F_cov(A) = 0.683 (so {A, B} minus A gives 0.598).

## Table S-sel-3: two-world example (old figS_risk_1 panel b, a caption sentence)

| Quantity | Value |
|---|---|
| Reference weights pi | (0.5, 0.5) |
| Utilities U | (0.9, 0.3) |
| eta | 2 |
| Adversarial weights nu* | (0.231, 0.769) |
| U_ent | 0.515 (= mean 0.439 + KL penalty 0.076) |
| KL ball, radius about 0.100 | admits nu = (0.28, 0.72) with mean 0.468 (delta approx. 0.100) |

## Plan example (old figS_uot_1 panel b, text lines under the matrix)

Plan Gamma = diag(0.4, 0.3), reference masses mu_R = mu_E = (0.5, 0.5), cost C = [[0, 2], [2, 0]]. Rows = (0.4, 0.3), columns = (0.4, 0.3); each marginal KL = 0.05749; matched mass 0.7; unmatched 0.3 per side. (The five objective terms of old panel c, 0.05749 + 0.05749 + 0.05427 = 0.16926 with the cost term 0.00000, belong to another plate.)
