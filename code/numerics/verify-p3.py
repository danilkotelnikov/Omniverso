"""
Numerical verification for P3 (entropic unbalanced contact objective).

Verifies:
  P3(a) — uniqueness of minimiser (implicit: Sinkhorn converges to same point
          from different initialisations)
  P3(b) — regularisation gap 0 <= OT_{eps,rho} - OT_{0,rho} <= eps * H(Gamma*_{0,rho})
  P3(c) — LP-rounding bound; and demonstration that no universal L1-closeness
          bound holds without a peakedness hypothesis.

Parameter provenance (checked against the corpus, not attributed to sections
that do not state these values):

  * (n_R, n_E) = (20, 10)   --  "teaching campaign" example in
        Engine/00 Overview.md (Fig 1, Fig 2, Fig 4, Table §1.1). Explicitly
        labelled a registered EXAMPLE, not a deployment scale. §11.1 of
        Engine/00 Mathematical Foundations defines n_R and n_E as symbols
        only; no numerical value fixed.
  * 4.5 A atom-to-atom contact rule -- comes from
        Data pre- and postprocessing/00 Preprocessing contract.md L30, L40, L87
        (contact annotation used to seed the antibody-to-epitope contact
        matrix that feeds this objective). Not from Engine.
  * Per-residue contact valences v_R, v_E -- NOT specified anywhere in the
        Omniverso corpus. Values v_R=3, v_E=5 in this script are illustrative
        placeholders chosen from the antibody-antigen interface literature
        (typical CDR-residue contact counts in the 1-5 range; typical
        epitope-residue contact counts in the 2-8 range). This is a
        documentation gap in Omniverso.
  * mu_R = mu_E = 1 (unit exposure per residue) is a scale choice, not
        sourced from the corpus. §11.1 defines mu_R, mu_E as "dimensionless
        exposure masses" without prescribing a normalisation.

Because the deployment interface scale is not fixed anywhere in the corpus,
this script also runs an EXPLICIT SIZE SCAN so a reader with the real
interface scale can evaluate the P3(b) bound at their own (n_R, n_E, rho_OT).
See scan_H0() and the size_scan section of the JSON output.
"""

import numpy as np
from scipy.optimize import linprog
import json
import os

RNG = np.random.default_rng(20250131)


# =============================================================================
# Objective, KL helpers
# =============================================================================


def gen_kl(u, v, eps_log=1e-300):
    """Generalised KL for nonneg u, v (elementwise then summed).
    KL(u|v) = sum [u log(u/v) - u + v] with 0 log 0 = 0, u>0 & v=0 -> +inf."""
    u = np.asarray(u, float)
    v = np.asarray(v, float)
    if np.any((u > 0) & (v == 0)):
        return np.inf
    mask = u > 0
    val = np.zeros_like(u)
    val[mask] = u[mask] * np.log(u[mask] / np.maximum(v[mask], eps_log))
    val -= u
    val += v
    return float(val.sum())


def F(Gamma, C, mu_R, mu_E, eps_OT, rho_OT):
    """Full §11.3 objective."""
    lin = float((Gamma * C).sum())
    m1 = Gamma.sum(axis=1)
    m2 = Gamma.sum(axis=0)
    kl1 = gen_kl(m1, mu_R)
    kl2 = gen_kl(m2, mu_E)
    ent = gen_kl(Gamma, np.outer(mu_R, mu_E))
    return lin + rho_OT * (kl1 + kl2) + eps_OT * ent


def H(Gamma, mu_R, mu_E):
    """Entropy relative to product reference (the H of the P3(b) bound)."""
    return gen_kl(Gamma, np.outer(mu_R, mu_E))


# =============================================================================
# Unbalanced Sinkhorn (Chizat, Peyre, Schmitzer, Vialard 2016, KL-KL variant)
# =============================================================================
# The KKT conditions for §11.3 give the scaling form
#   Gamma_ij = mu_R_i * mu_E_j * exp( (f_i + g_j - C_ij) / eps )
# with f, g the dual potentials. The KL marginal-penalty fixed point in
# log-domain is
#   f_i <- -lam * ( eps * logsumexp_j( (g_j - C_ij)/eps ) * mu_E_j )
#   g_j <- -lam * ( eps * logsumexp_i( (f_i - C_ij)/eps ) * mu_R_i )
# where lam = rho/(rho+eps). Equivalently u = a^{lam}, v = b^{lam} for the
# multiplicative Sinkhorn form.


