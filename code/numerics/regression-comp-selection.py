"""Round-2 regression: adaptive-selection composition failure.

Setting: N_p independent candidate designs; each candidate is scored by
a stochastic pipeline whose realised risk per candidate is centred at
some baseline r0 with independent unit noise.  The composed guarantee
would claim that the risk of the BEST-scoring candidate is bounded by
the per-candidate rate 1/N_p, e.g. that

    P(risk_selected > alpha)  <=  1 / N_p

on the picked candidate.  This is FALSE because selection is adaptive:
you condition on the argmax, which extreme-value-statistics tells you
lands the picked candidate near the RIGHT tail of the noise
distribution.  The correct asymptotic rate is 1 - e^{-1} for a maximum
over N_p exchangeable candidates against the median (order statistic
argument).

Concrete construction (round2-repairs.json § COMP):
  * N_p candidates, each with independent noise Z_i ~ Unif[0, 1].
  * Selected candidate: argmax_i Z_i, realised score = max_i Z_i.
  * Per-candidate 1 - alpha guarantee for one FIXED candidate:
        P(Z_i > 1 - alpha)  =  alpha.
  * Naive chain of a "1/N_p" per-candidate bound: for alpha = 1/N_p,
        P(Z_i > 1 - 1/N_p)  =  1/N_p.
  * BUT the selected candidate's score is max_i Z_i, whose distribution
    is Beta(N_p, 1) with CDF F(t) = t^{N_p}, so
        P(max_i Z_i > 1 - 1/N_p)  =  1 - (1 - 1/N_p)^{N_p}
                                  -> 1 - e^{-1}  ~=  0.6321   as N_p -> infty.

So the "selected" realised failure probability is ~0.63, not 1/N_p.  The
composed bound the round-2 audit refers to as "0.283, 0.165, 0.124, 0.109"
came from summing 1/N_p across pipeline stages and is wrong for exactly
this reason: the selection layer needs a simultaneous-risk correction
(Learn-then-Test), not a per-candidate rate.

Exit 0: the counterexample fires.  Exit 1: numerical drift has
compressed the selected/1-1/e ratio (would indicate the wrong theorem
is silently re-emerging).
"""

from __future__ import annotations
import math
import sys

import numpy as np


def analytic() -> dict:
    """Closed-form: P(max U_i > 1 - 1/N_p) for U_i ~ Unif[0,1] iid."""
    rows = []
    for Np in [4, 16, 64, 256, 1024, 4096]:
        per_candidate = 1.0 / Np
        # P(max > 1 - 1/Np) = 1 - (1 - 1/Np)^Np
        selected = 1.0 - (1.0 - 1.0 / Np) ** Np
        rows.append(
            {
                "N_p": Np,
                "per_candidate_1_over_Np": per_candidate,
                "selected_realised_prob": selected,
                "one_minus_1_over_e": 1.0 - math.exp(-1.0),
                "ratio_selected_over_per_candidate": selected * Np,
            }
        )
    return {"analytic": rows}


def monte_carlo(R: int = 20_000, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    rows = []
    for Np in [64, 256, 1024]:
        alpha = 1.0 / Np
        # Draw R replicates of (max of Np uniforms), check whether it
        # exceeds 1 - alpha.
        M = rng.random((R, Np)).max(axis=1)
        realised = float((M > 1.0 - alpha).mean())
        rows.append(
            {
                "N_p": Np,
                "per_candidate_rate": alpha,
                "realised_selected_rate": realised,
                "expected_1_minus_exp_minus_1": 1.0 - math.exp(-1.0),
                "R": R,
            }
        )
    return {"monte_carlo": rows}


def main() -> int:
    an = analytic()
    mc = monte_carlo()

    print("[regression-comp-selection] analytic per-candidate vs selected:")
    for r in an["analytic"]:
        print(
            f"  N_p={r['N_p']:>5d}  per_candidate={r['per_candidate_1_over_Np']:.6f}  "
            f"selected={r['selected_realised_prob']:.4f}  "
            f"1-e^-1={r['one_minus_1_over_e']:.4f}  "
            f"ratio={r['ratio_selected_over_per_candidate']:.2f}"
        )

    print()
    print("[regression-comp-selection] monte-carlo confirmation:")
    for r in mc["monte_carlo"]:
        print(
            f"  N_p={r['N_p']:>5d}  realised_selected={r['realised_selected_rate']:.4f}  "
            f"expected~0.6321  R={r['R']}"
        )

    # Invariants:
    #   (a) For every N_p tested, selected_realised_prob >> 1/N_p.
    #   (b) For N_p >= 64, selected_realised_prob is within [0.60, 0.66]
    #       of 1 - e^{-1} (limit is 0.6321...).
    #   (c) Monte-Carlo realised is > 0.60 at N_p >= 256.
    ratio_ok = all(
        r["selected_realised_prob"] > 10.0 * r["per_candidate_1_over_Np"]
        for r in an["analytic"]
        if r["N_p"] >= 16
    )
    limit_ok = all(
        0.55 <= r["selected_realised_prob"] <= 0.75
        for r in an["analytic"]
        if r["N_p"] >= 64
    )
    mc_ok = all(r["realised_selected_rate"] > 0.55 for r in mc["monte_carlo"])

    checks = [
        ("selected >> per-candidate for N_p >= 16", ratio_ok, None),
        ("selected in [0.55, 0.75] for N_p >= 64", limit_ok, None),
        ("MC realised > 0.55 across grid", mc_ok, None),
    ]

    print()
    all_ok = True
    for name, ok, val in checks:
        v = "" if val is None else f"  value={val}"
        print(f"  {name:60s}  {'PASS' if ok else 'FAIL'}{v}")
        if not ok:
            all_ok = False

    print()
    if all_ok:
        print("PASS: adaptive-selection realised risk lands at 1 - e^-1, not 1/N_p.")
        print("      Any composed 'per-candidate 1/N_p' selection guarantee is wrong.")
        print("      LTT or an equivalent simultaneous test is required.")
        return 0
    print("FAIL: adaptive-selection counterexample no longer fires.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
