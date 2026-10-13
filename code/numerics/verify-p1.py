"""
Numerical verification for P1 (Interface-JEPA non-collapse and predictive sufficiency).

Executes four checks; failures raise `AssertionError` so this file also serves as an
executable gate.

  P1(a).1  Random-batch sanity: the corrected bound holds by construction under the
           stated hinge / covariance losses.
  P1(a).2  Adversarial tightness: the corrected variance term (tau - d*eta)_+^2 - delta
           is attained by a diagonal batch that spikes one coordinate.
  P1(a).3  Chair's bound counterexample: at d*eta > 1 the chair's formula
           (tau - sqrt(d*eta))^2 - delta - sqrt(d(d-1)*kappa) evaluated WITHOUT the
           positive part gives a spurious POSITIVE value while the true attainable
           lambda_min is 0. As stated (with the missing positive-part), the chair's
           bound is not a valid unconditional lower bound.
  P1(a).4  Non-vacuity sweep at Omniverso-realistic (d, B, eta, kappa) and comparison
           with the F-J3 median-variance surrogate.

  P1(b).1  Discrete simulation of a chain X -> H -> Y with a computable
           I(X;Y|H) shows the excess-risk bound M * sqrt(2 I(X;Y|H)) holds and
           tracks I(X;Y|H) tightly.

The chair's proposition uses `d` for embedding dimension and `B` for batch size. The
Interface-JEPA document does not fix numeric values; realistic sweeps use
d in {128, 256, 512, 1024} and B in {256, 1024, 4096}, tau=1 (VICReg convention),
delta in [1e-6, 1e-4], eta in [1e-5, 1e-2], kappa in [1e-6, 1e-2].
"""

from __future__ import annotations

import math
import os
import numpy as np
import pandas as pd

TAU = 1.0
DELTA = 1e-4
DIMENSIONS = [128, 256, 512, 1024]
BATCHES = [256, 1024, 4096]

# ---------------------------------------------------------------------------
# Loss and bound formulas
# ---------------------------------------------------------------------------


def losses(H: np.ndarray, tau: float, delta: float):
    """Return (L_var, L_cov, lambda_min(Sigma), min_diag(Sigma))."""
    B, d = H.shape
    mu = H.mean(axis=0)
    Hc = H - mu
    Sigma = (Hc.T @ Hc) / (B - 1)
    diag_var = np.diag(Sigma).copy()
    Off = Sigma - np.diag(diag_var)
    L_var = float(np.mean(np.maximum(0.0, tau - np.sqrt(diag_var + delta))))
    L_cov = float(np.sum(Off * Off) / d)
    lam_min = float(np.linalg.eigvalsh(Sigma)[0])
    return L_var, L_cov, lam_min, float(diag_var.min())


def chair_bound_positive_part(tau, delta, eta, kappa, d):
    a = max(0.0, tau - math.sqrt(d * eta))
    return a * a - delta - math.sqrt(d * (d - 1) * kappa)


def chair_bound_asstated(tau, delta, eta, kappa, d):
    """Chair's expression evaluated WITHOUT (`.)_+ — verbatim as written."""
    return (tau - math.sqrt(d * eta)) ** 2 - delta - math.sqrt(d * (d - 1) * kappa)


def corrected_bound(tau, delta, eta, kappa, d):
    """Proved in proof-p1.md: linear-hinge + Frobenius/Weyl."""
    a = max(0.0, tau - d * eta)
    return a * a - delta - math.sqrt(d * kappa)


# ---------------------------------------------------------------------------
# P1(a).1  Sanity: bound holds on the well-behaved batch (random Gaussian)
# ---------------------------------------------------------------------------


def check_random_holds(seed: int = 0) -> None:
    rng = np.random.default_rng(seed)
    fails = []
    for d in DIMENSIONS:
        for B in BATCHES:
            H = rng.standard_normal((B, d))
            L_var, L_cov, lam_min, _ = losses(H, TAU, DELTA)
            # Use the OBSERVED losses as (eta, kappa) — the bound must hold at any
            # (eta >= L_var, kappa >= L_cov).
            bound = corrected_bound(TAU, DELTA, L_var, L_cov, d)
            if lam_min + 1e-10 < bound:
                fails.append((d, B, L_var, L_cov, lam_min, bound))
    assert not fails, f"Corrected bound violated on random data: {fails}"


# ---------------------------------------------------------------------------
# P1(a).2  Adversarial tightness of the variance term
# ---------------------------------------------------------------------------