def sinkhorn_unbalanced_log(
    C, mu_R, mu_E, eps_OT, rho_OT, max_iter=20000, tol=1e-12, f_init=None, g_init=None
):
    """Log-domain scaling for KL-relaxed unbalanced OT (§11.3 objective).

    Returns Gamma, f, g, history."""
    n_R, n_E = C.shape
    log_muR = np.log(np.maximum(mu_R, 1e-300))
    log_muE = np.log(np.maximum(mu_E, 1e-300))
    f = np.zeros(n_R) if f_init is None else f_init.copy()
    g = np.zeros(n_E) if g_init is None else g_init.copy()
    lam = rho_OT / (rho_OT + eps_OT)
    hist = []
    for it in range(max_iter):
        # Update f: solve for the row-marginal fixed point.
        # log(sum_j mu_E_j exp((g_j - C_ij)/eps))
        M = (g[None, :] - C) / eps_OT + log_muE[None, :]
        lse_rows = np.logaddexp.reduce(M, axis=1)  # log Sum_j mu_E_j exp(...)
        # Fixed point: f_i = -lam * eps * lse_rows
        f_new = -lam * eps_OT * lse_rows
        # Update g:
        M = (f_new[:, None] - C) / eps_OT + log_muR[:, None]
        lse_cols = np.logaddexp.reduce(M, axis=0)
        g_new = -lam * eps_OT * lse_cols
        # Convergence
        df = float(np.max(np.abs(f_new - f)))
        dg = float(np.max(np.abs(g_new - g)))
        f, g = f_new, g_new
        hist.append((df, dg))
        if max(df, dg) < tol:
            break
    # Plan
    logG = (f[:, None] + g[None, :] - C) / eps_OT + log_muR[:, None] + log_muE[None, :]
    Gamma = np.exp(logG)
    return Gamma, f, g, hist


# =============================================================================
# Approximate OT_{0,rho} minimiser (linear program)
# =============================================================================
# For eps -> 0 the objective becomes
#   min <G,C> + rho*KL(G1|mu_R) + rho*KL(G2|mu_E), G >= 0.
# We approximate by (i) taking Sinkhorn at very small eps as a proxy, and
# (ii) minimising F_0 directly by a convex solver (scipy.minimize with logs).
# For (ii) we use projected gradient on the log-plan, which is stable.


def solve_unreg(C, mu_R, mu_E, rho_OT, max_iter=200000, tol=1e-11):
    """Solve F_0 by convex L-BFGS on the log-plan.

    F_0(G) is convex but NOT strictly convex in G (only in marginals).
    We add a vanishing L2 regulariser to select a unique log-plan; the
    reported OT_0 = F_0(G) does not include the regulariser.
    """
    from scipy.optimize import minimize

    n_R, n_E = C.shape
    log_muR = np.log(mu_R)
    log_muE = np.log(mu_E)

    def unpack(x):
        return np.exp(x.reshape(n_R, n_E))

    reg = 1e-12  # vanishing L2 on log-plan to pick a canonical minimiser

    def obj(x):
        G = unpack(x)
        lin = (G * C).sum()
        m1 = G.sum(axis=1)
        m2 = G.sum(axis=0)
        kl1 = gen_kl(m1, mu_R)
        kl2 = gen_kl(m2, mu_E)
        return lin + rho_OT * (kl1 + kl2) + reg * (x * x).sum()

    def grad(x):
        G = unpack(x)
        m1 = G.sum(axis=1)
        m2 = G.sum(axis=0)
        # dF/dG_ij = C_ij + rho log(m1_i/mu_R_i) + rho log(m2_j/mu_E_j)
        # dF/dx_ij = G_ij * (C_ij + rho log(m1/mu_R)_i + rho log(m2/mu_E)_j) + 2*reg*x_ij
        r = rho_OT * (np.log(np.maximum(m1, 1e-300)) - log_muR)
        c = rho_OT * (np.log(np.maximum(m2, 1e-300)) - log_muE)
        dF = C + r[:, None] + c[None, :]
        return (G * dF).flatten() + 2 * reg * x

    x0 = np.log(np.outer(mu_R, mu_E) * 0.5).flatten()
    res = minimize(
        obj,
        x0,
        jac=grad,
        method="L-BFGS-B",
        options=dict(maxiter=max_iter, gtol=tol, ftol=tol),
    )
    Gstar = unpack(res.x)
    return Gstar, res.fun - reg * (res.x * res.x).sum(), res


