#!/usr/bin/env python3
"""S14: the a-priori bias constant  c = 4 * wbar^2 * sum_j Zbar_j^-2  of Mathematical Foundations
(note after Theorem 1, lines 698-704) is refuted by an exact two-state construction.
Stdlib only; runs in about 10 seconds.

Construction (.xtalk/regression-p2t3-sol.py): states {0,1}, identity mutation, bootstrap proposal,
potential G(1) = 1, G(0) = 1/2 at every step, M = 12 steps, P(X_0 = 1) = q = 2^-12, N = 4096
particles, multinomial resampling at every step, phi = 1_{1}. Every hypothesis (H1)-(H5) holds:
R = K (H1); omega <= 1 (H2); multinomial offspring are unbiased (H3), negatively associated (H4)
and satisfy the deviation condition (H5) (Gerber-Chopin-Whiteley, Corollary 1).

The number K_j of particles in state 1 is a Markov chain. This script computes E[eta_hat] exactly
by dynamic programming over K_j (double precision, tails below 1e-14 dropped), under two timing
conventions, and cross-checks the recursion against brute-force enumeration for N = 4.
"""
import math
from fractions import Fraction as F
from itertools import product


def pmf_window(n, p, nsd=12):
    if p <= 0:
        return {0: 1.0}
    if p >= 1:
        return {n: 1.0}
    mu, sd = n * p, math.sqrt(n * p * (1 - p))
    lo, hi = max(0, int(mu - nsd * sd - 3)), min(n, int(mu + nsd * sd + 3))
    lp, lq = math.log(p), math.log1p(-p)
    out = {}
    lg = math.lgamma
    for k in range(lo, hi + 1):
        out[k] = math.exp(lg(n + 1) - lg(k + 1) - lg(n - k + 1) + k * lp + (n - k) * lq)
    return out


def expected_eta(N, M, q, convention):
    """E[eta_hat(1_{1})].
    'vault': at each of M iterations weight by G then resample; estimate = fraction of 1s after the last resample.
    'MF'   : at each of M steps resample from the carried weights (uniform at step 1), then weight by G;
             estimate = weighted fraction of 1s after the last weighting."""
    dist = pmf_window(N, q, 14)
    for j in range(1, M + 1):
        new = {}
        for K, pk in dist.items():
            if pk < 1e-18:
                continue
            if convention == "vault":
                p = 2 * K / (N + K)
            else:
                p = K / N if j == 1 else 2 * K / (N + K)
            for k2, pm in pmf_window(N, p, 10).items():
                new[k2] = new.get(k2, 0.0) + pk * pm
        dist = new
    if convention == "vault":
        return sum(k * p for k, p in dist.items()) / N
    return sum(p * 2 * k / (N + k) for k, p in dist.items())


def brute_force(N, M, q, convention):
    """Exact enumeration over particle labels (Fractions), for small N."""
    G = lambda x: F(1) if x == 1 else F(1, 2)
    total = F(0)
    for xs in product((0, 1), repeat=N):
        p0 = F(1)
        for x in xs:
            p0 *= q if x == 1 else 1 - q
        states = {xs: p0}
        for j in range(1, M + 1):
            new = {}
            for xs_, pr in states.items():
                if convention == "vault" or j > 1:
                    w = [G(x) for x in xs_]
                else:
                    w = [F(1)] * N
                s = sum(w)
                w = [wi / s for wi in w]
                for A in product(range(N), repeat=N):
                    pa = F(1)
                    for a in A:
                        pa *= w[a]
                    ys = tuple(xs_[a] for a in A)
                    new[ys] = new.get(ys, F(0)) + pr * pa
            states = new
        for xs_, pr in states.items():
            if convention == "vault":
                est = F(sum(xs_), N)
            else:
                w = [G(x) for x in xs_]
                est = sum(wi * x for wi, x in zip(w, xs_)) / sum(w)
            total += pr * est
    return total


print("Cross-check of the dynamic programme against brute-force enumeration (N = 4, M = 3, q = 1/4):")
for conv in ("vault", "MF"):
    bf = brute_force(4, 3, F(1, 4), conv)
    dp = expected_eta(4, 3, 0.25, conv)
    print(f"  convention {conv:5s}: brute force = {bf} = {float(bf):.12f}   DP = {dp:.12f}")
    assert abs(float(bf) - dp) < 1e-9

N, M = 4096, 12
q = 2.0 ** -12
target = q / (q + (1 - q) * 0.5 ** M)
Zbar_inv2 = 0.0
for j in range(1, M + 1):
    pi1 = q / (q + (1 - q) * 0.5 ** (j - 1))
    Zbar_inv2 += 1.0 / (pi1 + 0.5 * (1 - pi1)) ** 2
old_bound = 4.0 * 1.0 ** 2 * Zbar_inv2 / N
print()
print(f"N = {N}, M = {M}, q = 2^-12.  target eta_M(1_1) = {target:.10f}")
print(f"  sum_j Zbar_j^-2 = {Zbar_inv2:.8f};  printed constant gives |bias| <= 4*sum/N = {old_bound:.10f}")
for conv in ("vault", "MF"):
    E = expected_eta(N, M, q, conv)
    bias = target - E
    print(f"  convention {conv:5s}: E[eta_hat] = {E:.10f},  bias = {bias:.10f},  bias / printed bound = {bias / old_bound:.2f}")
    assert bias > old_bound
print()
print("The exact bias exceeds the printed a-priori bound under both conventions. The printed constant is not a bound.")
print("(The vault's earlier Jensen argument gave bias >= 0.1321; the exact value is larger.)")
