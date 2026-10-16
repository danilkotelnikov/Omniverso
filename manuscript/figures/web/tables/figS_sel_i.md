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

## Table T5: placement counts of the old plate (figS_sel_g) and the metrics they give; the new panel d uses the real counts of T8

| Quantity | Value |
|---|---|
| Requested epitope residues | 10 = 4 epitope only + 6 overlap |
| Contacted antigen residues | 8 = 6 overlap + 2 contact only |
| Precision P_E = 6/8 | 0.75 |
| Coverage R_E = 6/10 | 0.60 |
| EpiF1 = 2 x 6 / (12 + 4 + 2) | 0.667 |

Epitope registration reuses P_E, R_E and EpiF1 of the conditioning section, computed on the selected pose (Judging and specificity). These were hand-chosen counts (10 requested = 4 + 6, 8 contacted = 6 + 2); the new panel d shows a real render and the counts of T8.

## Table T6: values drawn in panel b (provisional; designs 2 and 3 are chosen for the picture)

World 1 and world 2 have reference weights (0.5, 0.5); eta = 2. One rule gives every cautious score: U_ent = -(1/eta) log( 0.5 exp(-eta U_1) + 0.5 exp(-eta U_2) ). The page computes the numbers from this rule and asserts them at load (0.515, 0.5278, 0.490) and that each cautious score lies strictly between the worst world and the average. All scores are printed with two decimals. Ranks are among a pool of 10 designs; the seven designs not drawn are assumed to score below 0.4 in world 1, and in world 2 one scores above 0.6 and six score between 0.3 and 0.4.

| Design | U (world 1, world 2) | Rank (world 1, world 2) | Average | Worst world | Cautious score U_ent (printed) | Weights nu* (world 1, world 2) |
|---|---|---|---|---|---|---|
| 1 | (0.9, 0.3) | (1, 10) | 0.60 | 0.3 | 0.5149 (0.51; the manuscript's check example, 0.515) | (0.231, 0.769) |
| 2 | (0.7, 0.4) | (2, 3) | 0.55 | 0.4 | 0.5278 (0.53) | (0.354, 0.646) |
| 3 | (0.4, 0.6) | (3, 2) | 0.50 | 0.4 | 0.4901 (0.49) | (0.599, 0.401) |

The average picks design 1 (0.60); the cautious score picks design 2 (0.53 against 0.51 and 0.49). In each row the cautious score lies strictly between the worst world and the average, and the weights shift toward the worse world (world 2, world 2 and world 1 respectively). Design 1 is the manuscript's own check example; designs 2 and 3 are not in the manuscript. Design 2 was (0.6, 0.5) in the first version of the plate (cautious 0.5475); it became (0.7, 0.4) so that the cautious score and the average differ at two decimals (0.53 against 0.55).

## Table T7: panel c, which designs aim where (pictogram choices, no data)

| Row | Designs | Aimed at | Reading |
|---|---|---|---|
| Top three scores | 1, 2, 3 | patch 1, patch 1, patch 1 | patch 2 not covered |
| Chosen together | 1, 2, 4 | patch 1, patch 1, patch 2 | both covered; design 4 replaces design 3 |

Gain bars (manuscript check, two targets of weight 1, p(A) = (0.8, 0.1), p(B) = (0.2, 0.7)): in the figure design 2 plays B and design 1 plays A. Alone 0.713 (printed 0.71); after design 1 0.598 (printed 0.60); the stub is the difference, 0.115. The page asserts both values from the formula log(1 + p / (1 + S)).

## Table T8: the residue sets of panels c and d (PDB 1MEL, lysozyme chain L, author numbering)

Computed and asserted by `struct/render_fig_sel_i.py` (group `seli`); written to `struct/out_G/seli.data.json`. Contact rule: any atom within 4.5 angstrom of the VHH, protein only (24 residues, equal to the lysozyme residues of `tables/fig_modules_1_contacts.csv`). Exposed: residue SASA over 50 A^2 (Shrake-Rupley, lysozyme alone).

| Set | Residues | Count |
|---|---|---|
| Contacted (the project's contact definition) | 35, 46, 47, 48, 50, 52, 57, 58, 59, 61, 62, 63, 73, 75, 98, 101, 103, 106, 107, 108, 109, 112, 113, 116 | 24 |
| Requested (also patch 1 of panel c): the 10 exposed residues with C-alpha nearest the centroid of the contacted C-alpha | 44, 46, 62, 75, 97, 103, 106, 107, 109, 112 | 10 |
| Overlap (requested and contacted) | 46, 62, 75, 103, 106, 107, 109, 112 | 8 |
| Requested only | 44, 97 | 2 |
| Contacted only | 35, 47, 48, 50, 52, 57, 58, 59, 61, 63, 73, 98, 101, 108, 113, 116 | 16 |
| Patch 2 of panel c: the 10 exposed, non-contacted, non-requested residues nearest the one whose direction from the centroid is closest to 90 degrees from patch 1 (anchor residue 22, centroid angle between the two patches 94 degrees) | 13, 18, 19, 21, 22, 23, 96, 100, 102, 121 | 10 |

Precision of the contact set against the request, P = 8/24 = 0.33, coverage R = 8/10 = 0.80 (the metrics of the conditioning section; not printed in the figure, whose reading line quotes the counts). The contact set is that of the native VHH in 1MEL and stands in for the contacts of a design; the requested patch is a chosen target, not an annotation of the entry.