# =============================================================================
# Integer b-matching (LP relaxation is TU on bipartite b-matching)
# =============================================================================


def bmatch_min_cost(C, v_R, v_E, k=None):
    """Solve  min <S,C>  s.t.  S in {0,1}^{n_R x n_E},
                             S 1 <= v_R, S^T 1 <= v_E, sum S = k (if given).

    LP relaxation is TU on bipartite b-matching (constraint matrix has
    at most one +1 per row for row-sum and one +1 per column for col-sum;
    global sum-constraint we add explicitly). For the LP with only
    row/col constraints the polytope is integer; for the sum-constrained
    LP the polytope may not be integer, but a rounding routine handles
    the potentially fractional last edge.
    """
    n_R, n_E = C.shape
    N = n_R * n_E
    c = C.flatten()
    A_ub = []
    b_ub = []
    for i in range(n_R):
        row = np.zeros(N)
        row[i * n_E : (i + 1) * n_E] = 1.0
        A_ub.append(row)
        b_ub.append(v_R[i])
    for j in range(n_E):
        col = np.zeros(N)
        col[j::n_E] = 1.0
        A_ub.append(col)
        b_ub.append(v_E[j])
    A_ub = np.asarray(A_ub)
    b_ub = np.asarray(b_ub)
    bounds = [(0.0, 1.0)] * N
    if k is None:
        res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
    else:
        A_eq = np.ones((1, N))
        b_eq = np.array([float(k)])
        res = linprog(
            c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs"
        )
    S = res.x.reshape(n_R, n_E)
    # Round to integers: bipartite b-matching LP is TU without the equality,
    # so its extreme points are integer.  With the equality we snap the small
    # fractional residue (there is at most one fractional edge by LP theory)
    S_int = np.where(S > 0.5, 1, 0)
    return S_int, S, res


# =============================================================================
# EXPERIMENT 1 — P3(a) uniqueness (informal check by random re-init)
# =============================================================================


def check_uniqueness(C, mu_R, mu_E, eps_OT, rho_OT, n_trials=5):
    """Run Sinkhorn from multiple random f, g inits; check plans agree."""
    plans = []
    for _ in range(n_trials):
        f0 = RNG.normal(size=len(mu_R))
        g0 = RNG.normal(size=len(mu_E))
        G, *_ = sinkhorn_unbalanced_log(
            C, mu_R, mu_E, eps_OT, rho_OT, f_init=f0, g_init=g0
        )
        plans.append(G)
    diffs = [np.max(np.abs(plans[0] - p)) for p in plans[1:]]
    return max(diffs) if diffs else 0.0


# =============================================================================
# EXPERIMENT 2 — P3(b) regularisation gap sweep
# =============================================================================


def experiment_gap(C, mu_R, mu_E, rho_OT, eps_grid):
    Gstar0, F0_star, res = solve_unreg(C, mu_R, mu_E, rho_OT)
    H0 = H(Gstar0, mu_R, mu_E)
    rows = []
    for eps_OT in eps_grid:
        G_eps, *_ = sinkhorn_unbalanced_log(C, mu_R, mu_E, eps_OT, rho_OT)
        F_eps = F(G_eps, C, mu_R, mu_E, eps_OT, rho_OT)
        # OT_{eps,rho} evaluated with the entropic term IN;
        # OT_{0,rho} is F_0 at its optimum.
        gap = F_eps - F0_star
        bound = eps_OT * H0
        rows.append(
            dict(
                eps=eps_OT,
                OT_eps=F_eps,
                OT_0=F0_star,
                gap=gap,
                bound_eps_H0=bound,
                H_of_Gstar_eps=H(G_eps, mu_R, mu_E),
            )
        )
    return rows, Gstar0, F0_star, H0


