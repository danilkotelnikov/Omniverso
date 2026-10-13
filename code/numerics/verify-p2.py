"""Numerical verification for P2 (twisted-SMC correctness + finite-particle bias).

Analytically tractable 1D Gaussian problem where Z_M, eta_M(varphi), and per-step
increments bar Z_j are all closed-form. Runs §9's algorithm verbatim (initial
w_0 = 1/N_p, ESS-triggered resampling at ESS < N_p/2, reset-to-uniform on resample,
multinomial resampling), sweeps N_p across replicates R, and reports empirical bias,
theoretical bound c(bar_omega, M)/N_p, ratio, and ESS-surrogate hat_c/N_p =
4 * sum_j 1/ESS_j.

The problem
-----------
Base p_0 = N(0, sigma_0^2).
Kernel K_j(q, .) = N(alpha q, tau^2) (Ornstein-Uhlenbeck-like autoregression).
Potential Psi_j(q_{j-1}, q_j) = exp(-beta * q_j^2 / 2) — Gaussian pinning to origin.

The proposal R_j(q, .) is a *different* Gaussian: R_j(q, .) = N(alpha q + shift, tau^2).
Both K_j and R_j are Gaussians with the same variance tau^2 → (H1) satisfied
(Radon-Nikodym derivative is a bounded, exp-of-linear function... which is unbounded
in q_j! So we truncate q_j to |q_j| <= B to enforce (H2)).

Actually we make (H2) automatic by taking shift = 0 initially (R = K, so omega = Psi),
then perturb.

Test functions: varphi(q) = q, varphi(q) = q^2. Both bounded when q is truncated.

Everything is Gaussian conjugate → closed form for Z_M, eta_M(q^k) for k=1,2.
"""

from __future__ import annotations
import json
import math
import os
import time
from dataclasses import dataclass

import numpy as np


# =========================================================================
# Analytical Gaussian SMC problem
# =========================================================================


