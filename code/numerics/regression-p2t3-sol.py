"""Round-2 regression: Sol Ultra's counterexample against P2 Theorem 3.

Construction (attack2.log lines 285-305).  States {0,1}, identity mutation,
multinomial resampling, G_j(1)=1, G_j(0)=1/2, M=12, q=P(X_0=1)=2**-12,
N_p=4096, phi=1_{{1}}.  Every stated hypothesis of the OLD Theorem 3
(H4 + H5 with omega_bar = 1) is satisfied.  The target is

    eta_M(phi) = 1 / (2 - q) = 0.5000610426...

By Jensen on K ~ Binom(N_p, q),

    E[eta_hat_M(phi)]  <=  E[K / (1 + (1-q) * K)]  =  0.3679529120...

so the empirical bias is at least 0.1321081307, while the OLD a-priori
constant gives

    4 * omega_bar^2 / N_p * sum_j Zbar_j^-2  =  0.0423451173,

violated by a factor of ~3.12.  The repaired bound (post-hoc semigroup
factor) exists but is 6.6e5x loose on the same construction.

This script:
  * Reproves the analytic contradiction WITHOUT sampling (exit 0).
  * Runs a small Monte-Carlo (R = 128 replicates at N_p = 4096) and
    demands the observed |bias| exceed 0.10 (statistical version of the
    same failure).

Exit code 0 means the counterexample still fires — the OLD Theorem 3 is
still refuted.  Exit code 1 means numerical drift has erased the
counterexample, which would be a REAL regression to investigate.
"""

from __future__ import annotations
import math
import sys

import numpy as np


BIAS_LOWER = 0.1321081307
OLD_BOUND = 0.0423451173
SUM_ZBAR2 = 43.36140008
ETA_TARGET = 0.5000610426


def analytic_contradiction() -> dict:
    """Recompute Sol's constants from scratch.  No sampling."""
    M, q = 12, 2.0**-12
    Np = 4096

    # Under identity mutation X_j = X_0 for all j, and after j-1
    # reweightings by G(x) = 1 or 1/2 the running marginal is
    #   pi_{j-1}(1) = q / (q + (1-q) * (1/2)^{j-1})
    # so the incremental normaliser Zbar_j := pi_{j-1}(G_j) satisfies
    #   Zbar_j = pi_{j-1}(1) + (1/2) * pi_{j-1}(0).
    Zbars = []
    sum_zbar_inv2 = 0.0
    for j in range(1, M + 1):
        num = q
        den = q + (1.0 - q) * (0.5 ** (j - 1))
        pi_prev_1 = num / den
        pi_prev_0 = 1.0 - pi_prev_1
        Zbar_j = pi_prev_1 + 0.5 * pi_prev_0
        Zbars.append(Zbar_j)
        sum_zbar_inv2 += 1.0 / (Zbar_j * Zbar_j)

    Zbar = Zbars[0]  # for the summary print
    sum_zbar2 = sum_zbar_inv2

    # Old bound c/N_p = 4 * 1 / N_p * sum_j Zbar_j^-2.
    old_bound = 4.0 * sum_zbar2 / Np

    # Target eta_M(phi) with phi = 1_{{1}}.  After M reweightings
    # pi_M(1) = q / (q + (1-q) * 2^-M).
    pi_M_1 = q / (q + (1.0 - q) * (0.5**M))
    eta_M = pi_M_1

    # Jensen upper bound on E[eta_hat] using the exact ratio K/(1 + (1-q)K)
    # with K ~ Binom(N_p, q).  We sum in log-space.
    # E[K / (1 + (1-q) K)] = sum_{k=0}^{Np} P(K=k) * k / (1 + (1-q)*k)
    log_p0 = Np * math.log(1.0 - q)
    log_ratio = math.log(q) - math.log(1.0 - q)
    log_pmf = log_p0
    exp_eta_hat = 0.0
    for k in range(Np + 1):
        if k > 0:
            log_pmf += math.log((Np - k + 1) / k) + log_ratio
        p_k = math.exp(log_pmf)
        exp_eta_hat += p_k * (k / (1.0 + (1.0 - q) * k))

    bias_lower = eta_M - exp_eta_hat

    return {
        "M": M,
        "q": q,
        "N_p": Np,
        "Zbar": Zbar,
        "sum_Zbar_inv2": sum_zbar2,
        "old_bound_c_over_Np": old_bound,
        "eta_M_target": eta_M,
        "E_eta_hat_Jensen_upper": exp_eta_hat,
        "bias_lower_bound": bias_lower,
    }


def monte_carlo_bias(R: int = 128, seed: int = 20260904) -> dict:
    """Small Monte-Carlo: N_p = 4096, R replicates, multinomial resampling."""
    M, q = 12, 2.0**-12
    Np = 4096
    rng = np.random.default_rng(seed)

    eta_hats = np.empty(R)
    for r in range(R):
        # Initial particles from Bernoulli(q)
        x = (rng.random(Np) < q).astype(np.int64)
        w = np.full(Np, 1.0 / Np)
        for _ in range(M):
            # Potential G_j: 1 if x=1, 1/2 if x=0
            g = np.where(x == 1, 1.0, 0.5)
            w = w * g
            w = w / w.sum()
            # Always resample under multinomial (equivalent to systematic
            # ESS-triggered rule when ESS < N_p/2; the initial state is
            # heavily degenerate under q = 2^-12, so ESS drops on the first
            # step).
            ancestors = rng.choice(Np, size=Np, p=w)
            x = x[ancestors]
            w = np.full(Np, 1.0 / Np)
        eta_hats[r] = float((x == 1).mean())

    mean = float(eta_hats.mean())
    return {
        "R": R,
        "empirical_E_eta_hat": mean,
        "empirical_abs_bias": abs(ETA_TARGET - mean),
        "empirical_se": float(eta_hats.std(ddof=1) / math.sqrt(R)),
    }


def main() -> int:
    analytic = analytic_contradiction()
    print("[regression-p2t3-sol] analytic (no sampling):")
    for k, v in analytic.items():
        print(f"  {k:32s} = {v}")

    # Invariants that make the OLD P2 Theorem 3 statement false:
    b_analytic = analytic["bias_lower_bound"]
    old_bound = analytic["old_bound_c_over_Np"]

    checks = []
    checks.append(
        ("analytic_bias>=0.1321", b_analytic >= BIAS_LOWER - 1e-6, b_analytic)
    )
    checks.append(("old_bound<=0.0424", old_bound <= OLD_BOUND + 1e-6, old_bound))
    checks.append(
        ("analytic_bias>old_bound", b_analytic > old_bound, b_analytic - old_bound)
    )

    mc = monte_carlo_bias()
    print("[regression-p2t3-sol] monte-carlo (R=128):")
    for k, v in mc.items():
        print(f"  {k:32s} = {v}")
    checks.append(
        ("mc_abs_bias>0.10", mc["empirical_abs_bias"] > 0.10, mc["empirical_abs_bias"])
    )

    print()
    all_ok = True
    for name, ok, val in checks:
        print(f"  {name:32s}  {'PASS' if ok else 'FAIL'}  value={val}")
        if not ok:
            all_ok = False

    if all_ok:
        print()
        print("PASS: Sol Ultra's counterexample still refutes OLD P2 Theorem 3.")
        print("      Bias > old a-priori bound by a factor of ~3.12.")
        return 0
    print()
    print("FAIL: the counterexample no longer fires.  Investigate before")
    print("      accepting any repaired form of the OLD Theorem 3 statement.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