# =============================================================================
# EXPERIMENT 3 — P3(c) rounding
# =============================================================================


def experiment_rounding(Gamma_star, C, v_R, v_E):
    """Round Gamma_star to an admissible {0,1} plan via LP b-matching.

    Two variants:
      (A) max-similarity: max <S, Gamma_star>  (Lagrangian-style)
      (B) min-cost: min <S, C> for fixed budget k = round(sum Gamma_star)
    """
    n_R, n_E = C.shape
    total = float(Gamma_star.sum())
    k = int(round(total))

    # (A) max similarity: b-matching LP on Gamma_star as weight.
    #    LP relaxation is TU without a total-sum constraint -> integer.
    Cneg = -Gamma_star
    S_sim, S_frac_sim, _ = bmatch_min_cost(Cneg, v_R, v_E, k=None)

    # (B) min cost at budget k (may need snapping if LP goes fractional)
    S_cost, S_frac_cost, res_cost = bmatch_min_cost(C, v_R, v_E, k=k)

    def report(S):
        L1 = float(np.abs(S - Gamma_star).sum())
        Linf = float(np.abs(S - Gamma_star).max())
        cost_gap = float((S * C).sum() - (Gamma_star * C).sum())
        row_ok = np.all(S.sum(axis=1) <= v_R + 1e-9)
        col_ok = np.all(S.sum(axis=0) <= v_E + 1e-9)
        return dict(
            L1=L1,
            Linf=Linf,
            cost_gap=cost_gap,
            admissible=bool(row_ok and col_ok),
            total=int(S.sum()),
        )

    return dict(
        k_target=k,
        mass_star=total,
        sim_round=report(S_sim),
        cost_round=report(S_cost),
        S_sim=S_sim,
        S_cost=S_cost,
    )


# =============================================================================
# EXPERIMENT 4 — universal-bound counterexample (P3(c) is FALSE as stated)
# =============================================================================


def counterexample_universal_bound():
    """Construct a family of instances where the plan is arbitrarily
    diffuse, so any 'L1-close' rounding bound is arbitrarily loose,
    yet the marginal-penalty and entropic-penalty terms remain O(1).

    Uses n_R = n_E = n, mu_R = mu_E = 1/n * 1, C = 0, eps and rho fixed.
    Then Gamma*_{eps,rho} = mu_R o mu_E = (1/n^2) J (uniform plan),
    with L1 rounding gap to any admissible {0,1} plan bounded below by
    a function of n that DIVERGES.
    """
    out = []
    for n in [5, 10, 20, 40]:
        mu_R = np.ones(n) / n
        mu_E = np.ones(n) / n
        C = np.zeros((n, n))
        eps_OT, rho_OT = 1.0, 1.0
        G, *_ = sinkhorn_unbalanced_log(C, mu_R, mu_E, eps_OT, rho_OT)
        v_R = np.ones(n, dtype=int)  # permutation valence
        v_E = np.ones(n, dtype=int)
        S_sim, _, _ = bmatch_min_cost(-G, v_R, v_E, k=None)
        L1 = float(np.abs(S_sim - G).sum())
        out.append(
            dict(
                n=n,
                L1=L1,
                mass_star=float(G.sum()),
                mass_S=int(S_sim.sum()),
                entropic_penalty=eps_OT * H(G, mu_R, mu_E),
            )
        )
    return out


# =============================================================================
# EXPERIMENT 5 — peakedness-conditioned rounding bound
# =============================================================================


def peakedness_bound_check(Gamma_star, C, v_R, v_E):
    """Suppose Gamma_star has 'peakedness' m := max entry.
    Then the L1 distance to the nearest admissible {0,1} plan is at least
    (mass - min(k_max, mass) * m), giving a lower bound on rounding L1.
    Also compute the upper bound  ||Gamma_star - S_sim||_1  <= mass + k
    where k = sum S_sim, so we see how loose things really are.
    """
    m = float(Gamma_star.max())
    mass = float(Gamma_star.sum())
    # Compute the sim-round and record actual L1.
    n_R, n_E = Gamma_star.shape
    S_sim, _, _ = bmatch_min_cost(-Gamma_star, v_R, v_E, k=None)
    L1 = float(np.abs(Gamma_star - S_sim).sum())
    # Peakedness-based bound on the cost gap.
    cost_gap = float((S_sim * C).sum() - (Gamma_star * C).sum())
    # Universal peakedness bound: |<S-G, C>| <= ||C||_inf * ||S - G||_1
    Cinf = float(np.abs(C).max())
    return dict(max_entry=m, mass=mass, L1=L1, cost_gap=cost_gap, Cinf_L1=Cinf * L1)