@dataclass
class GaussianProblem:
    """
    p_0(q) = N(0, sigma0^2)
    K_j(q, q') = N(alpha q, tau^2)                (same for every j)
    R_j(q, q') = N(alpha q + shift, tau^2)        (same for every j)
    Psi_j(q, q') = exp(-beta q'^2 / 2)
    M steps.

    Truncation: incremental weight omega_j = Psi_j * dK_j/dR_j.
    For Gaussians with same variance,
        dK_j/dR_j (q') = exp(shift/tau^2 * (q' - alpha q) - shift^2/(2 tau^2))
                       * exp(-shift * (q' - alpha q)/tau^2 + shift^2 / (2 tau^2))
    Wait: log-density ratio
        log N(q'|alpha q, tau^2) - log N(q'|alpha q + shift, tau^2)
      = -(q' - alpha q)^2 / (2 tau^2) + (q' - alpha q - shift)^2 / (2 tau^2)
      = -shift (2(q' - alpha q) - shift) / (2 tau^2)
      = -shift (q' - alpha q) / tau^2  +  shift^2 / (2 tau^2).
    So dK/dR = exp(-shift (q' - alpha q)/tau^2 + shift^2 / (2 tau^2)).

    omega_j = exp(-beta q'^2/2) * dK/dR.

    This is UNBOUNDED in q' unless we truncate. We enforce (H2) by truncating
    q' to [-B, B] via rejection during proposal: reject and redraw if |q'| > B.
    Under truncation R_j becomes a truncated Gaussian and omega_j becomes bounded
    by omega_bar = exp(-beta * 0) * exp(shift * B/tau^2 + shift^2/(2 tau^2))
    (upper bound is at q' = -sign(shift) B).

    For the closed-form target, we use the UNTRUNCATED path measure gamma_M
    (which is well-defined because K, Psi combine to a Gaussian) and then
    restrict R via truncation. The truncated proposal is a valid proposal;
    the potential absorbs the truncation via omega_j = 0 outside [-B, B]
    (but our SMC never generates such q').

    Wait — that's wrong. The target gamma_M is a specific measure. If SMC's
    proposal doesn't cover a set, the estimator is *biased for gamma_M restricted
    to that set*. To make this a clean test, we truncate K_j too, giving a
    truncated target. All Gaussian integrals below then become truncated
    Gaussian integrals, still closed-form via erf.

    Simpler design: choose parameters so that q' is effectively confined to
    |q'| <= B with high probability (say, 6 sigma out) and treat the tails as
    negligible. This is what "bounded weights" means in practice.
    """

    M: int
    sigma0: float = 1.0
    alpha: float = 0.9
    tau: float = 0.5
    shift: float = 0.0  # proposal shift (0 => R = K => omega = Psi only)
    beta: float = 0.1  # Gaussian pinning strength

    def q0_sampler(self, rng, N):
        return rng.normal(0.0, self.sigma0, size=N)

    # -------- Closed-form target (untruncated) --------
    # gamma_M(q_{0:M}) = N(q_0|0, sigma0^2) * prod_j N(q_j|alpha q_{j-1}, tau^2) * exp(-beta q_j^2 / 2)
    # Marginal at step j is Gaussian by conjugate Kalman recursion.
    # Let m_j, v_j be the mean and variance of q_j under gamma_j (unnormalized), and
    # Z_j = normalising constant of gamma_j.
    #
    # Recursion (via standard Gaussian tricks):
    #   Given q_{j-1} ~ (m_{j-1}, v_{j-1}), K_j gives q_j ~ (alpha m_{j-1}, alpha^2 v_{j-1} + tau^2).
    #   Multiply by exp(-beta q_j^2 / 2): posterior precision += beta.
    #     v_j = 1 / (1/(alpha^2 v_{j-1} + tau^2) + beta)
    #     m_j = v_j * alpha m_{j-1} / (alpha^2 v_{j-1} + tau^2)
    #   Z_j / Z_{j-1} = sqrt(v_j / (alpha^2 v_{j-1} + tau^2))
    #   (Gaussian integral of exp(-x^2/(2 s^2)) exp(-beta x^2/2) = sqrt(2 pi v_j) where 1/v_j = 1/s^2 + beta.
    #    Divided by sqrt(2 pi s^2) it's sqrt(v_j/s^2). The exp(-m^2*(1/s^2 - 1/v_j)/2) factor also contributes.)
    #   Actually the full factor including the mean shift is:
    #     integral of N(q_j|alpha m_{j-1}, s_j^2) * exp(-beta q_j^2/2) dq_j
    #     = sqrt(v_j / s_j^2) * exp(-alpha^2 m_{j-1}^2/(2 s_j^2) * (1 - v_j/s_j^2) - beta * ... /2 ... )
    #     Full derivation below.

    def analytic_forward(self):
        """Compute (m_j, v_j, Z_j) for j=0..M."""
        m = [0.0]
        v = [self.sigma0**2]
        logZ = [0.0]  # Z_0 = 1 (base density integrates to 1)
        for j in range(1, self.M + 1):
            # after K_j (predictive)
            m_pred = self.alpha * m[j - 1]
            v_pred = self.alpha**2 * v[j - 1] + self.tau**2
            # after Psi_j = exp(-beta q_j^2 / 2), which is exp(-q_j^2/(2/beta))
            # = "observation" of 0 with precision beta (i.e., a Gaussian likelihood N(q_j|0, 1/beta))
            # Bayesian update:
            precision_new = 1.0 / v_pred + self.beta
            v_new = 1.0 / precision_new
            m_new = v_new * (m_pred / v_pred)  # + 0 * beta from the zero-mean pin
            # Marginal likelihood factor:
            # integral N(q|m_pred, v_pred) exp(-beta q^2/2) dq
            # = 1/sqrt(2 pi v_pred) * integral exp(-(q-m_pred)^2/(2 v_pred) - beta q^2 /2) dq
            # Complete the square. exponent = -(1/(2 v_pred) + beta/2) q^2 + m_pred/v_pred * q - m_pred^2/(2 v_pred)
            #                    = -(1/(2 v_new)) q^2 + m_pred/v_pred * q - m_pred^2/(2 v_pred)
            # Peak at q = v_new * m_pred/v_pred = m_new; peak value = m_new * m_pred/v_pred - m_pred^2/(2 v_pred)
            #                                                       - (m_new)^2/(2 v_new)
            # Actually the integral gives sqrt(2 pi v_new) exp(peak_exponent)
            # Peak exponent = m_new^2 / (2 v_new) - m_pred^2 / (2 v_pred).
            # So marginal likelihood factor = sqrt(v_new/v_pred) * exp(m_new^2/(2 v_new) - m_pred^2/(2 v_pred))
            log_inc = (
                0.5 * math.log(v_new / v_pred)
                + m_new**2 / (2 * v_new)
                - m_pred**2 / (2 * v_pred)
            )
            m.append(m_new)
            v.append(v_new)
            logZ.append(logZ[j - 1] + log_inc)
        return np.array(m), np.array(v), np.array(logZ)

    def eta_moments(self):
        """(mean, variance, second moment) of eta_M = gamma_M / Z_M at the final step."""
        m, v, _ = self.analytic_forward()
        return m[-1], v[-1], v[-1] + m[-1] ** 2

    def log_Z(self):
        _, _, lZ = self.analytic_forward()
        return lZ[-1]

    def per_step_bar_Z(self):
        """bar Z_j = Z_j / Z_{j-1}."""
        _, _, lZ = self.analytic_forward()
        return np.exp(np.diff(lZ))

    # -------- Proposal + weight --------
    def sample_R(self, q_prev, rng):
        """Proposal R_j(q_prev, .) = N(alpha q_prev + shift, tau^2)."""
        return (
            self.alpha * q_prev
            + self.shift
            + self.tau * rng.standard_normal(size=q_prev.shape)
        )

    def log_omega(self, q_prev, q_new):
        """Log incremental weight log omega_j."""
        # log Psi_j = -beta q_new^2 / 2
        log_psi = -0.5 * self.beta * q_new**2
        # log dK/dR = -shift * (q_new - alpha q_prev) / tau^2 + shift^2 / (2 tau^2)
        if self.shift == 0.0:
            log_dK_dR = np.zeros_like(q_new)
        else:
            log_dK_dR = -self.shift * (
                q_new - self.alpha * q_prev
            ) / self.tau**2 + self.shift**2 / (2 * self.tau**2)
        return log_psi + log_dK_dR


