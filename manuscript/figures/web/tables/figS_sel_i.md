# figS_sel_i, demoted content (tables), 2026-10-16

Everything the old plate figS_sel_g drew as mathematics (utility curve with KL ball, gain against coverage, 2 x 2 transport plan with marginals) moved here. Sources: `notes/figS_sel_g.md`, `tables/figS_sel.md`, manuscript section "Decisions under ambiguity and portfolio selection" (Methods, sec_selection). All values are provisional worked-example numbers, not measurements and not Omniverso output. The utility-curve and gain numbers below were recomputed on 2026-10-16 from the formulas (Python, math module) and agree with the manuscript text (0.515, 0.439, 0.468, 0.713, 0.598).

## Table T1: two-world utility example (old panel a)

| Quantity | Value |
|---|---|
| Reference weights pi | (0.5, 0.5) |
| Utilities U | (0.9, 0.3) |
| Risk aversion eta | 2 |
| Plain mean under pi | 0.6 |
| Adversarial weights nu* | (0.231, 0.769) |
| Entropic pessimistic utility U_ent | 0.515 (= mean at nu* 0.439 + KL penalty 0.076) |
| Hard KL ball, radius about 0.100 | admits nu = (0.28, 0.72), mean 0.468 (KL = 0.1002) |

Formulas (manuscript wording):
- U_ent(X, A) = -(1/eta) log( sum_j pi_j exp(-eta U_j(X, A)) ), eta > 0.
- U_ent = min over nu of { sum_j nu_j U_j + (1/eta) KL(nu | pi) }, with nu*_j = pi_j exp(-eta U_j) / sum_k pi_k exp(-eta U_k).
- U_KL-ball(delta) = min{ sum_j nu_j U_j : KL(nu | pi) <= delta } = sup over lambda_DRO >= 0 of [ -lambda_DRO log sum_j pi_j exp(-U_j / lambda_DRO) - lambda_DRO delta ]; the entropic form fixes lambda_DRO = 1/eta.

## Table T2: curve behind old panel a (mean and penalised objective against the weight nu_2 on world 2)

| nu_2 | mean = nu . U | mean + KL(nu | pi) / eta |
|---|---|---|
| 0.500 | 0.600 | 0.600 |
| 0.600 | 0.540 | 0.550 |
| 0.700 | 0.480 | 0.521 |
| 0.720 | 0.468 | 0.518 (KL ball point) |
| 0.769 | 0.439 | 0.515 (minimum, entropic value) |
| 0.800 | 0.420 | 0.516 |
| 0.900 | 0.360 | 0.544 |
| 1.000 | 0.300 | 0.647 |

## Table T3: candidates against two targets (old panel b)

| Candidate | p_1 (target 1) | p_2 (target 2) |
|---|---|---|
| A | 0.8 | 0.1 |
| B | 0.2 | 0.7 |
| C | 0.5 | 0.5 |

Coverage F_cov(B) = sum_j w_j log(1 + sum over X in B of p_j(X)), here w_j = 1. Gain of adding X to a set with coverage S_j on target j: sum_j w_j log(1 + p_j(X) / (1 + S_j)). Open marks of the old plot: B alone (S = 0), 0.713. Filled marks: B after A (S = p(A) = (0.8, 0.1)), 0.598 (= 1.281 - 0.683). These are the two values printed in panel c ("alone 0.71", "after another 0.60"); in the manuscript check A covers target 1 and B mostly target 2, so the figure says "after another", not "on the same patch".

Pair scores for N = 2: {A, B} 1.281; {A, C} 1.303; {B, C} 1.319. F_cov(B) = 0.713, F_cov(A) = 0.683.

Gain of B on one target against the coverage S already there (curve of old panel b):

| S | target 1 (p = 0.2) | target 2 (p = 0.7) |
|---|---|---|
| 0 | 0.182 | 0.531 |
| 0.1 | 0.167 | 0.492 |
| 0.2 | 0.154 | 0.460 |
| 0.4 | 0.134 | 0.405 |
| 0.6 | 0.118 | 0.363 |
| 0.8 | 0.105 | 0.329 |
| 1.0 | 0.095 | 0.300 |
| 1.4 | 0.080 | 0.256 |