def adversary_diag(d: int, B: int, tau: float, delta: float, eta: float, seed: int):
    """Independent Gaussians per coord that saturates the linear-hinge bound.

    Individual hinge_i = max(0, tau - sqrt(Var_i + delta)) is in [0, tau].
      * If d*eta <= tau, concentrate all hinge mass on coord 0:
        set Var_0 = (tau - d*eta)^2 - delta so hinge_0 = d*eta, mean = eta.
      * If d*eta > tau, collapse floor(d*eta/tau) coords to Var = 0 (hinge = tau),
        and put the remainder eta*d - k*tau on one further coord.
    All other coords are placed well above tau^2 so their hinge = 0."""
    rng = np.random.default_rng(seed)
    var = np.full(d, tau**2 + 0.5)
    total_hinge_budget = d * eta  # sum of individual hinges
    k_full = min(d, int(math.floor(total_hinge_budget / tau)))
    var[:k_full] = 0.0  # each contributes hinge_i = tau - sqrt(delta) ~ tau
    remainder = total_hinge_budget - k_full * (tau - math.sqrt(delta))
    if k_full < d and remainder > 0.0:
        # place `remainder` on coord k_full
        var[k_full] = max(0.0, (tau - remainder) ** 2 - delta)
    H = rng.standard_normal((B, d)) * np.sqrt(np.maximum(var, 1e-14))
    return H


def check_variance_term_tight(tol: float = 5e-2) -> None:
    """The adversary's realised min-diag saturates (tau - d*eta)_+^2 - delta."""
    B = 8192  # enough samples that empirical variance ~ target
    for d in [128, 256, 512]:
        for eta in [1e-4, 5e-4, 1e-3]:
            H = adversary_diag(d, B, TAU, DELTA, eta, seed=17)
            L_var, L_cov, lam_min, min_diag = losses(H, TAU, DELTA)
            target = max(0.0, (TAU - d * eta) ** 2 - DELTA)
            # Loss should not exceed eta by more than sampling noise
            assert L_var <= eta * 1.3 + 1e-3, (d, eta, L_var)
            # Realised min-diag should be close to the target
            rel = abs(min_diag - target) / max(target, 1e-6)
            assert rel < tol, (
                f"Variance term not tight: d={d}, eta={eta}, min_diag={min_diag}, target={target}"
            )


# ---------------------------------------------------------------------------
# P1(a).3  Chair's as-written formula fails when d*eta > 1
# ---------------------------------------------------------------------------


def check_chair_formula_fails_as_stated():
    """When d*eta > 1 the (tau - sqrt(d*eta))^2 term is positive but attainable
    lambda_min = 0. So the chair's formula lacking positive-part is not a valid
    unconditional lower bound. With positive-part it becomes valid but loose."""
    d, B = 256, 2048
    tau, delta = 1.0, 1e-4
    # Choose eta so that d*eta > 1 and sqrt(d*eta) > 1
    eta = (
        4.0 / d
    )  # d*eta = 4, sqrt(d*eta) = 2, chair-as-stated = (1-2)^2 - delta = 1 - delta
    kappa = 0.0
    H = adversary_diag(d, B, tau, delta, eta, seed=41)
    L_var, L_cov, lam_min, min_diag = losses(H, tau, delta)
    chair_stated = chair_bound_asstated(tau, delta, eta, kappa, d)
    chair_pp = chair_bound_positive_part(tau, delta, eta, kappa, d)
    corr = corrected_bound(tau, delta, eta, kappa, d)
    assert chair_stated > 0.5, f"Sanity failed: chair-as-stated = {chair_stated}"
    assert lam_min < 0.02, f"Attainable lambda_min should be near zero; got {lam_min}"
    assert corr <= 0.0
    return dict(
        d=d,
        eta=eta,
        chair_stated=chair_stated,
        chair_positive_part=chair_pp,
        corrected=corr,
        attained_lambda_min=lam_min,
    )


# ---------------------------------------------------------------------------
# P1(a).4  Non-vacuity sweep + F-J3 median-variance comparison
# ---------------------------------------------------------------------------


def bound_sweep():
    rows = []
    for d in DIMENSIONS:
        for eta in [1e-5, 1e-4, 5e-4, 1e-3, 5e-3, 1e-2]:
            for kappa in [1e-6, 1e-5, 1e-4, 1e-3, 1e-2]:
                b = corrected_bound(TAU, DELTA, eta, kappa, d)
                rows.append(dict(d=d, eta=eta, kappa=kappa, bound=b, nonvacuous=b > 0))
    return pd.DataFrame(rows)


def nonvacuity_threshold_kappa(d, eta, tau=TAU, delta=DELTA):
    """Given (d, eta), what kappa upper bound makes corrected bound positive?"""
    a = max(0.0, tau - d * eta)
    slack = a * a - delta
    if slack <= 0:
        return 0.0
    return slack**2 / d