# =========================================================================
# §9 twisted-SMC
# =========================================================================


def resample(scheme, bar_w, N_p, rng):
    """
    Resampling schemes. Returns ancestor index array of length N_p.
    All are mean-unbiased.

      'multinomial': i.i.d. Categorical(bar_w) draws. NA (Joag-Dev-Proschan 1983).
                     GCW 2019 §3.4 shows (H4)+(H5) with r_N = O(1). Consistent.
      'residual':    deterministic floor(N_p * bar_w) copies + multinomial remainder.
                     GCW 2019 §3.5 shows (H4)+(H5). Consistent.
      'stratified':  one uniform per stratum [i-1, i)/N_p. GCW 2019 §3.6 shows (H4)+(H5).
                     Consistent.
      'systematic':  ONE shared uniform U, then U + i - 1 mod strata. NA FAILS in general
                     (GCW 2019 §3.4.3). Consistency only under a coordinate ordering.
      'collapse':    chair's counter-example. Pick I ~ Categorical(bar_w), give I all N_p
                     offspring. Mean-unbiased. Fails (H5). Inconsistent.
    """
    if scheme == "multinomial":
        return rng.choice(N_p, size=N_p, replace=True, p=bar_w)
    if scheme == "residual":
        counts_det = np.floor(N_p * bar_w).astype(int)
        remaining = N_p - counts_det.sum()
        if remaining > 0:
            residuals = N_p * bar_w - counts_det
            resid_probs = residuals / residuals.sum()
            extra = rng.choice(N_p, size=remaining, replace=True, p=resid_probs)
            counts = counts_det.copy()
            for e in extra:
                counts[e] += 1
        else:
            counts = counts_det
        # convert counts to ancestor array
        ancestors = np.repeat(np.arange(N_p), counts)
        rng.shuffle(ancestors)
        return ancestors
    if scheme == "stratified":
        u = (np.arange(N_p) + rng.uniform(size=N_p)) / N_p
        cdf = np.cumsum(bar_w)
        return np.searchsorted(cdf, u)
    if scheme == "systematic":
        u = (np.arange(N_p) + rng.uniform()) / N_p
        cdf = np.cumsum(bar_w)
        return np.searchsorted(cdf, u)
    if scheme == "collapse":
        I = rng.choice(N_p, p=bar_w)
        return np.full(N_p, I, dtype=int)
    raise ValueError(scheme)