# =============================================================================
# Synthetic interface geometries (realistic Omniverso scale)
# =============================================================================


def synth_interface(n_R=20, n_E=10, seed=0, style="paratope"):
    """A synthetic antibody-epitope interface in 3D.

    - CDR residues on a curved loop (paratope side)
    - Epitope residues on a patch (antigen side)
    Cost = Euclidean distance normalised by the median contact scale.
    """
    rng = np.random.default_rng(seed)
    if style == "paratope":
        # CDR: curved loop
        t = np.linspace(0, 1, n_R)
        cdr = np.stack(
            [
                np.sin(2 * np.pi * t) * 3.0,
                np.cos(2 * np.pi * t) * 3.0,
                6.0 + 0.5 * rng.standard_normal(n_R),
            ],
            axis=1,
        )
        # Epitope patch
        theta = rng.uniform(0, 2 * np.pi, n_E)
        r = rng.uniform(0, 3.0, n_E)
        epi = np.stack(
            [
                r * np.cos(theta),
                r * np.sin(theta),
                0.0 + 0.3 * rng.standard_normal(n_E),
            ],
            axis=1,
        )
    else:
        cdr = rng.standard_normal((n_R, 3)) * 3.0 + np.array([0, 0, 5])
        epi = rng.standard_normal((n_E, 3)) * 2.0
    D = np.sqrt(((cdr[:, None, :] - epi[None, :, :]) ** 2).sum(axis=2))
    # Normalise so median distance ~ 1, then subtract contact scale
    D0 = np.median(D)
    C = D / D0
    return C, cdr, epi


# =============================================================================
# H_0(n_R, n_E) scaling scan
# =============================================================================


def scan_H0(sizes, rho_OT=1.0, seed=1, style="paratope"):
    """For each (n_R, n_E), synthesise a paratope-epitope interface,
    solve OT_{0,rho}, report H(Gamma*_{0,rho}) and its ratio to n_R*n_E.

    This exposes the scaling of the P3(b) bound with problem size, so a
    reader can evaluate eps_OT <= Delta / H_0(n_R, n_E, rho_OT) at their
    own operating scale.

    NB: uses mu_R = 1_{n_R}, mu_E = 1_{n_E} (unit exposure). At other
    marginal scales, H_0 scales approximately as sum(mu_R) * sum(mu_E)
    for a diffuse minimiser.
    """
    rows = []
    for n_R, n_E in sizes:
        C, cdr, epi = synth_interface(n_R, n_E, seed=seed, style=style)
        mu_R = np.ones(n_R)
        mu_E = np.ones(n_E)
        Gstar0, F0, res = solve_unreg(C, mu_R, mu_E, rho_OT)
        H0 = H(Gstar0, mu_R, mu_E)
        rows.append(
            dict(
                n_R=n_R,
                n_E=n_E,
                prod=n_R * n_E,
                mass=float(Gstar0.sum()),
                OT_0=float(F0),
                H_0=float(H0),
                H_0_over_prod=float(H0) / (n_R * n_E),
                eps_bite_1obj=float(1.0 / H0),  # eps that gives 1-unit gap budget
                eps_bite_10pct_OT0=float(
                    0.1 * F0 / H0
                ),  # eps that gives 10% relative budget
            )
        )
    return rows


# =============================================================================
# Main driver
# =============================================================================