Reference configuration of the manuscript: N = 5, c_max = 2, R_self = 0, a collision when two designs lie in one CDR-H3 cluster at 80 percent identity (at most two designs per cluster for N = 5). Greedy forward selection reaches at least 1 - (1 - 1/N)^N of the optimum under a size constraint alone (0.672 at N = 5).

## Table T4: 2 x 2 transport plan (old panel c; moved out of the figure)

Plan Gamma = diag(0.4, 0.3), reference masses mu_R = mu_E = (0.5, 0.5), cost C = [[0, 2], [2, 0]].

| | E1 | E2 | row marginal |
|---|---|---|---|
| R1 | 0.4 (cost 0) | 0.0 (cost 2) | 0.4 |
| R2 | 0.0 (cost 2) | 0.3 (cost 0) | 0.3 |
| column marginal | 0.4 | 0.3 | matched mass 0.7 |

Unmatched mass 0.3 per side (0.1 and 0.2 for the two rows, and the same for the columns); each marginal KL = 0.05749. The objective terms 0.05749 + 0.05749 + 0.05427 = 0.16926 with a cost term of 0.00000 belong to another plate. The plan is written by hand, not solver output.

## Table T5: placement counts (panel d) and the metrics they give

| Quantity | Value |
|---|---|
| Requested epitope residues | 10 = 4 epitope only + 6 overlap |
| Contacted antigen residues | 8 = 6 overlap + 2 contact only |
| Precision P_E = 6/8 | 0.75 |
| Coverage R_E = 6/10 | 0.60 |
| EpiF1 = 2 x 6 / (12 + 4 + 2) | 0.667 |

Epitope registration reuses P_E, R_E and EpiF1 of the conditioning section, computed on the selected pose (Judging and specificity). The c1 render of PDB 1MEL (c1__ag) shows 24 epitope residues, not 10, so no structure sits in panel d.

## Table T6: values drawn in panel b (provisional; designs 2 and 3 are chosen for the picture)

World 1 and world 2 have reference weights (0.5, 0.5); eta = 2. One rule gives every cautious score: U_ent = -(1/eta) log( 0.5 exp(-eta U_1) + 0.5 exp(-eta U_2) ). The page computes the numbers from this rule and asserts them at load (0.515, 0.5475, 0.490). Ranks are among a pool of 10 designs; the seven designs not drawn are assumed to score below 0.4 in world 1, and in world 2 one scores above 0.6 and six score between 0.3 and 0.5.

| Design | U (world 1, world 2) | Rank (world 1, world 2) | Average | Worst world | Cautious score U_ent (shown) |
|---|---|---|---|---|---|
| 1 | (0.9, 0.3) | (1st, 10th) | 0.60 | 0.3 | 0.515 (0.515; the manuscript's check example) |
| 2 | (0.6, 0.5) | (2nd, 3rd) | 0.55 | 0.5 | 0.5475 (0.548) |
| 3 | (0.4, 0.6) | (3rd, 2nd) | 0.50 | 0.4 | 0.490 (0.490) |

The average would pick design 1 (0.60); the cautious score picks design 2 (0.548 against 0.515 and 0.490). The cautious score lies strictly between the worst world and the average in each row, and the weights shift toward the worse world: nu* = (0.231, 0.769) for design 1, (0.45, 0.55) for design 2, (0.599, 0.401) for design 3 (the worse world is world 2, world 2 and world 1 respectively). Design 1 is the manuscript's own check example; designs 2 and 3 are not in the manuscript.

## Table T7: panel c, which designs aim where (pictogram choices, no data)

| Row | Designs | Aimed at | Reading |
|---|---|---|---|
| Top three scores | 1, 2, 3 | patch 1, patch 1, patch 1 | patch 2 not covered |
| Chosen together | 1, 2, 4 | patch 1, patch 1, patch 2 | both patches covered; design 4 replaces design 3 |

Gain bars (manuscript check, two targets of weight 1, p(A) = (0.8, 0.1), p(B) = (0.2, 0.7)): in the figure design 2 plays B and design 1 plays A. Alone 0.713 (shown 0.71); after design 1 0.598 (shown 0.60); the stub is the difference, 0.115.