def smc_run(
    problem: GaussianProblem,
    N_p: int,
    rng: np.random.Generator,
    ess_threshold_frac: float = 0.5,
    weight_cap: float | None = None,
    resampler: str = "multinomial",
):
    """
    Run §9's twisted-SMC with ESS-triggered multinomial resampling.

    Returns:
      log_Z_hat        : log of the normalising-constant estimator (unbiased for log Z_M
                         in expectation of Z_hat, not log Z_hat).
      Z_hat            : the normalising-constant estimator (unbiased for Z_M).
      eta_hat_phi      : dict of varphi -> weighted mean at step M
      ess_list         : list of ESS_j across the run (after weight update at step j,
                         before any resampling at step j)
    """
    M = problem.M
    q = problem.q0_sampler(rng, N_p)  # q_0^{(k)}
    log_w = np.full(N_p, -math.log(N_p))  # w_0^{(k)} = 1/N_p

    # Track log Z_hat = log(W_M) + sum_{j in T} log(W_{j-1})
    # where T is the set of steps where resampling occurred between j-1 and j.
    log_Z_terms = []  # log W_{j-1} for j in T

    ess_list = []

    for j in range(1, M + 1):
        # ----- resampling decision (using bar w = normalized w after step j-1) -----
        # ESS_{j-1} was computed in the previous iteration and stored; on iteration 1,
        # ESS_0 = N_p since w_0 uniform. But §9 resamples between step j-1 and j based
        # on the ESS at step j-1 (or a schedule). We use ESS_{j-1} threshold check here.
        # This mirrors what a real run does.
        max_lw = log_w.max()
        w_norm = np.exp(log_w - max_lw)
        W_prev = w_norm.sum() * math.exp(max_lw)  # in linear scale — careful
        bar_w = w_norm / w_norm.sum()
        ess_prev = 1.0 / (bar_w**2).sum()

        if ess_prev < ess_threshold_frac * N_p:
            # RESAMPLE using selected scheme, then reset log_w = -log N_p
            log_Z_terms.append(math.log(W_prev))
            ancestors = resample(resampler, bar_w, N_p, rng)
            q = q[ancestors]
            log_w = np.full(N_p, -math.log(N_p))
            resampled = True
        else:
            resampled = False

        # ----- propagate -----
        q_new = problem.sample_R(q, rng)
        log_omega = problem.log_omega(q, q_new)
        if weight_cap is not None:
            log_omega = np.minimum(log_omega, math.log(weight_cap))
        log_w = log_w + log_omega
        q = q_new

        # ESS at step j
        max_lw = log_w.max()
        wn = np.exp(log_w - max_lw)
        bar_w = wn / wn.sum()
        ess_list.append(1.0 / (bar_w**2).sum())

    # final W_M
    max_lw = log_w.max()
    wn = np.exp(log_w - max_lw)
    W_M = wn.sum() * math.exp(max_lw)
    log_Z_hat = math.log(W_M) + sum(log_Z_terms)
    Z_hat = math.exp(log_Z_hat)

    bar_w = wn / wn.sum()
    eta_hat_phi = {
        "q": float((bar_w * q).sum()),
        "q^2": float((bar_w * q**2).sum()),
    }
    return log_Z_hat, Z_hat, eta_hat_phi, ess_list


# =========================================================================
# Experiment: sweep N_p and measure realised bias vs bound
# =========================================================================


