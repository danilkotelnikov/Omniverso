#!/usr/bin/env python3
"""S40: effective sample size statements, exact rational check. Stdlib only.

Statements checked (monograph 17-uot-smc.tex eq. ess-formal and ess-bounds; supplement I prop:ess-cv;
Mathematical Foundations section 9):
  ESS(W) = 1 / sum_i W_i^2 = N / (1 + CV^2),  CV^2 = (1/N) sum_i (w_i - wbar)^2 / wbar^2,
  1 <= ESS <= N,  1/ESS <= max_i W_i <= 1/sqrt(ESS),
  ESS = N iff all weights are equal;  ESS = 1 iff one particle carries all the mass.
"""
import random
from fractions import Fraction as F

rng = random.Random(11)
checked = 0
for trial in range(3000):
    N = rng.randint(1, 9)
    w = [F(rng.randint(0, 12)) for _ in range(N)]
    if sum(w) == 0:
        continue
    s = sum(w)
    W = [x / s for x in w]
    ess = 1 / sum(x * x for x in W)
    wbar = s / N
    cv2 = sum((x - wbar) ** 2 for x in w) / N / wbar ** 2
    assert ess == N / (1 + cv2)                       # identity with the coefficient of variation
    assert 1 <= ess <= N                               # Cauchy-Schwarz
    mx = max(W)
    assert 1 / ess <= mx                               # sum W^2 <= max W * sum W
    assert mx * mx <= 1 / ess                          # max W^2 <= sum W^2   (i.e. max W <= 1/sqrt(ESS))
    assert (ess == N) == (len(set(w)) == 1)            # equality cases
    assert (ess == 1) == (sum(1 for x in w if x > 0) == 1)
    checked += 1
print(f"{checked} random weight vectors (N = 1..9, with zero weights allowed): all statements hold exactly.")

print("Mathematical Foundations section 9 examples:")
for W in ([F(1, 4)] * 4, [F(85, 100), F(5, 100), F(5, 100), F(5, 100)]):
    ess = 1 / sum(x * x for x in W)
    print(f"  W = {[str(x) for x in W]}: ESS = {ess} = {float(ess):.4f}")
assert 1 / sum(x * x for x in [F(1, 4)] * 4) == 4
assert round(float(1 / (F(85, 100) ** 2 + 3 * F(5, 100) ** 2)), 2) == 1.37
print("ESS statements in S40 are correct as written.")
