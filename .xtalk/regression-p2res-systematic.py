"""Round-2 regression: systematic resampling fails negative association.

Construction (round2-repairs.json § P2res).  N = 4, w = (1, 1, 1, 5) / 8.
Systematic resampling: draw U ~ Uniform[0, 1/N), take cumulative CDF
cutpoints at (U + i) / N for i = 0, ..., N-1, and count strata falls.

For N = 4 and this w, U is partitioned into two intervals of equal length:
    U in [0, 1/8): offspring vector O = (1, 0, 1, 2)
    U in [1/8, 1/4): offspring vector O = (0, 1, 0, 3)

Both happen with probability 0.5, so

    P(O_1 = 1, O_3 = 1) = 0.5,
    P(O_1 = 1) * P(O_3 = 1) = 0.5 * 0.5 = 0.25.

Cov(O_1, O_3) = 0.25 > 0, so O_1 and O_3 are POSITIVELY correlated —
systematic resampling is not negatively associated even on a
one-dimensional state space with the offspring order induced by the
scheme.  This breaks (H4) of P2 as stated in Engine/00 §9, which lists
multinomial, residual, stratified, and systematic as interchangeable.

Exit 0: the counterexample fires.  Exit 1: numerical drift has erased
it (highly unlikely — the construction is exact rational arithmetic).
"""
from __future__ import annotations
import math
import sys
from fractions import Fraction

import numpy as np


def systematic_offspring_from_U(U: Fraction, w: list[Fraction]) -> list[int]:
    N = len(w)
    cum = [Fraction(0)]
    for wi in w:
        cum.append(cum[-1] + wi)
    total = cum[-1]
    step = total / N
    offspring = [0] * N
    for i in range(N):
        u_i = U + i * step
        # find the bin b such that cum[b] <= u_i < cum[b+1]
        for b in range(N):
            if cum[b] <= u_i < cum[b + 1]:
                offspring[b] += 1
                break
        else:
            # boundary: put into last bin
            offspring[-1] += 1
    return offspring


def enumerate_regions(w: list[Fraction]) -> list[tuple[Fraction, Fraction, list[int]]]:
    """Return list of (a, b, offspring) intervals covering U in [0, 1/N)."""
    N = len(w)
    total = sum(w)
    step = total / N
    # breakpoints in U: cum[b] - i*step for i in 0..N-1, b in 0..N.
    cum = [Fraction(0)]
    for wi in w:
        cum.append(cum[-1] + wi)
    bps = set()
    for i in range(N):
        for b in range(N + 1):
            v = cum[b] - i * step
            if Fraction(0) <= v <= step:
                bps.add(v)
    bps = sorted(bps)
    regions = []
    for a, b in zip(bps[:-1], bps[1:]):
        if b > a:
            mid = (a + b) / 2
            off = systematic_offspring_from_U(mid, w)
            regions.append((a, b, off))
    return regions


def main() -> int:
    N = 4
    w = [Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), Fraction(5, 8)]
    total = sum(w)  # 1
    step = total / N  # 1/4

    regions = enumerate_regions(w)
    print("[regression-p2res-systematic] enumerated U-regions and offspring:")
    for a, b, off in regions:
        mass = (b - a) / step  # probability under U ~ Uniform[0, step)
        print(f"  U in [{a}, {b})  mass={mass}  offspring={off}")

    # Compute P(O_1 = 1, O_3 = 1) and P(O_1 = 1), P(O_3 = 1)
    p_joint = Fraction(0)
    p_O1_1 = Fraction(0)
    p_O3_1 = Fraction(0)
    for a, b, off in regions:
        mass = (b - a) / step
        if off[0] == 1 and off[2] == 1:
            p_joint += mass
        if off[0] == 1:
            p_O1_1 += mass
        if off[2] == 1:
            p_O3_1 += mass

    p_indep = p_O1_1 * p_O3_1
    cov = p_joint - p_indep

    print()
    print(f"  P(O_1 = 1, O_3 = 1)       = {p_joint} = {float(p_joint)}")
    print(f"  P(O_1 = 1)                 = {p_O1_1} = {float(p_O1_1)}")
    print(f"  P(O_3 = 1)                 = {p_O3_1} = {float(p_O3_1)}")
    print(f"  P(O_1=1) * P(O_3=1)        = {p_indep} = {float(p_indep)}")
    print(f"  Cov(O_1, O_3)              = {cov} = {float(cov)}")

    # Independent cross-check with Monte-Carlo
    R = 100_000
    rng = np.random.default_rng(0)
    U = rng.random(R) * float(step)
    O1_eq1 = np.zeros(R, dtype=bool)
    O3_eq1 = np.zeros(R, dtype=bool)
    cum = np.cumsum([float(wi) for wi in w])
    for r in range(R):
        u = U[r]
        offs = [0, 0, 0, 0]
        for i in range(N):
            u_i = u + i * float(step)
            for b in range(N):
                lo = 0.0 if b == 0 else cum[b - 1]
                hi = cum[b]
                if lo <= u_i < hi:
                    offs[b] += 1
                    break
            else:
                offs[-1] += 1
        O1_eq1[r] = offs[0] == 1
        O3_eq1[r] = offs[2] == 1
    mc_joint = float((O1_eq1 & O3_eq1).mean())
    mc_indep = float(O1_eq1.mean()) * float(O3_eq1.mean())

    print()
    print(f"  MC P(O_1=1, O_3=1) [R={R}] = {mc_joint:.4f}")
    print(f"  MC P(O_1=1)*P(O_3=1)       = {mc_indep:.4f}")

    checks = [
        ("analytic P(joint) == 1/2", p_joint == Fraction(1, 2), p_joint),
        ("analytic P(indep) == 1/4", p_indep == Fraction(1, 4), p_indep),
        ("analytic Cov > 0",         cov > 0,                    cov),
        ("MC P(joint) > 0.45",       mc_joint > 0.45,            mc_joint),
    ]

    all_ok = True
    print()
    for name, ok, val in checks:
        print(f"  {name:32s}  {'PASS' if ok else 'FAIL'}  value={val}")
        if not ok:
            all_ok = False

    print()
    if all_ok:
        print("PASS: systematic resampling exhibits Cov(O_1, O_3) = +1/4.")
        print("      §9's interchangeability claim for the four resamplers is refuted.")
        return 0
    print("FAIL: the systematic-NA counterexample no longer fires.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