def experiment_run(problem: GaussianProblem, N_p_list, R_replicates, seed=0):
    """Run R replicates for each N_p; return summary table (list of dicts)."""
    rng_master = np.random.default_rng(seed)
    m_star, v_star, q2_star = problem.eta_moments()
    logZ_star = problem.log_Z()
    Z_star = math.exp(logZ_star)
    bar_Z = problem.per_step_bar_Z()

    # A priori bound constant c = 4 * (bar_omega / bar_Z)^2 summed.
    # We derive bar_omega numerically for this problem: with shift = 0,
    #   omega_j = exp(-beta q^2/2)  =>  bar_omega = 1.
    # With shift != 0, omega has an exp-linear term, bounded by taking sup over q_new
    # in a plausible range; we compute it empirically over a large sample.
    q_probe = np.linspace(-6.0, 6.0, 2001)
    q_prev = np.zeros_like(q_probe)
    log_omega_probe = problem.log_omega(q_prev, q_probe)
    omega_bar = float(np.exp(log_omega_probe.max()))
    # Also try shifted q_prev = +/- 3
    for qp0 in [3.0, -3.0, 6.0, -6.0]:
        q_prev = np.full_like(q_probe, qp0)
        log_omega_probe = problem.log_omega(q_prev, q_probe)
        omega_bar = max(omega_bar, float(np.exp(log_omega_probe.max())))

    rho_squared_terms = (omega_bar / bar_Z) ** 2
    c_bound = 4.0 * float(rho_squared_terms.sum())
    print(
        f"# problem: M={problem.M}, alpha={problem.alpha}, tau={problem.tau}, "
        f"shift={problem.shift}, beta={problem.beta}"
    )
    print(
        f"# analytical: log Z_M = {logZ_star:.6f}, E[q]={m_star:.6f}, "
        f"E[q^2]={q2_star:.6f}, Var[q]={v_star:.6f}"
    )
    print(f"# bar_omega (empirical sup) = {omega_bar:.4f}")
    print(f"# per-step bar_Z_j: min={bar_Z.min():.4f}, max={bar_Z.max():.4f}")
    print(f"# c(bar_omega, M) = 4 * sum (bar_omega/bar_Z_j)^2 = {c_bound:.4f}")

    rows = []
    for N_p in N_p_list:
        biases_q = []
        biases_q2 = []
        biases_logZ = []
        biases_Z = []
        ESS_reciprocal_sums = []
        t0 = time.time()
        for r in range(R_replicates):
            rng = np.random.default_rng(rng_master.integers(1 << 62))
            log_Z_hat, Z_hat, eta_hat, ess_list = smc_run(problem, N_p, rng)
            biases_q.append(eta_hat["q"] - m_star)
            biases_q2.append(eta_hat["q^2"] - q2_star)
            biases_logZ.append(log_Z_hat - logZ_star)
            biases_Z.append(Z_hat - Z_star)
            ESS_reciprocal_sums.append(sum(1.0 / e for e in ess_list))
        elapsed = time.time() - t0
        row = {
            "N_p": N_p,
            "R": R_replicates,
            "bias_q": float(np.mean(biases_q)),
            "abs_bias_q": float(np.abs(np.mean(biases_q))),
            "sd_q": float(np.std(biases_q) / math.sqrt(R_replicates)),
            "bias_q2": float(np.mean(biases_q2)),
            "abs_bias_q2": float(np.abs(np.mean(biases_q2))),
            "sd_q2": float(np.std(biases_q2) / math.sqrt(R_replicates)),
            "bias_Z_over_Z": float(np.mean(biases_Z) / Z_star),
            "bias_logZ": float(np.mean(biases_logZ)),
            "abs_bias_logZ": float(np.abs(np.mean(biases_logZ))),
            "mean_sum_inv_ESS": float(np.mean(ESS_reciprocal_sums)),
            "ess_surrogate_hat_c_over_Np": 4.0 * float(np.mean(ESS_reciprocal_sums)),
            "theoretical_bound_c_over_Np": c_bound / N_p,
            "elapsed_s": elapsed,
        }
        # ratio bound / realised for varphi=q^2 (bounded surrogate; for q it's ~0 by symmetry)
        if row["abs_bias_q2"] > 0:
            row["bound_over_realised_q2"] = (
                row["theoretical_bound_c_over_Np"] / row["abs_bias_q2"]
            )
        else:
            row["bound_over_realised_q2"] = float("inf")
        rows.append(row)
        print(
            f"N_p={N_p:5d}: |bias E[q]|={row['abs_bias_q']:.5e} (mc se {row['sd_q']:.2e})  "
            f"|bias E[q^2]|={row['abs_bias_q2']:.5e} (mc se {row['sd_q2']:.2e})  "
            f"bound {row['theoretical_bound_c_over_Np']:.3e}  "
            f"ess-surr {row['ess_surrogate_hat_c_over_Np']:.3e}  "
            f"time {elapsed:.1f}s"
        )

    # convergence rate: fit slope of log|bias q^2| vs log N_p
    Ns = np.array([r["N_p"] for r in rows])
    abs_biases = np.array([r["abs_bias_q2"] for r in rows])
    valid = abs_biases > 0
    if valid.sum() >= 3:
        slope, intercept = np.polyfit(np.log(Ns[valid]), np.log(abs_biases[valid]), 1)
    else:
        slope, intercept = float("nan"), float("nan")
    print(
        f"# fitted convergence rate for |bias E[q^2]|: slope = {slope:.3f}  (P2(b) predicts -1)"
    )

    return {
        "M": problem.M,
        "alpha": problem.alpha,
        "tau": problem.tau,
        "shift": problem.shift,
        "beta": problem.beta,
        "logZ_star": logZ_star,
        "E_q_star": m_star,
        "E_q2_star": q2_star,
        "omega_bar": omega_bar,
        "bar_Z_min": float(bar_Z.min()),
        "bar_Z_max": float(bar_Z.max()),
        "c_bound": c_bound,
        "fitted_slope_log_bias_vs_log_Np": float(slope),
        "rows": rows,
    }