def fj3_half_collapse_counterexample():
    """Construct a batch where median per-dim variance easily clears any
    reasonable v_min but the bound (and lambda_min) collapse toward zero.
    F-J3 passes; P1(a) fails."""
    d, B = 256, 4096
    tau, delta = 1.0, 1e-4
    var = np.full(d, tau**2)
    # Half the dimensions collapsed to variance << tau^2
    var[: d // 2] = 1e-8
    rng = np.random.default_rng(1234)
    H = rng.standard_normal((B, d)) * np.sqrt(np.maximum(var, 1e-14))
    L_var, L_cov, lam_min, min_diag = losses(H, tau, delta)
    med_var = float(np.median(np.diag(np.cov(H.T))))
    # Rank via participation ratio (a normalised effective rank)
    _, s, _ = np.linalg.svd(H - H.mean(0), full_matrices=False)
    eigs = (s**2) / (B - 1)
    part_ratio = float((eigs.sum() ** 2) / (eigs**2).sum()) / d  # in (0, 1]
    return dict(
        d=d,
        B=B,
        L_var=L_var,
        L_cov=L_cov,
        lambda_min=lam_min,
        min_diag=min_diag,
        median_diag=med_var,
        normalised_effective_rank=part_ratio,
    )


# ---------------------------------------------------------------------------
# P1(a).6  Sol's counterexample against the chair's ORIGINAL constants
# ---------------------------------------------------------------------------


def sol_p1a_counterexample():
    """d=2, tau=3, delta=1e-4, batch = all zeros: fully collapsed.
    Chair's (tau - sqrt(d*eta))^2 - delta > 0 while lambda_min = 0. Corrected
    bound gives -delta and holds."""
    d, tau, delta = 2, 3.0, 1e-4
    B = 4
    H = np.zeros((B, d))
    L_var, L_cov, lam_min, min_diag = losses(H, tau, delta)
    chair_stated = chair_bound_asstated(tau, delta, L_var, L_cov, d)
    chair_pp = chair_bound_positive_part(tau, delta, L_var, L_cov, d)
    corr = corrected_bound(tau, delta, L_var, L_cov, d)
    assert lam_min == 0.0
    assert chair_stated > 0.3, chair_stated  # violated
    assert corr <= 0.0  # holds
    escape = L_var >= tau**2 / d
    return dict(
        d=d,
        tau=tau,
        L_var=L_var,
        L_cov=L_cov,
        lambda_min=lam_min,
        chair_stated_RHS=chair_stated,
        chair_positive_part_RHS=chair_pp,
        corrected_RHS=corr,
        failure_mode_escape_applies=escape,
    )


# ---------------------------------------------------------------------------
# P1(a).7  Non-vacuity FEASIBILITY ENVELOPE at target margin lam0
#          (fixed: this is a curve, NOT a rectangle. Independent one-at-a-time
#           thresholds may NOT be applied simultaneously.)
# ---------------------------------------------------------------------------


def kappa_ceiling(eta, tau, delta, lam0, d):
    """Given eta, largest kappa such that corrected bound >= lam0."""
    a = max(0.0, tau - d * eta)
    slack = a * a - delta - lam0
    if slack <= 0:
        return 0.0
    return (slack**2) / d


def eta_ceiling(kappa, tau, delta, lam0, d):
    """Given kappa, largest eta such that corrected bound >= lam0."""
    inside = delta + math.sqrt(d * kappa) + lam0
    if inside > tau**2:
        return 0.0
    return (tau - math.sqrt(inside)) / d


def envelope_at_margin(lam0, d=256, tau=1.0, delta=1e-4):
    """Sample the joint feasible curve. IMPORTANT: eta_ceiling(kappa=0) and
    kappa_ceiling(eta=0) are the ENDPOINTS of the curve, not attainable
    simultaneously."""
    etas = [0.0, 5e-4, 1e-3, 1.5e-3, 2e-3, 2.5e-3]
    rows = []
    for eta in etas:
        k_max = kappa_ceiling(eta, tau, delta, lam0, d)
        # Sanity: bound at (eta, k_max) equals lam0 (to numerical precision)
        b = corrected_bound(tau, delta, eta, k_max, d)
        if k_max > 0:
            assert abs(b - lam0) < 5e-6, (eta, k_max, b, lam0)
        rows.append((eta, k_max, b))
    eta_endpoint = eta_ceiling(0.0, tau, delta, lam0, d)
    return rows, eta_endpoint


def check_envelope_not_rectangle():
    """Confirm the auditor's finding: independent one-at-a-time bounds are NOT
    simultaneously attainable at any positive margin."""
    d, tau, delta, lam0 = 256, 1.0, 1e-4, 0.1
    # 'Corner' point (eta_max_at_kappa=0, kappa_max_at_eta=0)
    eta_corner = eta_ceiling(0.0, tau, delta, lam0, d)  # ~2.67e-3
    kappa_corner = kappa_ceiling(0.0, tau, delta, lam0, d)  # ~3.16e-3
    # Bound at (eta_corner, kappa_corner) simultaneously: MUST be << lam0
    b_together = corrected_bound(tau, delta, eta_corner, kappa_corner, d)
    assert b_together < 0.0, (b_together, eta_corner, kappa_corner)
    return dict(
        eta_corner=eta_corner,
        kappa_corner=kappa_corner,
        bound_together=b_together,
        interpretation="These are ENDPOINTS of a curve; using both simultaneously gives negative bound.",
    )


# ---------------------------------------------------------------------------
# P1(b).0  Sol's counterexample severing L_pred -> I(X;Y|h)
# ---------------------------------------------------------------------------


def sol_p1b_bridge_counterexample(cardY: int = 4, N: int = 200_000, seed: int = 7):
    """X = (U, Y) with U ⊥ Y; encoder returns h = U for any mask.
    L_pred = 0 identically; I(X;Y|h) = log |Y|."""
    rng = np.random.default_rng(seed)
    U = rng.integers(0, cardY, N).astype(float)  # continuous-valued surrogate
    Y = rng.integers(0, cardY, N).astype(float)
    X = np.stack([U, Y], axis=1)  # X = (U, Y)
    # "Encoder" returns U; on any mask both predictor and EMA target output U.
    h = U
    L_pred_zero = 0.0
    # I(X;Y|h) = H(Y|h) - H(Y|X,h). h = U, so H(Y|U) = H(Y) since U ⊥ Y.
    # H(Y|X,h) = H(Y|U,Y,U) = 0 (Y is a coordinate of X).
    H_Y = math.log(cardY)
    I_XY_given_h_theoretical = H_Y
    # Bayes-from-X can recover Y perfectly (Y is a coordinate); Bayes-from-h can't.
    return dict(
        cardY=cardY,
        L_pred=L_pred_zero,
        I_XY_given_h_nats=I_XY_given_h_theoretical,
        bayes_risk_from_X_01=0.0,
        bayes_risk_from_h_01=1.0 - 1.0 / cardY,
        excess_01=1.0 - 1.0 / cardY,
        message="L_pred = 0 alongside I(X;Y|h) = log(cardY); bridge severed.",
    )


# ---------------------------------------------------------------------------
# P1(b).1  Excess risk bound on a small discrete model with computable MI
# ---------------------------------------------------------------------------


def discrete_p1b_check(p=0.15, q=0.20, N=500_000, seed=3):
    """X -> H, X -> Y, all binary.

      X ~ Bern(1/2)
      H = X XOR Bern(q)   -- noisy view (visible context surrogate)
      Y = X XOR Bern(p)   -- interface label

    I(X;Y|H) is finite, closed-form-ish. Empirically estimate:
      - Bayes risk R*_X = min_f E[1{f(X) != Y}]  (0-1 loss)
      - Bayes risk R*_H = min_g E[1{g(H) != Y}]
      - Excess = R*_H - R*_X
      - I(X;Y|H) via empirical joint probabilities

    Under 0-1 loss the range is M=1, so the theorem says
      excess <= sqrt(2 * I(X;Y|H)).
    """
    rng = np.random.default_rng(seed)
    X = rng.integers(0, 2, N)
    Nb = rng.integers(0, 2, N)  # placeholder
    H = np.bitwise_xor(X, (rng.random(N) < q).astype(int))
    Y = np.bitwise_xor(X, (rng.random(N) < p).astype(int))

    # Bayes classifier from X: predict Ŷ = X iff p < 0.5, always yields error rate p
    err_X = np.mean(X != Y)
    # Bayes classifier from H: predict Ŷ = argmax_y P(Y=y|H)
    # E[Y|H=1] = P(Y=1|H=1) = ?, compute empirically
    err_H_candidates = []
    for rule in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        Yhat = np.where(H == 0, rule[0], rule[1])
        err_H_candidates.append(np.mean(Yhat != Y))
    err_H = min(err_H_candidates)

    excess = err_H - err_X

    # I(X;Y|H) = H(Y|H) - H(Y|X, H) = H(Y|H) - H(Y|X)  (since Y ⫫ H | X)
    # Compute plug-in.
    # Actually Y ⫫ H | X holds by construction (both noises independent of each other and X).
    def cond_entropy_binary(cond, target):
        H_ent = 0.0
        for c in [0, 1]:
            m = cond == c
            pc = m.mean()
            if pc == 0:
                continue
            pt1 = target[m].mean()
            for pt in [pt1, 1 - pt1]:
                if pt > 0:
                    H_ent -= pc * pt * math.log(pt)
        return H_ent

    H_YgivenH = cond_entropy_binary(H, Y)
    H_YgivenX = cond_entropy_binary(X, Y)
    I_XYgivenH = H_YgivenH - H_YgivenX
    bound = math.sqrt(2 * max(0.0, I_XYgivenH))  # M=1 for 0-1 loss

    assert excess <= bound + 1e-3, (excess, bound, I_XYgivenH)
    return dict(
        p=p,
        q=q,
        err_X=err_X,
        err_H=err_H,
        excess=excess,
        I_XY_given_H_nats=I_XYgivenH,
        bound=bound,
        ratio=excess / max(bound, 1e-12),
    )


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


def main():
    print("== P1(a).1: corrected bound holds on random data ==")
    check_random_holds()
    print("  OK")

    print("== P1(a).2: variance term is TIGHT for the diagonal adversary ==")
    check_variance_term_tight()
    print("  OK")

    print("== P1(a).3: chair formula as stated fails (missing positive-part) ==")
    d = check_chair_formula_fails_as_stated()
    for k, v in d.items():
        print(f"  {k}: {v}")

    print("== P1(a).4: non-vacuity sweep ==")
    sweep = bound_sweep()
    # Where the bound BITES (bound > 0)
    biting = sweep[sweep["nonvacuous"]]
    vacuous = sweep[~sweep["nonvacuous"]]
    print(f"  Bound positive in {len(biting)}/{len(sweep)} of the (d,eta,kappa) grid.")
    print("  Boundary (largest eta with bound > 0 at each d, kappa=1e-4):")
    for d in DIMENSIONS:
        sub = sweep[(sweep["d"] == d) & (sweep["kappa"] == 1e-4)]
        etas_ok = sub[sub["bound"] > 0]["eta"]
        etamax = etas_ok.max() if len(etas_ok) else float("nan")
        print(f"    d={d}: largest eta with bound>0 (kappa=1e-4) = {etamax}")

    print("== P1(a).5: F-J3 half-collapse counterexample ==")
    hc = fj3_half_collapse_counterexample()
    for k, v in hc.items():
        print(f"  {k}: {v}")
    print("  Half the coordinates have variance ~1e-8 while median variance ≈ 1.0.")
    print("  F-J3 tests MEDIAN variance; P1(a) requires MIN variance.")

    print("== P1(a).6: Sol's counterexample vs chair's original constants ==")
    sc = sol_p1a_counterexample()
    for k, v in sc.items():
        print(f"  {k}: {v}")

    print("== P1(a).7: Feasibility ENVELOPE at lam0=0.1 (d=256, tau=1) ==")
    ne = check_envelope_not_rectangle()
    for k, v in ne.items():
        print(f"  {k}: {v}")
    rows, endpoint = envelope_at_margin(0.1, d=256, tau=1.0, delta=1e-4)
    print(
        "  Trade-off curve (each row: bound is exactly 0.1 at that (eta, kappa_max)):"
    )
    for eta, kmax, b in rows:
        print(f"    eta={eta:.4e}, kappa_max={kmax:.3e}, achieved bound={b:.4f}")
    print(f"  eta boundary at kappa=0: {endpoint:.4e}")

    print("== P1(b).0: Sol's counterexample against L_pred -> I(X;Y|h) bridge ==")
    br = sol_p1b_bridge_counterexample()
    for k, v in br.items():
        print(f"  {k}: {v}")

    print("== P1(b): excess risk bound on discrete model ==")
    for p, q in [(0.1, 0.1), (0.15, 0.2), (0.05, 0.3), (0.2, 0.4)]:
        r = discrete_p1b_check(p=p, q=q)
        print(
            f"  p={p}, q={q}: excess={r['excess']:.4f}, I(X;Y|H)={r['I_XY_given_H_nats']:.4f} nats, "
            f"bound={r['bound']:.4f}, ratio={r['ratio']:.3f}"
        )

    # Save the sweep to CSV
    out = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "verify-p1-sweep.csv"
    )
    sweep.to_csv(out, index=False)
    print(f"\nSweep saved to {out}")


if __name__ == "__main__":
    main()
