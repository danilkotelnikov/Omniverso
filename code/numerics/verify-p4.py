"""Numerical verification for Proposition P4 (prospective validity of the
designable call).

We check three things:

  1. Under exchangeability, the conformal-risk-control (CRC) threshold rule
     of Angelopoulos et al. [1] gives realised false-designable rate
     bounded by alpha (with the finite-sample O(B/n) correction).

  2. Under covariate shift with density ratio w = dQ/dP, ||w||_infty <= M,
     the naive (unweighted) CRC threshold has realised risk under Q
     bounded by M * alpha. This bound is non-vacuous only when
     M < B / alpha; beyond that ratio the guarantee is trivial.

  3. If instead we run the weighted CRC procedure (Prop. 2 of [1]) with
     the true w on the calibration set, exact control returns.

The rule tested here is:
   \hat lambda = inf { lambda : (n/(n+1)) * R_hat_n(lambda) + B/(n+1) <= alpha }.
This is the exact CRC rule. Proposition P4(a) in prop_statements.md
uses the slightly looser correction B_L/n, which is MORE conservative
(picks a strictly larger lambda), so any guarantee proved for the exact
rule holds for the P4(a) rule as well.

Realistic Omniverso campaign sizes drawn from Benchmarking/03
Falsifier registry.md. Registered CALIBRATION cohorts (the n
of P4's Angelopoulos-style calibration set) appear in exactly two
rows: F-DIL at 300 calibration and F-COV at 1000 calibration.
Registered DESIGN-EVALUATION cohorts appear at 200 (F-CHI held-out,
F-C1 benchmark targets, F-J3 independent complexes), 300 (F-M4
parents), 400 (F-SET), 500 (F-Gphi, F-IND), 1000 (F-EPI, F-BAI,
F-Dev, F-SIGN, F-SPEC), 1500 survivors (F-J2), 2000 paired benchmark
units (F-CYC contrast pairs; F-J4 target/decoy pairs), and 2400
designs per arm (F-TTS, computed as 12 held-out antigens × 200
designs per antigen per arm = 2400). We report at n_cal=1000, m_test=1000 with
alpha=0.10 and average over 400 replicate calibration/test splits,
and additionally scan n_cal in {100, 200, 300, 500, 1000, 2000} to
bracket both registered calibration values and the smaller regime
below F-DIL.

References
----------
[1] Angelopoulos AN, Bates S, Fisch A, Lei L, Schuster T.
    Conformal Risk Control. arXiv:2208.02814, 2022.
[2] Barber RF, Candes EJ, Ramdas A, Tibshirani RJ.
    Conformal prediction beyond exchangeability. arXiv:2202.13415, 2022.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# -----------------------------------------------------------------------------
# Data-generating process
# -----------------------------------------------------------------------------
# A design X has:
#   Y in {0, 1}         true label: 1 = actually bad ('undesignable')
#   S in R^2            (developability score, pose-judge score)
# The "designable call" is a nested family
#   D_lambda = { X : min(S_dev, S_pose) >= lambda }
# so lambda -> D_lambda is nested (higher lambda => smaller set).
# False-designable loss L(lambda) = 1[X in D_lambda] * 1[Y = 1].
# L(.) is monotone non-increasing in lambda, bounded by B=1. Good.
#
# The generator: with prior pi_bad on Y=1, X | Y=y ~ N(mu_y, Sigma).
# Under P, mu_0 = (+1, +1), mu_1 = (-0.5, -0.5), Sigma diagonal 1, prior 0.30.
# Under Q ("novel antigen"), we shift the marginal by mixing: with probability
# gamma we draw from a bad-heavy source (higher share of Y=1 AND scores
# concentrated near the boundary). We take gamma such that the marginal
# density ratio ||w||_infty is controlled.


@dataclass
class Params:
    alpha: float = 0.10
    B: float = 1.0
    n_cal: int = 1000
    m_test: int = 1000
    n_replicate: int = 400
    pi_bad_P: float = 0.30
    mu_good: tuple = (+1.0, +1.0)
    mu_bad: tuple = (-0.5, -0.5)
    sigma: float = 1.0
    lambda_grid: np.ndarray = None  # set below

    def finalize(self) -> "Params":
        # Grid of scalar thresholds; the loss L(lambda) is stepwise but
        # CRC only needs monotonicity/right-continuity of L. Right-continuous
        # right? L is monotone non-increasing in lambda; at each data
        # point i the loss jumps at exactly lambda = min(S_dev_i, S_pose_i)
        # from B=1 down to 0 (only if Y_i = 1). Between jumps it is
        # constant. Right-continuity holds by convention.
        self.lambda_grid = np.linspace(-4.0, 4.0, 2001)
        return self


def gauss_density(x, mu, sigma):
    d = x.shape[-1]
    diff = x - mu
    inv_var = 1.0 / (sigma * sigma)
    log_p = -0.5 * (diff * diff).sum(-1) * inv_var - 0.5 * d * np.log(
        2 * np.pi * sigma * sigma
    )
    return np.exp(log_p)


def sample_P(n, rng, params: Params):
    Y = (rng.random(n) < params.pi_bad_P).astype(np.int64)
    mu = np.where(Y[:, None] == 1, np.array(params.mu_bad), np.array(params.mu_good))
    X = mu + params.sigma * rng.standard_normal((n, 2))
    return X, Y


def sample_Q_scaled(n, rng, params: Params, mix_gamma: float, mu_far: tuple = None):
    """Q = (1 - gamma) * P + gamma * P_far where P_far is a bad-heavy source
    whose mean can be pushed arbitrarily far to inflate ||w||_inf.

    If mu_far is None, P_far uses mu_bad (same as P's bad component), so
    ||w||_inf is bounded by 1/pi_bad_P ~ 3.33 at gamma=1.
    If mu_far is provided, P_far is a Gaussian at mu_far with Y=1 label;
    ||w||_inf then scales as exp(||mu_far - mu_center||^2 / (2 sigma^2))
    and can exceed B/alpha, entering the vacuous regime.
    """
    is_shifted = rng.random(n) < mix_gamma
    if mu_far is None:
        Y = np.where(is_shifted, 1, (rng.random(n) < params.pi_bad_P).astype(np.int64))
        mu = np.where(
            Y[:, None] == 1, np.array(params.mu_bad), np.array(params.mu_good)
        )
        X = mu + params.sigma * rng.standard_normal((n, 2))
    else:
        Y = np.where(is_shifted, 1, (rng.random(n) < params.pi_bad_P).astype(np.int64))
        mu_shifted = np.where(
            is_shifted[:, None],
            np.array(mu_far),
            np.where(
                Y[:, None] == 1, np.array(params.mu_bad), np.array(params.mu_good)
            ),
        )
        X = mu_shifted + params.sigma * rng.standard_normal((n, 2))
    return X, Y


def density_P(x, params: Params):
    p_good = gauss_density(x, np.array(params.mu_good), params.sigma)
    p_bad = gauss_density(x, np.array(params.mu_bad), params.sigma)
    return (1 - params.pi_bad_P) * p_good + params.pi_bad_P * p_bad


def density_Q_mix(x, params: Params, mix_gamma: float, mu_far: tuple = None):
    if mu_far is None:
        p_bad = gauss_density(x, np.array(params.mu_bad), params.sigma)
    else:
        p_bad = gauss_density(x, np.array(mu_far), params.sigma)
    p = density_P(x, params)
    return (1 - mix_gamma) * p + mix_gamma * p_bad


def w_inf_bound(
    params: Params, mix_gamma: float, mu_far: tuple = None, grid=None
) -> float:
    """Compute ||w||_inf = sup_x q(x)/p(x) on a dense grid.

    For the mixture Q = (1-gamma) P + gamma P_far we have
        w(x) = (1-gamma) + gamma * p_far(x) / p(x).
    The ratio p_far/p is maximised at the tail on the far-mean side;
    when p_far concentrates far outside P's support, ||w||_inf can be
    arbitrarily large.
    """
    if grid is None:
        # extend grid to cover the far mean
        span = 10.0 if mu_far is None else max(10.0, 2 * max(abs(m) for m in mu_far))
        grid = np.linspace(-span, span, 601)
    xx, yy = np.meshgrid(grid, grid)
    xy = np.stack([xx.ravel(), yy.ravel()], axis=1)
    p = density_P(xy, params)
    if mu_far is None:
        p_far = gauss_density(xy, np.array(params.mu_bad), params.sigma)
    else:
        p_far = gauss_density(xy, np.array(mu_far), params.sigma)
    ratio = p_far / np.maximum(p, 1e-300)
    return float((1 - mix_gamma) + mix_gamma * ratio.max())


# -----------------------------------------------------------------------------
# CRC threshold selection (Angelopoulos et al. 2022, Theorem 1)
# -----------------------------------------------------------------------------
def loss_of(X: np.ndarray, Y: np.ndarray, lam: np.ndarray) -> np.ndarray:
    """False-designable loss L_i(lambda) = 1[X_i in D_lambda AND Y_i = 1].

    D_lambda = { X : min(S_dev, S_pose) >= lambda }.
    Returns shape (len(lam), n)."""
    s = X.min(axis=1)  # (n,)
    admitted = s[None, :] >= lam[:, None]  # (K, n)
    bad = (Y == 1)[None, :]  # (1, n)
    return (admitted & bad).astype(np.float64)


def crc_threshold(X_cal, Y_cal, params: Params) -> float:
    """Exact CRC (Angelopoulos et al. 2022, eq. (4)): pick smallest lambda
    with (n/(n+1)) R_hat_n(lambda) + B/(n+1) <= alpha."""
    lam = params.lambda_grid
    L = loss_of(X_cal, Y_cal, lam)  # (K, n)
    R = L.mean(axis=1)  # (K,)
    n = len(Y_cal)
    corrected = (n / (n + 1)) * R + params.B / (n + 1)
    ok = corrected <= params.alpha
    if not ok.any():
        return float(lam.max())
    return float(lam[np.argmax(ok)])  # first True in monotone-decreasing R


def crc_threshold_p4a(X_cal, Y_cal, params: Params) -> float:
    """The looser Proposition P4(a) rule with correction B_L/n."""
    lam = params.lambda_grid
    L = loss_of(X_cal, Y_cal, lam)
    R = L.mean(axis=1)
    n = len(Y_cal)
    ok = R <= (params.alpha - params.B / n)
    if not ok.any():
        return float(lam.max())
    return float(lam[np.argmax(ok)])


def weighted_crc_threshold_batch(
    X_cal, Y_cal, params: Params, w_cal, w_test
) -> np.ndarray:
    """Per-test-point weighted CRC (Prop. 2 of [1]).

    lambda_hat(x_test) = inf { lambda :
        (sum_i w_i L_i(lambda) + B w(x_test)) / (sum_i w_i + w(x_test)) <= alpha
    }
    Returns a (len(w_test),) array of thresholds.
    """
    lam = params.lambda_grid
    L = loss_of(X_cal, Y_cal, lam)  # (K, n)
    numer_cal = (w_cal[None, :] * L).sum(axis=1)  # (K,)
    W_cal = w_cal.sum()
    thresholds = np.empty(len(w_test))
    for t, wt in enumerate(w_test):
        corrected = (numer_cal + params.B * wt) / (W_cal + wt)
        ok = corrected <= params.alpha
        if not ok.any():
            thresholds[t] = float(lam.max())
        else:
            thresholds[t] = float(lam[np.argmax(ok)])
    return thresholds


# -----------------------------------------------------------------------------
# Experiments
# -----------------------------------------------------------------------------
def run_exchangeable(params: Params, rng: np.random.Generator) -> dict:
    """Verify E[L_test(hat lambda)] <= alpha under exchangeability."""
    losses_exact = []
    losses_p4a = []
    for _ in range(params.n_replicate):
        Xc, Yc = sample_P(params.n_cal, rng, params)
        Xt, Yt = sample_P(params.m_test, rng, params)
        lam_exact = crc_threshold(Xc, Yc, params)
        lam_p4a = crc_threshold_p4a(Xc, Yc, params)
        losses_exact.append(loss_of(Xt, Yt, np.array([lam_exact]))[0].mean())
        losses_p4a.append(loss_of(Xt, Yt, np.array([lam_p4a]))[0].mean())
    losses_exact = np.array(losses_exact)
    losses_p4a = np.array(losses_p4a)
    return {
        "exact_mean_realised_risk": float(losses_exact.mean()),
        "exact_p95_realised_risk": float(np.quantile(losses_exact, 0.95)),
        "exact_frac_over_alpha": float((losses_exact > params.alpha).mean()),
        "p4a_mean_realised_risk": float(losses_p4a.mean()),
        "p4a_p95_realised_risk": float(np.quantile(losses_p4a, 0.95)),
        "p4a_frac_over_alpha": float((losses_p4a > params.alpha).mean()),
        "alpha": params.alpha,
        "n_cal": params.n_cal,
        "m_test": params.m_test,
        "n_replicate": params.n_replicate,
    }


def run_covariate_shift(
    params: Params, rng: np.random.Generator, shift_configs: list
) -> list:
    """Run the naive unweighted CRC under Q for a grid of shift strengths.

    shift_configs: list of dicts with keys mix_gamma, mu_far (optional).
    """
    out = []
    for cfg in shift_configs:
        gamma = cfg["mix_gamma"]
        mu_far = cfg.get("mu_far", None)
        M = w_inf_bound(params, gamma, mu_far=mu_far)
        losses_naive = []
        losses_weighted = []
        n_rep = (
            params.n_replicate
            if not cfg.get("small", False)
            else max(80, params.n_replicate // 4)
        )
        for _ in range(n_rep):
            Xc, Yc = sample_P(params.n_cal, rng, params)
            Xt, Yt = sample_Q_scaled(params.m_test, rng, params, gamma, mu_far=mu_far)
            # Naive: use plain CRC on calibration from P, deploy under Q
            lam_naive = crc_threshold(Xc, Yc, params)
            losses_naive.append(loss_of(Xt, Yt, np.array([lam_naive]))[0].mean())
            # Weighted CRC (per-test-point threshold, Prop. 2 of [1])
            w_cal = density_Q_mix(Xc, params, gamma, mu_far=mu_far) / np.maximum(
                density_P(Xc, params), 1e-300
            )
            w_test = density_Q_mix(Xt, params, gamma, mu_far=mu_far) / np.maximum(
                density_P(Xt, params), 1e-300
            )
            lam_weighted = weighted_crc_threshold_batch(Xc, Yc, params, w_cal, w_test)
            # Evaluate each test point at its own threshold
            L_test = loss_of(Xt, Yt, lam_weighted)  # (K_i,); diagonal
            # We need L_i at lam_weighted[i]. Rebuild:
            s_test = Xt.min(axis=1)
            admitted_t = s_test >= lam_weighted
            bad_t = Yt == 1
            per_point_loss = (admitted_t & bad_t).astype(np.float64)
            losses_weighted.append(per_point_loss.mean())
        losses_naive = np.array(losses_naive)
        losses_weighted = np.array(losses_weighted)
        out.append(
            {
                "mix_gamma": gamma,
                "mu_far": mu_far,
                "w_inf": M,
                "M_alpha_bound": min(M * params.alpha, params.B),
                "vacuous_bound": M * params.alpha >= params.B,
                "naive_mean_realised_risk": float(losses_naive.mean()),
                "naive_p95_realised_risk": float(np.quantile(losses_naive, 0.95)),
                "naive_frac_over_Malpha": float(
                    (losses_naive > min(M * params.alpha, params.B)).mean()
                ),
                "weighted_mean_realised_risk": float(losses_weighted.mean()),
                "weighted_p95_realised_risk": float(np.quantile(losses_weighted, 0.95)),
                "weighted_frac_over_alpha": float(
                    (losses_weighted > params.alpha).mean()
                ),
            }
        )
    return out


def run_smaller_calibration(params: Params, rng: np.random.Generator) -> list:
    """Report tightness at Omniverso's smaller registered calibration sizes."""
    out = []
    for n_cal in (100, 200, 300, 500, 1000, 2000):
        p2 = Params(**{**params.__dict__, "lambda_grid": None})
        p2.n_cal = n_cal
        p2 = p2.finalize()
        losses = []
        for _ in range(min(params.n_replicate, 300)):
            Xc, Yc = sample_P(n_cal, rng, p2)
            Xt, Yt = sample_P(p2.m_test, rng, p2)
            lam = crc_threshold(Xc, Yc, p2)
            losses.append(loss_of(Xt, Yt, np.array([lam]))[0].mean())
        losses = np.array(losses)
        out.append(
            {
                "n_cal": n_cal,
                "mean_realised_risk": float(losses.mean()),
                "alpha_minus_B_over_n": float(p2.alpha - p2.B / n_cal),
                "correction_term_B_over_n": float(p2.B / n_cal),
            }
        )
    return out


def run_monotonicity_check(params: Params, rng: np.random.Generator) -> dict:
    """Verify: for the scalar-collapse rule s(X) = min(S_dev, S_pose),
    L(lambda) = 1[s(X) >= lambda AND Y=1] is monotone non-increasing in lambda.

    In contrast, the ORIGINAL Omniverso two-threshold rule
    A(X) = 1[S_dev >= tau_D] AND 1[S_pose >= tau_pose]  is monotone in
    each coordinate SEPARATELY but not in a single scalar lambda:
    increasing tau_D can decrease admission while tau_pose stays fixed,
    so the SUM tau_D + tau_pose does not index a monotone family, and
    conformal risk control (Angelopoulos et al. 2022, §2.4) does NOT
    control the risk for such non-monotone parameterisations.

    We check this by showing that with lambda = tau_D + tau_pose parameters
    varying non-monotonically, the naive CRC guarantee fails.
    """
    Xc, Yc = sample_P(params.n_cal, rng, params)
    lam = params.lambda_grid

    # Scalar collapse rule
    L_scalar = loss_of(Xc, Yc, lam).mean(axis=1)
    # L is non-increasing?
    diffs_scalar = np.diff(L_scalar)
    scalar_monotone = bool((diffs_scalar <= 1e-12).all())

    # Two-dim rule at fixed pose threshold but varying tau_D; keeps monotone.
    # But suppose we naively index by lambda = tau_D + tau_pose with
    # tau_pose = f(lambda) that is non-monotone. Concrete example: fix
    # tau_pose = 0 and let tau_D vary — monotone. Now let both vary in
    # a non-monotone way: tau_D = lambda, tau_pose = sin(lambda). We check
    # that L(lambda) is NOT monotone.
    lam_bad = np.linspace(-2, 2, 401)
    tau_D = lam_bad
    tau_pose = np.sin(lam_bad * 3.0)  # oscillates
    s_dev, s_pose = Xc[:, 0], Xc[:, 1]
    admitted = (s_dev[None, :] >= tau_D[:, None]) & (
        s_pose[None, :] >= tau_pose[:, None]
    )
    bad = (Yc == 1)[None, :]
    L_nonmono = (admitted & bad).astype(np.float64).mean(axis=1)
    diffs_nonmono = np.diff(L_nonmono)
    nonmono_monotone = bool((diffs_nonmono <= 1e-12).all())

    return {
        "scalar_min_rule_monotone_in_lambda": scalar_monotone,
        "two_dim_with_oscillating_reparam_monotone": nonmono_monotone,
        "num_violations_in_oscillating_reparam": int((diffs_nonmono > 1e-12).sum()),
    }


def sample_covariate_shift(n, rng, params: Params, shift_delta: float):
    """PURE covariate shift: keep P(Y|X) the same, but tilt the marginal of X.

    We construct Q by rejection sampling from P using acceptance probability
    proportional to exp(-shift_delta * (x_1 + x_2)) — a linear tilt in x.
    Because tilt depends only on X, P(Y|X) is unchanged under Q. The
    density ratio w(x) = q(x)/p(x) is proportional to exp(-shift_delta *
    (x_1 + x_2)), bounded on any bounded window of X.
    """
    accepted_X = []
    accepted_Y = []
    while len(accepted_X) < n:
        Xchunk, Ychunk = sample_P(4 * n, rng, params)
        tilt = np.exp(-shift_delta * (Xchunk[:, 0] + Xchunk[:, 1]))
        # rejection with M = max(tilt); to keep it stable we clip
        Mtilt = (
            np.exp(-shift_delta * (-5)) if shift_delta < 0 else np.exp(shift_delta * 5)
        )
        Mtilt = max(Mtilt, tilt.max())
        u = rng.random(len(Xchunk))
        keep = u < tilt / Mtilt
        accepted_X.append(Xchunk[keep])
        accepted_Y.append(Ychunk[keep])
    X = np.concatenate(accepted_X, axis=0)[:n]
    Y = np.concatenate(accepted_Y, axis=0)[:n]
    return X, Y


def cov_shift_w(x, shift_delta: float, params: Params, grid=None) -> np.ndarray:
    """w(x) = q(x)/p(x) for the linear tilt. Requires the normalising constant.

    For X ~ P a 2D Gaussian mixture, the tilt marginal is Q(x) ∝ exp(-shift_delta
    * (x_1+x_2)) P(x). The normaliser is
        Z = E_P[exp(-shift_delta*(X_1+X_2))]
    which we compute numerically.
    """
    if grid is None:
        grid = np.linspace(-6, 6, 401)
    xx, yy = np.meshgrid(grid, grid)
    xy = np.stack([xx.ravel(), yy.ravel()], axis=1)
    p_grid = density_P(xy, params)
    tilt_grid = np.exp(-shift_delta * (xy[:, 0] + xy[:, 1]))
    dx = (grid[-1] - grid[0]) / (len(grid) - 1)
    Z = float((tilt_grid * p_grid).sum() * dx * dx)
    tilt_x = np.exp(-shift_delta * (x[:, 0] + x[:, 1]))
    return tilt_x / Z


def run_pure_covariate_shift(
    params: Params, rng: np.random.Generator, deltas: list
) -> list:
    """Verify weighted-CRC delivers E_Q[L] <= alpha under PURE covariate shift."""
    out = []
    for delta in deltas:
        # ||w||_inf on a wide grid
        grid = np.linspace(-6, 6, 401)
        # sup w = sup exp(-delta*(x1+x2))/Z on the grid
        w_test_grid = cov_shift_w(
            np.stack([np.tile(grid, len(grid)), np.repeat(grid, len(grid))], axis=1),
            delta,
            params,
            grid=grid,
        )
        M = float(w_test_grid.max())
        losses_naive = []
        losses_weighted = []
        n_rep = max(80, params.n_replicate // 4)
        for _ in range(n_rep):
            Xc, Yc = sample_P(params.n_cal, rng, params)
            Xt, Yt = sample_covariate_shift(params.m_test, rng, params, delta)
            # naive
            lam_naive = crc_threshold(Xc, Yc, params)
            losses_naive.append(loss_of(Xt, Yt, np.array([lam_naive]))[0].mean())
            # weighted, per-test-point
            w_cal = cov_shift_w(Xc, delta, params)
            w_test = cov_shift_w(Xt, delta, params)
            lam_w = weighted_crc_threshold_batch(Xc, Yc, params, w_cal, w_test)
            s_test = Xt.min(axis=1)
            admitted = s_test >= lam_w
            bad = Yt == 1
            losses_weighted.append(float((admitted & bad).mean()))
        losses_naive = np.array(losses_naive)
        losses_weighted = np.array(losses_weighted)
        out.append(
            {
                "shift_delta": delta,
                "w_inf": M,
                "M_alpha_bound": min(M * params.alpha, params.B),
                "naive_mean_realised_risk": float(losses_naive.mean()),
                "weighted_mean_realised_risk": float(losses_weighted.mean()),
                "weighted_frac_over_alpha": float(
                    (losses_weighted > params.alpha).mean()
                ),
            }
        )
    return out


def run_bh_correction_check(params: Params, rng: np.random.Generator) -> dict:
    """Sanity check: the B/(n+1) correction is what makes the exact bound
    hold. If we OMIT it, expected risk should exceed alpha.
    """
    lam = params.lambda_grid
    losses_no_correction = []
    losses_with_correction = []
    for _ in range(200):
        Xc, Yc = sample_P(params.n_cal, rng, params)
        Xt, Yt = sample_P(params.m_test, rng, params)
        L = loss_of(Xc, Yc, lam)
        R = L.mean(axis=1)
        # No correction:
        ok_nc = R <= params.alpha
        lam_nc = float(lam[np.argmax(ok_nc)]) if ok_nc.any() else float(lam.max())
        # With correction:
        lam_c = crc_threshold(Xc, Yc, params)
        losses_no_correction.append(loss_of(Xt, Yt, np.array([lam_nc]))[0].mean())
        losses_with_correction.append(loss_of(Xt, Yt, np.array([lam_c]))[0].mean())
    return {
        "no_correction_mean_risk": float(np.mean(losses_no_correction)),
        "with_correction_mean_risk": float(np.mean(losses_with_correction)),
        "alpha": params.alpha,
    }


def main():
    params = Params().finalize()
    rng = np.random.default_rng(20260904)

    results = {}
    print("[1] Exchangeable calibration/test at Omniverso sizes...")
    results["exchangeable"] = run_exchangeable(params, rng)
    print(json.dumps(results["exchangeable"], indent=2))

    print("\n[2] Covariate shift with bounded ||w||_inf...")
    shift_configs = [
        {"mix_gamma": 0.0},
        {"mix_gamma": 0.05},
        {"mix_gamma": 0.10},
        {"mix_gamma": 0.20},
        {"mix_gamma": 0.30},
        {"mix_gamma": 0.50},
        {"mix_gamma": 0.70},
        {"mix_gamma": 0.90},
        {"mix_gamma": 1.00},
        # push into the vacuous regime by moving mu_far far away
        {"mix_gamma": 0.30, "mu_far": (-3.0, -3.0), "small": True},
        {"mix_gamma": 0.30, "mu_far": (-4.5, -4.5), "small": True},
        {"mix_gamma": 0.30, "mu_far": (-6.0, -6.0), "small": True},
    ]
    results["covariate_shift"] = run_covariate_shift(params, rng, shift_configs)
    for row in results["covariate_shift"]:
        print(json.dumps(row, indent=2))

    print("\n[3] Bound tightness as a function of calibration size...")
    results["n_scan"] = run_smaller_calibration(params, rng)
    for row in results["n_scan"]:
        print(json.dumps(row))

    print("\n[4] Monotonicity of L(lambda) — scalar vs nested rules...")
    results["monotonicity"] = run_monotonicity_check(params, rng)
    print(json.dumps(results["monotonicity"], indent=2))

    print("\n[5] Necessity of the B/(n+1) correction...")
    results["correction_necessity"] = run_bh_correction_check(params, rng)
    print(json.dumps(results["correction_necessity"], indent=2))

    print("\n[6] PURE covariate shift (P(Y|X) unchanged): verify weighted CRC...")
    deltas = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.5]
    results["pure_covariate_shift"] = run_pure_covariate_shift(params, rng, deltas)
    for row in results["pure_covariate_shift"]:
        print(json.dumps(row, indent=2))

    # Save results
    out_path = Path(__file__).with_suffix(".json")
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