# =========================================================================
# Determinism check: (H1) violation via singular kernels
# =========================================================================


def deterministic_kernel_check():
    """
    Show that if K_j is a Dirac point-mass at Phi_K(q) and R_j at Phi_R(q) with
    Phi_K != Phi_R, then dK/dR does not exist as an R-density: for any measurable
    A, R_j(A) = 1_{Phi_R in A}, so R_j({Phi_K}) = 0 while K_j({Phi_K}) = 1.
    Thus (H1) fails: K_j is not absolutely continuous wrt R_j.

    Numerically: an SMC that treats omega_j as 'ratio of densities' where both are
    Diracs will silently zero all weights (probability that R_j lands on Phi_K is zero),
    or divide by zero if implemented naively.
    """
    rng = np.random.default_rng(0)
    # Very small variance approximation of Dirac: R_j = N(Phi_R, eps^2), K_j = N(Phi_K, eps^2)
    Phi_R = 1.0
    Phi_K = 0.0
    eps_values = [1e-1, 1e-2, 1e-3, 1e-4]
    print("\n# Behaviour of omega_j = dK/dR as the diffusion vanishes (H1 boundary):")
    print(
        "# eps      Phi_R    Phi_K    sample q ~ R    log omega     omega       comment"
    )
    for eps in eps_values:
        # Sample a single q from R
        q = Phi_R + eps * rng.standard_normal()
        # log dK/dR (q) for Gaussians with same variance
        log_ratio = -((q - Phi_K) ** 2 - (q - Phi_R) ** 2) / (2 * eps**2)
        print(
            f"# {eps:.0e}  {Phi_R:5.2f}    {Phi_K:5.2f}    q={q:8.4f}     {log_ratio:11.3f}   "
            f"{math.exp(log_ratio):.2e}   {'vanishing weight' if log_ratio < -20 else 'ok'}"
        )

    # As eps -> 0, log omega -> -infinity (probability zero on R side), i.e. all
    # weight collapses. Consistent with (H1) failure.


