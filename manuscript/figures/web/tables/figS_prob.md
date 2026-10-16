# figS_prob: toy numbers and demoted content

Source of the numbers: `plots/figS_prob_h.py` (every value below is computed there and the laws are asserted). Source of the old plate: `plots/figS_prob_g.py`, `notes/figS_prob_g.md`; before that `alt/src/figS_math_1.py` (panel c), `figS_math_3.py` (panel a) and `figS_density.py` (panel a). All of it is a computed toy: it shows no Omniverso output.

## 1. The toy in one table

| Item | Value | Where in the plate | Check in the script |
|---|---|---|---|
| Chances of three amino acids at one position | serine 0.7, glycine 0.2, alanine 0.1 (sum 1) | a, bars | `assert abs(sum(P.values()) - 1) < 1e-12` |
| Density of the coordinate q at u = 0 | p_0 = N(2, 0.25^2); peak 1/(0.25 sqrt(2 pi)) = 1.5958 | a, curve; b, strip at u = 0 | `p0` |
| Interval | 1.5 to 2.5 (two standard deviations either side of 2); called a and b in the script and in the old plate, written as plain numbers on the q axes of a and b | a, shaded area | |
| Chance in the interval | 0.9545 (= 2 Phi(2) - 1), printed 0.95 | a, label "area = 0.95" | `assert abs(mass_ab - 0.9545) < 1e-4`, agrees with the trapezoid integral to 1e-3 |
| Crowd | 40 dots at q_i = 2 + 0.25 Phi^-1((i + 0.5)/40), i = 0 to 39 (list in section 2) | a, b | `N = 40` |
| Dots between a and b | 38 of 40 (0.95) | a, label "38 of 40 dots" | `assert int(inside.sum()) == 38` and `abs(inside.mean() - mass_ab) < 0.01` |
| Rule of motion | dq/du = -q, so q(u) = q_0 e^-u | b, label and paths | |
| Density on the path | p_u(q) = p_0(q e^u) e^u | b, heat map | `assert abs(trapz(p_1) - 1) < 1e-6` and `peak(p_1) / peak(p_0) = e` to 1e-3 |
| Top of the colour scale | e x 1.5958 = 4.338 (peak of p_1); colour = ramp of the square root of the density | b, c | `VMAX`, `PowerNorm(gamma=0.5)` |
| Followed dots | q_0 = 1.555, 1.992, 2.445 (the dots nearest to 1.5, 2, 2.5); at u = 0.5: 0.943, 1.208, 1.483; at u = 1: 0.572, 0.733, 0.899 | b, three paths | `FOLLOW`, assert distance to a, 2, b below 0.07 |
| Bridge | q = I(u) + gamma(u) zeta, I(u) = 2u, gamma(u) = 1.6 u (1 - u), zeta ~ N(0, 1) | c | `assert gam(0) == 0 and gam(1) == 0 and abs(gam(0.5) - 0.4) < 1e-15 and abs(I(0.5) - 1) < 1e-15` |
| Eight balanced draws of zeta | zeta_k = Phi^-1((k - 0.5)/8), k = 1 to 8: -1.534, -0.887, -0.489, -0.157, 0.157, 0.489, 0.887, 1.534 (symmetric; sum 0; root-mean-square 0.9225). At u = 0.5 the eight paths are q = 1 + 0.4 zeta_k = 0.386, 0.645, 0.804, 0.937, 1.063, 1.196, 1.355, 1.614 | c, rose paths | `assert abs(zeta.sum()) < 1e-12`, `zeta == -zeta[::-1]`, `allclose(paths[:, 0], 0)`, `allclose(paths[:, -1], 2)`, `allclose(paths.mean(axis=0), I(ua))` |
| Bell at u = 0.5 | N(1, 0.4^2), drawn over the plot height from the bottom (q = -0.22) to q = 2.6 (four widths above the centre, where it is zero), so that both tails reach the baseline u = 0.5; its shoulder at q = 1.6 (1.5 widths) is where the leader of the label ends | c, violet curve | |
| Heat map of c | N(I(u), gamma(u)^2) at every u (mass per pixel divided by the pixel height; the two ends saturate to the dark end) | c | `f_bridge` |
| Colour ramp | white #FFFFFF, palelilac #EFCBFF, indigo #1D397B (`pal.RAMP`) | b, c, key | |
| Heat-map resolution | 1200 x 1000 cells over u in [0, 1] and q in [-0.22, 3.0]; embedded at 600 dpi | b, c | |