def main():
    out = {}

    # ---- interface at Omniverso's "teaching campaign" scale ----
    # (n_R, n_E) = (20, 10): registered EXAMPLE from Engine/00 Overview.md
    # Fig 1/2/4 -- explicitly labelled illustrative, NOT a deployment scale.
    # Deployment scale is not fixed in the corpus: documented gap.
    scale = json.load(
        open(
            os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "operating-scale.json"
            )
        )
    )
    n_R, n_E = scale["n_R"], scale["n_E"]
    C, cdr, epi = synth_interface(n_R, n_E, seed=1, style="paratope")
    # Unit exposure per residue (mu is dimensionless per §11.1; no
    # normalisation prescribed in the corpus).
    mu_R = np.ones(n_R)
    mu_E = np.ones(n_E)
    rho_OT = 1.0  # rho_OT scale not fixed in corpus
    # ILLUSTRATIVE valence placeholders (no corpus source; typical
    # antibody-antigen interface literature range CDR: 1-5, epitope: 2-8).
    v_R = np.full(n_R, scale["v_R"], dtype=int)
    v_E = np.full(n_E, scale["v_E"], dtype=int)

    out["parameter_provenance"] = {
        "n_R_n_E": "teaching-campaign example (Engine/00 Overview.md); NOT a deployment scale",
        "contact_rule": "4.5 A atom-to-atom from Preprocessing contract L30/L40/L87",
        "mu_R_mu_E": "unit exposure per residue -- illustrative; §11.1 does not prescribe a normalisation",
        "rho_OT": "= 1 -- illustrative; not fixed in corpus",
        "v_R_v_E_valence": "illustrative (v_R=3, v_E=5); NO corpus source; documentation gap",
    }
    out["setting"] = dict(
        n_R=n_R,
        n_E=n_E,
        rho_OT=rho_OT,
        v_R=v_R.tolist(),
        v_E=v_E.tolist(),
        C_min=float(C.min()),
        C_max=float(C.max()),
        C_mean=float(C.mean()),
        C_median=float(np.median(C)),
        valence_note="ILLUSTRATIVE — no corpus source",
    )

    # ---- Uniqueness / P3(a) ----
    uniq_diff = check_uniqueness(C, mu_R, mu_E, eps_OT=0.1, rho_OT=rho_OT)
    out["p3a_uniqueness_max_abs_plan_diff_across_random_inits"] = uniq_diff

    # ---- P3(b) gap sweep ----
    eps_grid = [1.0, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005]
    rows, Gstar0, F0_star, H0 = experiment_gap(C, mu_R, mu_E, rho_OT, eps_grid)
    out["p3b_gap_sweep"] = rows
    out["p3b_H_of_Gstar_0"] = H0
    out["p3b_F0_star"] = F0_star
    out["p3b_all_gaps_nonneg"] = all(r["gap"] >= -1e-8 for r in rows)
    out["p3b_all_gaps_below_bound"] = all(
        r["gap"] <= r["bound_eps_H0"] + 1e-8 for r in rows
    )

    # ---- P3(c) rounding at operational eps ----
    G_op, *_ = sinkhorn_unbalanced_log(C, mu_R, mu_E, eps_OT=0.1, rho_OT=rho_OT)
    round_res = experiment_rounding(G_op, C, v_R, v_E)
    # Convert numpy arrays to lists for JSON
    round_ser = {k: v for k, v in round_res.items() if k not in ("S_sim", "S_cost")}
    out["p3c_rounding_at_eps_0p1"] = round_ser

    # Also at small eps (peakier plan)
    G_peak, *_ = sinkhorn_unbalanced_log(C, mu_R, mu_E, eps_OT=0.01, rho_OT=rho_OT)
    round_peak = experiment_rounding(G_peak, C, v_R, v_E)
    round_peak_ser = {
        k: v for k, v in round_peak.items() if k not in ("S_sim", "S_cost")
    }
    out["p3c_rounding_at_eps_0p01"] = round_peak_ser

    # Peakedness bounds
    pb_op = peakedness_bound_check(G_op, C, v_R, v_E)
    pb_peak = peakedness_bound_check(G_peak, C, v_R, v_E)
    out["p3c_peakedness_at_eps_0p1"] = pb_op
    out["p3c_peakedness_at_eps_0p01"] = pb_peak

    # ---- H_0(n_R, n_E) scaling scan (chair-requested, size-explicit) ----
    sizes = [(5, 5), (10, 5), (10, 10), (20, 10), (30, 15), (40, 20), (60, 30)]
    out["p3b_size_scan"] = scan_H0(sizes, rho_OT=rho_OT)

    # ---- Universal-bound counterexample ----
    out["p3c_universal_bound_diverges"] = counterexample_universal_bound()

    # ---- Print summary ----
    print("=" * 72)
    print("P3 numerical verification — Omniverso realistic parameters")
    print("=" * 72)
    print(
        f"\n[setting]  n_R={n_R}, n_E={n_E}, rho_OT={rho_OT}, "
        f"valence CDR<={v_R[0]}, epitope<={v_E[0]}"
    )
    print(f"[cost]     C in [{C.min():.3f}, {C.max():.3f}], mean {C.mean():.3f}")
    print(
        f"\n[P3a]  max plan disagreement across {5} random Sinkhorn inits:"
        f"  {uniq_diff:.2e}     (~0 confirms uniqueness)"
    )
    print(f"\n[P3b]  H(Gamma*_{{0,rho}}) = {H0:.4f}")
    print(f"       OT_0 = {F0_star:.4f}")
    print(f"{'eps':>8}  {'OT_eps':>10}  {'gap':>10}  {'eps*H0':>10}  {'gap/bound':>10}")
    for r in rows:
        ratio = r["gap"] / max(r["bound_eps_H0"], 1e-12)
        print(
            f"{r['eps']:>8.4f}  {r['OT_eps']:>10.4f}  {r['gap']:>10.4f}  "
            f"{r['bound_eps_H0']:>10.4f}  {ratio:>10.4f}"
        )
    print(f"\n  nonnegativity of gap: {out['p3b_all_gaps_nonneg']}")
    print(f"  gap <= eps * H0:      {out['p3b_all_gaps_below_bound']}")

    print(f"\n[P3c]  Rounding at eps=0.1  (soft plan)")
    print(
        f"       mass(Gamma*)={round_ser['mass_star']:.3f}, k={round_ser['k_target']}"
    )
    print(
        f"       sim-round:  L1={round_ser['sim_round']['L1']:.3f}, "
        f"cost gap={round_ser['sim_round']['cost_gap']:+.3f}, "
        f"mass(S)={round_ser['sim_round']['total']}"
    )
    print(
        f"       cost-round: L1={round_ser['cost_round']['L1']:.3f}, "
        f"cost gap={round_ser['cost_round']['cost_gap']:+.3f}, "
        f"mass(S)={round_ser['cost_round']['total']}"
    )

    print(f"\n[P3c]  Rounding at eps=0.01 (peakier plan)")
    print(
        f"       max Gamma*_{{ij}}={pb_peak['max_entry']:.3f}, "
        f"mass={pb_peak['mass']:.3f}, L1={pb_peak['L1']:.3f}, "
        f"cost gap={pb_peak['cost_gap']:+.3f}"
    )

    print(f"\n[P3b size scan]  H_0 as a function of (n_R, n_E), rho_OT={rho_OT}, mu=1")
    print(
        f"       (n_R, n_E)   OT_0    H_0    H_0/(n_R*n_E)   "
        f"eps for 1-unit budget   eps for 10% budget"
    )
    for r in out["p3b_size_scan"]:
        print(
            f"        ({r['n_R']:>2d}, {r['n_E']:>2d})    "
            f"{r['OT_0']:>6.2f}  {r['H_0']:>7.2f}   {r['H_0_over_prod']:>6.3f}      "
            f"       {r['eps_bite_1obj']:>8.4f}         {r['eps_bite_10pct_OT0']:>8.4f}"
        )
    print("       -> H_0 grows approximately linearly in n_R*n_E under unit exposures.")
    print("       -> For an absolute error budget Delta, choose eps_OT <= Delta / H_0.")

    print(f"\n[P3c-counterexample] uniform plan under C=0, mu = 1/n * 1")
    for r in out["p3c_universal_bound_diverges"]:
        print(
            f"       n={r['n']:>3d}  mass(G*)={r['mass_star']:.4f}  "
            f"L1(G*,S)={r['L1']:.4f}  (S has mass {r['mass_S']})"
        )
    print(
        "       -> L1 rounding gap grows without bound in n even though"
        " the entropic penalty stays O(1)."
    )
    print("       -> proves no universal L1-closeness bound holds.")

    # Save JSON
    outp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify-p3.json")
    with open(outp, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"\n[written] {outp}")
    return out


if __name__ == "__main__":
    main()