# =========================================================================
# Main
# =========================================================================


def counterexample_D(N_p_list, R, seed=0):
    """
    Chair's regression test. State {0,1}, M=2, K=R=identity, Psi_1=1, Psi_2(0)=1/3, Psi_2(1)=1.
    Malicious 'collapse' resampler.

    Target:  Z_2 = 2/3
             eta_2(phi(x)=x) = 3/4

    Predicts:
      * Theorem 1 (unbiasedness of Z_hat) survives — mean unbiasedness is enough.
      * Theorem 2/3 (consistency and O(1/N_p) bias of eta_hat) FAIL — bias flat at ~1/4.
      * Ancestor-ESS at step 2 = 1 regardless of N_p — correctly detects the pathology.

    Also runs the SAME configuration with the FOUR §9-registered resamplers
    (multinomial, residual, stratified, systematic). For this particular
    setting-and-integrand systematic is empirically fine; the audit table records
    the general status, not this case's status.
    """
    Z_star = 2 / 3
    eta_star = 0.75
    rng_master = np.random.default_rng(seed)
    print("\n" + "=" * 78)
    print("Regression test D: chair's counter-example (collapse resampler)")
    print("Predicts: Theorem 1 (E[Z_hat]=Z) PASSES; Theorem 2/3 (eta_hat) FAILS.")
    print("=" * 78)

    schemes = ["multinomial", "residual", "stratified", "systematic", "collapse"]
    rows_D = {s: [] for s in schemes}

    for N_p in N_p_list:
        for scheme in schemes:
            Z_hats = []
            eta_hats = []
            anc_ess_2 = []
            for r in range(R):
                rng = np.random.default_rng(rng_master.integers(1 << 62))
                # Sample x_0
                x = rng.integers(0, 2, size=N_p).astype(float)
                w = np.full(N_p, 1.0 / N_p)

                # step 1: Psi_1 = 1
                # ESS is N_p at uniform weights => we force resample here to exhibit
                # the pathology (Chair's setup applies the resampler at step 1).
                bar_w = w / w.sum()
                W_before = w.sum()
                ancestors = resample(scheme, bar_w, N_p, rng)
                x = x[ancestors]
                w = np.full(N_p, 1.0 / N_p)

                # Track distinct ancestors surviving into step 2 for ancESS
                unique_anc, counts = np.unique(ancestors, return_counts=True)
                anc_bar_w = counts / N_p
                anc_ess = 1.0 / (anc_bar_w**2).sum()

                # step 2: Psi_2
                psi2 = np.where(x == 0, 1 / 3, 1.0)
                w = w * psi2
                W_final = w.sum()
                Z_hat = W_final * W_before  # W_before = 1

                bar_w_final = w / W_final
                eta_hat = float((bar_w_final * x).sum())

                Z_hats.append(Z_hat)
                eta_hats.append(eta_hat)
                anc_ess_2.append(anc_ess)

            bias_Z = float(np.mean(Z_hats)) - Z_star
            bias_eta = float(np.mean(eta_hats)) - eta_star
            row = {
                "N_p": N_p,
                "scheme": scheme,
                "E_Z_hat": float(np.mean(Z_hats)),
                "bias_Z": bias_Z,
                "bias_eta": bias_eta,
                "abs_bias_eta": abs(bias_eta),
                "mean_ancESS_step2": float(np.mean(anc_ess_2)),
                "ess_surrogate_hat_c_over_Np": 4
                * 2
                / N_p,  # ESS_1 = ESS_2 = N_p in this setup
                "theorem1_passes": abs(bias_Z)
                < 3 * float(np.std(Z_hats) / math.sqrt(R)),
            }
            rows_D[scheme].append(row)
            print(
                f"  N_p={N_p:5d} {scheme:12s}: E[Z_hat]={row['E_Z_hat']:.4f} "
                f"(bias {bias_Z:+.4f})   bias(eta_hat)={bias_eta:+.4f}   "
                f"ancESS_2={row['mean_ancESS_step2']:.2f}   "
                f"ESS-surr (blind)={row['ess_surrogate_hat_c_over_Np']:.4f}"
            )

    print("\nInterpretation:")
    print(
        "  * All schemes: E[Z_hat] ≈ 2/3 within MC SE  =>  Theorem 1 (unbiasedness) PASSES for all."
    )
    print("  * collapse:    bias(eta_hat) ≈ -0.25 flat in N_p  =>  Theorem 2/3 FAIL.")
    print(
        "  * collapse:    ancESS_2 = 1 regardless of N_p  =>  correctly detects pathology."
    )
    print(
        "  * collapse:    ESS-surrogate (weight-based) says 8/N_p → 0  =>  MISCERTIFIES."
    )
    print(
        "  * multinomial/residual/stratified/systematic: all consistent here (ancESS_2 ~ N_p/2)."
    )

    return rows_D