Axes: q from -0.22 to 3.0 in a (right tile), b and c; u from 0 to 1 (b axis range -0.09 to 1.12, c axis range -0.03 to 1.03 so that the strips at the ends are not cut).

## 2. The 40 dots of the crowd (q at u = 0, rounded to 3 decimals)

1.440, 1.555, 1.616, 1.661, 1.697, 1.727, 1.754, 1.778, 1.801, 1.821, 1.841, 1.860, 1.878, 1.895, 1.912, 1.929, 1.945, 1.961, 1.976, 1.992, 2.008, 2.024, 2.039, 2.055, 2.071, 2.088, 2.105, 2.122, 2.140, 2.159, 2.179, 2.199, 2.222, 2.246, 2.273, 2.303, 2.339, 2.384, 2.445, 2.560.

The first and last dot (1.440 and 2.560) lie just outside 1.5 and 2.5 (the other 38 lie between). The positions at u = 0.5 and 1 are these values times e^-0.5 and e^-1. Strips are drawn without overlap (a greedy packing in the script, `swarm`, that alternates left and right so that each strip is symmetric about its time line), so the horizontal position inside a strip carries no value.

## 3. Demoted from the figure (exact text, where it goes)

All of this was on the old plate `figS_prob_g` and is not on `figS_prob_h`.

- **Score at one marked state (old panel c: arrow, black dot, line under the panel).** Text: "s_0.5(0.8) = 1.25". Values: at u = 0.5 the interpolant is I = 1 and the width gamma = 0.4; at the marked state E[zeta | q] = -0.5, so q = I + gamma E[zeta | q] = 1 + 0.4 (-0.5) = 0.8 and the score is s = -E[zeta | q] / gamma = 0.5 / 0.4 = 1.25. The Gaussian form gives the same: -(q - I) / gamma^2 = 0.2 / 0.16 = 1.25. The arrow gave the direction only; the value holds at this one state, not for all q. Asserted in the script (`E_ZETA`, `Q_SCORE`) although it is no longer drawn. Place: caption sentence of the plate, next to the section 208 formula for the score:
  "At u = 0.5 the width is gamma = 0.4; at the state q = 0.8, where E[zeta | q] = -0.5, the score is 1.25."
- **gamma(u) strip above c.** gamma(u) = 1.6 u (1 - u): 0 at u = 0 and u = 1, 0.4 at u = 0.5 (maximum). The pinch of the heat map at both ends shows it; the value 0.4 is in the label "noise width gamma = 0.4".
- **Random draws of the first versions of c (replaced by the balanced draws above).** Seed 20261011, `default_rng(seed).standard_normal(8)`: 0.73, 0.31, -0.91, -1.04, 0.63, 0.01, 1.02, -0.73. Five of the eight lay above the mean path and three below (mean of the draws 0.0025), so the bundle looked lopsided and the mean path looked wrong; this is why they were replaced.
- **Symbols on the old b and c:** p_0 and p_1 (start and end density), q_0 = 2 and q_1 = 2/e = 0.736 (the blue path of the old plate, now one of three followed paths: 1.992 and 0.733), "initial crowd p_0", "p_1 contracted by e^-1", the interpolant label I, the words "analytic bridge draws" and "analytic Gaussian kernel", "master time u" (now "time u"). Place: caption text of the plate.
- **Equations dropped from old panel a (source `figS_math_1` c):** `sum_s P(s | c_gen) = 1` and `P(a <= q <= b | c_gen) = integral from a to b of p(q | c_gen) dq`. Place: caption or equation block of the plate. Abbreviations of the old caption: Ala, alanine; Gly, glycine; Ser, serine (now written out in the plate).
- **Key words of the old plate:** "probability mass" (y title of the bars, now "chance"), "density" with a gradient bar (now "darker = more crowded").
- **Caption sentence kept from the old plate:** "Panels b and c show distinct analytic constructions; neither uses a learned field." (in `notes/figS_prob_h.md`).

## 4. What the plate does not use (and why)

- No histogram of 1MEL coordinates. Residues of one structure are not samples of an ensemble, and a coordinate depends on how the structure is oriented. The 1MEL render is a pointer; no coordinate of it is plotted.
- No model sample. The dots are quantile points of a Gaussian; the paths are an ODE solution (q_0 e^-u) and eight noise-bridge draws.