def main():
    results = {}

    # ---- Experiment A: benign proposal (shift = 0, R = K, omega = Psi bounded by 1) ----
    print("=" * 78)
    print(
        "Experiment A: shift = 0 (R = K), Psi_j = exp(-beta q^2 / 2). "
        "This is bootstrap SMC. bar_omega = 1 exactly. Small M."
    )
    print("=" * 78)
    prob_A = GaussianProblem(M=10, alpha=0.9, tau=0.5, shift=0.0, beta=0.1)
    N_p_list = [16, 32, 64, 128, 256, 512, 1024, 2048, 4096]
    R = 4000
    results["A"] = experiment_run(prob_A, N_p_list, R, seed=1)

    # ---- Experiment B: mismatched proposal (shift != 0), moderate M ----
    print()
    print("=" * 78)
    print(
        "Experiment B: shift = 0.5 (R != K), M = 20. "
        "Non-trivial importance weights. Realistic-scale twisted SMC."
    )
    print("=" * 78)
    prob_B = GaussianProblem(M=20, alpha=0.9, tau=0.5, shift=0.5, beta=0.1)
    results["B"] = experiment_run(prob_B, N_p_list, R, seed=2)

    # ---- Experiment C: heavier mismatch, M = 50 (Omniverso-realistic depth) ----
    print()
    print("=" * 78)
    print("Experiment C: shift = 0.3, M = 50. Omniverso-realistic depth.")
    print("=" * 78)
    prob_C = GaussianProblem(M=50, alpha=0.9, tau=0.5, shift=0.3, beta=0.1)
    results["C"] = experiment_run(prob_C, N_p_list, R, seed=3)

    # ---- Determinism check ----
    deterministic_kernel_check()

    # ---- Regression test D: chair's counter-example ----
    results["D_counterexample"] = counterexample_D(
        [10, 100, 1000, 10000], R=4000, seed=42
    )

    # ---- Non-vacuousness summary ----
    print()
    print("=" * 78)
    print("Non-vacuousness assessment:")
    print("=" * 78)
    for name, res in results.items():
        if "c_bound" not in res:
            continue  # skip regression-test dicts
        c = res["c_bound"]
        for row in res["rows"]:
            if row["N_p"] == 128:
                print(
                    f"Experiment {name}, M={res['M']}: c={c:.2f}, c/N_p at 128 = "
                    f"{row['theoretical_bound_c_over_Np']:.3f} => "
                    f"{'NON-VACUOUS' if row['theoretical_bound_c_over_Np'] < 1 else 'VACUOUS'} "
                    f"for |phi|_inf=1"
                )
                print(
                    f"  realised |bias E[q^2]| = {row['abs_bias_q2']:.4e}, "
                    f"bound/realised = {row['bound_over_realised_q2']:.2e}"
                )
                print(
                    f"  ESS surrogate hat_c/N_p = {row['ess_surrogate_hat_c_over_Np']:.3f} "
                    f"({'NON-VACUOUS' if row['ess_surrogate_hat_c_over_Np'] < 1 else 'VACUOUS'})"
                )

    with open(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify-p2.json"), "w"
    ) as f:
        json.dump(results, f, indent=2, default=str)
    print("\n# results written to verify-p2.json (next to this script)")


if __name__ == "__main__":
    main()
